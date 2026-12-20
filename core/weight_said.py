"""
core.weight_said
==================

His weight and what he eats, asked in his words and answered from his own fitness plan and weigh-ins
(core/fitness_manager.py), in code (the seventeenth live sweep, 2026-12-01: "I want to lose 20 pounds" was the model
asking why, "how many calories should I eat?" was the model saying fat should be 55-60% of calories and protein 9
calories a gram, and "how's my weight going?" was "I don't have any information on your weight"):

- **A goal** (`set_goal`): "I want to lose 20 pounds" is a goal weight 20 under his last weigh-in, "get down to 190"
  is 190, kept in his plan through the screen's own action (fitness.plan, undoable), with the time it takes at a
  steady 1 to 2 lb (0.5 to 1 kg) a week.
- **A target** (`set_target`): "set my calorie target to 2100", "set my protein to 160 g", kept the same way.
- **Calories** (`calories`): his plan's number and today's total when he has one; else a rough start from his last
  weigh-in (14 to 16 calories a pound to hold, about 500 a day less to lose a pound a week, never under 1,500 without
  a doctor), said as rough, his weigh-ins being the real check.
- **Protein** (`protein`): his plan's protein target and today's; else 0.7 to 1 g a pound of his last weigh-in when
  he trains or is losing fat, the RDA's 0.36 the floor (a sweep, 2026-12-01: it went to the model).
- **The trend** (`trend_said`): his last weigh-in, the 7-day average, the weekly rate, the change since he started,
  and when he's on track to reach his goal.
- **A past weigh-in** (`weighed_on`, sweep 260): "what did I weigh last week?" is the weigh-in nearest that day,
  with the change since.

The plan's units (lb or kg) are used throughout; a weight said in the other unit is converted.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# a steady pace, the range commonly advised for losing weight and keeping it off
PACE = {"lb": (1.0, 2.0), "kg": (0.5, 1.0)}
GAIN_PACE = {"lb": (0.5, 1.0), "kg": (0.25, 0.5)}  # gaining slowly, mostly muscle: about SURPLUS a day
HOLD_PER_LB = (14, 16)  # a rough day's calories a pound to hold a weight, less to more active
DEFICIT = 500  # a day, about a pound a week
SURPLUS = 300  # a day, for gaining slowly
FLOOR = 1500  # never suggested below this without a doctor

_UNIT = r"(lbs?|pounds?|kgs?|kilos?|kilograms?)"
_LOSE = re.compile(r"\b(lose|drop|shed|cut|gain|put on) (?:about |around |another )?(\d{1,3}(?:\.\d)?) ?" + _UNIT +
                   r"?(?![\w.])", re.I)
_TO = re.compile(r"\b(?:get (?:down |up )?to|weigh|reach|hit|be|down to|goal weight (?:is|of|to|at|should be)|target "
                 r"weight (?:is|of|to|at|should be)|goal (?:is|of)|weight goal (?:is|of|to)|set my (?:goal|target) "
                 r"weight (?:to|at)|set my (?:goal|target) (?:to|at)) (?:about |around )?(\d{2,3}(?:\.\d)?) ?"
                 + _UNIT + r"?\b", re.I)
_CALORIES = re.compile(r"\b(?:calories?|kcal|cals?)\b[^\d]{0,30}?(\d{1,2},?\d{3}|\d{3})\b|\b(\d{1,2},?\d{3}|\d{3}) ?(?:calories|kcal|"
                       r"cals?)\b", re.I)
_PROTEIN = re.compile(r"\bprotein\b[^\d]{0,30}?(\d{2,4}) ?(?:g|grams?)?\b|\b(\d{2,4}) ?(?:g|grams?) (?:of )?protein\b",
                      re.I)


def _unit(word: Optional[str], default: str) -> str:
    """Pure logic. "pounds" is lb, "kilos" is kg; nothing said is the plan's unit."""
    word = str(word or "").lower()
    return "kg" if word.startswith("k") else "lb" if word else default


def _num(value: float) -> str:
    """Pure logic. A weight as said: no trailing ".0"."""
    return f"{round(value, 1):g}"


def _day(when: date, today: Optional[date] = None) -> str:
    """Pure logic. "Apr 20" (no zero-padded day; %-d isn't on Windows), with the year when it isn't this one."""
    year = f", {when.year}" if when.year != (today or date.today()).year else ""
    return f"{when:%b} {when.day}{year}"


def goal_said(text: str, units: str = "lb") -> Optional[tuple[str, float, str]]:
    """Pure logic. What a goal said asks for: ("lose", 20, "lb"), ("gain", 10, "lb") or ("to", 190, "lb"); None
    when it names no weight."""
    said = str(text or "")
    lose = _LOSE.search(said)
    if lose:
        way = "gain" if lose.group(1).lower() in ("gain", "put on") else "lose"
        return way, float(lose.group(2)), _unit(lose.group(3), units)
    to = _TO.search(said)
    if to:
        return "to", float(to.group(1)), _unit(to.group(2), units)
    return None


def _fit(context):
    """His fitness store, or None."""
    return getattr(context, "fitness", None)


def _run_plan(context, targets: dict) -> str:
    """Keeps `targets` in his plan through the screen's action (fitness.plan, undoable); "" when kept, else why not."""
    from core.assistant_correction_actions import _run

    said = _run(context, "fitness.plan", {"changes": {"targets": targets}})
    return "" if said.startswith("Your plan is updated") else said


def _weeks(gap: float, units: str, today: date) -> str:
    """Pure logic. How long `gap` takes at the steady pace (a loss's, or a gain's when `gap` is up): "about 10 to 20
    weeks (Feb 9 to Apr 20)"."""
    slow, fast = (GAIN_PACE if gap > 0 else PACE)[units]
    short, long = max(1, round(abs(gap) / fast)), max(1, round(abs(gap) / slow))
    first, last = today + timedelta(weeks=short), today + timedelta(weeks=long)
    if short == long:
        return f"about {short} week{'' if short == 1 else 's'} ({_day(first, today)})"
    return f"about {short} to {long} weeks ({_day(first, today)} to {_day(last, today)})"


def set_goal(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "I want to lose 20 pounds" / "get down to 190": the goal weight kept in his plan and how long it takes at
    a steady pace; None when his words name no weight."""
    today = today or date.today()
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    units = fit.plan.get("units") or "lb"
    said = goal_said(text, units)
    if said is None:
        return None
    from core.fitness_manager import convert

    way, amount, unit = said
    amount = convert(amount, unit, units)
    latest = fit.weight_trend(today).get("latest")
    if way in ("lose", "gain"):
        if latest is None:
            return (f"What do you weigh now? Say \"I weigh {'212' if units == 'lb' else '96'}\" and then tell me again, "
                    "and I'll set the goal from it.")
        target = latest - amount if way == "lose" else latest + amount
    else:
        target = amount
    target = round(target * 2) / 2
    if not (20 <= target <= 700):
        return "That doesn't look like a weight I can set as a goal. Say it like \"get down to 190\"."
    other = "lb" if unit == "kg" else "kg"
    swapped = convert(said[1], other, units)
    if latest is not None and way == "to" and abs(swapped - latest) <= 0.25 * latest < abs(target - latest):
        return (f"That's {_num(abs(target - latest))} {units} from your last weigh-in ({_num(latest)} {units}), so "
                f"I haven't set it. Did you mean {_num(said[1])} {other}? Say it with the unit, like \"get down to "
                f"{_num(said[1])} {'pounds' if other == 'lb' else 'kilos'}\".")  # "190 kg" for 190 lb: asked
    if latest is not None and not (0.45 * latest <= target <= 2 * latest):
        return (f"{_num(target)} {units} is a long way from your last weigh-in ({_num(latest)} {units}), so I haven't "
                "set it. Say the goal weight with its unit, like \"get down to 190 pounds\".")
    problem = _run_plan(context, {"target_weight": target})
    if problem:
        return problem
    out = f"Goal set: {_num(target)} {units}"
    if latest is None:
        return out + ". Log a weigh-in (\"I weigh ...\") and I'll show how far you are and when you'll get there." \
                     " (Say \"undo that\" to take it back.)"
    gap = target - latest
    if abs(gap) < 0.5:
        return out + f", right about where you are now ({_num(latest)}). (Say \"undo that\" to take it back.)"
    out += f", {_num(abs(gap))} {'under' if gap < 0 else 'over'} your last weigh-in ({_num(latest)}). "
    slow, fast = (GAIN_PACE if gap > 0 else PACE)[units]
    out += (f"At a steady {_num(slow)} to {_num(fast)} {units} a week, that's {_weeks(gap, units, today)}. "
            "Weigh in a couple of times a week and I'll show the trend.")
    if gap < 0 and abs(gap) > 0.2 * latest:
        out += " That's a big change; worth going over the plan with a doctor."
    return out + " (Say \"undo that\" to take it back.)"


def set_target(context, text: str) -> Optional[str]:
    """For "set my calorie target to 2100" / "set my protein to 160 g": kept in his plan; None when his words name
    neither."""
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    targets, said = {}, []
    cal = _CALORIES.search(str(text or ""))
    if cal:
        kcal = int((cal.group(1) or cal.group(2)).replace(",", ""))
        if 300 <= kcal < 1200:
            return (f"{kcal:,} calories a day is very low: under 1,200 is one to set with a doctor, so I haven't kept "
                    "it.")
        if not 1200 <= kcal <= 6000:
            return f"{kcal:,} calories a day doesn't look right. Say it like \"set my calories to 2,100\"."
        targets["calories"] = kcal
        said.append(f"{kcal:,} calories a day")
    pro = _PROTEIN.search(str(text or ""))
    if pro:
        grams = int(pro.group(1) or pro.group(2))
        if not 20 <= grams <= 400:
            return f"{grams} g of protein a day doesn't look right. Say it like \"set my protein to 160 grams\"."
        targets["protein_g"] = grams
        said.append(f"{grams} g of protein a day")
    if not targets:
        return None
    problem = _run_plan(context, targets)
    if problem:
        return problem
    return "Target set: " + " and ".join(said) + ". (Say \"undo that\" to take it back.)"


def _round50(value: float) -> int:
    """Pure logic. To the nearest 50 calories."""
    return int(round(value / 50) * 50)


def calories(context, today: Optional[date] = None) -> str:
    """For "how many calories should I eat?": his plan's target and today's total, else a rough start from his last
    weigh-in, said as rough."""
    today = today or date.today()
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    targets = fit.plan.get("targets") or {}
    goal = targets.get("calories")
    if goal:
        out = f"Your target is {goal:,} calories a day"
        approach = targets.get("calorie_approach")
        out += f" ({approach})." if approach else "."
        eaten = fit.day_totals(today.isoformat())["totals"].get("kcal")
        if eaten:
            left = goal - eaten
            out += (f" Today so far: {round(eaten):,}, {round(left):,} left." if left >= 0 else
                    f" Today so far: {round(eaten):,}, {round(-left):,} over.")
        if targets.get("protein_g"):
            out += f" Protein: {targets['protein_g']:g} g."
        return out
    from core.fitness_manager import convert

    units = fit.plan.get("units") or "lb"
    picture = fit.weight_trend(today)
    latest = picture.get("latest")
    if latest is None:
        return ("No calorie target is set and there's no weigh-in yet. Tell me your weight (\"I weigh 212\") and I'll "
                "work out a rough starting number.")
    pounds = convert(latest, units, "lb")
    low, high = _round50(pounds * HOLD_PER_LB[0]), _round50(pounds * HOLD_PER_LB[1])
    target = picture.get("target")
    gaining = target is not None and target > latest + 0.5
    holding = target is not None and abs(target - latest) <= 0.5
    pound = "a pound" if units == "lb" else "half a kilo"
    out = (f"No calorie target is set yet. A rough rule: {HOLD_PER_LB[0]} to {HOLD_PER_LB[1]} calories a pound holds "
           f"a weight, depending on how active you are; at {_num(latest)} {units} that's about {low:,} to {high:,} a "
           "day. ")
    if holding:
        out += f"You're at your goal of {_num(target)}, so that's the range to stay in. "
        pick = _round50((low + high) / 2)
    elif gaining:
        out += (f"To gain slowly toward {_num(target)}, about {SURPLUS} more: {low + SURPLUS:,} to "
                f"{high + SURPLUS:,}. ")
        pick = _round50((low + high) / 2 + SURPLUS)
    else:
        lo, hi = max(FLOOR, low - DEFICIT), max(FLOOR, high - DEFICIT)
        out += f"To lose about {pound} a week, about {DEFICIT} less: " + (f"{lo:,} to {hi:,}" if lo != hi else f"{lo:,}")
        out += f" (not under {FLOOR:,} without a doctor's say). " if low - DEFICIT < FLOOR else ". "
        pick = _round50((lo + hi) / 2)
    return out + (f"It's a starting point: your weigh-ins over 2 or 3 weeks show the real number. Say \"set my "
                  f"calories to {pick:,}\" to keep one.")


PROTEIN_G_PER_LB = (0.7, 1.0)  # active, lifting or losing fat while keeping muscle (sports-nutrition guidance)
PROTEIN_RDA_G_PER_LB = 0.36  # the RDA, 0.8 g a kilogram: the floor for anyone


def protein(context, today: Optional[date] = None) -> str:
    """For "how much protein should I eat?": his plan's protein target and today's, else a range from his last
    weigh-in (0.7 to 1 g a pound when he trains or is losing fat, the RDA's 0.36 the floor), said as guidance."""
    today = today or date.today()
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    targets = fit.plan.get("targets") or {}
    try:
        eaten = fit.day_totals(today.isoformat())["totals"].get("protein_g")
    except Exception:  # noqa: BLE001 - today's total is one part
        eaten = None
    today_said = f" Today so far: {round(eaten)} g." if eaten else ""
    if targets.get("protein_g"):
        return f"Your target is {targets['protein_g']:g} g of protein a day.{today_said}"
    from core.fitness_manager import convert

    units = fit.plan.get("units") or "lb"
    latest = fit.weight_trend(today).get("latest")
    if latest is None:
        return ("Tell me your weight (\"I weigh 212\") and I'll work out your protein: about 0.7 to 1 g a pound when "
                "you train or are losing fat.")
    pounds = convert(latest, units, "lb")
    low, high = round(pounds * PROTEIN_G_PER_LB[0] / 5) * 5, round(pounds * PROTEIN_G_PER_LB[1] / 5) * 5
    floor = round(pounds * PROTEIN_RDA_G_PER_LB / 5) * 5
    return (f"At your last weigh-in ({_num(latest)} {units}): about {low} to {high} g of protein a day if you train or "
            f"are losing fat and want to keep muscle; {floor} g is the minimum anyone needs (the RDA). Spread it over "
            f"your meals: eggs (6 g each), chicken or beef (about 25 g in 4 oz), beans (15 g a cup).{today_said} "
            "Kidney trouble changes this: check with your doctor.")


def trend_said(context, today: Optional[date] = None) -> str:
    """For "how's my weight going?": his last weigh-in, the 7-day average, the weekly rate, the change since he
    started, and when he's on track for his goal."""
    today = today or date.today()
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    picture = fit.weight_trend(today)
    units = picture.get("units") or "lb"
    if picture.get("latest") is None:
        return "No weigh-ins yet. Say \"I weigh 212\" (your number) to log one, and I'll keep the trend."
    when = date.fromisoformat(picture["latest_on"])
    out = f"Last weigh-in: {_num(picture['latest'])} {units} on {_day(when)}"
    if picture.get("average_7d") is not None and picture["count"] > 1:
        out += f"; 7-day average {_num(picture['average_7d'])}"
    out += "."
    rate = picture.get("weekly_change")
    if rate is None:
        out += (" Not enough recent weigh-ins for a weekly rate (it needs 3 in the last 4 weeks, spread over a week "
                "or more).")
    elif abs(rate) < 0.1:
        out += " Steady over the last 4 weeks."
    else:
        out += f" {'Down' if rate < 0 else 'Up'} {_num(abs(rate))} {units} a week over the last 4 weeks."
    since = picture.get("since_start")
    if picture["count"] > 1 and since:
        out += f" {'Down' if since < 0 else 'Up'} {_num(abs(since))} since your first weigh-in."
    target = picture.get("target")
    if target is not None:
        gap = target - picture["latest"]
        if abs(gap) < 0.5:
            out += f" You're at your goal of {_num(target)}."
        elif picture.get("on_track_for"):
            out += f" Goal {_num(target)}: on track for {_day(date.fromisoformat(picture['on_track_for']))}."
        elif rate is not None and abs(rate) >= 0.1:
            out += f" Goal {_num(target)}: {_num(abs(gap))} to go, and the trend is heading the other way for now."
        else:
            out += f" Goal {_num(target)}: {_num(abs(gap))} to go."
    return out


_AGO = re.compile(r"\b(?:(a|one|two|three|four|\d{1,2}) (day|week|month)s? ago|last (week|month)|(yesterday))\b", re.I)
_AGO_N = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4}


def weighed_on(context, text: str, today: Optional[date] = None) -> Optional[str]:
    """For "what did I weigh last week?" (sweep 260): the weigh-in nearest the day meant (yesterday, N days, weeks or
    months ago, last week or month), within half that span, said with its date and the change since. None when no
    day is named; says so when there's no weigh-in near it."""
    found = _AGO.search(text or "")
    if not found:
        return None
    today = today or date.today()
    if found.group(4):
        back = 1
    elif found.group(3):
        back = 7 if found.group(3).lower() == "week" else 30
    else:
        n = found.group(1).lower()
        back = (_AGO_N.get(n) or int(n)) * {"day": 1, "week": 7, "month": 30}[found.group(2).lower()]
    fit = _fit(context)
    if fit is None:
        return "Fitness isn't on this MIA."
    weighs = fit.weigh_ins()
    if not weighs:
        return "No weigh-ins yet. Say \"I weigh 212\" (your number) to log one, and I'll keep the trend."
    aim = today - timedelta(days=back)
    near = min(weighs, key=lambda w: abs((date.fromisoformat(w["date"]) - aim).days))
    on = date.fromisoformat(near["date"])
    if abs((on - aim).days) > max(1, back // 2):
        return f"No weigh-in near {aim:%b} {aim.day}. The closest is {_num(near['weight'])} {near['unit']} on {_day(on, today)}."
    out = f"{_num(near['weight'])} {near['unit']} on {_day(on, today)}."
    latest = weighs[-1]
    if latest["date"] != near["date"]:
        change = latest["weight"] - near["weight"]
        if abs(change) < 0.1:
            out += " The same as now."
        else:
            out += f" You're {'down' if change < 0 else 'up'} {_num(abs(change))} since then."
    return out


def why_calories(context, question: str = "", today: Optional[date] = None) -> str:
    """"Why?" after a calorie answer: the rule behind the numbers, and his own target beside it, never a reason the
    model makes up."""
    today = today or date.today()
    fit = _fit(context)
    units = (fit.plan.get("units") if fit is not None else None) or "lb"
    picture = fit.weight_trend(today) if fit is not None else {}
    latest, target = picture.get("latest"), picture.get("target")
    if latest is not None and target is not None and target > latest + 0.5:
        out = (f"Gaining slowly takes about {SURPLUS} a day more than holding your weight, mostly as muscle if you "
               f"train. Holding a weight takes very roughly {HOLD_PER_LB[0]} to {HOLD_PER_LB[1]} calories a pound a "
               "day, more the more active you are: a rule of thumb, not a measurement.")
    else:
        out = (f"A pound of body fat holds roughly 3,500 calories, so about {DEFICIT} a day less is about a pound a "
               f"week. Holding a weight takes very roughly {HOLD_PER_LB[0]} to {HOLD_PER_LB[1]} calories a pound a "
               "day, more the more active you are: a rule of thumb, not a measurement.")
    if fit is not None:
        from core.fitness_manager import convert

        goal = (fit.plan.get("targets") or {}).get("calories")
        if goal and latest is not None:
            pounds = convert(latest, units, "lb")
            low, high = _round50(pounds * HOLD_PER_LB[0]), _round50(pounds * HOLD_PER_LB[1])
            if goal < low:
                out += (f" Your {goal:,} is about {low - goal:,} to {high - goal:,} under what holding "
                        f"{_num(latest)} {units} typically takes.")
            elif goal > high:
                out += f" Your {goal:,} is about {goal - high:,} over what holding {_num(latest)} {units} typically takes."
            else:
                out += f" Your {goal:,} is about what holding {_num(latest)} {units} typically takes."
    fast = "2 lb" if units == "lb" else "1 kg"
    return out + (" Your weigh-ins settle it: if the 2 to 3 week trend isn't going your way, change it by 200 or so; "
                  f"if it moves faster than {fast} a week, ease off.")


def why_goal(context, question: str = "") -> str:
    """"Why?" after a goal: why the steady pace, never a reason the model makes up."""
    fit = _fit(context)
    units = (fit.plan.get("units") if fit is not None else None) or "lb"
    picture = fit.weight_trend() if fit is not None else {}
    if picture.get("latest") is not None and picture.get("target") is not None and \
            picture["target"] > picture["latest"] + 0.5:
        slow, fast = GAIN_PACE[units]
        return (f"{_num(slow)} to {_num(fast)} {units} a week is a slow gain, mostly muscle if you train: faster is "
                "mostly fat. The weeks are the gap to your goal at that pace; your weigh-ins show which end of it "
                "you're on.")
    slow, fast = PACE[units]
    return (f"{_num(slow)} to {_num(fast)} {units} a week is the pace commonly advised for losing weight and keeping it "
            "off: faster tends to cost muscle and come back. The weeks are the gap to your goal at that pace; your "
            "weigh-ins show which end of it you're on.")


def _goal_tool(context, arguments: dict) -> str:
    """Tool set_weight_goal: his goal weight from his words, kept; asked about when no weight is named."""
    return set_goal(context, str(arguments.get("question") or "")) or \
        "What weight are you aiming for? Like \"I want to lose 20 pounds\" or \"get down to 190\"."


def _target_tool(context, arguments: dict) -> str:
    """Tool set_fitness_target: his calorie or protein target from his words, kept; asked about when neither is
    named."""
    return set_target(context, str(arguments.get("question") or "")) or \
        "Which target? Like \"set my calories to 2,100\" or \"set my protein to 160 grams\"."


def register_weight_said_actions(registry) -> None:
    """Registers set_weight_goal and set_fitness_target (kept in his plan, undoable), calories_to_eat,
    protein_to_eat and weight_trend (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="set_weight_goal", domain="workout",
        description="Set his goal weight from his words (\"I want to lose 20 pounds\", \"get down to 190\"), and say "
                    "how long it takes at a steady pace.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_goal_tool, prompt_arg="question",
        trigger_phrases=("want to lose", "goal weight", "target weight", "get down to"),
    ))
    registry.register(AssistantAction(
        name="set_fitness_target", domain="workout",
        description="Set his daily calorie or protein target (\"set my calories to 2,100\", \"protein to 160 g\").",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_target_tool, prompt_arg="question",
        trigger_phrases=("calorie target", "calorie goal", "protein target", "protein goal"),
    ))
    registry.register(AssistantAction(
        name="calories_to_eat", domain="workout",
        description="How many calories he should eat a day: his plan's target and today's total, or a rough start "
                    "from his weight.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: calories(c),
        trigger_phrases=("how many calories should", "calories should i eat", "how many calories do i need"),
    ))
    registry.register(AssistantAction(
        name="protein_to_eat", domain="workout",
        description="How much protein he should eat a day: his plan's target and today's, or a range from his weight.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: protein(c),
        trigger_phrases=("how much protein", "protein should i eat", "protein do i need", "grams of protein"),
    ))
    registry.register(AssistantAction(
        name="weight_trend", domain="workout",
        description="How his weight is going: last weigh-in, weekly rate, change since he started, and when he'll "
                    "reach his goal.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: trend_said(c),
        trigger_phrases=("my weight going", "losing weight", "weight trend", "how much weight have i lost"),
    ))
