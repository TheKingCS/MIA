"""
core.renewal_said
===================

A renewal's due date said and asked in his words (the two-hundred-and-twentieth mixed sweep, 2026-12-19: "the truck
registration is due March 15" and "when is the truck registration due?" both went to the model, which keeps
nothing and knows no date of his):

- **Said** (`_SAID`): "the truck registration is due March 15", "my car insurance renews on the 3rd", "the
  inspection expires June 1": an event "Truck registration due" on that day, through the tool add_calendar_event
  (undoable like any change of hers). The day is read by core/plan_mentions (this month's or the next one coming;
  a month and day this year or the next).
- **Asked** (`_ASK`): "when is the truck registration due?", "when does my insurance expire?": the next calendar
  event naming that renewal (and its thing, when said), else the one upkeep task that renews it ("Renew Tags" on the
  truck, `_upkeep_due`, sweep 272; asked as the registration too, `_SAME_KIND`, sweep 317), else where to tell her it.

`answer` gives None for anything else. Only add_calendar_event changes anything.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_KIND = (r"registration|tags?|plates?|insurance|inspection|emissions(?: test)?|license|licence|permit|"
         r"lease|warranty|passport|subscription|membership|domain|policy")
_DAY = (r"(?:the\s+)?\d{1,2}(?:st|nd|rd|th)|(?:january|february|march|april|may|june|july|august|september|"
        r"october|november|december)\s+(?:the\s+)?\d{1,2}(?:st|nd|rd|th)?")
_SAID = re.compile(r"^\s*(?:hey mia,? )?(?:the |my |our )(?P<thing>[a-z][a-z' -]{1,25}? )?(?P<kind>" + _KIND + r")"
                   r" (?:is|are) (?:due|up)(?: for renewal)?(?: on)? (?P<day>" + _DAY + r")"
                   r"|^\s*(?:hey mia,? )?(?:the |my |our )(?P<thing2>[a-z][a-z' -]{1,25}? )?(?P<kind2>" + _KIND + r")"
                   r" (?:expires?|runs out|renews|ends) (?:on )?(?P<day2>" + _DAY + r")\s*[.!]?\s*$", re.I)
_ASK = re.compile(r"^\s*(?:hey mia,? )?when (?:is|are|'s|does|do) (?:the |my |our )(?P<thing>[a-z][a-z' -]{1,25}? )?"
                  r"(?P<kind>" + _KIND + r") (?:due|up|expire|run out|renew|end)(?: for renewal)?\s*[?.!]*\s*$", re.I)


# a vehicle's registration is its tags and plates, by any of the three words (sweep 317: "when is the truck
# registration due?" missed the Truck's "Renew Tags" task)
_SAME_KIND = {"registration": ("registration", "tag", "plate"), "tag": ("tag", "registration", "plate"),
              "plate": ("plate", "tag", "registration")}


def _names_kind(title: str, kind: str) -> bool:
    """Pure logic. Whether a task's or event's title names the renewal, or the same one by another word
    (`_SAME_KIND`: "Renew Tags" names the registration)."""
    title = str(title).lower()
    return any(k in title for k in _SAME_KIND.get(kind, (kind,)))


def _title(thing: str, kind: str) -> str:
    """Pure logic. The event's name: "Truck registration due" (the thing first, when said)."""
    words = f"{thing.strip()} {kind.strip().lower()}".strip()
    return words[:1].upper() + words[1:] + " due"


def _upkeep_due(context, kind: str, thing: list, today: date) -> Optional[str]:
    """A renewal kept as an upkeep task instead of on the calendar (sweep 272: "when do my tags expire?" with the Truck's
    "Renew Tags" task said there was nothing): the one task naming the kind, or the same one by another word
    (`_names_kind`, sweep 317) (and the thing, when said), with its item
    and next due date in words; None when none or more than one."""
    maintenance = getattr(context, "maintenance", None)
    if maintenance is None:
        return None
    from core.maintenance_manager import next_due_date

    try:
        assets = {a.asset_id: a.name for a in maintenance.all_assets()}
        tasks = [t for t in maintenance.all_tasks() if _names_kind(t.title, kind)
                 and all(w in (str(t.title) + " " + assets.get(t.asset_id, "")).lower() for w in thing)]
    except Exception:  # noqa: BLE001  no upkeep to read
        return None
    if len(tasks) != 1:
        return None
    task = tasks[0]
    due = next_due_date(task)
    owner = assets.get(task.asset_id, "")
    head = f"{task.title}" + (f" ({owner})" if owner else "")
    if due is None:
        return f"{head} has no date yet. Tell me the day (\"the tags are due March 15\") and I'll put it on the calendar."
    left = (due - today).days
    when = f"{due:%B} {due.day}, {due.year}"
    return (f"{head} is due {when}" + (" (today)." if left == 0 else f" ({left} days away)." if left > 0
                                        else f", {-left} days ago."))


def answer(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For a renewal's due date said or asked (see the module's opening): the event added, or the day it's on, named
    by the same renewal's other words too (`_names_kind`; none on the calendar: an upkeep task that renews it,
    `_upkeep_due`, sweep 272); None
    when his words aren't one of those, the day isn't one there is, or the tools aren't there."""
    said = str(words or "").replace("’", "'").strip()
    today = today or date.today()
    found = _SAID.match(said)
    if found and not said.rstrip().endswith("?"):
        from core import plan_mentions

        thing = (found.group("thing") or found.group("thing2") or "")
        kind = found.group("kind") or found.group("kind2")
        day = plan_mentions._day((found.group("day") or found.group("day2")).lower(), today)
        actions = getattr(context, "assistant_actions", None)
        if day is None or actions is None:
            return None
        try:
            return actions.execute(context, "add_calendar_event", {"title": _title(thing, kind), "date": day})
        except Exception:
            log.exception("Couldn't put the renewal on the calendar")
            return None
    found = _ASK.match(said)
    if found:
        calendar = getattr(context, "calendar", None)
        if calendar is None:
            return None
        kind = found.group("kind").lower().rstrip("s")
        thing = [w for w in re.findall(r"[a-z]+", (found.group("thing") or "").lower()) if len(w) > 2]
        try:
            events = list(calendar.all_events())
        except Exception:  # noqa: BLE001  no calendar then
            return None
        named = sorted((e for e in events if _names_kind(e.title, kind)
                        and all(w in str(e.title).lower() for w in thing)
                        and str(getattr(e, "date", "")) >= today.isoformat()), key=lambda e: str(e.date))
        what = f"{(found.group('thing') or '').strip()} {found.group('kind').lower()}".strip()  # in his own words
        if not named:
            upkeep = _upkeep_due(context, kind, thing, today)  # the Truck's "Renew Tags" task (sweep 272)
            if upkeep:
                return upkeep
            verb = "are" if what.endswith("s") else "is"  # "the tags are due" (sweep 272: "the tags is due")
            return (f"I don't have the {what} on your calendar. Tell me (\"the {what} {verb} due March 15\") and I'll "
                    "put it there.")
        event = named[0]
        day = date.fromisoformat(str(event.date)[:10])
        left = (day - today).days
        return (f"{event.title}: {day:%B} {day.day}, {day.year}"
                + (" (today)." if left == 0 else f" ({left} day{'s' if left != 1 else ''} away)."))
    return None
