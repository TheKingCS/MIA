"""
core.calendar_manager
========================

Backs the Calendar tool (modules/toolbox/tools/calendar_tool.py) — a
CRUD event store, persisted to data/calendar_events.json so events
survive a restart, same durability guarantee
core.notification_manager.NotificationManager gives notifications.

Lives in core/ (not modules/toolbox/) even though only the Calendar
tool uses it today, matching the existing convention that data/ is
only ever written to by core/ services (profile_manager,
notification_manager, backup_manager) — this also means calendar
events are automatically swept up by backup_manager's data/ rglob,
with no backup/restore code changes needed.

Recurring events (2026-09-08, closing a real documented gap —
docs/KNOWN_ISSUES.md's "Calendar has no recurring-event support"):
a CalendarEvent's `date` is always its one stored anchor date;
`recurrence` (None or one of CALENDAR_RECURRENCE_TYPES, daily included) plus the pure
occurs_on() function below determine whether it ALSO occurs on any
other date being asked about. This is the one place that logic lives —
events_for_date()/events_for_month() and
core.daily_occasions.calendar_events_today() all resolve through it,
so an anniversary now surfaces every year, not just on the day it was
originally entered.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

from core import life_events

import json
import uuid
from calendar import monthrange
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

from core.app_context import AppContext
from core.logger import get_logger
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_EVENTS_FILE = _DATA_DIR / "calendar_events.json"

RECURRENCE_TYPES = ["yearly", "monthly", "weekly", "biweekly"]  # bills and income use these (core/budget_manager.py)
# A calendar event also repeats daily ("remind me every morning to ...", 2026-11-25); a bill or income never does
CALENDAR_RECURRENCE_TYPES = RECURRENCE_TYPES + ["daily"]


@dataclass
class CalendarEvent:
    """A calendar event: its title, the day it falls on (the first, for a repeating one), a time (None: all day),
    notes, how it repeats (RECURRENCE_TYPES, or not), the days it was checked off (`done_on`, ISO days),
    and how long it is in minutes (0: not said).
    """
    event_id: str
    title: str
    date: str  # ISO "YYYY-MM-DD" — the anchor date; see occurs_on() for recurrence
    time: Optional[str] = None  # "HH:MM", or None for an all-day event
    notes: str = ""
    recurrence: Optional[str] = None  # None, or one of CALENDAR_RECURRENCE_TYPES
    done_on: list[str] = field(default_factory=list)  # checked off on these days (core/day_line.py, 2026-12-30)
    minutes: int = 0  # how long, when he said ("for 45 min"); the week draws it that tall

    def to_dict(self) -> dict:
        """The record as the plain dict saved in its JSON file."""
        return {
            "event_id": self.event_id,
            "title": self.title,
            "date": self.date,
            "time": self.time,
            "notes": self.notes,
            "recurrence": self.recurrence,
            "done_on": list(self.done_on),
            "minutes": self.minutes,
        }

    @staticmethod
    def from_dict(data: dict) -> "CalendarEvent":
        """A record from its saved dict; a missing field takes its default, so older files load."""
        return CalendarEvent(
            event_id=data.get("event_id", uuid.uuid4().hex[:10]),
            title=data.get("title", ""),
            date=data.get("date", ""),
            time=data.get("time"),
            notes=data.get("notes", ""),
            recurrence=data.get("recurrence"),
            done_on=[str(d) for d in data.get("done_on") or []],
            minutes=int(data.get("minutes") or 0),
        )


def date_recurs_on(anchor: date, recurrence: Optional[str], check_date: date) -> bool:
    """
    True if a thing anchored on `anchor` with `recurrence` (None/
    "yearly"/"monthly"/"weekly"/"biweekly") occurs on `check_date`. The shared
    recurrence primitive underneath both `occurs_on()` below (Calendar
    events) and `core.budget_manager`'s Bill due-date logic — extracted
    here rather than reimplemented a second time, since it's plain date
    arithmetic with no Calendar-specific concept in it at all. A `core/`
    module importing another `core/` module is unrestricted (only
    `modules/` has the no-cross-import layering rule).

    No recurrence: only the anchor date itself. Recurring: the anchor
    date and every matching anniversary AFTER it — never retroactively
    before the anchor. Monthly recurrence on a day that doesn't exist
    in a given month (the 31st in February) simply doesn't occur that
    month — never fabricated onto a nearby date.
    Daily: every day from the anchor (a calendar event only).
    """
    if check_date < anchor:
        return False
    if recurrence is None:
        return check_date == anchor
    if recurrence == "yearly":
        return (check_date.month, check_date.day) == (anchor.month, anchor.day)
    if recurrence == "monthly":
        return check_date.day == anchor.day
    if recurrence == "weekly":
        return check_date.weekday() == anchor.weekday() and (check_date - anchor).days % 7 == 0
    if recurrence == "biweekly":
        return check_date.weekday() == anchor.weekday() and (check_date - anchor).days % 14 == 0
    if recurrence == "daily":
        return True  # every day from the anchor on (2026-11-25: a reminder every morning had nowhere to go)
    return check_date == anchor  # unknown recurrence value — fail safe to exact-date-only


def occurs_on(event: CalendarEvent, check_date: date) -> bool:
    """
    True if `event` occurs on `check_date`, accounting for recurrence —
    same "take the date as an explicit parameter" testability
    convention as core.alarm_manager.Alarm.check_due/
    core.maintenance_manager's recurrence functions. See
    date_recurs_on() above for the actual comparison logic.
    """
    try:
        anchor = date.fromisoformat(event.date)
    except ValueError:
        return False
    return date_recurs_on(anchor, event.recurrence, check_date)


class CalendarManager:
    """The household's calendar (calendar_events.json, written through atomic_write_text so undo can restore it);
    repeating events are worked out per day, never copied.
    """
    def __init__(self, context: AppContext, data_dir: Optional[Path] = None) -> None:
        # Whose data: a household's own folder (core/personal_data.py), or data/ by default.
        """Points at its file (the household's or person's folder, data/ by default) and loads it."""
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._events_file = self.data_dir / "calendar_events.json" if data_dir is not None else _EVENTS_FILE
        self.context = context
        self._events: list[CalendarEvent] = []
        self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Reads the events file; a damaged file is logged, reported (notify_data_corruption) and starts empty. Sealed at rest: read through open_text (WP-04)."""
        if not self._events_file.exists():
            self._events = []
            return
        try:
            raw = json.loads(open_text(self._events_file))  # sealed at rest (WP-04)
            self._events = [CalendarEvent.from_dict(d) for d in raw]
        except (ValueError, OSError):
            log.exception("Failed to load calendar_events.json — starting with an empty list.")
            notify_data_corruption(self.context, "calendar_events.json")
            self._events = []

    def _save(self) -> None:
        """Writes the events file atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._events_file,
            json.dumps([e.to_dict() for e in self._events], indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Writing
    # ------------------------------------------------------------------

    @life_events.on_change("event_added", "an event", "calendar_event")
    def add_event(
        self,
        title: str,
        date: str,
        time: Optional[str] = None,
        notes: str = "",
        recurrence: Optional[str] = None,
        minutes: int = 0,
    ) -> CalendarEvent:
        """Adds an event (its length in minutes when it's known)."""
        event = CalendarEvent(
            event_id=uuid.uuid4().hex[:10],
            title=title,
            date=date,
            time=time,
            notes=notes,
            recurrence=recurrence,
            minutes=max(0, int(minutes or 0)),
        )
        self._events.append(event)
        self._save()
        log.info("Calendar event added: '%s' on %s", title, date)
        return event

    @life_events.on_change("event_updated", "an event", "calendar_event")
    def update_event(self, event_id: str, **fields) -> CalendarEvent:
        """Changes an event's fields (ValueError for an unknown event or field)."""
        event = self.get_event(event_id)
        if event is None:
            raise ValueError(f"No calendar event with id '{event_id}'.")
        for key, value in fields.items():
            if not hasattr(event, key):
                raise ValueError(f"CalendarEvent has no field '{key}'.")
            setattr(event, key, value)
        self._save()
        return event

    @life_events.on_change("event_updated", "an event", "calendar_event")
    def mark_done(self, event_id: str, day: str, done: bool = True) -> CalendarEvent:
        """Checks an event off for one day (ISO), or puts it back; each day of a repeating one is its own."""
        event = self.get_event(event_id)
        if event is None:
            raise ValueError(f"No calendar event with id '{event_id}'.")
        event.done_on = sorted(set(event.done_on) | {day} if done else set(event.done_on) - {day})
        self._save()
        return event

    @life_events.on_change("event_removed", "an event", "calendar_event")
    def delete_event(self, event_id: str) -> None:
        """Deletes an event (all its repeats)."""
        self._events = [e for e in self._events if e.event_id != event_id]
        self._save()

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def get_event(self, event_id: str) -> Optional[CalendarEvent]:
        """The event with this id, or None."""
        for event in self._events:
            if event.event_id == event_id:
                return event
        return None

    def all_events(self) -> list[CalendarEvent]:
        """Every event, in the order added."""
        return list(self._events)

    def events_for_date(self, date_str: str) -> list[CalendarEvent]:
        """Events occurring on `date_str` (ISO "YYYY-MM-DD"), all-day
        events first, then sorted by time. Accounts for recurrence via
        occurs_on() — a recurring event surfaces here on every matching
        anniversary, not just the exact date it was originally entered."""
        check_date = date.fromisoformat(date_str)
        matches = [e for e in self._events if occurs_on(e, check_date)]
        return sorted(matches, key=lambda e: (e.time is not None, e.time or ""))

    def events_for_month(self, year: int, month: int) -> dict[str, list["CalendarEvent"]]:
        """Every real day in `year`-`month`, grouped by ISO date (only
        dates with at least one occurrence included), each list in
        events_for_date order. Walks real calendar days rather than
        string-matching stored dates, since a recurring event's
        anchor date can be in a completely different month/year from
        an occurrence being displayed here."""
        days_in_month = monthrange(year, month)[1]
        grouped: dict[str, list[CalendarEvent]] = {}
        for day in range(1, days_in_month + 1):
            date_str = date(year, month, day).isoformat()
            matches = self.events_for_date(date_str)
            if matches:
                grouped[date_str] = matches
        return grouped
