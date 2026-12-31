"""
core.web_equipment
====================

Garage, Property, Greenhouse and Maintenance on the web (2026-10-06,
DEC-0017), and one page per asset in the shape of Zac's concept (the
mower page): everything the PC app shows, assembled here so `web/`
holds no logic. Served as `/api/equipment?scope=…` and
`/api/assets/{asset_id}`; changes are the action kinds in
core/equipment_actions.py and `maintenance.done`.

- **Scopes** follow the PC modules: Garage = vehicles and power
  equipment, Property = appliances, the property and tools, Greenhouse =
  garden and plants, Maintenance = everything (with the full task list
  and the upcoming calendar).
- **Task status** speaks the PC app's vocabulary ("overdue 13d", "due in
  3d", "120/150 engine hours", "ok — 72°F"), computed from the same
  due-date functions in core/maintenance_manager.py. Each task also says
  when it's due in the Garage card's plain words (`due_words`: "Due
  tomorrow", "Due in 188 mi", "Jan"; DEC-0113), and each asset's card
  carries its latest meter reading (`meter_reading`).
- **Photos** (2026-11-07): `asset_photo_url` is where a card or page
  fetches an asset's photo (`/api/garage/asset/<id>/photo`).
- **Trends** (2026-11-07): each reading tile on an asset's page carries
  `trend`, the Lab's chart points and the series to open in the Lab.
- **An asset's page:** its photo, details, quick stats (meters), current tasks,
  related missions, documents, cost of ownership (with this year's
  upkeep and the latest spending), its history from the life events
  log, and the parts it uses with what's on hand (core/asset_parts.py).
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SCOPES: dict[str, dict] = {
    # Zac, 2026-10-16: three apps, one job each. Garage holds vehicles,
    # power equipment, tools and anything else; Real Estate holds every
    # building you own and its appliances; Greenhouse holds plants.
    # "maintenance" stays as the everything view the Calendar reads; it no
    # longer has an app of its own (nor does "property").
    "garage": {"name": "Garage", "icon": "🚗", "tagline": "Keep it running. Keep it ready.",
               "categories": ("Vehicle", "Power Equipment", "Tool", "Other"), "default_category": "Vehicle"},
    "real_estate": {"name": "Real Estate", "icon": "🏘", "tagline": "Every building you own, and what's in it.",
                    "categories": ("Property", "Appliance"), "default_category": "Appliance"},
    "greenhouse": {"name": "Greenhouse", "icon": "🌱", "tagline": "Grow food. Grow freedom.",
                   "categories": ("Garden/Plant",), "default_category": "Garden/Plant"},
    "maintenance": {"name": "Maintenance", "icon": "🔧", "tagline": "Everything you own, cared for.",
                    "categories": None, "default_category": "Other"},
}
# Where an asset's own page goes back to (its app's screen).
SCOPE_PAGES = {"garage": "garage.html", "real_estate": "real-estate.html", "greenhouse": "greenhouse.html",
               "maintenance": "garage.html"}
NEXT_UP_DAYS = 30
CALENDAR_DAYS = 60


def scope_of(category: str) -> str:
    """Pure logic. Which screen an asset of this category lives on."""
    for key, scope in SCOPES.items():
        if scope["categories"] and category in scope["categories"]:
            return key
    return "garage"


def _readings(context, task) -> list:
    """A meter-based task's readings, oldest first ([] for a calendar task, or with no data logger)."""
    if task.trigger_type == "calendar":
        return []
    try:
        return sorted(context.maintenance.readings_for_task(task.task_id) or [], key=lambda r: r.timestamp)
    except AttributeError:  # no data logger on this MIA (tests, headless)
        return []


def task_status(task, readings: list, today: date) -> dict:
    """Pure logic (given readings). A task's urgency and its status line,
    in the PC app's words ("needs a reading" for one counting from a starting day with no meter reading yet,
    DEC-0319); a meter task that also comes due by the calendar (DEC-0131) says that side too, and
    is due when either is."""
    from core.maintenance_manager import (calendar_fallback_days_until, calendar_fallback_due_date, days_until_due,
                                          is_meter_task_due, is_sensor_task_due, meter_baseline, meter_used_since_last,
                                          predicted_due_date, task_urgency)

    urgency = task_urgency(task, readings, today)
    days = None
    quick = (task.is_meter_task and task.meter_interval is None) or (task.is_sensor_task and task.threshold_value is None)
    latest = readings[-1].value if readings else None
    unit = task.meter_unit or ""
    if task.trigger_type == "calendar":
        days = days_until_due(task, today)
        if days is None:
            text = ("one time" if not task.last_completed else "done") if task.interval_days is None else "never done"
        elif days < 0:
            text = f"overdue {-days}d"
        elif days == 0:
            text = "due today"
        else:
            text = f"due in {days}d"
        attention = days is not None and days <= 0
    elif task.is_meter_task:
        if quick:
            text = f"{latest:g} {unit}".strip() if latest is not None else "no reading logged"
            attention = False
        elif meter_baseline(task) is None:
            text, attention = ("needs a reading" if task.starts_on and not task.last_completed else "never done"), False
        elif not readings:
            text, attention = "no readings logged", False
        else:
            used = meter_used_since_last(task, readings) or 0.0
            left = (task.meter_interval or 0.0) - used
            text = f"overdue {-left:g} {unit}".strip() if left <= 0 else f"{used:g}/{task.meter_interval:g} {unit}".strip()
            attention = is_meter_task_due(task, readings)
        # DEC-0131: "every 50 hours or a year, whichever comes first": the calendar side, said beside the meter's
        by = calendar_fallback_days_until(task, today) if not quick else None
        if by is not None:
            days = by
            if by <= 0:
                text, attention = (f"overdue {-by}d (by the calendar)" if by < 0 else "due today (by the calendar)"), True
            else:
                text = f"{text} · or {_by(calendar_fallback_due_date(task), today)}"
    else:
        if latest is None:
            text, attention = "no readings logged", False
        else:
            due = is_sensor_task_due(task, readings) if not quick else False
            text = ("due — " if due else ("" if quick else "ok — ")) + f"{latest:g}{unit}"
            attention = due
    predicted = predicted_due_date(task, readings, today) if task.is_meter_task else None
    # Life left until it's due (the gear condition bar, DEC-0028): 1 just
    # done, 0 due or overdue, None when it can't be said (never done, one
    # time, a plain reading).
    life = None
    if quick:
        life = None
    elif task.trigger_type == "calendar":
        if days is not None and task.interval_days:
            life = days / task.interval_days
    elif task.is_meter_task:
        if task.meter_interval and meter_baseline(task) is not None and readings:
            life = ((task.meter_interval or 0.0) - (meter_used_since_last(task, readings) or 0.0)) / task.meter_interval
    elif latest is not None:
        life = 0.0 if attention else 1.0
    if life is not None:
        life = round(min(1.0, max(0.0, life)), 3)
    return {"urgency": urgency, "text": text, "days": days, "needs_attention": bool(attention), "quick_stat": quick,
            "latest": latest, "predicted": predicted[1] if predicted else None, "life": life}


def due_words(task, status: dict, readings: list, today: date) -> str:
    """Pure logic (given readings). When a task is due, in the words the Garage card shows (the design canvas,
    DEC-0113): "Due tomorrow", "Due in 5 days", "Jan" (further than a month: the month it falls in), "Due in 188 mi"
    (a meter task, by what's left; "or by Mar 4" when it also comes due by the calendar, DEC-0131), "Past due 3 days" /
    "Past due 20 h". Plain, never scolding (DEC-0014). "" for
    a quick stat; the status text (never done, no readings logged...) when there's no due point to give."""
    from core.maintenance_manager import (calendar_fallback_days_until, meter_baseline, meter_used_since_last,
                                          next_due_date)

    if status.get("quick_stat"):
        return ""
    days, unit = status.get("days"), (task.meter_unit or "").strip()
    if task.trigger_type == "calendar" and days is not None:
        if days < 0:
            return f"Past due {-days} day{'s' if days != -1 else ''}"
        if days == 0:
            return "Due today"
        if days == 1:
            return "Due tomorrow"
        if days <= 31:
            return f"Due in {days} days"
        due = next_due_date(task)
        return due.strftime("%b") if due.year == today.year else due.strftime("%b %Y")
    by = calendar_fallback_days_until(task, today) if task.is_meter_task else None  # DEC-0131's calendar side
    if by is not None and by <= 0:
        return "Due today" if by == 0 else f"Past due {-by} day{'s' if by != -1 else ''}"
    if task.is_meter_task and task.meter_interval and meter_baseline(task) is not None and readings:
        left = task.meter_interval - (meter_used_since_last(task, readings) or 0.0)
        amount = f"{abs(left):,.0f} {unit}".strip()
        if left <= 0:
            return f"Past due {amount}"
        return f"Due in {amount}" + (f" or {_when(by, today)}" if by is not None else "")
    if by is not None:
        return f"Due {_when(by, today)}"
    return (status.get("text") or "").capitalize()


def _when(days: int, today: date) -> str:
    """Pure logic. A day so many days off in a due line's words: "tomorrow", "in 5 days", or "by Mar 4"."""
    if days == 1:
        return "tomorrow"
    if days <= 31:
        return f"in {days} days"
    from datetime import timedelta

    due = today + timedelta(days=days)
    return _by(due, today)


def _by(due: date, today: date) -> str:
    """Pure logic. "by Mar 4", with the year when it isn't this one."""
    return f"by {due:%b} {due.day}" + (f", {due.year}" if due.year != today.year else "")


def meter_reading(context, tasks: list) -> Optional[str]:
    """An asset's latest meter reading across its meter tasks ("4,812 mi", "50 h"), for its card; None without
    one."""
    latest = None
    for task in tasks:
        if not task.is_meter_task:
            continue
        readings = _readings(context, task)
        if readings and (latest is None or readings[-1].timestamp > latest[0].timestamp):
            latest = (readings[-1], task.meter_unit or "")
    if latest is None:
        return None
    return f"{latest[0].value:,.0f} {latest[1]}".strip()


CONDITION = ((80, "Mint", "ok"), (50, "Good", "ok"), (25, "Worn", "soon"), (1, "Needs Care", "bad"), (0, "Needs Care", "bad"))


def condition(rows: list) -> Optional[dict]:
    """Pure logic. An asset's condition, the game layer's gear bar (DEC-0028):
    the average life left across its upkeep, so doing a task refills it.
    None when nothing it has can say (no recurring upkeep yet)."""
    lives = [r["life"] for r in rows if r.get("life") is not None]
    if not lives:
        return None
    percent = round(100 * sum(lives) / len(lives))
    label, tone = next((lab, t) for floor, lab, t in CONDITION if percent >= floor)
    return {"percent": percent, "label": label, "tone": tone, "tracked": len(lives)}


def bucket_of(days: Optional[int], urgency: str = "") -> Optional[str]:
    """Pure logic. Past Due / Due Today / Due Soon (Zac, 2026-10-16): the one
    way MIA sorts everything with a date. None: not due on any day yet."""
    if urgency == "overdue" or (days is not None and days < 0):
        return "past_due"
    if days == 0:
        return "due_today"
    if urgency == "due_soon" or days is not None:
        return "due_soon"
    return None


def _task_row(context, task, asset, today: date) -> dict:
    """One maintenance task for the screens: its status (due, overdue, its bucket, the due words the Garage card shows), its form values, its
    readings' series in the Lab once there are two to chart (`series`), and its Done action (asking for the meter
    reading on a meter task); a quick stat has no action. A never-done task MIA found carries the day it counts from and
    its source.
    """
    from core.equipment_actions import RECORDS

    readings = _readings(context, task)
    status = task_status(task, readings, today)
    status["due"] = due_words(task, status, readings, today)
    data = asdict(task)
    values = {f.name: data.get(f.name) for f in RECORDS["maintenance_task"].fields}
    return {"id": task.task_id, "title": task.title, "asset_id": task.asset_id,
            "asset": asset.name if asset is not None else None, "trigger": task.trigger_type, "unit": task.meter_unit,
            "priority": task.priority, "last_completed": task.last_completed, "interval_days": task.interval_days,
            "meter_interval": task.meter_interval, **status, "values": values,
            "starts_on": task.starts_on if not task.last_completed else "", "source": task.source,
            "series": task.series_id if len(readings) > 1 else None,
            "bucket": bucket_of(status.get("days"), status.get("urgency") or "") if not status["quick_stat"] else None,
            "action": None if status["quick_stat"] else
            {"kind": "maintenance.done", "label": "Done", "params": {"task_id": task.task_id},
             "asks_meter": task.is_meter_task}}


def _order(row: dict) -> tuple:
    """How tasks sort: needing attention first, then overdue, due soon, on track, unknown, then the soonest, then by
    title.
    """
    rank = {"overdue": 0, "due_soon": 1, "on_track": 2, "unknown": 3}.get(row["urgency"], 4)
    return (not row["needs_attention"], rank, row["days"] if row["days"] is not None else 10_000, row["title"])


def _owner(context, asset) -> Optional[str]:
    """The name of the asset's owner, or None."""
    profiles = getattr(context, "profiles", None)
    owner = profiles.get_profile(asset.owner_profile_id) if profiles is not None and asset.owner_profile_id else None
    return getattr(owner, "name", None)


def _asset_meter(context, asset) -> Optional[str]:
    """The asset's latest meter reading (`meter_reading` over its tasks), or None."""
    maintenance = getattr(context, "maintenance", None)
    if maintenance is None:
        return None
    return meter_reading(context, [t for t in maintenance.all_tasks() if t.asset_id == asset.asset_id])


def trend(series_id: str, readings: list) -> dict:
    """Pure logic. A reading tile's small chart (2026-11-07): {"chart": the Lab's points (core/web_lab.chart), "series":
    the series to open in the Lab} once there are two readings; {} before that."""
    from core.web_lab import chart

    drawn = chart(readings)
    return {"chart": drawn, "series": series_id} if drawn["points"] and series_id else {}


def asset_photo_url(context, asset) -> str:
    """Where a screen fetches the asset's photo ("" for none); the link changes with the file, so a new photo is never
    shown stale."""
    maintenance = getattr(context, "maintenance", None)
    path = maintenance.asset_photo_path(asset.asset_id) if maintenance is not None else None
    return f"/api/garage/asset/{asset.asset_id}/photo?v={path.name}" if path else ""


def _asset_card(context, asset, rows: list, today: date) -> dict:
    """One asset's card: its details, owner, photo, its latest meter reading, how many tasks need attention, its next
    three tasks, its quick stats, warranty, scope and condition bar.
    """
    current = sorted((r for r in rows if not r["quick_stat"]), key=_order)
    return {"id": asset.asset_id, "name": asset.name, "category": asset.category,
            "make_model": " ".join(p for p in (asset.manufacturer, asset.model) if p), "owner": _owner(context, asset),
            "photo": asset_photo_url(context, asset), "meter": _asset_meter(context, asset),
            "overdue": sum(r["needs_attention"] for r in rows), "tasks": current[:3], "task_count": len(current),
            "quick_stats": [{"title": r["title"], "text": r["text"]} for r in rows if r["quick_stat"]],
            "warranty_until": asset.warranty_until or None,
            "scope": scope_of(asset.category), "condition": condition(rows)}


def equipment_page(context, scope: str = "maintenance", today: Optional[date] = None) -> dict:
    """The data an equipment screen (maintenance, garage, greenhouse, real estate) shows, assembled here: its
    assets' cards (most overdue first), what needs attention, what's next (within 30 days), every task in its bucket,
    the forms, for maintenance the calendar of the next 60 days, and for the greenhouse its setup's step while it's
    being set up (core/greenhouse_setup.page_card; the mission itself is in Missions).
    """
    from core.equipment_actions import form_spec
    from core.maintenance_manager import ASSET_CATEGORIES, next_occurrence_date

    today = today or date.today()
    scope = scope if scope in SCOPES else "maintenance"
    info = SCOPES[scope]
    maintenance = getattr(context, "maintenance", None)
    page = {"scope": scope, **{k: v for k, v in info.items() if k != "categories"},
            "categories": list(info["categories"] or ASSET_CATEGORIES), "forms": form_spec(), "as_of": today.isoformat()}
    if maintenance is None:
        page.update(available=False, assets=[], attention=[], next_up=[], tasks=[], calendar=[])
        return page
    assets = [a for a in maintenance.all_assets() if info["categories"] is None or a.category in info["categories"]]
    by_id = {a.asset_id: a for a in assets}
    rows = [_task_row(context, t, by_id[t.asset_id], today) for t in maintenance.all_tasks() if t.asset_id in by_id]
    page["available"] = True
    page["assets"] = sorted((_asset_card(context, a, [r for r in rows if r["asset_id"] == a.asset_id], today)
                             for a in assets), key=lambda c: (-c["overdue"], c["name"].lower()))
    page["attention"] = sorted((r for r in rows if r["needs_attention"]), key=_order)
    page["next_up"] = sorted((r for r in rows if not r["needs_attention"] and not r["quick_stat"]
                              and (r["urgency"] == "due_soon" or (r["days"] is not None and r["days"] <= NEXT_UP_DAYS))),
                             key=_order)
    page["all_assets"] = [{"id": a.asset_id, "name": a.name} for a in maintenance.all_assets()]
    # Every task, each in its bucket: Past Due / Due Today / Due Soon (Zac, 2026-10-16).
    page["tasks"] = sorted((r for r in rows if not r["quick_stat"]), key=_order)
    if scope == "maintenance":
        calendar = []
        for task in maintenance.all_tasks():
            if task.asset_id not in by_id:
                continue
            when = next_occurrence_date(task, _readings(context, task), today)
            if when is not None and when <= today + timedelta(days=CALENDAR_DAYS):
                calendar.append({"date": when.isoformat(), "title": task.title, "asset": by_id[task.asset_id].name,
                                 "task_id": task.task_id, "overdue": when < today})
        page["calendar"] = sorted(calendar, key=lambda c: (c["date"], c["title"]))
    if scope == "greenhouse":
        from core.greenhouse_setup import page_card

        page["setup"] = page_card(context)
    return page


def _upkeep_this_year(context, asset, today: date, recent: int = 5) -> dict:
    """What the asset's upkeep cost this calendar year (the expenses tagged to it, not its purchase) and its latest
    upkeep spending with dates, for the asset page's "Spent this year" and its history with costs (the design
    canvas, DEC-0113)."""
    tagged = sorted((e for e in context.budget.all_expenses() if e.asset_id == asset.asset_id and not e.asset_purchase),
                    key=lambda e: e.date or "", reverse=True)
    start = date(today.year, 1, 1).isoformat()
    return {"this_year": round(sum(e.amount for e in tagged if (e.date or "") >= start), 2),
            "recent": [{"date": e.date, "what": e.description or e.payee or e.category, "amount": round(e.amount, 2)}
                       for e in tagged[:recent]]}


def asset_page(context, asset_id: str, today: Optional[date] = None) -> Optional[dict]:
    """One asset's page: its photo, details, notes, tasks and what needs attention, its condition, quick stats and
    meter readings (each with its trend), the missions about it, its documents, what it has cost (with a budget: this year's upkeep and the
    latest spending too), its history (undone changes left out), its parts with what's on hand, where its upkeep
    schedule came from (core/asset_upkeep.page_card), and this year's business use with its Log Use form (None without the log); None when it's gone.
    """
    from core import life_events
    from core.equipment_actions import RECORDS, form_spec

    today = today or date.today()
    maintenance = getattr(context, "maintenance", None)
    asset = maintenance.get_asset(asset_id) if maintenance is not None else None
    if asset is None:
        return None
    rows = sorted((_task_row(context, t, asset, today) for t in maintenance.tasks_for_asset(asset_id)), key=_order)
    data = asdict(asset)
    page = {"id": asset.asset_id, "name": asset.name, "category": asset.category, "scope": scope_of(asset.category),
            "scope_name": SCOPES[scope_of(asset.category)]["name"], "scope_page": SCOPE_PAGES[scope_of(asset.category)],
            "owner": _owner(context, asset), "photo": asset_photo_url(context, asset),
            "details": [{"label": label, "value": value} for label, value in (
                ("Year", str(asset.year or "")), ("Make", asset.manufacturer), ("Model", asset.model),
                ("Serial number", asset.serial_number),
                ("Bought on", asset.purchase_date), ("Warranty until", asset.warranty_until),
                ("Owner", _owner(context, asset))) if value],
            "notes": asset.notes, "values": {f.name: data.get(f.name) for f in RECORDS["asset"].fields},
            "tasks": [r for r in rows if not r["quick_stat"]],
            "attention": [r for r in rows if r["needs_attention"]], "condition": condition(rows),
            "forms": form_spec(), "as_of": today.isoformat()}

    logger = getattr(context, "data_logger", None)
    stats = []
    for r in rows:
        if r["quick_stat"]:
            task = maintenance.get_task(r["id"])
            series = getattr(task, "series_id", "") or ""
            readings = sorted(logger.readings_for(series), key=lambda x: x.timestamp) if logger is not None and series else []
            stats.append({"title": r["title"], "text": r["text"], "task_id": r["id"], **trend(series, readings)})
    try:
        for meter in maintenance.asset_meter_names(asset_id):
            readings = sorted(maintenance.asset_readings(asset_id, meter), key=lambda r: r.timestamp)
            if readings:
                last = readings[-1]
                stats.append({"title": meter, "text": f"{last.value:g} {last.unit or ''}".strip(), "meter": meter,
                              **trend(maintenance._asset_series_id(asset_id, meter), readings)})
    except AttributeError:
        pass
    page["quick_stats"] = stats

    missions = getattr(context, "missions", None)
    page["missions"] = []
    if missions is not None:
        for m in missions.missions_for_maintenance_asset(asset_id):
            done = sum(1 for i, o in enumerate(m.objectives) if (missions.objective_progress(m.mission_id, i) or 0) >= o.target)
            page["missions"].append({"id": m.mission_id, "name": m.name, "status": m.status, "summary": m.summary,
                                     "objectives": len(m.objectives), "objectives_done": done,
                                     "reward_xp": m.reward_xp, "icon": m.icon})

    page["documents"] = [{"name": name} for name in asset.documents]

    page["costs"] = None
    if getattr(context, "budget", None) is not None:
        try:
            from core.homestead_costs import tool_cost

            cost = tool_cost(context, asset)
            page["costs"] = {"purchase": cost.purchase_price, "upkeep": cost.upkeep, "total": cost.total,
                             "hours": cost.hours, "per_hour": cost.cost_per_hour,
                             "by_category": [{"category": k, "amount": round(v, 2)} for k, v in cost.by_category.items()],
                             "for_builds": cost.for_builds, **_upkeep_this_year(context, asset, today)}
        except Exception:
            log.exception("Couldn't work out the cost of %s.", asset.name)

    events = life_events.events_for(context, ref=f"asset:{asset_id}")
    taken_back = life_events.reversed_ids(life_events.events_for(context, types=["undone"]))
    page["history"] = [{"at": e.at, "summary": e.summary, "type": e.type} for e in events
                       if e.event_id not in taken_back][:50]
    from core.asset_parts import choices, parts_for

    page["parts"] = {"status": "REAL", "items": parts_for(context, asset.asset_id), "choices": choices(context)}
    from core.asset_upkeep import page_card as upkeep_card
    from core.business_use_actions import page_section

    page["upkeep"] = upkeep_card(context, asset)

    page["business_use"] = page_section(context, asset, today)
    return page
