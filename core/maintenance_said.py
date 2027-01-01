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
- **One thing's upkeep** (`due_for`, a sweep 2026-12-04): "what's due on the truck?": every task of the one
  thing of his named, dated, overdue first; a meter task with no reading by when it was last done.
- **A dated note's last time** (`last_noted`, sweep 327): "when did I last rotate the tires?" from the note "Rotated
  the tires" he'd kept on the truck, when no upkeep task is that job.

- **How often** (`how_often`): his own task's interval (days, or so many miles or hours), else the usual interval
  for the job and thing his words name (`TYPICAL`: a car's oil, a furnace filter, a septic tank, a tractor's or a
  small engine's oil, a chainsaw's chain, a chimney, a water heater, tires, smoke alarms; a house sweep, 2026-12-02:
  each had been "which job on which thing?"), said as typical guidance with the manual's own figure first.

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


# the words of a question about a task that name no job ("how often should I", "when did I last ... ago")
_ASKING = {"how", "often", "should", "what", "when", "need", "does", "long", "much", "time", "ago", "again", "next",
           "due", "every", "about", "today", "yesterday", "week", "month", "year", "any", "can", "could", "would",
           "will", "get", "got", "this", "that", "out", "from", "new", "old", "all", "you", "your", "there", "here",
           "and", "one", "ever", "mine", "our", "its", "they", "them", "say", "said", "know", "tell", "want", "add"}
# one part said two ways ("the furnace filter" is his Replace HVAC Filter)
_SAME_PART = {"hvac": "furnace"}
# a word that names its own part: said and missing from a task's title (and its thing's name), that task is never his
# words' (sweep 554: "replace my wiper blades" had been his Riding Mower's Sharpen Blades)
_OWN_PART = {"wiper", "windshield", "headlight", "taillight", "bulb"}


def task_named(context, words: str):
    """(task, asset) his words name: the task whose title and its thing's name share the most words with his, one
    clear match; (None, None) otherwise. A task is never his words' when he said a job word its title hasn't AND its
    title has a word he didn't say (the review, 2026-12-02: "brake fluid" had been his Brake Pads, "furnace filter" his
    truck's Air Filter), while a title's extra word alone is fine ("change the oil" is his Change Oil and Filter,
    "rotate the tires" his Tire Rotation: the second review); "hvac" and "furnace" are one part. A part word of its
    own (`_OWN_PART`: wiper, windshield, a bulb) his title and thing don't have rules the task out (sweep 554)."""
    maint = getattr(context, "maintenance", None)
    if maint is None:
        return None, None
    said = {_SAME_PART.get(w, w) for w in _words(words)}
    best, score, tie = (None, None), 0, False
    for asset in maint.all_assets():
        for task in maint.tasks_for_asset(asset.asset_id) if hasattr(maint, "tasks_for_asset") else []:
            own = {_SAME_PART.get(w, w) for w in _words(task.title)} - {"and"}
            hits = len(said & own)
            extra = said - own - _words(asset.name) - _ASKING
            if extra and own - said:
                continue  # "brake fluid" against Brake Pads: another job on the same part
            if (said & _OWN_PART) - own - _words(asset.name):
                continue  # "wiper blades" against Sharpen Blades: another part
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


def _when_next(context, task, today: Optional[date] = None) -> str:
    """Pure logic over his records. When his task next comes round: the meter's distance left (or that it's due), and
    the date it's next due or predicted from his readings; "" when there's nothing honest to say."""
    from core import maintenance_manager as mm

    today = today or date.today()
    store = getattr(context, "maintenance", None)
    readings = store.readings_for_task(task.task_id) if store is not None else []
    parts = []
    if getattr(task, "meter_interval", None):
        used = mm.meter_used_since_last(task, readings)
        if used is not None:
            left = task.meter_interval - used
            unit = task.meter_unit or "on its meter"
            parts.append(f"it's due now ({used:,g} {unit} since it was last done)" if left <= 0 else
                         f"about {left:,g} {unit} to go")
    when = mm.next_occurrence_date(task, readings, today)
    if when is not None and when > today:
        days = (when - today).days
        parts.append(f"next due about {when:%b} {when.day}, in {days} day{'s' if days != 1 else ''}")
    elif when is not None and not parts:
        parts.append("it's due now")
    return (" Right now " + "; ".join(parts) + ".") if parts else ""


def how_often(context, words: str) -> Optional[str]:
    """For "how often should I change my oil?": the interval his own task keeps on the thing his words name (days, or
    miles or hours on its meter), a one-time job said as that; else the usual interval for the job and thing named
    (`typical`), also when his task is on another thing than the machine named; None when nothing fits. Asked
    "when should I..." (a sweep, 2026-12-03), his own task's next time too (`_when_next`)."""
    said = str(words or "")
    task, asset = task_named(context, said)
    if task is not None:
        named_thing = bool(_words(asset.name) & _words(said))
        if not named_thing and _OTHER_MACHINE.search(said):
            return typical(said)  # "the oil in my lawn mower" is never the truck's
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
            when = _when_next(context, task) if re.match(r"\s*(?:hey mia,? )?when\b", said, re.I) else ""
            return f"{what}: " + ", ".join(parts) + ", as you've set it." + when
        return f"{what} is a one-time job: no interval is set. Give it one in Maintenance to have it come round again."
    return typical(said)


_ADD = " Add it in Maintenance and I'll say when it's due."
_CAR_OIL = ("Most cars and trucks today: every 5,000 to 7,500 miles on synthetic oil, 3,000 to 5,000 on conventional, "
            "and at least once a year; towing, dust and short trips call for the shorter end. Your owner's manual has "
            "your engine's own. Add it in Maintenance (every so many miles) and I'll say when it's due.")
# the usual interval for a job on a thing, checked in order (the most exact first): (the thing, the job or None for
# any, the answer). Typical guidance, said as that; the thing's manual comes first.
TYPICAL = (
    # sweep 554: wiper blades (the model's, after "replace my wiper blades" stopped being the mower's blades)
    (r"\bwipers?\b|\bwiper blades?\b", None,
     "Wiper blades: about every 6 to 12 months, sooner when they streak, skip, chatter or squeak, or the rubber is "
     "cracked or split; hot sun and an icy winter both wear them faster. Lift them off the glass before an ice "
     "storm, and never run them on a frozen windshield." + _ADD),
    (r"\bchain ?saws?\b|\bbar\b", r"\bbar oil\b",
     "A chainsaw's bar oil: the reservoir filled at every fill-up of gas (it's sized to run out about when the fuel "
     "does); if the bar runs dry and smokes, check the oiler hole is clear."),
    (r"\btiming chains?\b", None,
     "A timing chain usually lasts the engine's life with clean oil changed on time; replace it when it rattles at a "
     "cold start, the timing slips, or the engine sets a timing code." + _ADD),
    (r"\bchain ?saws?\b|(?<!timing )(?<!bike )(?<!bicycle )\bchains?\b", r"\breplac",  # never a bike's: sweep 575
     "A chainsaw chain is replaced, not on a schedule, when its cutters are filed back to the line marked on them (about "
     "a quarter of their length left), when one cracks or breaks, or when it won't cut straight after a careful "
     "sharpening; a chain often lasts 5 to 10 sharpenings."),
    (r"\bwater heater\b|\bhot water (?:heater|tank)\b", r"\breplac",
     "A tank water heater lasts about 8 to 12 years (a tankless one about 20); replace it when it leaks from the tank or "
     "rusts at the bottom, before it floods. The date is in the serial number on its label."),
    (r"\b(?:gear ?(?:oil|box)|hydraulic|transmission|differential|diff)\b", None,
     "Gear oil and hydraulic fluid go by the machine's manual, much longer than engine oil: a tractor's hydraulic and "
     "transmission fluid often every 300 to 600 hours, a tiller's gearbox checked each season, a vehicle's differential "
     "every 30,000 to 60,000 miles." + _ADD),
    (r"\b(?:cars?|trucks?|vans?|suvs?|vehicles?|engine|cabin)\b.*\bair filters?\b|\bcabin (?:air )?filters?\b|"
     r"\bair filters?\b.*\b(?:cars?|trucks?|vans?|suvs?|vehicles?)\b", None,
     "A vehicle's engine air filter: every 15,000 to 30,000 miles, sooner on dusty roads; the cabin filter every 15,000 "
     "to 25,000 miles or once a year." + _ADD),
    (r"\b(?:mowers?|tractors?|tillers?|generators?|small engines?|splitters?|chain ?saws?|atvs?|utvs?)\b.*\bair "
     r"filters?\b|\bair filters?\b.*\b(?:mowers?|tractors?|tillers?|generators?|small engines?|splitters?|atvs?|utvs?)\b",
     None,
     "A small engine's air filter: tapped out or cleaned every 25 hours (every day in dust), replaced once a season; a "
     "foam one washed and lightly oiled." + _ADD),
    (r"\bchain ?saws?\b", r"\boil\b",
     "A chainsaw's engine is a two-stroke: there's no oil to change. Its oil goes in the fuel (most saws today 50 to 1; "
     "ask me \"how much oil for a gallon at 50 to 1?\"), and the bar oil reservoir is filled at every fill-up of gas."),
    (r"\bchain ?saws?\b|\bchains?\b", r"\bsharpen",
     "A chainsaw chain: a few strokes of the file every tank or two of gas, and straight away when it throws dust instead "
     "of chips, pulls to one side or you have to push it; after hitting dirt or a rock, before the next cut."),
    (r"\bchain ?saws?\b", None,
     "A chainsaw: the air filter cleaned every day it cuts, the chain touched up every tank or two, the bar flipped and "
     "its groove cleaned every few fills, the spark plug and fuel filter once a season."),
    (r"\b(?:furnace|hvac|ac|a/c|return|heat pump)\b.*\bfilters?\b|\bfilters?\b.*\b(?:furnace|hvac|ac|a/c)\b|"
     r"^(?!.*\b(?:coffee|water|oil|fuel|pool|fish|pond|aquarium|fridge|range hood|vacuum)\b).*\bair filters?\b", None,
     "A furnace filter: a 1-inch one every 1 to 3 months (every month with pets, dust, a wood stove or while it runs "
     "hard), a 4 or 5-inch media filter every 6 to 12 months. Hold it to a light: if you can't see through it, it's "
     "due." + _ADD),
    (r"\bseptic\b", None,
     "A septic tank: pumped every 3 to 5 years for a typical household (sooner with a small tank, a big family or a "
     "garbage disposal), and looked at every 1 to 3 years; the pumper measures the sludge and says when." + _ADD),
    (r"\btractors?\b", r"\boil\b",
     "A tractor's engine oil: by its manual's hours, commonly every 100 to 250 hours and at least once a year, the "
     "first change at about 50 hours on a new one; hydraulic and transmission fluid much longer, often 300 to 600 "
     "hours. Its hour meter is the clock: add it in Maintenance by hours and I'll say when it's due."),
    (r"\bgenerators?\b", r"\boil\b",
     "A generator's oil: the first change after its break-in (about 20 to 25 hours), then every 50 to 100 hours by its "
     "manual, and at least once a year; more often running hard in heat or dust." + _ADD),
    (r"\b(?:mowers?|tillers?|snow ?blowers?|atvs?|utvs?|splitters?|pressure washers?|small engines?)\b", r"\boil\b",
     "A small four-stroke engine (a mower, tiller or splitter): every 50 hours or once a season, whichever comes first, "
     "the first change at about 5 hours on a new one; check the dipstick before each use." + _ADD),
    (r"\bchimney|\bflue\b|\bstove ?pipe\b", None,
     "A chimney: inspected once a year, before the burning season, and swept whenever the creosote is about 1/8 inch "
     "thick; green wood and slow, smoky fires build it faster." + _ADD),
    (r"\bwater heater\b|\bhot water (?:heater|tank)\b", None,
     "A tank water heater: flushed once a year (twice with hard water), the anode rod checked every 3 to 5 years, and "
     "the relief valve tested once a year." + _ADD),
    # a vehicle's fluids and parts asked with no vehicle named (a sweep, 2026-12-02: "which job on which thing?")
    (r"\bbrake fluid\b", None,
     "Brake fluid: flushed every 2 to 3 years (it soaks up water, which lowers its boiling point and rusts the lines), "
     "whatever the miles; the manual's interval and the fluid type (DOT 3, 4 or 5.1, never mixed with DOT 5) rule." + _ADD),
    (r"\b(?:coolant|antifreeze)\b", None,
     "Coolant (antifreeze): long-life coolant every 5 years or 100,000 to 150,000 miles, the older green kind every 2 to "
     "3 years; checked cold at the overflow tank, never opened hot. A tractor's often every 2 years or 1,000 to 2,000 "
     "hours." + _ADD),
    (r"\bserpentine belt\b|\btiming belt\b", None,
     "A serpentine belt: every 60,000 to 100,000 miles, or sooner if it's cracked, glazed or squealing; a timing belt "
     "(where the engine has one) by the manual, often 60,000 to 105,000 miles, before it breaks (on many engines a "
     "broken one wrecks the valves)." + _ADD),
    (r"\bspark plugs?\b", None,
     "Spark plugs: iridium or platinum plugs in a car every 60,000 to 100,000 miles, copper ones every 20,000 to 30,000; "
     "a mower's or small engine's every season or about 100 hours." + _ADD),
    (r"\btires?\b", r"\brotat",
     "Tires: rotated every 5,000 to 7,500 miles, handily at each oil change; the pressure checked once a month." + _ADD),
    (r"\bsmoke (?:alarms?|detectors?)\b", None,
     "Smoke alarms: tested once a month, batteries changed once a year (unless it's a sealed 10-year one), and the "
     "alarm itself replaced every 10 years." + _ADD),
    (r"\bwater filters?\b|\b(?:whole[- ]house|sediment) (?:water )?filters?\b", None,
     "A whole-house sediment filter: every 3 to 6 months, sooner when the pressure drops; a fridge or pitcher filter "
     "every 6 months." + _ADD),
    (r"\b(?:cars?|trucks?|vans?|suvs?|jeeps?|vehicles?)\b", r"\boil\b", _CAR_OIL),
)


def typical(words: str) -> Optional[str]:
    """Pure logic. The usual interval for the job and thing his words name (`TYPICAL`, the most exact first: replacing
    a thing before servicing it, bar oil and gear oil before engine oil), said as typical guidance; a car's or truck's
    oil also when "oil" is named with no machine and no cooking or heating oil; None when nothing in the table fits."""
    said = str(words or "")
    for thing, job, answer in TYPICAL:
        if re.search(thing, said, re.I) and (job is None or re.search(job, said, re.I)):
            return answer
    if (re.search(r"\boil\b", said, re.I) and not _OTHER_MACHINE.search(said)
            and not re.search(r"\b(?:olive|cooking|vegetable|canola|essential|coconut|frying|deep fry\w*|lamp|"
                              r"heating|furnace)\b", said, re.I)):
        return _CAR_OIL
    return None


def _span_days(words: str) -> Optional[int]:
    """Pure logic. The days a span in his words covers for what's due: today 0, this week 7, this month 31; None
    (two weeks) when none is said."""
    said = str(words or "").lower()
    if re.search(r"\btoday\b", said):
        return 0
    if re.search(r"\b(?:this|the) week\b", said):
        return 7
    if re.search(r"\b(?:this|the) month\b", said):
        return 31
    return None


def due(context, today: Optional[date] = None, within: Optional[int] = None, job: str = "") -> str:
    """For "what maintenance is due?": tasks due by their meter or reading, calendar tasks (or a calendar fallback)
    overdue or due within two weeks (or `within` days: "this week" is 7, sweep 255, when it had said one due in 12),
    most overdue first, open one-time jobs (never one on a meter), and the ones never logged. `job` ("water" for "what
    needs watering?", sweep 277) keeps only the tasks whose name has it, and says "Nothing needs watering ..." when
    none is due."""
    soon = SOON_DAYS if within is None else within
    from core.maintenance_manager import next_due_date

    today = today or date.today()
    maint = getattr(context, "maintenance", None)
    if maint is None:
        return "Maintenance isn't on this MIA."
    from core.maintenance_manager import calendar_fallback_due_date, is_meter_task_due, is_sensor_task_due

    rows, never, open_once = [], [], []
    for asset in maint.all_assets():
        for task in maint.tasks_for_asset(asset.asset_id) if hasattr(maint, "tasks_for_asset") else []:
            if job and job not in task.title.lower():
                continue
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
                elif not task.interval_days and not task.last_completed and not getattr(task, "is_meter_task", False):
                    open_once.append(name)
                continue
            days = (when - today).days
            if days <= soon:
                rows.append((days, f"{asset.name}'s {task.title.lower()} " + (f"{-days} days overdue" if days < 0 else
                                                                              "due today" if days == 0 else
                                                                              f"due in {days} days")))
    rows.sort()
    parts = []
    if rows:
        parts.append("Due: " + "; ".join(r for _d, r in rows[:8]) + ".")
    else:
        doing = _JOB_ING.get(job, "")
        parts.append((f"Nothing needs {doing} in the next {soon} days." if soon else f"Nothing needs {doing} today.")
                     if doing else f"Nothing is due in the next {soon} days." if soon else "Nothing is due today.")
    if open_once:
        parts.append("One-time jobs still open: " + ", ".join(open_once[:5]) + ".")
    if never:
        parts.append("Never logged as done, so I can't say when they're due: " + ", ".join(never[:5])
                     + (f" and {len(never) - 5} more" if len(never) > 5 else "") + ".")
    return " ".join(parts)


# "what needs watering?" (sweep 277): the job's stem in his task names, and how it's said back
_JOB_ING = {"water": "watering", "mow": "mowing", "weed": "weeding", "feed": "feeding", "mulch": "mulching",
            "prun": "pruning", "fertiliz": "fertilizing", "sharpen": "sharpening", "clean": "cleaning"}
_JOB_ASKED = re.compile(r"\bneeds? (?P<ing>watering|mowing|weeding|feeding|mulching|pruning|fertilizing|sharpening|"
                        r"cleaning)\b", re.I)


def _job_asked(question: str) -> str:
    """The job's stem from "what needs watering?" ("water"), or "" when no job is named (sweep 277)."""
    found = _JOB_ASKED.search(question or "")
    if not found:
        return ""
    ing = found.group("ing").lower()
    return next(stem for stem, said in _JOB_ING.items() if said == ing)


# "what's due on the truck?", "what does the mower need?" (a whole-turn sweep, 2026-12-04: it went to the model)
_DUE_FOR = re.compile(r"^\s*(?:hey mia,? )?(?:what(?:'s| is) (?:due|coming up|next|overdue) (?:on|for) (?:the |my |our )?"
                      r"(?P<thing>[a-z0-9][a-z0-9' -]{1,30}?)|what (?:does|do) (?:the |my |our )?(?P<thing2>[a-z0-9][a-z0-9' -]"
                      r"{1,30}?) need(?: next| done)?|what needs (?:to be )?done (?:on|to) (?:the |my |our )?(?P<thing5>[a-z0-9]"
                      r"[a-z0-9' -]{1,30}?)|what maintenance (?:does|do) (?:the |my |our )?(?P<thing3>[a-z0-9]"
                      r"[a-z0-9' -]{1,30}?) need|what (?:maintenance|upkeep|service|work) is (?:due|coming up|overdue) (?:on|for) "
                      r"(?:the |my |our )?(?P<thing4>[a-z0-9][a-z0-9' -]{1,30}?))\s*[?.!]*\s*$", re.I)


def due_for(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "what's due on the truck?" (and, sweep 211, "what maintenance is due on the truck"; sweep 277, "what needs
    to be done on the mower"): every task of the one thing of his the words name (its name's words all said,
    one asset only), each with when it's next due by the calendar (overdue first), or by its meter, when it was
    last done (a meter task with no reading since; done at a reading, sweep 287, the reading it's next due at), or that
    it was never logged. None when the words aren't this or name none of his things (or two), so the model has it."""
    from core.maintenance_manager import calendar_fallback_due_date, is_meter_task_due, next_due_date

    found = _DUE_FOR.match((text or "").replace("\u2019", "'"))
    maint = getattr(context, "maintenance", None)
    if not found or maint is None:
        return None
    thing = _words(found.group("thing") or found.group("thing2") or found.group("thing3") or found.group("thing4")
                   or found.group("thing5") or "")
    named = [a for a in maint.all_assets() if thing and thing <= _words(a.name) | _words(getattr(a, "category", "") or "")]
    if len(named) != 1:
        return None
    asset = named[0]
    today = today or date.today()
    rows, never = [], []
    for task in maint.tasks_for_asset(asset.asset_id) if hasattr(maint, "tasks_for_asset") else []:
        title = task.title.lower()
        try:
            readings = maint.readings_for_task(task.task_id) if hasattr(maint, "readings_for_task") else []
            if getattr(task, "is_meter_task", False) and is_meter_task_due(task, readings):
                rows.append((-10**6, f"{title} due now by its {task.meter_unit or 'meter'}"))
                continue
        except Exception:  # noqa: BLE001 - its calendar date still counts
            log.exception("Maintenance due for %s: readings couldn't be read", asset.name)
        when = next_due_date(task)
        if when is None:
            try:
                when = calendar_fallback_due_date(task)
            except Exception:  # noqa: BLE001
                when = None
        if when is None:
            if task.last_completed:  # done, its next set by a meter with no reading yet: when it was last done
                done = date.fromisoformat(str(task.last_completed)[:10])
                unit = getattr(task, "meter_unit", "") or ""
                done_at = getattr(task, "last_completed_meter_value", None)
                every = getattr(task, "meter_interval", None)
                if unit and done_at is not None and every:  # sweep 287: done at a reading, so due at one
                    nxt = f" (done at {done_at:,.0f} {unit}, next due at {done_at + every:,.0f} {unit})"
                else:
                    nxt = f" (next by its {unit}: log a reading)" if unit else ""
                rows.append((10**6, f"{title} last done {done:%b} {done.day}, {done.year}" + nxt))
            else:
                never.append(title)
            continue
        days = (when - today).days
        rows.append((days, f"{title} " + (f"{-days} days overdue" if days < 0 else "due today" if days == 0 else
                                          f"due in {days} days ({when:%b} {when.day})")))
    if not rows and not never:
        return f"Nothing's set up for {asset.name} yet: add its upkeep in Maintenance (\"oil change every 5,000 miles\")."
    rows.sort()
    line = f"{asset.name}: " + ("; ".join(r for _d, r in rows) + "." if rows else "nothing with a date yet.")
    if never:
        line += " Never logged as done, so not dated: " + ", ".join(never) + "."
    return line


def last_noted(context, words: str, today: Optional[date] = None) -> Optional[str]:
    """For "when did I last rotate the tires?" when he'd said "I rotated the tires on the truck" (sweep 327: it was kept
    as a dated note on the truck, and the question said "that isn't one of your upkeep tasks"): the newest dated note
    line on any of his items with every word of the activity (the verb in its past form), or on the item said ("on the
    truck"), said with the item and the day; None when the words don't ask it or no note matches."""
    from core.did_it import LAST_ASK, _PAST, _VERBS, key

    found = LAST_ASK.match(str(words or "").replace("’", "'"))
    maint = getattr(context, "maintenance", None)
    if not found or maint is None:
        return None
    what = found.group("what").lower()
    on_item = re.search(r"\s+(?:on|for|in) (?:the|my|our) (?P<item>[a-z0-9' -]{2,30})$", what)
    if on_item:  # "... the tires on the truck": the item said apart, kept only for choosing among his items
        what = what[:on_item.start()]
    asked = what.split()
    first = asked[0]
    verb = _PAST.get(first) or next((first + end for end in ("ed", "d") if first + end in _VERBS),
                                    first + ("d" if first.endswith("e") else "ed"))  # rotate -> rotated
    wanted = set(key(" ".join([verb] + asked[1:])).split())
    if len(wanted) < 2:
        return None
    best = None
    item = set(key(on_item.group("item")).split()) if on_item else set()
    for asset in maint.all_assets():
        if item and not item <= set(key(asset.name).split()) | set(key(getattr(asset, "category", "") or "").split()):
            continue
        for line in str(getattr(asset, "notes", "") or "").splitlines():
            day, _sep, note = line.partition(": ")
            if not re.fullmatch(r"\d{4}-\d\d-\d\d", day.strip()) or not wanted <= set(key(note).split()):
                continue
            if best is None or day > best[0]:
                best = (day.strip(), asset.name, note.strip())
    if best is None:
        return None
    today = today or date.today()
    done = date.fromisoformat(best[0])
    ago = (today - done).days
    when = "today" if ago == 0 else "yesterday" if ago == 1 else f"{done:%b} {done.day}, {done.year} ({ago} days ago)"
    return f"{best[2][:1].upper() + best[2][1:]}, on the {best[1]}: {when}."


def _last_done_tool(context, arguments: dict) -> str:
    """Tool maintenance_last_done: an upkeep task's last time (`last_done`), else his last run, walk or workout from his
    workout log (core/assistant_life_actions.last_activity, sweep 167), else the last time he said he did it
    (core/did_it.last_did), else a dated note on one of his items (`last_noted`, sweep 327), else that it's no upkeep task of his and how to keep it: never a claim about what he said
    that wasn't checked (the review)."""
    from core import did_it

    from core.assistant_life_actions import last_activity

    question = str(arguments.get("question") or "")
    return (last_done(context, question) or last_activity(context, question) or did_it.last_did(context, question) or
            last_noted(context, question) or
            "That isn't one of your upkeep tasks. If it's something you do, say it when you do it (\"I fed the fish\") "
            "and I'll keep the day.")


def register_maintenance_said_actions(registry) -> None:
    """Registers maintenance_last_done, maintenance_how_often and maintenance_due (read only; maintenance_due keeps to
    the job his words name, "what needs watering?", sweep 277). Asked of something
    that's no upkeep task of his, maintenance_last_done (`_last_done_tool`) says when he said he last did it, else
    that it's no upkeep task and how to keep it, never "which task on which thing?" (a sweep, 2026-12-03).
    maintenance_due reads the span in his words ("this week" is 7 days, sweep 255)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="maintenance_last_done", domain="maintenance",
        description="When a maintenance task was last done on one of his things, and when it's next due.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_last_done_tool,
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
        description="What maintenance is overdue or due in the next two weeks (or the span he says).",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: due(c, within=_span_days(str(a.get("question") or "")),
                                 job=_job_asked(str(a.get("question") or ""))), prompt_arg="question",
        trigger_phrases=("maintenance is due", "maintenance due", "upkeep is due"),
    ))
