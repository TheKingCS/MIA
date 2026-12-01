"""
core.week_fit
===============

"I only have 10 hours free this week" (the twenty-first live sweep, 2026-12-01: after "plan my week" the model had
looked for a recipe called breakfast): what he can get done in the hours he has, in code. The week's list
(core/today.week_days: what's overdue, today's and each day's next six, from bills, upkeep, tasks, birthdays, health)
and his active missions, each given a typical time (`MINUTES`, said as typical: nothing in his records says how
long a thing takes), taken in order (overdue first, then the soonest due, then his missions) until his hours are
used; what doesn't fit is said as left for later, and what's on the calendar at a set time is said apart (it's
already in his week).

Read only: nothing is planned or changed; "plan my week" lines up the steps (core/step_plans.plan_week).
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# a typical time a thing on his list takes, by the app it's in (minutes), said as typical
# (the wallet's renewals, the pantry and the inbox aren't due on a day, as on Your Week: left out, the review)
MINUTES = {"budget": 10, "maintenance": 60, "toolbox": 45, "relationships": 15, "health": 20}
MISSION_MINUTES = 60
MISSIONS_SHOWN = 3
_HOURS = re.compile(r"\b(\d+(?:\.\d+)?|a couple(?: of)?|a few|an|one|two|three|four|five|six|seven|eight|nine|ten|"
                    r"eleven|twelve|fifteen|twenty)\s*(?:free\s+)?(?:hours?|hrs?|h)\b", re.I)
_MINUTES = re.compile(r"\b(\d+)\s*(?:minutes?|mins?)\b|\bhalf an hour\b", re.I)
_WORDS = {"a couple of": 2, "a couple": 2, "a few": 3, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
          "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15,
          "twenty": 20}


def hours_in(words: str) -> Optional[float]:
    """Pure logic. The hours his words say he has ("10 hours", "a few hours", "6 hrs", "3h", "half an hour", "90
    minutes"), or None; never 0 (nothing to fit)."""
    text = str(words or "").replace(",", "")
    if re.search(r"\bhalf an hour\b", text, re.I):
        return 0.5
    found = _HOURS.search(text)
    if found:
        raw = found.group(1).lower()
        got = float(raw) if raw[0].isdigit() else float(_WORDS[raw])
        return got or None
    found = _MINUTES.search(text)
    if found:
        return (int(found.group(1)) / 60 if found.group(1) else 0.5) or None
    return None


def _time(minutes: float) -> str:
    """Pure logic. "about 10 minutes", "about an hour", "about 1 hour 10 minutes", "about 3 hours": exact to 5 minutes,
    so what's used and what's spare add up to his hours (the review)."""
    minutes = int(round(minutes / 5) * 5)
    hours, left = divmod(minutes, 60)
    if not hours:
        return f"about {left} minutes"
    head = "an hour" if hours == 1 and not left else f"{hours} hour{'s' if hours != 1 else ''}"
    return f"about {head}" + (f" {left} minutes" if left else "")


def candidates(context, today: Optional[date] = None) -> tuple[list[dict], list[str]]:
    """([{title, minutes, why}], [what's set on the calendar]) in the order to do them: the week's list (overdue
    first, then the soonest due), then his active missions."""
    from core.today import week_days

    today = today or date.today()
    out, fixed, seen = [], [], set()
    listed_ids = set()
    for n, day in enumerate(week_days(context, today)):
        weekday = "today" if n == 0 else date.fromisoformat(day["date"]).strftime("%A")
        for item in day["items"]:
            module, title = item.get("module_id", ""), item.get("title", "")
            if module == "calendar":
                fixed.append(f"{title} ({weekday}" + (f" {item.get('time')}" if item.get("time") else "") + ")")
                continue
            if module not in MINUTES or (module, title) in seen or item.get("detail") == "alarm":
                continue
            if title.startswith("Payday:") or item.get("when") == "waiting":
                continue
            seen.add((module, title))
            if item.get("record_id"):
                listed_ids.add(str(item["record_id"]))
            when = item.get("when", "")
            why = ("overdue" if when == "overdue" else "today" if n == 0 else
                   date.fromisoformat(day["date"]).strftime("%A"))
            out.append({"title": title, "minutes": MINUTES[module], "why": why})
    missions = getattr(context, "missions", None)
    try:
        active = [m for m in (missions.all_missions() if missions is not None else [])
                  if getattr(m, "status", "active") == "active"]
    except Exception:  # noqa: BLE001 - the week's list still stands
        log.exception("Week fit: the missions couldn't be read")
        active = []
    titles = {r["title"].lower() for r in out}
    shown = 0
    for m in active:
        name = str(getattr(m, "name", "") or "")
        if not name or str(getattr(m, "task_id", "") or "") in listed_ids or name.lower() in titles:
            continue  # a mission for a task already on the list is that task, counted once (the review)
        out.append({"title": name, "minutes": MISSION_MINUTES, "why": "a mission"})
        shown += 1
        if shown >= MISSIONS_SHOWN:
            break
    return out, fixed


def say(context, words: str = "", today: Optional[date] = None) -> str:
    """For "I only have 10 hours free this week": what fits in his hours, in order, and what's left for later."""
    hours = hours_in(words)
    if hours is None:
        return "How many hours do you have free this week? Like \"I have 10 hours this week\"."
    rows, fixed = candidates(context, today)
    if not rows:
        return (f"Nothing on your list needs your time this week, so the {hours:g} hours are yours: a good week for a "
                "project or a mission. Say \"what should I work on\" and I'll pick one.")
    budget, used, fits, later = hours * 60, 0.0, [], []
    for r in rows:
        if used + r["minutes"] <= budget:
            fits.append(r)
            used += r["minutes"]
        else:
            later.append(r)
    head = f"With {_time(hours * 60)[6:]}: "
    if not fits:
        head += "that's less than any of it takes."
    lines = [f"{i}. {r['title']} ({r['why']}, {_time(r['minutes'])})" for i, r in enumerate(fits, 1)]
    out = head + "; ".join(lines) + "." if lines else head
    if fits:
        out += f" That's {_time(used)} of it"
        spare = budget - used
        out += (f", {_time(spare)} spare." if spare >= 30 else ".")
        if spare >= 120:
            out += " Room for a project: say \"what should I build next?\" or \"what's my next step off grid?\"."
    if later:
        out += " Left for later: " + ", ".join(r["title"] for r in later[:4]) + (
            f" and {len(later) - 4} more" if len(later) > 4 else "") + "."
    if fixed:
        out += " Already set on your calendar: " + ", ".join(fixed[:3]) + "."
    return out + " The times are typical; tell me how long a thing really takes you and I'll plan with yours."


def register_week_fit_actions(registry) -> None:
    """Registers week_fit (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="week_fit", domain="today",
        description="What he can get done in the hours he has free this week: the week's list (overdue first) and "
                    "his missions, fitted to his hours, and what's left for later.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("hours free", "hours this week", "only have", "fit in"),
    ))
