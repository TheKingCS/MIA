"""
core.maintenance_said
=======================

His upkeep, asked in his words and answered from his maintenance records (a sixteenth live sweep, 2026-12-01: "when
did I last change the truck's oil?" was "nothing about it in our conversations", "what maintenance is due?" asked
him what kind he meant; and "I need to change the oil in the truck" had been marked done, now refused in
core/assistant_turn's `_NOT_DONE`):

- **When it was last done** (`last_done`): the task his words name on the thing they name ("the truck's oil" is the
  Truck's Oil Change), its last date, and when it's next due by the calendar.
- **What's due** (`due`): every task due by its meter or its reading, every calendar task (or a compound task's
  calendar fallback) overdue or due within two weeks, most overdue first; open one-time jobs and the ones never logged
  said as that.

- **How often** (`how_often`): his own task's interval (days, or so many miles or hours), else for an oil change
  the usual guidance said as that.

Read-only. A task found by the words its title and its thing share with his (`_words`), one clear match only.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SOON_DAYS = 14
# small words and the verbs said about any task ("check", "service", "clean"): never what names one (the review: "when
# did I last check my email" had been the smoke detectors' check)
_SKIP = {"the", "my", "our", "a", "an", "did", "when", "last", "was", "is", "i", "we", "do", "change", "changed",
         "done", "it", "of", "on", "for", "in", "s", "check", "checked", "clean", "cleaned", "replace", "replaced",
         "service", "serviced", "rotate", "rotated", "sharpen", "sharpened", "flush", "flushed", "have", "with"}


def _words(text: str) -> set:
    """Pure logic. His words as stems, the small ones left out ("truck's oil" is {truck, oil})."""
    out = set()
    for w in re.findall(r"[a-z]+", str(text or "").lower()):
        if w in _SKIP or len(w) < 3:
            continue
        out.add(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


def task_named(context, words: str):
    """(task, asset) his words name: the task whose title and its thing's name share the most words with his, one
    clear match; (None, None) otherwise."""
    maint = getattr(context, "maintenance", None)
    if maint is None:
        return None, None
    said = _words(words)
    best, score, tie = (None, None), 0, False
    for asset in maint.all_assets():
        for task in maint.tasks_for_asset(asset.asset_id) if hasattr(maint, "tasks_for_asset") else []:
            hits = len(said & _words(task.title))
            thing = len(said & _words(asset.name))
            got = hits * 2 + thing if hits else 0
            if got > score:
                best, score, tie = (task, asset), got, False
            elif got and got == score:
                tie = True
    return (None, None) if tie else best


def last_done(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "when did I last change the truck's oil?": the task's last date and when it's next due; None when his
    words name no task of his."""
    from core.maintenance_manager import next_due_date

    today = today or date.today()
    task, asset = task_named(context, words)
    if task is None:
        return None
    name = f"The {asset.name}'s {task.title.lower()}"
    if not task.last_completed:
        return f"{name} has never been logged as done. Tell me when you do it (\"I changed the oil in the truck\")."
    last = date.fromisoformat(task.last_completed[:10])
    ago = (today - last).days
    said = f"{name} was last done {last:%b} {last.day}, {last.year} (" + (
        "today" if ago == 0 else "yesterday" if ago == 1 else f"{ago} days ago") + ")"
    due = next_due_date(task)
    if due is not None:
        days = (due - today).days
        said += (f"; next due {due:%b} {due.day}" + (f", {-days} days overdue" if days < 0 else f", in {days} days"))
    return said + "."


# machines other than a car or truck: their oil is never the vehicles' guidance (the review: "the oil in my lawn
# mower" had been the Truck's oil change)
_OTHER_MACHINE = re.compile(r"\b(?:mowers?|fryers?|generators?|chainsaws?|saws?|tractors?|atvs?|utvs?|boats?|"
                            r"motorcycles?|bikes?|tillers?|snow ?blowers?|compressors?|splitters?|furnaces?|heaters?|"
                            r"fridges?|refrigerators?|freezers?|bar)\b", re.I)


def _every(days: int) -> str:
    """Pure logic. "every day", "every week", "every month", "once a year", "every 90 days"."""
    return {1: "every day", 7: "every week", 30: "every month", 31: "every month", 365: "once a year",
            366: "once a year"}.get(days, f"every {days} days")


def how_often(context, words: str) -> Optional[str]:
    """For "how often should I change my oil?": the interval his own task keeps on the thing his words name (days, or
    miles or hours on its meter), a one-time job said as that; else for a car's or truck's oil the usual guidance
    said as that; None otherwise (the model's: another machine's oil, tires, a furnace filter with no task of his)."""
    said = str(words or "")
    task, asset = task_named(context, said)
    if task is not None:
        named_thing = bool(_words(asset.name) & _words(said))
        if not named_thing and _OTHER_MACHINE.search(said):
            return None  # "the oil in my lawn mower" is never the truck's
        what = f"{task.title} on the {asset.name}"
        parts = []
        if getattr(task, "meter_interval", None):
            parts.append(f"every {task.meter_interval:,g} " + (task.meter_unit or "(on its meter)"))
        if task.interval_days:
            parts.append(_every(int(task.interval_days)))
        fallback = getattr(task, "calendar_fallback_days", None)
        if fallback:
            parts.append(f"or {_every(int(fallback))}, whichever comes first")
        if parts:
            return f"{what}: " + ", ".join(parts) + ", as you've set it."
        return f"{what} is a one-time job: no interval is set. Give it one in Maintenance to have it come round again."
    if re.search(r"\boil\b", said, re.I) and not _OTHER_MACHINE.search(said):
        return ("Most cars and trucks today: every 5,000 to 7,500 miles on synthetic oil, 3,000 to 5,000 on "
                "conventional, and at least once a year; towing, dust and short trips call for the shorter end. Your "
                "owner's manual has your engine's own. Add it in Maintenance (every so many miles) and I'll say when "
                "it's due.")
    return None


def due(context, today: Optional[date] = None) -> str:
    """For "what maintenance is due?": tasks due by their meter or reading, calendar tasks (or a calendar fallback)
    overdue or due within two weeks, most overdue first, open one-time jobs, and the ones never logged."""
    from core.maintenance_manager import next_due_date

    today = today or date.today()
    maint = getattr(context, "maintenance", None)
    if maint is None:
        return "Maintenance isn't on this MIA."
    from core.maintenance_manager import calendar_fallback_due_date, is_meter_task_due, is_sensor_task_due

    rows, never, open_once = [], [], []
    for asset in maint.all_assets():
        for task in maint.tasks_for_asset(asset.asset_id) if hasattr(maint, "tasks_for_asset") else []:
            name = f"{asset.name}'s {task.title.lower()}"
            try:  # due by its meter or its sensor (hours on the mower, a filter's pressure)
                readings = maint.readings_for_task(task.task_id) if hasattr(maint, "readings_for_task") else []
                if getattr(task, "is_meter_task", False) and is_meter_task_due(task, readings):
                    rows.append((-1, f"{name} due by its {task.meter_unit or 'meter'}"))
                    continue
                if getattr(task, "is_sensor_task", False) and is_sensor_task_due(task, readings):
                    rows.append((-1, f"{name} due by its reading"))
                    continue
            except Exception:  # noqa: BLE001 - its calendar date still counts
                log.exception("Maintenance due: %s's readings couldn't be read", name)
            when = next_due_date(task)
            if when is None:
                try:
                    when = calendar_fallback_due_date(task)
                except Exception:  # noqa: BLE001
                    when = None
            if when is None:
                if task.interval_days and not task.last_completed:
                    never.append(name)
                elif not task.interval_days and not task.last_completed:
                    open_once.append(name)
                continue
            days = (when - today).days
            if days <= SOON_DAYS:
                rows.append((days, f"{asset.name}'s {task.title.lower()} " + (f"{-days} days overdue" if days < 0 else
                                                                              "due today" if days == 0 else
                                                                              f"due in {days} days")))
    rows.sort()
    parts = []
    if rows:
        parts.append("Due: " + "; ".join(r for _d, r in rows[:8]) + ".")
    else:
        parts.append(f"Nothing is due in the next {SOON_DAYS} days.")
    if open_once:
        parts.append("One-time jobs still open: " + ", ".join(open_once[:5]) + ".")
    if never:
        parts.append("Never logged as done, so I can't say when they're due: " + ", ".join(never[:5])
                     + (f" and {len(never) - 5} more" if len(never) > 5 else "") + ".")
    return " ".join(parts)


def register_maintenance_said_actions(registry) -> None:
    """Registers maintenance_last_done, maintenance_how_often and maintenance_due (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="maintenance_last_done", domain="maintenance",
        description="When a maintenance task was last done on one of his things, and when it's next due.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: last_done(c, str(a.get("question") or "")) or
        "Which task on which thing? Like \"when did I last change the truck's oil?\"",
        prompt_arg="question",
        trigger_phrases=("when did i last", "last changed", "last done"),
    ))
    registry.register(AssistantAction(
        name="maintenance_how_often", domain="maintenance",
        description="How often a maintenance job is done: his own task's interval, else typical guidance.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: how_often(c, str(a.get("question") or "")) or
        "Which job on which thing? Like \"how often should I change the truck's oil?\"", prompt_arg="question",
        trigger_phrases=("how often should i change", "how often do i need to change", "how often should i service"),
    ))
    registry.register(AssistantAction(
        name="maintenance_due", domain="maintenance",
        description="What maintenance is overdue or due in the next two weeks.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: due(c), trigger_phrases=("maintenance is due", "maintenance due", "upkeep is due"),
    ))
