"""
core.maintenance_manager
===========================

Backs the Maintenance module (modules/maintenance/module.py) — recurring
upkeep tracking for anything the user owns that needs it: vehicles,
power equipment (mower, e-bike), appliances, the property itself, and
tools. Same persisted-JSON pattern as core.journal_manager.JournalManager/
core.calendar_manager.CalendarManager: data/maintenance.json, dataclasses
with to_dict/from_dict, a manager class wrapping load/save. An asset can
have a photo (2026-11-07): `asset_photo_path` / `set_asset_photo`, kept in
the household's asset_photos/ folder.

No recurrence engine exists anywhere else in this app to reuse —
core.calendar_manager.CalendarEvent is a one-shot dated event with no
repeat field at all (a real, already-documented open gap, see
docs/KNOWN_ISSUES.md), and core.task_manager.Task (Project Manager's
to-do items) has a single due_date with no repeat concept either. The
closest real precedent is core.alarm_manager.Alarm's "does this recur,
is it due" shape (days: list[int] + last_triggered + a check_due(now)
pure function) — the interval/is_overdue functions below mirror that
same "take the current date as an explicit parameter, not
datetime.now() internally" testability convention, not a new one
invented for this file.

**A schedule with a starting point** (DEC-0307): a task MIA found for a new asset
(core/asset_upkeep.py) has never been done, so it counts from the day it was
got (`starts_on`) and, on a meter, from the last mark its schedule had already
passed at the first reading (`starts_at_meter`, `first_meter_start`), until
it's done once. That is never written as "last done". Those tasks (they carry a
`source`) share one odometer or hour meter: a reading on one, or on the asset's
own Odometer or Engine Hours, reaches them all (`_share_reading`).

v2 adds six trigger types (Calendar/Runtime/Mileage/Cycles/Condition/
Sensor) plus a derived Prediction estimate. Runtime/Mileage/Cycles/
Condition share one "meter" mechanism (a cumulative reading vs. an
interval since last service); Sensor uses a "threshold" mechanism (a
reading crossing a line). Neither fabricates live telemetry — both read
from core.data_logger_manager.DataLoggerManager (self.context.data_logger),
which already exists precisely for this ("no hardware-specific reading
producer exists yet... a future real-sensor integration is just another
caller of add_reading()" — its own docstring). A task's meter/sensor
values are logged manually via log_reading() until real hardware exists
to call the same method instead.

Documents (receipts/warranties/manuals) mirror core.trip_manager.Trip's
photo pattern exactly: a bare filename list on the asset, real files
copied into project-root maintenance_documents/<asset_id>/ (a sibling of
data/, not inside it — same reason trip_photos/ sits outside data/:
core.backup_manager only walks the data/ tree).

Calendar integration is one-directional: schedule_task() creates a real
core.calendar_manager.CalendarEvent via self.context.calendar.add_event()
and stores its event_id on the task. Editing/deleting that event later
directly in the Calendar tool won't reflect back onto the task
(calendar_event_id can go stale) — a real, small, stated limitation,
not silently glossed over. This manager never blocks scheduling on a
conflict; the caller (modules/maintenance/module.py's Schedule dialog)
checks self.context.calendar.events_for_date() first and shows a real
warning, same "inform, don't prevent" stance every other action in this
app takes.
"""

from __future__ import annotations

from core.data_root import DATA_DIR, home_dir

import json
import shutil
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from core.app_context import AppContext
from core.data_logger_manager import Reading
from core.gamification import SkillWeight, grant_xp
from core import life_events
from core.logger import get_logger
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption

log = get_logger(__name__)

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_DATA_DIR = DATA_DIR
_MAINTENANCE_FILE = _DATA_DIR / "maintenance.json"
_DOCUMENT_ROOT = home_dir("maintenance_documents")

ASSET_CATEGORIES = ["Vehicle", "Power Equipment", "Appliance", "Property", "Garden/Plant", "Tool", "Other"]

#: Suggested vocabulary for MaintenanceTask.priority (2026-09-12 "smart
#: calendar" pass) — a plain str, not an enum, same "unrecognized/blank
#: just means unspecified" reasoning as core.mission_manager's
#: DIFFICULTY_LEVELS. Independent of urgency below: a task can be
#: high-priority but not due for months (e.g. "inspect the mower's
#: safety interlocks"), or low-priority and overdue.
PRIORITY_LEVELS = ("low", "normal", "high")

#: Derived urgency tier (2026-09-12) — never persisted, always computed
#: from the same due-date primitives this module already has (see
#: task_urgency() below). Used for coloring, not stored anywhere.
URGENCY_LEVELS = ("overdue", "due_soon", "on_track", "unknown")

# Same 3-day window core.maintenance_insights.py's own _DUE_SOON_WITHIN_DAYS
# and core.smart_suggestions.py's _EXPIRING_WITHIN_DAYS already use.
_DUE_SOON_WITHIN_DAYS = 3

# trigger_type values that use the cumulative-meter mechanism (a reading
# minus its value at last completion, compared against an interval) —
# only the label/unit differs between them.
METER_TRIGGER_TYPES = ["runtime", "mileage", "cycles", "condition"]
# trigger_type values that use the threshold mechanism (latest reading
# crossing a line, not cumulative).
THRESHOLD_TRIGGER_TYPES = ["sensor"]
TRIGGER_TYPES = ["calendar"] + METER_TRIGGER_TYPES + THRESHOLD_TRIGGER_TYPES
# Sensible default units shown when a trigger type is first selected in
# the task dialog — all freely editable, not enforced here.
DEFAULT_METER_UNITS = {
    "runtime": "engine hours",
    "mileage": "miles",
    "cycles": "starts",
    "condition": "",
}


@dataclass
class MaintenanceAsset:
    """Something the household looks after: a vehicle, a tool, an appliance, the property, a plant. Its make, model,
    serial, purchase date and price (0 when unknown), warranty end, documents filed under it, its photo, notes, and whose it is
    (None: the household's, counting toward everyone's stats; a profile id: only theirs, like one person's car). Its
    model year, and what MIA's upkeep lookup found for it (`upkeep`, DEC-0307).
    """
    asset_id: str
    name: str  # "2019 Ford F-150", "Lawn Mower", "Trek E-Bike"
    category: str = "Other"
    notes: str = ""
    created_at: str = ""  # ISO datetime
    purchase_date: str = ""  # ISO date, optional
    serial_number: str = ""
    manufacturer: str = ""
    model: str = ""
    documents: list[str] = field(default_factory=list)  # bare filenames under maintenance_documents/<asset_id>/
    # Per-profile/per-vehicle rewards (2026-09-14) — None (the default,
    # every pre-existing asset included) means "shared/household," and
    # core.rewards_manager's stat computation counts it toward EVERY
    # profile, same as before this field existed. Set it to make an
    # asset belong to one specific profile (a vehicle, most concretely
    # — "she may not have the same [vehicle miles] I have"), and its
    # readings count ONLY toward that profile's own stats from then on.
    owner_profile_id: Optional[str] = None
    # 2026-09-28, Finance #2: what the owner paid for it (0 = unknown).
    # Cost of ownership adds the expenses tagged with this asset_id; see
    # core/homestead_costs.py and ExpenseEntry.asset_purchase.
    purchase_price: float = 0.0
    # 2026-09-28: warranty end (ISO date, "" = unknown), filled in by hand
    # or from a filed warranty/manual (core/inbox_classify.detail_proposals).
    warranty_until: str = ""
    # 2026-11-07 (Q-0014): its photo, a bare filename under the household's asset_photos/ ("" = none).
    photo: str = ""
    # DEC-0307: its model year (None = unknown), and what MIA's upkeep lookup found for it (core/asset_upkeep.py).
    year: Optional[int] = None
    upkeep: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """The record as the plain dict saved in maintenance.json (its photo too, by file name)."""
        return {
            "asset_id": self.asset_id,
            "name": self.name,
            "category": self.category,
            "notes": self.notes,
            "created_at": self.created_at,
            "purchase_date": self.purchase_date,
            "serial_number": self.serial_number,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "documents": list(self.documents),
            "owner_profile_id": self.owner_profile_id,
            "purchase_price": self.purchase_price,
            "warranty_until": self.warranty_until,
            "photo": self.photo,
            "year": self.year,
            "upkeep": dict(self.upkeep),
        }

    @staticmethod
    def from_dict(data: dict) -> "MaintenanceAsset":
        """A record from its saved dict; a missing field (like a photo, on older files) takes its default, so older
        files load."""
        return MaintenanceAsset(
            asset_id=data.get("asset_id", uuid.uuid4().hex[:10]),
            name=data.get("name", ""),
            category=data.get("category", "Other"),
            notes=data.get("notes", ""),
            created_at=data.get("created_at", ""),
            purchase_date=data.get("purchase_date", ""),
            serial_number=data.get("serial_number", ""),
            manufacturer=data.get("manufacturer", ""),
            model=data.get("model", ""),
            documents=list(data.get("documents", [])),
            owner_profile_id=data.get("owner_profile_id"),
            purchase_price=float(data.get("purchase_price", 0.0) or 0.0),
            warranty_until=data.get("warranty_until", "") or "",
            photo=data.get("photo", "") or "",
            year=data.get("year"),
            upkeep=dict(data.get("upkeep") or {}),
        )


@dataclass
class MaintenanceTask:
    """One thing to do for an asset, due in one of three ways: by the calendar (every interval_days, or once), by a
    meter (so many miles, hours or cycles since it was last done, read from logged readings), or by a sensor reading
    crossing a threshold. A meter task may also carry a calendar fallback (`calendar_fallback_days`, DEC-0131) and be
    due whichever comes first — "every 50 hours OR yearly" is one task and one completion, not two. It also carries a
    priority, whether to put it on the calendar by itself when due, the reading rewards count from (so a truck's
    existing miles aren't new achievement), and whether it's the asset's one lifetime-usage meter. One MIA found
    (`source`, DEC-0307) counts from a starting day and mark until it's first done.
    """
    task_id: str
    asset_id: str
    title: str  # "Oil change", "Mow lawn", "Replace HVAC filter"
    interval_days: Optional[int] = None  # None = one-time, not recurring — calendar trigger only
    last_completed: Optional[str] = None  # ISO date, None if never done
    calendar_event_id: Optional[str] = None  # set once schedule_task() places a real Calendar event
    notes: str = ""
    created_at: str = ""  # ISO datetime
    trigger_type: str = "calendar"  # one of TRIGGER_TYPES
    # Meter mechanism (runtime/mileage/cycles/condition) — a cumulative
    # reading vs. an interval since last service. Values are logged via
    # log_reading() into a Data Logger series keyed by this task's id.
    meter_unit: str = ""
    meter_interval: Optional[float] = None
    last_completed_meter_value: Optional[float] = None
    # Compound trigger (DEC-0131): a meter task that is ALSO due by the
    # calendar — "every N hours OR every M days, whichever comes first".
    # None = no calendar fallback (a pure meter task, unchanged). One
    # mark_complete resets both the meter baseline and the calendar date,
    # so there is one task and one service event, never a duplicate.
    calendar_fallback_days: Optional[int] = None
    # Threshold mechanism (sensor) — latest reading crossing a line.
    threshold_value: Optional[float] = None
    threshold_direction: str = "below"  # "below" or "above"
    # Opt-in: auto-create a Calendar event for today once due, checked
    # from the dashboard's existing refresh tick. Off by default — see
    # core/maintenance_manager.py module docstring.
    auto_schedule: bool = False
    # "Smart calendar" pass (2026-09-12) — user-set importance,
    # independent of due-date urgency (see PRIORITY_LEVELS above).
    priority: str = "normal"
    # Per-profile/per-vehicle rewards (2026-09-14) — the real starting
    # point for reward-stat purposes, distinct from meter tracking's
    # own last_completed_meter_value (which is about scheduling, not
    # rewards). None (the default) means "count the raw reading," the
    # same behavior as before this field existed — a brand-new task
    # genuinely starts at zero. Set it once, to the reading at the
    # moment reward tracking begins on an asset with real prior history
    # (e.g. a truck already showing 207,000 real miles), and
    # core.rewards_manager subtracts it from every future reading, so
    # existing mileage/hours never counts as new "achievement."
    reward_baseline_value: Optional[float] = None
    # Generalized shared-asset usage stats (2026-09-14) — marks this
    # meter task as the asset's ONE canonical lifetime-usage total (an
    # odometer, an hour meter), as opposed to a same-unit task that
    # merely reuses that meter for service-interval tracking (e.g. "Oil
    # & filter change" also logs in miles, but represents miles-since-
    # last-service, not the vehicle's real lifetime total). False by
    # default — every existing task is unaffected. core.rewards_manager
    # sums usage ONLY across tasks with this set, matched by
    # trigger_type ("runtime"->engine_hours_logged, "mileage"->
    # vehicle_miles_logged) rather than by title string — so a new
    # piece of powered equipment (a greenhouse pump, a generator) or a
    # second vehicle automatically contributes to the right stat the
    # moment its own primary meter task is marked this way, with zero
    # new Python code. Title-matching alone can't make this
    # distinction: a service-interval task can share both the same
    # trigger_type AND the same meter_unit as the real lifetime meter.
    tracks_lifetime_usage: bool = False
    # DEC-0307: where a task that has never been done counts from (see the module's opening). `first_at_meter` is a
    # first service later than the rest ("first at 200,000 miles, then every 100,000"); `source` says where MIA found
    # the job ("" for one a person made).
    starts_on: str = ""
    starts_at_meter: Optional[float] = None
    first_at_meter: Optional[float] = None
    source: str = ""

    def to_dict(self) -> dict:
        """The record as the plain dict saved in maintenance.json."""
        return {
            "task_id": self.task_id,
            "asset_id": self.asset_id,
            "title": self.title,
            "interval_days": self.interval_days,
            "last_completed": self.last_completed,
            "calendar_event_id": self.calendar_event_id,
            "notes": self.notes,
            "created_at": self.created_at,
            "trigger_type": self.trigger_type,
            "meter_unit": self.meter_unit,
            "meter_interval": self.meter_interval,
            "last_completed_meter_value": self.last_completed_meter_value,
            "calendar_fallback_days": self.calendar_fallback_days,
            "threshold_value": self.threshold_value,
            "threshold_direction": self.threshold_direction,
            "auto_schedule": self.auto_schedule,
            "priority": self.priority,
            "reward_baseline_value": self.reward_baseline_value,
            "tracks_lifetime_usage": self.tracks_lifetime_usage,
            "starts_on": self.starts_on,
            "starts_at_meter": self.starts_at_meter,
            "first_at_meter": self.first_at_meter,
            "source": self.source,
        }

    @staticmethod
    def from_dict(data: dict) -> "MaintenanceTask":
        """A record from its saved dict; a missing field takes its default, so older files load."""
        return MaintenanceTask(
            task_id=data.get("task_id", uuid.uuid4().hex[:10]),
            asset_id=data.get("asset_id", ""),
            title=data.get("title", ""),
            interval_days=data.get("interval_days"),
            last_completed=data.get("last_completed"),
            calendar_event_id=data.get("calendar_event_id"),
            notes=data.get("notes", ""),
            created_at=data.get("created_at", ""),
            trigger_type=data.get("trigger_type", "calendar"),
            meter_unit=data.get("meter_unit", ""),
            meter_interval=data.get("meter_interval"),
            last_completed_meter_value=data.get("last_completed_meter_value"),
            calendar_fallback_days=data.get("calendar_fallback_days"),
            threshold_value=data.get("threshold_value"),
            threshold_direction=data.get("threshold_direction", "below"),
            auto_schedule=data.get("auto_schedule", False),
            priority=data.get("priority", "normal"),
            reward_baseline_value=data.get("reward_baseline_value"),
            tracks_lifetime_usage=data.get("tracks_lifetime_usage", False),
            starts_on=data.get("starts_on", "") or "",
            starts_at_meter=data.get("starts_at_meter"),
            first_at_meter=data.get("first_at_meter"),
            source=data.get("source", "") or "",
        )

    @property
    def series_id(self) -> str:
        """The Data Logger series key this task's meter/sensor readings are logged under."""
        return f"maintenance_{self.task_id}"

    @property
    def is_meter_task(self) -> bool:
        """Whether it's due by a meter (runtime, mileage, cycles, condition)."""
        return self.trigger_type in METER_TRIGGER_TYPES

    @property
    def is_compound(self) -> bool:
        """Whether it's a meter task with a calendar fallback too (DEC-0131): due whichever comes first."""
        return self.is_meter_task and self.calendar_fallback_days is not None

    @property
    def is_sensor_task(self) -> bool:
        """Whether it's due by a sensor reading crossing a threshold."""
        return self.trigger_type in THRESHOLD_TRIGGER_TYPES


# ----------------------------------------------------------------------
# Pure recurrence logic — no Qt, no datetime.now()/date.today() called
# internally, so every case (on-time/due-soon/overdue/one-time/never-
# completed) is testable with a fixed date, same convention
# core.alarm_manager.Alarm.check_due(now) and core.daily_occasions'
# should_run_once_daily()/should_send_checkin() already established.
# ----------------------------------------------------------------------

def counts_from(task: MaintenanceTask) -> str:
    """Pure logic. The day a task's calendar side counts from: when it was last done, else the starting day it was
    given (DEC-0307); "" with neither."""
    return task.last_completed or task.starts_on or ""


def meter_baseline(task: MaintenanceTask) -> Optional[float]:
    """Pure logic. The reading a meter task counts from: the one at its last completion, else, while it has never been
    done, its starting mark (DEC-0307); None with neither."""
    if task.last_completed_meter_value is not None:
        return task.last_completed_meter_value
    return None if task.last_completed else task.starts_at_meter


def first_meter_start(task: MaintenanceTask, reading: float) -> Optional[float]:
    """Pure logic. Where a never-done meter task starts counting, from the first reading known: the last mark of its
    schedule already passed, so a car at 95,000 miles has its 10,000-mile job due at 100,000 (and its 100,000-mile one
    too), and one with a later first service has that first. None without an interval."""
    if not task.meter_interval or task.meter_interval <= 0:
        return None
    first = task.first_at_meter or task.meter_interval
    if reading < first:
        return first - task.meter_interval
    return first + ((reading - first) // task.meter_interval) * task.meter_interval


def next_due_date(task: MaintenanceTask) -> Optional[date]:
    """None if interval_days is None (one-time task) or the task has
    never been completed and has no starting day — there's no real anchor
    date to compute forward from in either case, so this honestly returns
    None rather than guessing from created_at."""
    if task.interval_days is None or not counts_from(task):
        return None
    last = date.fromisoformat(counts_from(task))
    return date.fromordinal(last.toordinal() + task.interval_days)


def days_until_due(task: MaintenanceTask, today: date) -> Optional[int]:
    """Negative = overdue by that many days. None if next_due_date() is None."""
    due = next_due_date(task)
    if due is None:
        return None
    return (due - today).days


def is_overdue(task: MaintenanceTask, today: date) -> bool:
    """Pure logic. Whether a calendar task's due date has passed."""
    remaining = days_until_due(task, today)
    return remaining is not None and remaining < 0


def calendar_fallback_due_date(task: MaintenanceTask) -> Optional[date]:
    """Pure logic. For a compound task (DEC-0131), the date its calendar fallback comes due (last completion, or its
    starting day, + calendar_fallback_days). None when there's no fallback or no day to count from, the same honesty
    as next_due_date()."""
    if not task.calendar_fallback_days or not counts_from(task):
        return None
    last = date.fromisoformat(counts_from(task))
    return date.fromordinal(last.toordinal() + task.calendar_fallback_days)


def calendar_fallback_days_until(task: MaintenanceTask, today: date) -> Optional[int]:
    """Negative = the calendar fallback is overdue by that many days. None when there's no fallback date."""
    due = calendar_fallback_due_date(task)
    if due is None:
        return None
    return (due - today).days


# ----------------------------------------------------------------------
# Meter mechanism (runtime/mileage/cycles/condition) and threshold
# mechanism (sensor) — same "take readings as an explicit parameter, no
# hidden Data Logger lookup" testability convention as the calendar
# functions above.
# ----------------------------------------------------------------------

def _latest_reading_value(readings: list[Reading]) -> Optional[float]:
    """The newest reading's value, or None when there are none."""
    if not readings:
        return None
    return sorted(readings, key=lambda r: r.timestamp)[-1].value


def meter_used_since_last(task: MaintenanceTask, readings: list[Reading]) -> Optional[float]:
    """Latest logged value minus the value at last completion (or its
    starting mark, meter_baseline). None if there are no readings yet, or
    there's no baseline to measure "used since" from."""
    baseline = meter_baseline(task)
    latest = _latest_reading_value(readings)
    if baseline is None or latest is None:
        return None
    return latest - baseline


def is_meter_task_due(task: MaintenanceTask, readings: list[Reading]) -> bool:
    """Pure logic. Whether a meter task's use since it was last done has reached its interval (False with no interval,
    no readings or no baseline yet).
    """
    if task.meter_interval is None:
        return False
    used = meter_used_since_last(task, readings)
    if used is None:
        return False
    return used >= task.meter_interval


def is_sensor_task_due(task: MaintenanceTask, readings: list[Reading]) -> bool:
    """Pure logic. Whether the latest sensor reading has crossed the threshold (above or below)."""
    if task.threshold_value is None:
        return False
    latest = _latest_reading_value(readings)
    if latest is None:
        return False
    if task.threshold_direction == "above":
        return latest >= task.threshold_value
    return latest <= task.threshold_value


def predicted_due_date(
    task: MaintenanceTask, readings: list[Reading], today: date
) -> Optional[tuple[date, str]]:
    """
    Linear usage-rate projection for a meter-type task: rate = (last
    value - first value) / (last timestamp - first timestamp) across all
    logged readings, projected forward from the remaining units until
    meter_interval is reached. Returns (estimated_date, caveat_string),
    e.g. (date(...), "~3 weeks at current usage (avg 2.1 hrs/week over 4
    logged readings)").

    Returns None — never a fabricated guess — when: the task isn't a
    meter task, fewer than 2 readings exist, the usage rate is <= 0 (not
    trending toward due), or the task has no completion baseline yet.
    """
    if not task.is_meter_task or task.meter_interval is None:
        return None
    if len(readings) < 2:
        return None
    used = meter_used_since_last(task, readings)
    if used is None:
        return None
    remaining = task.meter_interval - used
    if remaining <= 0:
        return None  # already due — a projection forward makes no sense

    ordered = sorted(readings, key=lambda r: r.timestamp)
    first, last = ordered[0], ordered[-1]
    first_dt = datetime.fromisoformat(first.timestamp)
    last_dt = datetime.fromisoformat(last.timestamp)
    elapsed_days = (last_dt - first_dt).total_seconds() / 86400
    # Readings minutes apart (two logged in one sitting) say nothing about
    # usage per week: 2026-10-06 the web showed "avg 342720.0 engine
    # hours/week". At least a day of readings, or no projection.
    if elapsed_days < 1:
        return None
    rate_per_day = (last.value - first.value) / elapsed_days
    if rate_per_day <= 0:
        return None  # usage isn't trending upward — no honest projection to make

    days_remaining = remaining / rate_per_day
    estimated = date.fromordinal(today.toordinal() + round(days_remaining))

    rate_per_week = rate_per_day * 7
    weeks_remaining = days_remaining / 7
    unit = task.meter_unit or "units"
    if weeks_remaining >= 1.5:
        when = f"~{round(weeks_remaining)} weeks"
    else:
        days = max(1, round(days_remaining))
        when = f"~{days} day" + ("s" if days != 1 else "")
    caveat = f"{when} at current usage (avg {rate_per_week:.1f} {unit}/week over {len(readings)} logged readings)"
    return estimated, caveat


def task_urgency(task: MaintenanceTask, readings: list[Reading], today: date) -> str:
    """
    One of URGENCY_LEVELS — a normalized tier across all three trigger
    types, for coloring a task row (never persisted). Reuses this
    module's own due-date primitives (is_overdue/days_until_due for
    calendar, is_meter_task_due/predicted_due_date for meter,
    is_sensor_task_due for sensor) rather than re-deriving anything. A
    compound task (meter + calendar_fallback_days, DEC-0131) is whichever
    is more urgent of its two sides.

    Deliberately a separate function from core.maintenance_insights.py's
    own _task_flag(), even though the underlying math overlaps — that
    function's (kind, detail) output feeds real, already-persisted
    Insight records keyed on exact kind strings that differ by trigger
    type for real reasons ("overdue" vs "due"); reshaping it to share
    code with a plain 4-value UI tier risked a subtle behavior change
    to a working, tested system for a purely cosmetic consolidation —
    a small, deliberate, accepted duplication, not an oversight.
    """
    if task.trigger_type == "calendar":
        remaining = days_until_due(task, today)
        if remaining is None:
            return "unknown"
        if remaining < 0:
            return "overdue"
        if remaining <= _DUE_SOON_WITHIN_DAYS:
            return "due_soon"
        return "on_track"

    if task.is_meter_task:
        # Compound (DEC-0131): due when the meter OR the calendar fallback fires, whichever comes first. A pure meter
        # task (no fallback) keeps its exact prior behavior, because fallback_remaining is then None.
        fallback_remaining = calendar_fallback_days_until(task, today)
        have_meter = meter_baseline(task) is not None and bool(readings)
        if (have_meter and is_meter_task_due(task, readings)) or (
            fallback_remaining is not None and fallback_remaining < 0
        ):
            return "overdue"
        meter_soon = False
        if have_meter:
            projection = predicted_due_date(task, readings, today)
            if projection is not None and (projection[0] - today).days <= _DUE_SOON_WITHIN_DAYS:
                meter_soon = True
        fallback_soon = fallback_remaining is not None and 0 <= fallback_remaining <= _DUE_SOON_WITHIN_DAYS
        if meter_soon or fallback_soon:
            return "due_soon"
        if have_meter or fallback_remaining is not None:
            return "on_track"
        return "unknown"

    # Sensor (threshold) task — no honest forward date exists (see
    # next_occurrence_date() below), so this only ever distinguishes
    # currently-due from currently-fine, never a "due_soon" trend.
    if not readings:
        return "unknown"
    return "overdue" if is_sensor_task_due(task, readings) else "on_track"


def next_occurrence_date(task: MaintenanceTask, readings: list[Reading], today: date) -> Optional[date]:
    """
    The best real date to place this task on a week/month overview, or
    None when no honest date exists (never a fabricated guess — same
    standard predicted_due_date() itself already holds to):
    calendar -> next_due_date(task); meter -> predicted_due_date()'s
    estimate if available, else today if already due, else None; a
    compound task (DEC-0131) -> the earlier of that and its calendar
    fallback date, whichever comes first; sensor -> today if currently
    due, else None (a threshold crossing has no forward trend to
    project).
    """
    if task.trigger_type == "calendar":
        return next_due_date(task)

    if task.is_meter_task:
        # The earliest real date from either side (whichever comes first, DEC-0131).
        candidates: list[date] = []
        if is_meter_task_due(task, readings):
            candidates.append(today)
        else:
            projection = predicted_due_date(task, readings, today)
            if projection is not None:
                candidates.append(projection[0])
        fallback = calendar_fallback_due_date(task)
        if fallback is not None:
            candidates.append(fallback)
        return min(candidates) if candidates else None

    return today if is_sensor_task_due(task, readings) else None


class MaintenanceManager:
    """The household's maintenance store: assets and their tasks in maintenance.json (in the household's folder,
    data/ by default), written through atomic_write_text so undo can restore it. Readings live in the Data Logger,
    in a series per task or per asset meter; documents in maintenance_documents/<asset_id>/; each asset's photo in
    the household's asset_photos/ (2026-11-07).
    """
    def __init__(self, context: AppContext, data_dir: Optional[Path] = None) -> None:
        # Whose data: a household's own folder (core/personal_data.py), or data/ by default.
        """Points at the household's file and loads it, and makes the documents folder (only logging when storage isn't
        there, never crashing the app over it).
        """
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._maintenance_file = self.data_dir / "maintenance.json" if data_dir is not None else _MAINTENANCE_FILE
        self.context = context
        self._assets: list[MaintenanceAsset] = []
        self._tasks: list[MaintenanceTask] = []
        self._load()
        try:
            _DOCUMENT_ROOT.mkdir(parents=True, exist_ok=True)
        except OSError:
            # Same rationale as TripManager's photo folder: don't crash
            # the app over a missing/unmounted storage location — the
            # document methods below just log and no-op if this folder
            # isn't there when actually needed.
            log.warning("Could not create/access maintenance document folder: %s", _DOCUMENT_ROOT)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Reads assets and tasks; a damaged file is logged, reported (notify_data_corruption) and starts empty. Sealed at rest: read through open_text (WP-04)."""
        if not self._maintenance_file.exists():
            self._assets, self._tasks = [], []
            return
        try:
            raw = json.loads(open_text(self._maintenance_file))
            self._assets = [MaintenanceAsset.from_dict(d) for d in raw.get("assets", [])]
            self._tasks = [MaintenanceTask.from_dict(d) for d in raw.get("tasks", [])]
        except (ValueError, OSError):
            log.exception("Failed to load maintenance.json — starting with an empty list.")
            notify_data_corruption(self.context, "maintenance.json")
            self._assets, self._tasks = [], []

    def reload(self) -> None:
        """Reads the file again (after undo restored it, or another writer changed it)."""
        self._load()

    def _save(self) -> None:
        """Writes assets and tasks atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._maintenance_file,
            json.dumps(
                {
                    "assets": [a.to_dict() for a in self._assets],
                    "tasks": [t.to_dict() for t in self._tasks],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Assets
    # ------------------------------------------------------------------

    def add_asset(
        self,
        name: str,
        category: str = "Other",
        notes: str = "",
        purchase_date: str = "",
        serial_number: str = "",
        manufacturer: str = "",
        model: str = "",
        owner_profile_id: Optional[str] = None,
        purchase_price: float = 0.0,
        warranty_until: str = "",
        year: Optional[int] = None,
    ) -> MaintenanceAsset:
        """Adds an asset with whatever details are known, its model year too (None: unknown)."""
        asset = MaintenanceAsset(
            asset_id=uuid.uuid4().hex[:10],
            name=name,
            category=category,
            notes=notes,
            created_at=datetime.now().isoformat(timespec="seconds"),
            purchase_date=purchase_date,
            serial_number=serial_number,
            manufacturer=manufacturer,
            model=model,
            owner_profile_id=owner_profile_id,
            purchase_price=purchase_price,
            warranty_until=warranty_until or "",
            year=year or None,
        )
        self._assets.append(asset)
        self._save()
        log.info("Maintenance asset added: '%s' (%s)", name, category)
        return asset

    def update_asset(self, asset_id: str, **fields) -> MaintenanceAsset:
        """Changes an asset's fields (ValueError for an unknown asset or field)."""
        asset = self.get_asset(asset_id)
        if asset is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")
        for key, value in fields.items():
            if not hasattr(asset, key):
                raise ValueError(f"MaintenanceAsset has no field '{key}'.")
            setattr(asset, key, value)
        self._save()
        return asset

    PHOTO_TYPES = (".jpg", ".jpeg", ".png", ".webp")

    def asset_photo_path(self, asset_id: str) -> Optional[Path]:
        """The asset's photo in the household's asset_photos/ folder, or None when it has none or the file is gone
        (only the stored name's last part is used, so it can't point outside the folder)."""
        asset = self.get_asset(asset_id)
        if asset is None or not asset.photo:
            return None
        path = self.data_dir / "asset_photos" / Path(asset.photo).name
        return path if path.is_file() else None

    def set_asset_photo(self, asset_id: str, source: Path) -> str:
        """Copies a picture in as the asset's photo, named by its id and the time (the earlier file is kept, so
        undoing the change shows it again); ValueError for an unknown asset or a file that isn't a JPG, PNG or WebP."""
        asset = self.get_asset(asset_id)
        if asset is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")
        ext = Path(source).suffix.lower()
        if ext not in self.PHOTO_TYPES:
            raise ValueError("A photo has to be a JPG, PNG or WebP picture.")
        folder = self.data_dir / "asset_photos"
        folder.mkdir(parents=True, exist_ok=True)
        name = f"{asset.asset_id}-{datetime.now():%Y%m%d%H%M%S}{ext}"
        shutil.copyfile(source, folder / name)
        self.update_asset(asset_id, photo=name)
        log.info("Photo set for asset '%s'", asset.name)
        return name

    def delete_asset(self, asset_id: str, keep_documents: bool = False) -> None:
        """Also deletes every task for this asset — an asset going away
        shouldn't leave orphaned tasks pointing at nothing — and removes
        its stored document copies from disk (unless `keep_documents`:
        the web's delete keeps them so "undo" brings the asset back whole)."""
        self._assets = [a for a in self._assets if a.asset_id != asset_id]
        self._tasks = [t for t in self._tasks if t.asset_id != asset_id]
        self._save()
        if keep_documents:
            return
        try:
            shutil.rmtree(_DOCUMENT_ROOT / asset_id, ignore_errors=True)
        except OSError:
            log.warning("Could not remove document folder for deleted asset '%s'.", asset_id)

    def get_asset(self, asset_id: str) -> Optional[MaintenanceAsset]:
        """The asset with this id, or None."""
        for asset in self._assets:
            if asset.asset_id == asset_id:
                return asset
        return None

    def all_assets(self) -> list[MaintenanceAsset]:
        """Every asset, by name."""
        return sorted(self._assets, key=lambda a: a.name.lower())

    # ------------------------------------------------------------------
    # Documents (receipts/warranties/manuals) — mirrors
    # core.trip_manager.TripManager's add_photo/remove_photo/photo_path
    # exactly, just renamed for this domain.
    # ------------------------------------------------------------------

    def add_document(self, asset_id: str, source_path: Path) -> str:
        """Copies an existing file into maintenance_documents/<asset_id>/
        and records its filename on the asset. Import-only (a file picker
        selects an existing receipt/manual/warranty PDF or image) — lets
        a copy failure (disk full, source vanished) propagate as OSError
        rather than silently no-op."""
        asset = self.get_asset(asset_id)
        if asset is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")

        asset_doc_dir = _DOCUMENT_ROOT / asset_id
        asset_doc_dir.mkdir(parents=True, exist_ok=True)
        destination = asset_doc_dir / source_path.name
        shutil.copy2(source_path, destination)

        if source_path.name not in asset.documents:
            asset.documents.append(source_path.name)
        self._save()
        return source_path.name

    def remove_document(self, asset_id: str, filename: str) -> MaintenanceAsset:
        """Removes the filename from the asset and deletes the stored copy (not the user's original, if any)."""
        asset = self.get_asset(asset_id)
        if asset is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")

        if filename in asset.documents:
            asset.documents.remove(filename)
            try:
                (_DOCUMENT_ROOT / asset_id / filename).unlink(missing_ok=True)
            except OSError:
                log.warning("Could not delete stored document copy for asset '%s': %s", asset_id, filename)

        self._save()
        return asset

    def document_path(self, asset_id: str, filename: str) -> Path:
        """Full on-disk path for an asset's stored document — for the UI to open/preview."""
        return _DOCUMENT_ROOT / asset_id / filename

    # ------------------------------------------------------------------
    # Tasks
    # ------------------------------------------------------------------

    def add_task(
        self,
        asset_id: str,
        title: str,
        interval_days: Optional[int] = None,
        last_completed: Optional[str] = None,
        notes: str = "",
        trigger_type: str = "calendar",
        meter_unit: str = "",
        meter_interval: Optional[float] = None,
        calendar_fallback_days: Optional[int] = None,
        threshold_value: Optional[float] = None,
        threshold_direction: str = "below",
        auto_schedule: bool = False,
        priority: str = "normal",
        reward_baseline_value: Optional[float] = None,
        tracks_lifetime_usage: bool = False,
        starts_on: str = "",
        first_at_meter: Optional[float] = None,
        source: str = "",
    ) -> MaintenanceTask:
        """Adds a task for an asset, due by calendar, meter or sensor. A meter task with calendar_fallback_days is
        compound (DEC-0131): due by the meter OR that many days since last done, whichever comes first. One MIA found
        (`source`) counts from `starts_on` until it's first done (DEC-0307)."""
        task = MaintenanceTask(
            task_id=uuid.uuid4().hex[:10],
            asset_id=asset_id,
            title=title,
            interval_days=interval_days,
            last_completed=last_completed,
            notes=notes,
            created_at=datetime.now().isoformat(timespec="seconds"),
            trigger_type=trigger_type,
            meter_unit=meter_unit,
            meter_interval=meter_interval,
            calendar_fallback_days=calendar_fallback_days,
            threshold_value=threshold_value,
            threshold_direction=threshold_direction,
            auto_schedule=auto_schedule,
            priority=priority,
            reward_baseline_value=reward_baseline_value,
            tracks_lifetime_usage=tracks_lifetime_usage,
            starts_on=starts_on,
            first_at_meter=first_at_meter,
            source=source,
        )
        self._tasks.append(task)
        self._save()
        log.info("Maintenance task added: '%s' for asset %s", title, asset_id)
        return task

    def update_task(self, task_id: str, **fields) -> MaintenanceTask:
        """Changes a task's fields (ValueError for an unknown task or field)."""
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No maintenance task with id '{task_id}'.")
        for key, value in fields.items():
            if not hasattr(task, key):
                raise ValueError(f"MaintenanceTask has no field '{key}'.")
            setattr(task, key, value)
        self._save()
        return task

    def delete_task(self, task_id: str) -> None:
        """Deletes a task."""
        self._tasks = [t for t in self._tasks if t.task_id != task_id]
        self._save()

    def get_task(self, task_id: str) -> Optional[MaintenanceTask]:
        """The task with this id, or None."""
        for task in self._tasks:
            if task.task_id == task_id:
                return task
        return None

    def all_tasks(self) -> list[MaintenanceTask]:
        """Every task, in the order added."""
        return list(self._tasks)

    def tasks_for_asset(self, asset_id: str) -> list[MaintenanceTask]:
        """One asset's tasks."""
        return [t for t in self._tasks if t.asset_id == asset_id]

    def mark_complete(
        self,
        task_id: str,
        completed_date: Optional[str] = None,
        meter_value: Optional[float] = None,
    ) -> MaintenanceTask:
        """For a meter-type task, meter_value sets the new
        last_completed_meter_value baseline (defaults to the latest
        logged reading for that task's series if omitted — None if
        nothing has been logged yet, which honestly leaves the task
        undue-computable until a reading exists)."""
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No maintenance task with id '{task_id}'.")
        task.last_completed = completed_date or date.today().isoformat()
        if task.is_meter_task:
            if meter_value is not None:
                task.last_completed_meter_value = meter_value
            else:
                task.last_completed_meter_value = _latest_reading_value(self.readings_for_task(task_id))
        self._save()
        log.info("Maintenance task completed: '%s' on %s", task.title, task.last_completed)
        asset = self.get_asset(task.asset_id)
        life_events.record(self, "maintenance_done", f"{task.title}" + (f": {asset.name}" if asset else ""),
                           [f"maintenance_task:{task.task_id}", f"asset:{task.asset_id}"],
                           {"date": task.last_completed, "meter": task.last_completed_meter_value})
        # 2026-09-11 gamification pass — a real, distinct completion
        # event each call, including a recurring task's own legitimate
        # re-completion on schedule (same reasoning as a recurring
        # Bill's mark_bill_paid() below — re-granting XP each real
        # completion is correct, not a bug).
        # "My Hero's Path" (2026-09-11) — Home Maintenance (Homestead
        # category) is the natural skill for a completed maintenance task.
        grant_xp(
            self.context,
            10,
            "\U0001F527 Task complete!",
            f"'{task.title}' is done.",
            skill_weights=[SkillWeight("home_maintenance", 10)],
        )
        return task

    # ------------------------------------------------------------------
    # Meter/sensor readings — thin wrapper around the shared Data Logger
    # service (core.data_logger_manager.DataLoggerManager). No new
    # storage here: a task's readings live in the same
    # data/data_logger_readings.json every other module already reads/
    # writes, keyed by this task's series_id.
    # ------------------------------------------------------------------

    def _start_meter(self, task: MaintenanceTask, value: float) -> bool:
        """Gives a never-done task MIA found its starting mark from the first reading (first_meter_start); whether it
        did (the caller saves)."""
        if not task.source or not task.is_meter_task or meter_baseline(task) is not None or task.last_completed:
            return False
        task.starts_at_meter = first_meter_start(task, value)
        return task.starts_at_meter is not None

    def restart_meter(self, task_id: str) -> None:
        """Works out a never-done task's starting mark again, after its interval was corrected (DEC-0307)."""
        task = self.get_task(task_id)
        if task is None or task.last_completed:
            return
        task.starts_at_meter = None
        latest = _latest_reading_value(self.readings_for_task(task_id))
        if latest is not None:
            self._start_meter(task, latest)
        self._save()

    def _share_reading(self, asset_id: str, trigger_type: str, value: float, unit: str, note: str,
                       profile_id: Optional[str], skip: str = "") -> None:
        """Passes an odometer or hour-meter reading on to the asset's other tasks MIA found that go by the same meter
        (DEC-0307), so it's told once. A task a person made is left alone: its readings may count from its last
        service rather than the whole meter."""
        started = False
        for task in self.tasks_for_asset(asset_id):
            if not task.source or task.task_id == skip or task.trigger_type != trigger_type:
                continue
            self.context.data_logger.add_reading(series_id=task.series_id, value=value, unit=task.meter_unit or unit,
                                                 note=note, profile_id=profile_id)
            started = self._start_meter(task, value) or started
        if started:
            self._save()

    @staticmethod
    def _meter_kind(meter_name: str) -> str:
        """Pure logic. The trigger type an asset meter's name stands for: mileage (Odometer), runtime (Engine Hours),
        else ""."""
        name = meter_name.lower()
        if "odometer" in name or "mile" in name:
            return "mileage"
        return "runtime" if "hour" in name else ""

    def catch_up_meter(self, asset_id: str) -> None:
        """Gives the tasks MIA just found the asset's latest odometer or hour reading, when one was already logged on
        its own meter and they have none."""
        for meter in self.asset_meter_names(asset_id):
            readings, kind = self.asset_readings(asset_id, meter), self._meter_kind(meter)
            latest = _latest_reading_value(readings)
            if not kind or latest is None:
                continue
            started = False
            for task in self.tasks_for_asset(asset_id):
                if task.source and task.trigger_type == kind and not self.readings_for_task(task.task_id):
                    self.context.data_logger.add_reading(series_id=task.series_id, value=latest, unit=task.meter_unit,
                                                         note=f"From its {meter.lower()}")
                    started = self._start_meter(task, latest) or started
            if started:
                self._save()

    def log_reading(self, task_id: str, value: float, unit: str = "", note: str = "", share: bool = True) -> Reading:
        """Logs a meter or sensor reading for a task into its Data Logger series, credited to whoever is signed in, and
        publishes activity.logged (what rewards count from). A reading on a task MIA found reaches the others on the
        same meter (`share`; a caller that logs each task itself passes False). ValueError for an unknown task.
        """
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No maintenance task with id '{task_id}'.")
        active_profile = self.context.profiles.get_active_profile() if self.context.profiles is not None else None
        reading = self.context.data_logger.add_reading(
            series_id=task.series_id, value=value, unit=unit or task.meter_unit, note=note,
            profile_id=active_profile.profile_id if active_profile is not None else None,
        )
        if self._start_meter(task, value):
            self._save()
        if share and task.source and task.is_meter_task:
            self._share_reading(task.asset_id, task.trigger_type, value, unit, note, reading.profile_id, skip=task_id)
        # Event-sourced groundwork (2026-09-14) — see
        # core/rewards_manager.py's own docstring for the full design;
        # this is real activity a hardware sensor would eventually
        # publish the same way.
        self.context.events.publish(
            "activity.logged", source="maintenance", category="meter_reading",
            timestamp=datetime.now().isoformat(timespec="seconds"),
            duration=None, quantity=value,
            metadata={"task_id": task_id, "asset_id": task.asset_id, "task_title": task.title},
        )
        return reading

    def readings_for_task(self, task_id: str) -> list[Reading]:
        """A task's readings ([] when the task is gone)."""
        task = self.get_task(task_id)
        if task is None:
            return []
        return self.context.data_logger.readings_for(task.series_id)

    # ------------------------------------------------------------------
    # Asset-level usage stats (fuel consumption, general odometer/hours
    # tracking, ...) — independent of any maintenance task's due-date
    # calculation. Named freely by the user (e.g. "Fuel", "Odometer");
    # same Data Logger series storage as task readings, just keyed by
    # asset + meter name instead of by task_id, so "how much fuel does
    # the mower use" is answerable even when no task is currently tied
    # to a fuel-based recurrence.
    # ------------------------------------------------------------------

    @staticmethod
    def _asset_series_id(asset_id: str, meter_name: str) -> str:
        """The Data Logger series for one of an asset's own meters ("Engine Hours")."""
        return f"maintenance_asset_{asset_id}_{meter_name}"

    def log_asset_reading(self, asset_id: str, meter_name: str, value: float, unit: str = "", note: str = "") -> Reading:
        """Logs a reading on one of an asset's own meters, not tied to a task; its odometer or hours also reach the
        tasks MIA found for it (_share_reading)."""
        if self.get_asset(asset_id) is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")
        active_profile = self.context.profiles.get_active_profile() if self.context.profiles is not None else None
        reading = self.context.data_logger.add_reading(
            series_id=self._asset_series_id(asset_id, meter_name), value=value, unit=unit, note=note,
            profile_id=active_profile.profile_id if active_profile is not None else None,
        )
        if self._meter_kind(meter_name):
            self._share_reading(asset_id, self._meter_kind(meter_name), value, unit, note, reading.profile_id)
        return reading

    def log_meter_now(self, asset_id: str, value: float) -> Reading:
        """Logs what an asset's own meter reads now, as given when it's added or edited: a vehicle's odometer in miles,
        anything else's engine hours. ValueError for an unknown asset."""
        asset = self.get_asset(asset_id)
        if asset is None:
            raise ValueError(f"No maintenance asset with id '{asset_id}'.")
        name, unit = ("Odometer", "miles") if asset.category == "Vehicle" else ("Engine Hours", "hours")
        return self.log_asset_reading(asset_id, name, value, unit=unit)

    def asset_meter_names(self, asset_id: str) -> list[str]:
        """Every meter name this asset has at least one logged reading
        under, derived from Data Logger series ids rather than stored
        separately — same "a series exists implicitly the moment it has
        a reading" convention DataLoggerManager itself uses."""
        prefix = self._asset_series_id(asset_id, "")
        return sorted(
            series_id[len(prefix):] for series_id in self.context.data_logger.list_series() if series_id.startswith(prefix)
        )

    def asset_readings(self, asset_id: str, meter_name: str) -> list[Reading]:
        """The readings on one of an asset's own meters."""
        return self.context.data_logger.readings_for(self._asset_series_id(asset_id, meter_name))

    # ------------------------------------------------------------------
    # Calendar integration
    # ------------------------------------------------------------------

    def schedule_task(self, task_id: str, date_str: str):
        """Creates a real core.calendar_manager.CalendarEvent for this
        task via self.context.calendar and stores its event_id on the
        task. Does NOT check for conflicts itself — the caller (the
        Schedule dialog) reads self.context.calendar.events_for_date()
        first and shows the user a real warning, same "inform, don't
        block" stance the rest of this app takes on user actions."""
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No maintenance task with id '{task_id}'.")
        asset = self.get_asset(task.asset_id)
        asset_name = asset.name if asset is not None else "Unknown asset"
        event = self.context.calendar.add_event(
            title=f"Maintenance: {task.title} ({asset_name})",
            date=date_str,
            notes=task.notes,
        )
        task.calendar_event_id = event.event_id
        self._save()
        log.info("Scheduled maintenance task '%s' on %s (calendar event %s)", task.title, date_str, event.event_id)
        return event
