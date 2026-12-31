"""
core.calendar_actions
=======================

Your own calendar events (Zac, 2026-10-16), through the action contract
(core/actions.py): `event.add` and `event.delete`. Everything else on the
calendar (upkeep, bills, meals, training, birthdays) is read from its own
store by core/calendar_view.py and changed where it lives. The calendar
store writes through atomic_write_text, so "undo" takes a change back.
"""

from __future__ import annotations

import re
from datetime import date

from core.actions import ACTION_TYPES, ActionError, ActionType, _need

_REPEATS = ("daily", "weekly", "biweekly", "monthly", "yearly")  # daily: a reminder every morning (2026-11-25)


def _event_fields(params) -> dict:
    """An event's fields from the params, checked: a title, a real date, a time read as 14:30 or 2:30 pm (made
    24-hour), a repeat from the allowed ones, a length in minutes, and notes; ActionError for anything that won't do.
    Daily is one of the repeats.
    """
    title = str(params.get("title") or "").strip()
    if not title:
        raise ActionError("What's the event? Give it a name.")
    raw = str(params.get("date") or "").strip()
    try:
        day = date.fromisoformat(raw)
    except ValueError:
        raise ActionError("Pick a date for it.") from None
    time = str(params.get("time") or "").strip() or None
    if time:
        match = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*([ap]\.?m\.?)?", time.lower())
        if not match:
            raise ActionError("Write the time like 14:30 or 2:30 pm.")
        hour, minute, half = int(match.group(1)), int(match.group(2) or 0), match.group(3)
        if half:
            hour = hour % 12 + (12 if half.startswith("p") else 0)
        if hour > 23 or minute > 59:
            raise ActionError("That time doesn't exist.")
        time = f"{hour:02d}:{minute:02d}"
    repeats = str(params.get("recurrence") or "").strip().lower() or None
    if repeats and repeats not in _REPEATS:
        raise ActionError("It can repeat daily, weekly, every two weeks, monthly or yearly.")
    try:
        minutes = int(float(params.get("minutes") or 0))
    except (TypeError, ValueError):
        raise ActionError("How long is it, in minutes?") from None
    if not 0 <= minutes <= 24 * 60:
        raise ActionError("It can be up to a day long.")
    return {"title": title, "date": day.isoformat(), "time": time, "recurrence": repeats, "minutes": minutes,
            "notes": str(params.get("notes") or "").strip()}


def _describe_add(context, params) -> str:
    """The sentence the approval card shows for `event.add` (Propose); raises ActionError when it can't be done. It names the day, the time and the repeat."""
    f = _event_fields(params)
    day = date.fromisoformat(f["date"])
    when = f"{day:%a}, {day:%b} {day.day}" + (f" at {f['time']}" if f["time"] else "")
    return f"Add \"{f['title']}\" to the calendar on {when}" + (f", repeating {f['recurrence']}" if f["recurrence"] else "")


def _add(context, params) -> str:
    """Does `event.add` once approved, and says what happened."""
    f = _event_fields(params)
    _need(context, "calendar").add_event(**f)
    return f"Added {f['title']} to the calendar."


def _event(context, params):
    """The calendar event the params name, or ActionError."""
    event = _need(context, "calendar").get_event(str(params.get("event_id") or ""))
    if event is None:
        raise ActionError("That event isn't on the calendar any more.")
    return event


def _describe_delete(context, params) -> str:
    """The sentence the approval card shows for `event.delete` (Propose); raises ActionError when it can't be done. A repeating event says every repeat goes."""
    event = _event(context, params)
    return f"Remove \"{event.title}\" from the calendar" + (" (every repeat)" if event.recurrence else "")


def _delete(context, params) -> str:
    """Does `event.delete` once approved, and says what happened."""
    event = _event(context, params)
    context.calendar.delete_event(event.event_id)
    return f"Removed {event.title}."


def _new_title(params) -> str:
    """The new title for `event.rename`, trimmed, or ActionError for none."""
    title = re.sub(r"\s+", " ", str(params.get("title") or "")).strip(" .!?")
    if not title:
        raise ActionError("What should it be called?")
    return title[:1].upper() + title[1:80]


def _describe_rename(context, params) -> str:
    """The sentence for `event.rename`."""
    return f"Rename \"{_event(context, params).title}\" to \"{_new_title(params)}\""


def _rename(context, params) -> str:
    """Does `event.rename`: the event keeps its day, time and repeats under the new title (sweep 230: "rename the
    haircut to barber" had gone to the model, and nothing could rename one)."""
    event = _event(context, params)
    title, was = _new_title(params), event.title  # the old name read first: update_event changes this same record
    context.calendar.update_event(event.event_id, title=title)
    return f"Renamed '{was}' to '{title}'."


for _a in (
    ActionType("event.add", "Add Event", {"title": "what it is", "date": "YYYY-MM-DD", "time": "optional: 14:30",
                                         "recurrence": "optional: daily, weekly, biweekly, monthly, yearly",
                                         "notes": "optional", "minutes": "optional: how long"}, _describe_add, _add),
    ActionType("event.delete", "Remove", {"event_id": "the event"}, _describe_delete, _delete),
    ActionType("event.rename", "Rename", {"event_id": "the event", "title": "the new name"}, _describe_rename, _rename),
):
    ACTION_TYPES[_a.kind] = _a
