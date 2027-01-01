"""
core.calendar_week
====================

The Calendar's week (DEC-0318, from Zac's video): seven days as columns, each thing a block at its hour, the now line
across, and things with no hour in a row at the top. Everything is read from the same place as the rest of the
Calendar (core/calendar_view.calendar_items), so nothing here is a second copy.

- `week_page(context, start, now)`: the screen's data, with each block's place worked out here (`lay_out`), so the
  page only draws it. Served as `/api/calendar/week`.
- `event.move` (the action): one of his events to another day and time, by dragging it or from its card. A repeating
  one says its whole series moves, as the voice tool does (core/calendar_move.py).

A habit (an event that repeats daily) with no hour is left out of the week: it would fill the top of every column, and
Home's Habits card is where it's ticked.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType, _need

DAY_STARTS, DAY_ENDS = 7, 21  # the hours always shown; an earlier or later thing widens them
USUAL_MINUTES = 60  # how long a block is drawn when he gave no length
SHORTEST = 30  # a block is never drawn shorter than this, so its words fit


def monday_of(day: date) -> date:
    """Pure logic. The Monday of a day's week."""
    return day - timedelta(days=day.weekday())


def _minutes(hhmm: str) -> Optional[int]:
    """Pure logic. "14:30" as minutes after midnight; None for anything that isn't a time."""
    found = re.fullmatch(r"(\d{1,2}):(\d{2})", str(hhmm or ""))
    if not found or int(found.group(1)) > 23 or int(found.group(2)) > 59:
        return None
    return int(found.group(1)) * 60 + int(found.group(2))


def lay_out(items: list[dict]) -> list[dict]:
    """Pure logic. A day's timed things as blocks: each with `start` and `length` in minutes, and, where some overlap,
    which side-by-side column it takes (`column` of `columns`), so none covers another."""
    blocks = []
    for item in items:
        start = _minutes(item.get("time", ""))
        if start is None:
            continue
        length = max(SHORTEST, int(item.get("minutes") or USUAL_MINUTES))
        blocks.append({**item, "start": start, "length": min(length, 24 * 60 - start)})
    blocks.sort(key=lambda b: (b["start"], -b["length"], b["title"].lower()))
    group: list[dict] = []
    ends: list[int] = []  # when each column of the group is free again

    def close() -> None:
        """Ends a run of overlapping blocks: they all share its number of columns."""
        for b in group:
            b["columns"] = len(ends)
        group.clear()
        ends.clear()

    for b in blocks:
        if group and b["start"] >= max(ends):
            close()
        free = next((n for n, end in enumerate(ends) if end <= b["start"]), None)
        if free is None:
            free = len(ends)
            ends.append(0)
        ends[free] = b["start"] + b["length"]
        b["column"] = free
        group.append(b)
    close()
    return blocks


def _shown(item: dict, iso_today: str) -> dict:
    """Pure logic. An item as the week draws it: its time in words, whether it's late, and, for his own event, its tick
    and whether it can be dragged (a repeating one can't: that would move every week)."""
    from core.day_line import clock_text

    out = {**item, "clock": clock_text(item["time"]) if _minutes(item.get("time", "")) is not None else "",
           "late": bool(item.get("due")) and item["date"] < iso_today}
    if item.get("event_id"):
        out["movable"] = not item.get("repeats")
        out["action"] = {"kind": "event.done", "label": "Not Done" if item.get("done") else "Done",
                         "params": {"event_id": item["event_id"], "date": item["date"],
                                    "done": "false" if item.get("done") else "true"}}
    return out


def week_page(context, start: str = "", now: Optional[datetime] = None) -> dict:
    """The week's data: its title, the weeks either side, the hours shown, now, and each day with what has no hour
    (`anytime`) and its blocks. `start` is any day of the week wanted; today's week without one."""
    from core.calendar_view import calendar_items
    from core.day_line import clock_text

    now = now or datetime.now()
    today = now.date()
    try:
        first = monday_of(date.fromisoformat(start)) if start else monday_of(today)
    except ValueError:
        first = monday_of(today)
    last = first + timedelta(days=6)
    items = [_shown(i, today.isoformat()) for i in calendar_items(context, first, last, today)
             if first.isoformat() <= i["date"] <= last.isoformat()
             and not (i.get("repeats") == "daily" and _minutes(i.get("time", "")) is None)]
    days, low, high = [], DAY_STARTS * 60, DAY_ENDS * 60
    for n in range(7):
        day = first + timedelta(days=n)
        mine = [i for i in items if i["date"] == day.isoformat()]
        blocks = lay_out(mine)
        for b in blocks:
            low, high = min(low, b["start"]), max(high, b["start"] + b["length"])
        days.append({"date": day.isoformat(), "weekday": f"{day:%a}", "day": day.day, "today": day == today,
                     "anytime": [i for i in mine if _minutes(i.get("time", "")) is None], "blocks": blocks})
    title = f"{first:%b} {first.day} – " + (f"{last:%b} " if last.month != first.month else "") + f"{last.day}, {last.year}"
    return {"title": title, "start": first.isoformat(), "prev": (first - timedelta(days=7)).isoformat(),
            "next": (first + timedelta(days=7)).isoformat(), "this_week": first == monday_of(today),
            "from_hour": low // 60, "to_hour": -(-high // 60), "days": days,
            "now": {"date": today.isoformat(), "minutes": now.hour * 60 + now.minute, "clock": clock_text(f"{now:%H:%M}")}}


# ---------------------------------------------------------------- moving one


def _move_to(context, params):
    """(the event, its new day, its new time or None) for `event.move`; ActionError when it can't move there. No time
    given keeps the one it has; "anytime" takes the time off."""
    from core.calendar_actions import _event, _event_fields

    event = _event(context, params)
    asked = str(params.get("time") or "").strip()
    time = "" if asked.lower() == "anytime" else asked or event.time or ""
    fields = _event_fields({"title": event.title, "date": params.get("date") or event.date, "time": time})
    if (fields["date"], fields["time"]) == (event.date, event.time):
        raise ActionError(f"{event.title} is already then.")
    return event, fields["date"], fields["time"]


def _describe_move(context, params) -> str:
    """The sentence the approval card shows for `event.move` (Propose); a repeating one says every repeat moves."""
    from core.day_line import clock_text

    event, day, time = _move_to(context, params)
    on = date.fromisoformat(day)
    return (f"Move {event.title} to {on:%a}, {on:%b} {on.day}" + (f" at {clock_text(time)}" if time else "")
            + (" (every repeat moves with it)" if event.recurrence else ""))


def _move(context, params) -> str:
    """Does `event.move`, and says it."""
    said = _describe_move(context, params)
    event, day, time = _move_to(context, params)
    context.calendar.update_event(event.event_id, date=day, time=time)
    return said.replace("Move ", "Moved ", 1) + "."


ACTION_TYPES["event.move"] = ActionType(
    "event.move", "Move", {"event_id": "the event", "date": "YYYY-MM-DD", "time": "14:30, or anytime"}, _describe_move, _move)
