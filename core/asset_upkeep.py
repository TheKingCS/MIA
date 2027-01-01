"""
core.asset_upkeep
===================

A new vehicle, tool or appliance gets its maintenance schedule by itself (DEC-0319; Zac, 2026-12-30: "MIA should be
able to look up newly added assets and build maintenance schedules based on public information about the assets and
automatically do so when a new asset is added"). core/upkeep_lookup.py finds the schedule; this puts it on the asset.

When: the background job `asset_upkeep` (`tick`, every minute) takes one asset that needs it (`needs_look`), so it
doesn't matter how it was added (the web, the phone, by voice, the classic window). That is one added since the
feature began (`SINCE`) with no upkeep of its own, or one already looked up whose make, model or year has changed
since, or one whose look has to be tried again (offline, a site that didn't answer, his search engine not running).
A person can ask for any asset, old ones too: the action `asset.upkeep_lookup` (its page's Look Up Its Upkeep) and
the tool `look_up_upkeep`. Property and plants are left out: they have no maker's schedule.

How: the web is read on a thread of its own (`start`), so the store lock is never held for it; then `apply`, under
the lock, adds the jobs:
- a job one of his own tasks already covers is left out (`upkeep_lookup.job_keys`);
- each counts from the day he got it, or the day he told MIA when that's long after (`starting_day`), and from the
  odometer or hours once one is logged. It is never written as done (core/maintenance_manager.py);
- on a second look (he gave the year) the tasks MIA made are corrected in place, except any he changed; one he
  deleted isn't brought back, and one the better schedule doesn't have is named to him, never deleted for him.

What allows it: his request is the standing yes for `maintenance_task.add` and `.edit` on this, through
`grants.require`, so "stop everything" holds it; `maintenance.auto_upkeep` turns it off (the page's switch, action
`asset.upkeep_auto`, tool `set_upkeep_lookup`). Each schedule is one undoable change, and one he undoes is not looked
up again. What leaves the computer is the make, model and year at most, never the asset's name, notes or serial
number (`facts_of`), and nothing at all while `online.lookup` is off (`online_lookup.allowed`).

What's kept on the asset (`MaintenanceAsset.upkeep`): status, what it was looked up as (`for`), when, the source and
its address, the reminder system's sentence, when to try again, and each task made with the values MIA gave it.
"""

from __future__ import annotations

import os
import re
import threading
from datetime import date, datetime, timedelta
from typing import Callable, Optional

from core.actions import ACTION_TYPES, ActionError, ActionType
from core.logger import get_logger
from core.upkeep_lookup import EXACT, NONE, PAGE, SHARED, TYPICAL, Facts, Found, _names, find, job_keys

log = get_logger(__name__)

SINCE = "2026-12-30"  # assets added from this day on are looked up by themselves
SETTING = "maintenance.auto_upkeep"
LEFT_OUT = ("Property", "Garden/Plant")
LATER, UNDONE = "later", "undone"
RETRY = {LATER: timedelta(hours=6), TYPICAL: timedelta(days=1)}
RECENT_DAYS = 90
BIG_JOB = 50000  # miles between services from which one missed before he had it is worth naming
WAITING = " Its own needs my search engine, which isn't running on this computer yet; I'll look again once it is."
_looking: set = set()  # asset ids being looked up now, in this process
_lock = threading.Lock()


# ------------------------------------------------------------------ what's known about it


def vin_year(serial: str) -> Optional[int]:
    """Pure logic. The model year a car's VIN says (its 10th character; the 7th tells 1980 to 2009 from 2010 on), read
    here without sending it anywhere; None for anything that isn't a VIN."""
    vin = re.sub(r"[\s-]", "", str(serial or "")).upper()
    if not re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", vin):
        return None
    at = "ABCDEFGHJKLMNPRSTVWXY123456789".find(vin[9])
    if at < 0:
        return None
    year = 1980 + at + (30 if vin[6].isalpha() else 0)
    return year if year <= date.today().year + 2 else None


def year_of(asset) -> Optional[int]:
    """Pure logic. An asset's model year: the one kept, else one in its model or name ("2019 Ford F-150"), else its
    VIN's; None when nothing says."""
    if asset.year:
        return int(asset.year)
    for words in (asset.model, asset.name):
        said = re.search(r"(?<![\d.])(19[5-9]\d|20[0-4]\d)(?![\d.])", words or "")
        if said and int(said.group(1)) <= date.today().year + 2:
            return int(said.group(1))
    return vin_year(asset.serial_number) if asset.category == "Vehicle" else None


def facts_of(asset) -> Facts:
    """Pure logic. What the lookup is given: kind, make, model and year, and its other words (read here to tell what
    it is, never sent)."""
    return Facts(asset.category, (asset.manufacturer or "").strip(), (asset.model or "").strip(), year_of(asset),
                 f"{asset.name} {asset.notes}")


def identity(asset) -> str:
    """Pure logic. What it was looked up as, to notice when that changes: kind, make, model and year."""
    facts = facts_of(asset)
    return "|".join((facts.category, facts.make.lower(), facts.model.lower(), str(facts.year or "")))


def automatic(context) -> bool:
    """Whether new assets are looked up by themselves (on unless he turned it off)."""
    config = getattr(context, "config", None)
    try:
        return bool(config.get(SETTING, True)) if config is not None else True
    except (AttributeError, TypeError):
        return True


def needs_look(asset, tasks: list, now: datetime) -> bool:
    """Pure logic. Whether MIA should look this asset up by herself now (see the module's opening)."""
    kept = asset.upkeep or {}
    status = kept.get("status", "")
    if asset.category in LEFT_OUT or status == UNDONE:
        return False
    if not status:
        return (asset.created_at or "")[:10] >= SINCE and not tasks
    if kept.get("for") != identity(asset):
        return True
    return bool(kept.get("retry")) and kept["retry"] <= now.isoformat(timespec="seconds")


def starting_day(asset, today: date) -> str:
    """Pure logic. The day its jobs count from: the day he got it when that's within RECENT_DAYS, else today."""
    try:
        got = date.fromisoformat((asset.purchase_date or "")[:10])
    except ValueError:
        return today.isoformat()
    return got.isoformat() if timedelta(0) <= today - got <= timedelta(days=RECENT_DAYS) else today.isoformat()


# ------------------------------------------------------------------ putting it on the asset


def _task_fields(job) -> dict:
    """Pure logic. A job as a maintenance task's fields: by miles or hours with its days as "whichever comes first",
    else by the calendar."""
    if job.miles or job.hours:
        return {"title": job.title, "trigger_type": "mileage" if job.miles else "runtime", "interval_days": None,
                "meter_unit": "miles" if job.miles else "hours", "meter_interval": job.miles or job.hours,
                "calendar_fallback_days": job.days, "first_at_meter": job.first_miles}
    return {"title": job.title, "trigger_type": "calendar", "interval_days": job.days, "meter_unit": "",
            "meter_interval": None, "calendar_fallback_days": None, "first_at_meter": None}


def _shape(task) -> list:
    """Pure logic. A task's title and intervals as `Job.shape` has them, to see whether a person changed it."""
    return [task.title, task.meter_interval, task.interval_days or task.calendar_fallback_days]


def _allowed(kind: str, asked: bool, granted: bool) -> bool:
    """Whether this change may be made now: he asked for it, or MIA's own start under his standing yes
    (core/grants.require, which "stop everything" holds)."""
    from core import grants

    try:
        grants.require(kind, grants.PERSON if asked else grants.MIA, granted=granted)
        return True
    except ActionError:
        return False


def apply(context, asset_id: str, found: Found, asked: bool = False, now: Optional[datetime] = None) -> Optional[dict]:
    """Puts what was found on the asset as one undoable change (see the module's opening): {added, changed (titles),
    left (tasks MIA made that the better schedule doesn't have)}; None when the asset is gone or it isn't allowed
    now. The caller holds the store lock."""
    from core import life_events
    from core.person_settings import person_id
    from core.undo_log import outside_undo, recording

    now = now or datetime.now()
    store = context.maintenance
    asset = store.get_asset(asset_id)
    granted = automatic(context)
    if asset is None or not _allowed("maintenance_task.add", asked, granted) or not _allowed(
            "maintenance_task.edit", asked, granted):
        return None
    before = dict(asset.upkeep or {})
    kept_jobs = {k: dict(v) for k, v in (before.get("jobs") or {}).items()}
    mine = {v.get("task") for v in kept_jobs.values()}
    his = set().union(*[job_keys(t.title) for t in store.tasks_for_asset(asset_id) if t.task_id not in mine] or [set()])
    better = found.status in (EXACT, SHARED, PAGE) or not kept_jobs
    done: dict = {"added": [], "changed": [], "left": []}
    with outside_undo():  # what "undo that" goes back to: undone, so she doesn't just do it again
        store.update_asset(asset_id, upkeep={**before, "status": UNDONE, "for": identity(asset), "retry": ""})
    with recording("asset_upkeep", person_id(context)) as change:
        for job in found.jobs if better else ():
            fields, was = _task_fields(job), kept_jobs.get(job.key)
            fields["notes"] = f"{job.note} From {found.source}.".strip()
            fields["source"] = found.url or found.source
            if was is not None:
                task = store.get_task(was.get("task", ""))
                if task is None or _shape(task) != was.get("shape"):
                    continue  # he deleted it, or it's his way now
                if was["shape"] != job.shape():
                    store.update_task(task.task_id, **fields)
                    if getattr(context, "data_logger", None) is not None:
                        store.restart_meter(task.task_id)
                    done["changed"].append(job.title)
                else:
                    store.update_task(task.task_id, notes=fields["notes"], source=fields["source"])
                kept_jobs[job.key] = {"task": task.task_id, "shape": job.shape()}
                continue
            if job.key.partition(":")[0] in his:
                continue
            task = store.add_task(asset_id, starts_on=starting_day(asset, now.date()), **fields)
            kept_jobs[job.key] = {"task": task.task_id, "shape": job.shape()}
            done["added"].append(job.title)
        if better and found.jobs:
            wanted = {job.key for job in found.jobs}
            done["left"] = [t.title for key, v in kept_jobs.items() if key not in wanted
                            for t in [store.get_task(v.get("task", ""))] if t is not None and not t.last_completed]
        retry = (now + RETRY[TYPICAL]).isoformat(timespec="seconds") if found.waiting else ""
        shown = found if better else Found(before.get("status", ""), (), before.get("source", ""), before.get("url", ""),
                                           before.get("reminder", ""), before.get("years", ""))
        store.update_asset(asset_id, upkeep={
            "status": shown.status or found.status, "for": identity(asset), "at": now.isoformat(timespec="minutes"),
            "source": shown.source, "url": shown.url, "reminder": shown.reminder, "years": shown.years,
            "retry": retry, "waiting": found.waiting, "jobs": kept_jobs})
        if getattr(context, "data_logger", None) is not None:
            store.catch_up_meter(asset_id)
        if done["added"] or done["changed"]:
            life_events.record(store, "upkeep_found", f"Upkeep schedule for {asset.name}: "
                               f"{len(done['added'])} added, {len(done['changed'])} corrected", [f"asset:{asset_id}"],
                               {"source": found.source, "url": found.url}, source="mia")
    undo = getattr(context, "undo", None)
    if undo is not None and change.files and (done["added"] or done["changed"]):
        change.by, change.summary = "mia", f"Built the upkeep schedule for {asset.name}"
        undo.add(change)
    return done


def _not_now(context, asset_id: str, now: datetime) -> None:
    """Notes that the look has to be tried again later (offline, or a site that didn't answer), keeping what an
    earlier look found. Not part of any undo."""
    from core.undo_log import outside_undo

    asset = context.maintenance.get_asset(asset_id)
    if asset is None:
        return
    kept = dict(asset.upkeep or {})
    with outside_undo():
        context.maintenance.update_asset(asset_id, upkeep={
            **kept, "status": kept.get("status") or LATER, "for": identity(asset),
            "retry": (now + RETRY[LATER]).isoformat(timespec="seconds")})


# ------------------------------------------------------------------ what she says


def _needs(context, asset) -> list:
    """What would make its schedule better, said shortly: the model year (a vehicle's), then the odometer or hours."""
    kept, out = asset.upkeep or {}, []
    if asset.category == "Vehicle" and year_of(asset) is None:
        out.append("year")
    tasks = [t for t in context.maintenance.tasks_for_asset(asset.asset_id) if t.source and t.is_meter_task]
    try:
        unread = [t for t in tasks if not context.maintenance.readings_for_task(t.task_id)]
    except AttributeError:  # no data logger on this MIA
        unread = []
    if kept.get("jobs") and unread:
        out.append("hours" if unread[0].trigger_type == "runtime" else "mileage")
    return out


def _ask_for(context, asset) -> str:
    """The sentence asking for what's missing ("" when nothing is)."""
    needs = _needs(context, asset)
    said = {"year": "its model year (Edit, on its page)",
            "mileage": f"its mileage (\"{asset.name} is at 60,000 miles\")",
            "hours": f"its hours (\"120 hours on {asset.name}\")"}
    if not needs:
        return ""
    why = "so I use the right year's schedule and know what's due" if len(needs) == 2 else (
        "and I'll use that year's own schedule" if needs == ["year"] else "so I know what's due")
    return f" Tell me {' and '.join(said[n] for n in needs)}, {why}."


def _before_him(context, asset) -> str:
    """The sentence naming the big jobs (every BIG_JOB miles or more) its mileage says were already due once, before
    MIA kept track: nobody has said they were done, so the next mark alone would hide them ("" for none)."""
    passed = [t for t in context.maintenance.tasks_for_asset(asset.asset_id)
              if t.source and t.trigger_type == "mileage" and not t.last_completed and (t.meter_interval or 0) >= BIG_JOB
              and (t.starts_at_meter or 0) >= (t.first_at_meter or t.meter_interval)]
    if not passed:
        return ""
    jobs = "; ".join(f"{t.title[:1].lower()}{t.title[1:]} (at {t.starts_at_meter:,.0f} miles)" for t in passed[:5])
    return (f" At its mileage these were already due once: {jobs}. If you can't find a record of one, count it as due "
            "now; if it was done, press Done on it with the mileage it was done at.")


def said(context, asset, found: Found, done: dict) -> str:
    """What MIA tells him once a schedule is on (or that she found none): how many jobs, from where, what they count
    from, what was corrected or left over, and what she still needs."""
    what = " ".join(p for p in (str(year_of(asset) or ""), asset.manufacturer, asset.model) if p)
    name = asset.name if not what or what.lower() in asset.name.lower() else f"{asset.name} ({what})"
    if not found.jobs and found.waiting:
        return f"I don't have a maintenance schedule for {name}." + WAITING
    if not found.jobs:
        return (f"I couldn't find a maintenance schedule for {name}. "
                + ("Add its make and model and I'll look again." if not (asset.manufacturer and asset.model)
                   else "Add its jobs from the manual, or put the manual in its documents."))
    parts = []
    kind = {EXACT: f"from its {found.years} maker's schedule", PAGE: f"from {found.source}",
            SHARED: f"from the middle of its maker's intervals for {found.years}",
            TYPICAL: f"at {found.source}"}[found.status]
    if done["changed"]:
        more = f" and added {len(done['added'])}" if done["added"] else ""
        parts.append(f"I corrected {len(done['changed'])} of {name}'s maintenance jobs{more}, {kind}.")
    elif done["added"]:
        count = len(done["added"])
        start = date.fromisoformat(starting_day(asset, date.today()))
        parts.append(f"{name} has {count} maintenance job{'s' if count != 1 else ''} now, {kind}. They count from "
                     f"{start:%b} {start.day}, since I don't know when each was last done.")
    if done["left"]:
        parts.append(f"This schedule doesn't list: {', '.join(done['left'][:4])}. Delete any that don't apply.")
    if not parts:
        parts.append(f"{name}'s upkeep already has what I found.")
    return " ".join(parts) + (WAITING if found.waiting else "") + _before_him(context, asset) + _ask_for(context, asset)


def _say(context, asset, words: str) -> None:
    """Tells him through the communication gate (it's a message he didn't wait for on a screen)."""
    from core.communication_gate import TIMELY, Candidate

    gate = getattr(context, "communication", None)
    if gate is None:
        return
    try:
        gate.offer(Candidate(topic="asset_upkeep", title=f"Upkeep for {asset.name}", message=words, urgency=TIMELY,
                             source="maintenance", fingerprint=f"{asset.asset_id}|{identity(asset)}|{words[:80]}"))
    except Exception:  # noqa: BLE001 - the schedule is on the asset whether or not it's said
        log.exception("Couldn't say that an upkeep schedule was built")


# ------------------------------------------------------------------ looking


def _read_page(url: str) -> str:
    """One page a search found: https, on the public internet at every hop (never this computer or the home network,
    core/connectors._public), read like World Intelligence reads a source (its agent, size and time limits)."""
    import urllib.request

    from core import world_sources
    from core.connectors import LinkError, _public, clean_link

    def check(address: str) -> str:
        """The address, or LinkError when it isn't a public https one."""
        address = clean_link(address)
        if not _public(re.sub(r":\d+$", "", address.split("/")[2].rpartition("@")[2])):
            raise LinkError("That address isn't on the public internet.")
        return address

    class _Checked(urllib.request.HTTPRedirectHandler):
        """Follows a redirect only to another public https address."""

        def redirect_request(self, req, fp, code, msg, headers, newurl):
            """The next hop, checked like the first."""
            return super().redirect_request(req, fp, code, msg, headers, check(newurl))

    opener = urllib.request.build_opener(_Checked, urllib.request.HTTPSHandler(context=world_sources._context()))
    request = urllib.request.Request(check(url), headers={"User-Agent": world_sources.AGENT})
    with opener.open(request, timeout=world_sources.TIMEOUT) as answer:
        return answer.read(world_sources.MAX_BYTES).decode("utf-8", errors="replace")


def look(context, facts: Facts) -> Found:
    """The real look, off the store lock: the carmaker schedules read directly, the search through his own engine, her
    local model for a page's words."""
    from core import online_lookup, world_sources

    llm = getattr(context, "llm", None)

    def ask(messages: list) -> str:
        """Her local model's answer ("" when it doesn't)."""
        reply = llm.chat_with_tools(messages, tools=[]) if llm is not None else None
        return getattr(reply, "content", "") or "" if reply is not None else ""

    return find(facts, world_sources.get, lambda words: online_lookup.search(context, words), ask, _read_page)


def start(context, asset_id: str, asked: bool = False, finder: Optional[Callable] = None,
          wait: bool = False) -> bool:
    """Looks an asset up on a thread of its own and puts what's found on it; False when it's gone or already being
    looked up. `finder` (facts -> Found) and `wait` are for tests."""
    from contextlib import nullcontext

    store = getattr(context, "maintenance", None)
    asset = store.get_asset(asset_id) if store is not None else None
    if asset is None:
        return False
    with _lock:
        if asset_id in _looking:
            return False
        _looking.add(asset_id)
    facts = facts_of(asset)

    def run() -> None:
        """The thread: find, then under the store lock apply (if it's still the same asset), then say."""
        now = datetime.now()
        try:
            try:
                found = finder(facts) if finder is not None else look(context, facts)
            except Exception as problem:  # noqa: BLE001 - offline, refused or a broken page: tried again later
                log.info("Upkeep lookup didn't finish (%s: %s)", type(problem).__name__, problem)
                found = None
            words = ""
            with getattr(context, "store_lock", None) or nullcontext():
                current = context.maintenance.get_asset(asset_id)
                if current is None or facts_of(current) != facts:
                    return  # gone, or he changed what it is meanwhile: the next look has it
                if found is None:
                    _not_now(context, asset_id, now)
                    words = (f"I couldn't reach the maintenance schedules for {current.name} just now. I'll try again "
                             "in a few hours." if asked else "")
                else:
                    retried = bool((current.upkeep or {}).get("retry"))
                    done = apply(context, asset_id, found, asked=asked, now=now)
                    current = context.maintenance.get_asset(asset_id)
                    # a daily retry that found nothing new isn't worth a message
                    if done is not None and (asked or not retried or done["added"] or done["changed"]):
                        words = said(context, current, found, done)
            if words:
                _say(context, current, words)
        except Exception:  # noqa: BLE001 - a look that fails never stops MIA
            log.exception("Building an upkeep schedule failed")
        finally:
            with _lock:
                _looking.discard(asset_id)
            try:  # its page stops saying "looking"
                from core import live

                live.bump()
            except Exception:  # noqa: BLE001
                log.exception("Couldn't tell the screens the look ended")

    if wait:
        run()
    else:
        threading.Thread(target=run, name="asset-upkeep", daemon=True).start()
    return True


def tick(context, now: Optional[datetime] = None, finder: Optional[Callable] = None, wait: bool = False) -> str:
    """The background job, every minute: starts the look for one asset that needs it, and returns its id ("" for
    none). Nothing while it's turned off or lookups aren't allowed (offline, a child's account); never online from a
    test run without its own finder."""
    store = getattr(context, "maintenance", None)
    if store is None or _looking or not automatic(context):
        return ""
    if finder is None and os.environ.get("PYTEST_CURRENT_TEST"):
        return ""
    now = now or datetime.now()
    due = next((a for a in store.all_assets() if needs_look(a, store.tasks_for_asset(a.asset_id), now)), None)
    if due is None:
        return ""
    from core.online_lookup import allowed

    if not allowed(context)[0]:
        return ""
    return due.asset_id if start(context, due.asset_id, finder=finder, wait=wait) else ""


# ------------------------------------------------------------------ its page


def page_card(context, asset) -> Optional[dict]:
    """The asset page's "Where this schedule comes from": what's said, the source's address, what's still needed,
    whether a look is running, and the look and the switch as actions; None for property and plants."""
    if asset.category in LEFT_OUT:
        return None
    kept = asset.upkeep or {}
    status, on = kept.get("status", ""), automatic(context)
    from core.online_lookup import allowed

    about_to = not status and on and allowed(context)[0] and needs_look(
        asset, context.maintenance.tasks_for_asset(asset.asset_id), datetime.now())
    looking = asset.asset_id in _looking or about_to
    words = {
        EXACT: f"From the {kept.get('source')}.",
        SHARED: f"From {kept.get('source')}: the middle of its intervals, until its own year's schedule is known.",
        PAGE: f"Read from {kept.get('source')}. Check it against the manual.",
        TYPICAL: "What's usual for its kind, not its maker's schedule. Check it against the manual.",
        NONE: "I couldn't find a published schedule for it.",
        LATER: "I couldn't reach the schedules yet. I'll try again in a few hours.",
        UNDONE: "You took back the schedule I built.",
    }.get(status, "I haven't looked up its maker's schedule.")
    if looking:
        words = "Looking up its maintenance schedule now."
    elif kept.get("waiting"):
        words += WAITING
    return {"status": "REAL", "found": status, "looking": looking, "said": words + _before_him(context, asset) + _ask_for(context, asset),
            "url": kept.get("url", "") if str(kept.get("url", "")).startswith("https://") else "",
            "reminder": kept.get("reminder", ""), "checked": str(kept.get("at", ""))[:10], "needs": _needs(context, asset),
            "auto": on, "look": {"kind": "asset.upkeep_lookup", "params": {"asset_id": asset.asset_id}},
            "switch": {"kind": "asset.upkeep_auto", "params": {"on": not on}}}


# ------------------------------------------------------------------ actions


def _asset(context, params):
    """The asset the params name, when it's one that can have a maker's schedule; ActionError saying why not."""
    store = getattr(context, "maintenance", None)
    asset = store.get_asset(str(params.get("asset_id", ""))) if store is not None else None
    if asset is None:
        raise ActionError("That asset isn't there anymore.")
    if asset.category in LEFT_OUT:
        raise ActionError(f"{asset.name} is {'a plant' if asset.category != 'Property' else 'property'}: there's no "
                          "maker's schedule to look up.")
    from core.online_lookup import allowed

    ok, why = allowed(context)
    if not ok:
        raise ActionError(why)
    return asset


def _look_describe(context, params) -> str:
    """What asset.upkeep_lookup says: what's looked up, and that only its make, model and year are used."""
    asset = _asset(context, params)
    return f"Look up {asset.name}'s maintenance schedule online (only its make, model and year) and add the jobs it's missing"


def _look_execute(context, params) -> str:
    """Does asset.upkeep_lookup: starts the look; the jobs arrive in a moment, as their own undoable change."""
    asset = _asset(context, params)
    if not start(context, asset.asset_id, asked=True):
        return f"I'm already looking up {asset.name}."
    return f"Looking up {asset.name}'s maintenance schedule. The jobs will be on its page in a minute or two."


def _on(params) -> bool:
    """Whether the params say on (true, "on", "yes")."""
    return str(params.get("on", True)).strip().lower() in ("true", "on", "yes", "1")


def _auto_describe(_context, params) -> str:
    """What asset.upkeep_auto says."""
    return ("Look up the maintenance schedule of anything new you add, by myself" if _on(params)
            else "Stop looking up maintenance schedules by myself")


def _auto_execute(context, params) -> str:
    """Does asset.upkeep_auto: keeps the switch in the settings."""
    config = getattr(context, "config", None)
    if config is None:
        raise ActionError("There's no settings store here.")
    config.set(SETTING, _on(params))
    if hasattr(config, "save"):
        config.save()
    return ("I'll look up the maintenance schedule of anything new you add." if _on(params)
            else "I won't look up maintenance schedules by myself. Ask me for one any time.")


ACTIONS = {a.kind: a for a in (
    ActionType("asset.upkeep_lookup", "Look Up Its Upkeep", {"asset_id": "the asset"}, _look_describe, _look_execute),
    ActionType("asset.upkeep_auto", "Look Up New Assets", {"on": "true to look them up by itself, false to stop"},
               _auto_describe, _auto_execute),
)}
ACTION_TYPES.update(ACTIONS)


# ------------------------------------------------------------------ by voice


def _look_tool(context, arguments: dict) -> str:
    """Tool look_up_upkeep: the same as the page's Look Up Its Upkeep, for the asset he names by its name, else by its
    make or model ("the pickup" by its model, when it goes by a nickname)."""
    from core.assistant_lookup import resolve_by_name

    assets, words = context.maintenance.all_assets(), str(arguments.get("asset") or "")
    asset, problem = resolve_by_name(assets, words, lambda a: a.name, "tracked item")
    if asset is None:
        named = [a for a in assets if any(_names(part, words) for part in (a.model, a.manufacturer) if part)]
        if len(named) != 1:
            return problem
        asset = named[0]
    try:
        return _look_execute(context, {"asset_id": asset.asset_id})
    except ActionError as refused:
        return str(refused)


def _auto_tool(context, arguments: dict) -> str:
    """Tool set_upkeep_lookup: the switch, by voice."""
    try:
        return _auto_execute(context, arguments)
    except ActionError as refused:
        return str(refused)


def register_upkeep_lookup_actions(registry) -> None:
    """Registers look_up_upkeep and set_upkeep_lookup (domain maintenance)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="look_up_upkeep", domain="maintenance",
        description="Look up the published maintenance schedule for one of his vehicles, tools or appliances online and "
                    "add its jobs (\"look up the maintenance schedule for the Mustang\").",
        parameters={"type": "object", "properties": {"asset": {"type": "string", "description": "The vehicle, tool or "
                                                                                                "appliance."}},
                    "required": ["asset"]},
        handler=_look_tool,
        trigger_phrases=("look up the maintenance", "look up maintenance", "find the maintenance schedule",
                         "build a maintenance schedule", "look up the upkeep", "maintenance schedule for my"),
    ))
    registry.register(AssistantAction(
        name="set_upkeep_lookup", domain="maintenance",
        description="Turn on or off MIA looking up maintenance schedules by herself when something new is added.",
        parameters={"type": "object", "properties": {"on": {"type": "boolean", "description": "true to turn it on"}},
                    "required": ["on"]},
        handler=_auto_tool,
        trigger_phrases=("stop looking up maintenance", "stop looking up upkeep", "look up new assets",
                         "looking up maintenance schedules"),
    ))
