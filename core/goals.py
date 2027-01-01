"""
core.goals
============

A goal in one line (DEC-0318, from Zac's video): "read 12 books by October" typed on Missions becomes a mission with a
count of 12 and the day it's for. A goal isn't a second kind of record: it's a mission (DEC-0300), its steps are the
mission's objectives, and `Mission.target_date` is the day he wants it by.

- `read_goal(text, today)`: pure. {name, count, unit, by, chips}: what the line says, shown as he types.
- `goal.add` (the action): makes the mission, with a counted objective when he said a number. One undo.
- `by_text(iso, today)`: "by Oct 31", said on the card, with whether the day has gone by.

A sum of money is left as his words ("Save $5,000"), never counted here: money set aside is a savings goal
(core/savings_goals.py), which keeps the real balance.
"""

from __future__ import annotations

import calendar
import re
from datetime import date
from typing import Optional

from core.actions import ACTION_TYPES, ActionError, ActionType, _need

MAX_LENGTH = 200
MOST = 100_000

_MONTHS = tuple(m.lower() for m in calendar.month_name[1:])
_SHORT = {m[:3]: m for m in _MONTHS} | {"sept": "september"}
_BY = re.compile(r"[\s,]+(?:by|before|until)\s+(?P<when>[^,]+?)\s*[.!]?$", re.I)
_YEAR = re.compile(r"[\s,]+(?:(?:this|next)\s+year|in\s+(?P<year>20\d\d))\s*[.!]?$", re.I)
_COUNT = re.compile(r"(?<![$€£\d.,:/-])\b(?P<n>\d{1,3}(?:,\d{3})+|\d+)\b(?![\d.:/%-]|\s*(?:am|pm|a\.m|p\.m)\b)\s+(?P<unit>[a-z][\w'-]*)", re.I)


def _end_of_month(year: int, month: int) -> date:
    """Pure logic. A month's last day."""
    return date(year, month, calendar.monthrange(year, month)[1])


def day_by(words: str, today: date) -> Optional[date]:
    """Pure logic. The day a "by ..." means: a month is its last day, a year (or the end of it) December 31, else what
    the clock's reader makes of it (core/clock.parse_day); None when it isn't a day."""
    from core.clock import parse_day

    said = " ".join(words.lower().replace(".", "").replace(",", " ").split())
    said = re.sub(r"^the\s+(?=end\b)", "", said)
    if said in ("end of the year", "end of year", "year end", "new year", "new years"):
        return date(today.year, 12, 31)
    if said == "next year":
        return date(today.year + 1, 12, 31)
    found = re.fullmatch(r"(?:the\s+)?(?:end of\s+)?(20\d\d)", said)
    if found:
        return date(int(found.group(1)), 12, 31)
    if said in ("end of the month", "end of month"):
        return _end_of_month(today.year, today.month)
    found = re.fullmatch(r"(?:the\s+)?(?:end of\s+)?([a-z]+)(?:\s+(20\d\d))?", said)
    month = _SHORT.get(found.group(1), found.group(1)) if found else ""
    if month in _MONTHS:
        n = _MONTHS.index(month) + 1
        year = int(found.group(2)) if found.group(2) else today.year + (n < today.month)
        return _end_of_month(year, n)
    first, _, rest = said.partition(" ")
    return parse_day(f"{_SHORT.get(first, first)} {rest}".strip(), today)


def by_text(iso: str, today: date) -> str:
    """Pure logic. "by Oct 31" (with its year when it isn't this one); "" for no day."""
    try:
        day = date.fromisoformat(iso or "")
    except ValueError:
        return ""
    return f"by {day:%b} {day.day}" + (f", {day.year}" if day.year != today.year else "")


def read_goal(text: str, today: Optional[date] = None) -> Optional[dict]:
    """Pure logic. What a goal's line says (see the module's opening), or None when there's no goal in it."""
    today = today or date.today()
    words = " ".join(str(text or "")[:MAX_LENGTH].replace("’", "'").split())
    words = re.sub(r"^(?:i\s+(?:want|need|would like|plan|hope)\s+to|i'd\s+like\s+to|my\s+goal\s+is\s+to)\s+", "", words, flags=re.I)
    by = None
    found = _BY.search(words)
    if found:
        by = day_by(found.group("when"), today)
        if by is not None:
            words = words[:found.start()]
    if by is None:
        found = _YEAR.search(words)
        if found:
            by = date(int(found.group("year")) if found.group("year") else today.year + ("next" in found.group(0).lower()), 12, 31)
            words = words[:found.start()]
    name = words.strip(" ,.!")
    if not re.search(r"[^\W\d_]{2,}", name) or re.match(r"(?:by|before|until)\b", name, re.I):  # a day and no goal
        return None
    count, unit = 0, ""
    found = _COUNT.search(name)
    if found:
        n = int(found.group("n").replace(",", ""))
        if 2 <= n <= MOST:
            count, unit = n, found.group("unit").lower()
    chips = [f"{count:,} {unit}"] if count else []
    if by is not None:
        chips.append(by_text(by.isoformat(), today))
    return {"name": name[:1].upper() + name[1:], "count": count, "unit": unit, "by": by.isoformat() if by else "",
            "chips": chips}


def _goal(params) -> dict:
    """The goal the action's line holds; ActionError when there isn't one, or its day has gone by."""
    found = read_goal(str(params.get("text") or ""))
    if found is None:
        raise ActionError("What do you want? Try \"read 12 books by October\".")
    if found["by"] and found["by"] < date.today().isoformat():
        raise ActionError("That day has already gone by. When would you like it by?")
    return found


def _describe(context, params) -> str:
    """The sentence the approval card shows for `goal.add` (Propose)."""
    g = _goal(params)
    return f"Add the goal {g['name']}" + (f" ({', '.join(g['chips'])})" if g["chips"] else "")


def _add(context, params) -> str:
    """Does `goal.add`: his own mission with its day, and a counted objective when he said a number."""
    from core.person_settings import person_id

    g = _goal(params)
    missions = _need(context, "missions")
    mission = missions.add_mission(g["name"], profile_id=person_id(context), icon="\U0001F3AF", target_date=g["by"] or None)
    if g["count"]:
        missions.add_objective(mission.mission_id, g["unit"][:1].upper() + g["unit"][1:], "tally", target=float(g["count"]))
    return f"Added the goal {g['name']}." + ("" if g["count"] else " Add its first step next.")


ACTION_TYPES["goal.add"] = ActionType("goal.add", "Add Goal", {"text": "the goal in his words: read 12 books by October"},
                                      _describe, _add)


def _tool(context, arguments: dict) -> str:
    """Tool add_goal: the same reading and keeping as the line on Missions."""
    from core.actions import run_as_tool

    return run_as_tool(context, "goal.add", {"text": str(arguments.get("text") or "")})


def register_goal_actions(registry) -> None:
    """Registers add_goal (DEC-0125: what the line does, voice does)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="add_goal", domain="missions",
        description="Adds a goal he wants to reach, with its number and the day he wants it by when he says them (\"add a "
                    "goal to read 12 books by October\"). Money he's saving is a savings goal instead.",
        parameters={"type": "object", "properties": {"text": {"type": "string", "description": "the goal, in his words"}},
                    "required": ["text"]},
        handler=_tool, trigger_phrases=("add a goal to", "new goal:", "set a goal to")))
