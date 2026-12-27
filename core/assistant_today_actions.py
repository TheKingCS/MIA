"""
core.assistant_today_actions
===============================

"What's on today?" (core/today.py, 2026-10-01): everything that needs
the person today, across every app, in one answer. And the rest of the
Dashboard by voice (DEC-0153, 2026-11-11): "what's this week?" (Your
Week, core/today.week_days), "what's the weather?" and "my town is
Springfield, Illinois" (core/weather.py; setting the town goes through the
action `weather.place`, so it's undoable). "What's due this month?" and this week
(`due_through`), and one weekday's due list, "what's due Friday?" (`due_on_day`, sweep 282).
"""

from __future__ import annotations

import re

from datetime import date

from core.assistant_actions import AssistantAction, AssistantActionRegistry
from core.today import describe, today_items


def _action_debt_free(context, arguments: dict) -> str:
    """Tool debt_free: when he's debt-free at the minimums and with extra a month (core/debt_math.say_debt_free); one
    debt his words name, when it's paid off, with the extra a month he said on it (core/debt_math.say_one_paid_off)."""
    import re as _re

    from core.debt_math import say_debt_free, say_one_paid_off

    # only an amount said as more a month ("$300 more", "an extra 200 a month"), never a year or a goal's number
    said = _re.search(r"(?:extra|another|additional)\s+\$?\s?(\d[\d,]*(?:\.\d+)?)|\$?\s?(\d[\d,]*(?:\.\d+)?)\s*"
                      r"(?:dollars\s+|bucks\s+)?(?:more|extra)\b", str(arguments.get("question") or ""), _re.I)
    extra = float((said.group(1) or said.group(2)).replace(",", "")) if said else 0.0
    extra = extra if 0 < extra < 50000 else 0.0
    one = say_one_paid_off(context, str(arguments.get("question") or ""), extra=extra)  # its extra kept (the review)
    if one:
        return one
    return say_debt_free(context, extra)


def _action_offgrid_next(context, arguments: dict) -> str:
    """Tool offgrid_next: the next step toward off grid (core/self_reliance.offgrid_next)."""
    from core import self_reliance

    return self_reliance.offgrid_next(context)


def _action_what_to_preserve(context, arguments: dict) -> str:
    """Tool what_to_preserve: a year's putting-by for his household (core/food_plan.say_preserve)."""
    from core import food_plan

    return food_plan.say_preserve(context, str(arguments.get("question") or ""))


def _action_homestead_spent(context, arguments: dict) -> str:
    """Tool homestead_spent: what the homestead cost this year, or the period his words say
    (core/homestead_costs.say_spent)."""
    from core import homestead_costs

    return homestead_costs.say_spent(context, words=str(arguments.get("question") or ""))


def _action_build_next(context, arguments: dict) -> str:
    """Tool build_next: the structures to build next on the homestead (core/self_reliance.say_build_next)."""
    from core import self_reliance

    return self_reliance.say_build_next(context)


def _action_getting_started(context, arguments: dict) -> str:
    """Tool homestead_start: how to start a self-reliant or off-grid homestead, cheapest first
    (core/self_reliance.getting_started)."""
    from core import self_reliance

    return self_reliance.getting_started(context)


def _action_biggest_loads(context, arguments: dict) -> str:
    """Tool biggest_loads: what's using the most power (core/power_picture.say_biggest)."""
    from core import power_picture

    return power_picture.say_biggest(context)


def _action_market_offer(context, arguments: dict) -> str:
    """Tool market_offer: what he has to sell at a market, from his records (core/market_offer.say)."""
    from core import market_offer

    return market_offer.say(context)


def _action_paying(context, arguments: dict) -> str:
    """Tool homestead_paying: whether the homestead paid for itself over the last twelve months (core/production
    .paying): its food at his store prices and sales against feed and the workshop's costs."""
    from core import production

    return production.paying(context)


def _action_money_moves(context, arguments: dict) -> str:
    """Tool money_moves: how to make more money from the homestead, from his own records, most money first
    (core/money_moves.say)."""
    from core import money_moves

    return money_moves.say(context)


def _action_rotation(context, arguments: dict) -> str:
    """Tool crop_rotation: what each bed should grow next year so no family follows itself, and any bed already
    repeating one (core/crop_rotation.say), with the family rule first for a crop his words name."""
    from core import crop_rotation

    return crop_rotation.say(context, str(arguments.get("question") or ""))


def _action_food_plan(context, arguments: dict) -> str:
    """Tool food_plan: how much to plant to grow a year's vegetables for his household (core/food_plan.say), for the
    people he says or the household he set; with `make` (or "make it my garden plan"), laid out as a draft garden plan
    on the Planner (projectplan.draft)."""
    from core import food_plan

    try:
        people = int(float(arguments.get("people"))) if arguments.get("people") not in (None, "") else None
    except (TypeError, ValueError):
        people = None
    if people is None:  # his own words: "for 4 people", "a family of five", "the two of us"
        people = food_plan.people_in(str(arguments.get("question") or ""))
    if arguments.get("make") or "garden plan" in str(arguments.get("question") or "").lower():
        from core.actions import ActionError, run_as_tool

        import re

        params = food_plan.garden_params(food_plan.plan(food_plan._people(context, people)))
        frost = re.search(r"last (?:spring )?frost(?: is| on| date is)?\s+(?:around |about )?([a-z]+ \d{1,2})",
                          str(arguments.get("question") or "").lower())
        if frost:
            params["last_frost"] = frost.group(1)
        try:  # the plan laid out on the Planner as a draft (his to change or confirm)
            return run_as_tool(context, "projectplan.draft", params)
        except ActionError as problem:
            if "frost" in str(problem).lower():  # said so the answer comes back to this same request
                return ("I need your last spring frost to date it. Say \"make it my garden plan, last frost April 20\" "
                        "with your own date (the extension office or a frost-date chart for your area has it).")
            return str(problem)
    return food_plan.say(context, people)


def _action_production(context, arguments: dict) -> str:
    """Tool homestead_production: what the homestead made this month and what it's worth (core/production.say); with
    `kind` and `price`, his store price kept first (production.price)."""
    from core import production

    kind, price = str(arguments.get("kind") or ""), arguments.get("price")
    if kind and price not in (None, ""):
        from core.actions import ActionError, run_as_tool

        try:
            return run_as_tool(context, "production.price", {"kind": kind, "price": price})
        except ActionError as problem:
            return str(problem)
    return production.say(context)


def _action_get_today(context, arguments: dict) -> str:
    """Tool get_today: everything that needs the person today, across every app (core.today)."""
    return describe(today_items(context))


def describe_week(days: list[dict], today: date) -> str:
    """Pure logic. Your Week in a few sentences: each day with something due, and what."""
    from core.web_surfaces import day_label

    parts = []
    for d in days:
        items = d["items"]
        if not items:
            continue
        names = "; ".join(i["title"] for i in items[:6]) + (f"; and {len(items) - 6} more" if len(items) > 6 else "")
        parts.append(f"{day_label(date.fromisoformat(d['date']), today)}: {names}.")
    return " ".join(parts) if parts else "Nothing is due this week."


def _action_get_week(context, arguments: dict) -> str:
    """Tool get_week: what's due each day this week (core.today.week_days), Your Week on the Dashboard; an alarm is
    never something due (the live sweep, 2026-11-25: the weekend plan said "you've got to ... wake up on time"), as the
    evening wrap and the morning briefing leave it out too.
    An alarm is told by `is_alarm`; a task stays. It ends with the look-ahead (core/week_ahead.extras, brainstorm
    round 16): a holiday, the weather against his plans, feed running out, the garden's steps, low supplies; not
    when `look_ahead` is false (the weekend plan, which looks those up itself)."""
    from core.today import is_alarm, week_days

    today = date.today()
    days = [dict(d, items=[i for i in d["items"] if not is_alarm(i)]) for d in week_days(context, today)]
    said = describe_week(days, today)
    if str(arguments.get("look_ahead", "")).lower() in ("false", "0", "no"):  # the weekend plan's own lookups
        return said
    try:
        from core.week_ahead import extras

        ahead = extras(context, today)
    except Exception:  # noqa: BLE001 - the week is still said without it
        ahead = []
    return said + (" Looking ahead: " + " ".join(ahead) if ahead else "")


def due_through(context, words: str, today=None) -> str:
    """"What's due this month?" (the live sweep, 2026-11-26: it had named one thing 36 days off and left out an
    overdue bill): everything overdue now, then each day to the month's end with what falls due (core.today.week_days,
    the Dashboard's sources), alarms left out; "in the next 30 days" or "next month" (from its 1st) read too; "bills"
    alone keeps the budget's bills (never a payday), with his debts' minimums not yet paid this month. "This week" (sweep
    275: "what bills are due this week?" had listed every bill) runs to Sunday, "the next 7 days" a week on; overdue
    still comes first, and the month's debt minimums stay out of a week's answer."""
    import calendar
    import re
    from datetime import timedelta

    from core.today import is_alarm, week_days

    today = today or date.today()
    said = (words or "").lower()
    week = bool(re.search(r"\bweek\b|\bnext (?:7|seven) days\b", said))
    if week:
        days = 7 if re.search(r"\bnext (?:7|seven) days\b", said) else 7 - today.weekday()
    elif re.search(r"\bnext (?:30|thirty) days\b|\bnext month\b|\bcoming month\b", said):
        days = 31 if "next month" not in said else (calendar.monthrange(today.year, today.month)[1] - today.day + 1
                                                    + calendar.monthrange(today.year + (today.month == 12),
                                                                          today.month % 12 + 1)[1])
    else:
        days = calendar.monthrange(today.year, today.month)[1] - today.day + 1
    only_bills = bool(re.search(r"\bbills?\b", said))
    first = None
    if "next month" in said:  # from the 1st of next month, never today's overdue
        first = (today.replace(day=28) + timedelta(days=4)).replace(day=1).isoformat()
    found = []
    for d in week_days(context, today, days=days):
        if first and d["date"] < first:
            continue
        items = [i for i in d["items"] if not is_alarm(i) and (not only_bills or (
            i.get("module_id") == "budget" and str(i.get("title", "")).startswith("Pay ")))]
        if items:
            found.append(dict(d, items=items))
    minimums = _minimums_due(context, today) if only_bills and first is None and not week else ""
    if not found:
        return ("Nothing's due " + ("this week." if week else "in that time." if days > 7 else
                                    "for the rest of the month.") if not minimums
                else minimums)
    return describe_week(found, today) + (f" {minimums}" if minimums else "")


_DAY_ASKED = re.compile(r"^\s*(?:hey mia,? )?what(?:'s| is) (?:due|on (?:my )?(?:list|plate)) (?:on |for )?(?P<next>this |next )?"
                        r"(?P<day>monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s*[?.!]*\s*$", re.I)


def due_on_day(context, words: str, today=None):
    """"What's due Friday?" (sweep 282: it went to the model): what falls due on that weekday, the next one from today
    ("next Friday" a week on from it), from the Dashboard's sources (core.today.week_days), alarms left out; that
    nothing is when none. None when the words aren't that."""
    from datetime import timedelta

    from core.today import is_alarm, week_days

    found = _DAY_ASKED.match(words or "")
    if not found:
        return None
    today = today or date.today()
    names = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
    gap = (names.index(found.group("day").lower()) - today.weekday()) % 7
    if (found.group("next") or "").strip().lower() == "next":
        gap += 7 if gap else 7
    target = (today + timedelta(days=gap)).isoformat()
    for d in week_days(context, today, days=gap + 1):
        if d["date"] == target:
            items = [i for i in d["items"] if not is_alarm(i) and i.get("when") != "overdue"]
            if items:
                return describe_week([dict(d, items=items)], today)
    day = date.fromisoformat(target)
    return f"Nothing's due {day:%A, %b} {day.day}."


def _minimums_due(context, today) -> str:
    """His household debts' minimums not paid yet this month (core/money_periods.afford counts them too), in one line;
    "" when none (the Fable review: "what bills are still due?" had left them out)."""
    try:
        from core import money_ahead
        from core.money_periods import _household
        from core.region import money

        _bills, _incomes, debts = (_household(r) for r in money_ahead._records(context))
    except Exception:  # noqa: BLE001
        return ""
    month = today.strftime("%Y-%m")
    owed = [(d.name, float(d.minimum_payment)) for d in debts
            if float(d.minimum_payment or 0) > 0 and float(d.balance or 0) > 0
            and not str(getattr(d, "last_payment_date", "") or "").startswith(month)]
    if not owed:
        return ""
    return "Debt minimums still to pay this month: " + ", ".join(f"{n} {money(a)}" for n, a in owed) + "."


def _action_get_weather(context, arguments: dict) -> str:
    """Tool get_weather: the weather in the person's town (core.weather), for the days his words name (Saturday, the
    weekend, the day after tomorrow, this week: core.weather.say_days), else now, today and tomorrow."""
    from core.weather import say_days

    return say_days(context, " ".join(str(arguments.get(k) or "") for k in ("question", "when")))


def _action_set_weather_place(context, arguments: dict) -> str:
    """Tool set_weather_place: which town the weather is for (the action weather.place, undoable)."""
    from core.actions import ActionError
    from core.weather import _do

    try:
        return _do(context, {"place": str(arguments.get("place") or "")})
    except ActionError as problem:
        return str(problem)


def _action_log_rain(context, arguments: dict) -> str:
    """Rainfall off his gauge, kept in the data logger in inches (core/weather_watch.RAIN_SERIES), dated the day it fell
    when he says ("Saturday"); the same amount again within a day is said, not added twice; a trace isn't counted.
    Said back with the week's total in inches ("1 inch" never "1 inches"), or as the week's first when it's the only
    rain logged this week (sweep 222)."""
    from core import weather_watch as ww

    from datetime import datetime, timedelta

    from core import hatch_tracker

    inches = ww.rain_inches(str(arguments.get("amount") or ""))
    if inches is None or not 0 <= inches < 30:
        return "How much rain did the gauge show? Say it in inches or millimeters, like \"half an inch\"."
    if inches == 0:
        return "A trace: nothing to count for the garden."
    logger = getattr(context, "data_logger", None)
    if logger is None:
        return "There's no data logger here to keep it in."
    day = hatch_tracker.set_day(str(arguments.get("when") or "today"))
    if day is None:
        return "Which day did it rain?"
    stamp = f"{day}T07:00:00" if day != datetime.now().date().isoformat() else None
    cutoff = (datetime.now() - timedelta(hours=18)).isoformat(timespec="seconds")
    if any(abs(r.value - inches) < 0.005 and str(r.timestamp) >= cutoff for r in logger.readings_for(ww.RAIN_SERIES)):
        return (f"I already have {inches:g} {'inch' if inches == 1 else 'inches'} from the last day; I haven't added it "
                "again. Empty the gauge after you read it.")
    from core.person_settings import person_id

    logger.add_reading(ww.RAIN_SERIES, inches, unit="in", note="rain gauge", timestamp=stamp,
                       profile_id=person_id(context))
    week = ww.rain_this_week(context)
    unit = "inch" if inches == 1 else "inches"  # "1 inch", never "1 inches" (a sweep, 2026-12-03)
    if not week:
        return f"Logged {inches:g} {unit}."
    if abs(week - inches) < 0.005:  # the week's only rain (sweep 222: "That's 1 this week" after logging 1 inch)
        return f"Logged {inches:g} {unit} of rain, the first this week."
    return f"Logged {inches:g} {unit} of rain. That's {week:g} {'inch' if week == 1 else 'inches'} this week."


def _action_should_i_water(context, arguments: dict) -> str:
    """Whether to water the garden today, from the forecast and what's in the ground (core/weather_watch.say_watering)."""
    from core import weather_watch

    return weather_watch.say_watering(context)


def _action_weather_for_my_plans(context, arguments: dict) -> str:
    """What the weather means for his garden and flock (core/weather_watch.say)."""
    from core import weather_watch

    return weather_watch.say(context)


def _action_morning_briefing(context, arguments: dict) -> str:
    """The morning briefing, now, on his own clock (core/morning_briefing.briefing)."""
    from core import clock, morning_briefing

    return morning_briefing.briefing(context, clock.now(context).replace(tzinfo=None)) or \
        "No forecast kept and nothing on today's list yet."


def _action_evening_wrap(context, arguments: dict) -> str:
    """The evening wrap, now, on his own clock (core/evening_wrap.wrap, core/clock.now)."""
    from core import clock, evening_wrap

    return evening_wrap.wrap(context, clock.now(context).replace(tzinfo=None)) or \
        "A quiet day, and nothing on tomorrow's list yet."


def _action_how_prepared(context, arguments: dict) -> str:
    """How ready he is: water, what to rotate, what isn't counted (core/preparedness.say)."""
    from core import preparedness

    return preparedness.say(context)



def _action_food_for_a_year(context, arguments: dict) -> str:
    """A year's basic food storage for his household and how far his staples go (core/preparedness.year_supply)."""
    from core import preparedness

    return preparedness.year_supply(context, str(arguments.get("question") or ""))


_PREPARED = {  # argument: (setting, lowest, highest, whole number, how it's said)
    "people": ("prepared.people", 1, 20, True, "people"),
    "target_days": ("prepared.target_days", 1, 365, True, "days to plan for"),
    "generator_gph": ("prepared.generator_gph", 0.05, 5.0, False, "generator gallons an hour"),
    "generator_hours": ("prepared.generator_hours", 1, 24, False, "generator hours a day"),
    "firewood_cords": ("prepared.firewood_cords", 0.25, 30, False, "cords of firewood a winter"),
    "roof_sqft": ("water.roof_sqft", 10, 50000, False, "catchment roof square feet"),
    "battery_kwh": ("power.battery_kwh", 0.1, 500, False, "battery kWh"),
    "well_depth_ft": ("land.well_depth_ft", 1, 2000, False, "feet down to the water in the well"),
    "creek_fall_ft": ("land.creek_fall_ft", 0.5, 1000, False, "feet the creek falls across the land"),
    "creek_gpm": ("land.creek_gpm", 0.5, 100000, False, "gallons a minute the creek runs in its driest month"),
    "average_wind_mph": ("land.average_wind_mph", 1, 40, False, "mph average wind"),
}


def _action_set_preparedness(context, arguments: dict) -> str:
    """Sets what "how prepared am I?" counts with: how many people, the target days, and his generator's burn rate,
    hours a day and fuel (core/preparedness.py, core/power_ready.py), and the cords of firewood a winter takes him
    (core/firewood.py), and the roof he catches rain from (core/water_budget.py), and his land for salvage builds
    (core/improvise.land_records: the water's depth in his well, his creek's fall and flow, his average wind, and his battery
    bank's volts, 12, 24 or 48). A propane rate in pounds an hour
    (`generator_lb_per_hour`, as manuals give it) is turned to gallons; "gas" or "petrol" is gasoline, "LP" propane.
    Each is checked against a sensible range; one out of range is said and not kept. His battery bank's chemistry
    (`battery_type`: lithium or lead-acid, "deep cycle lithium" lithium) is kept for when to start the generator. Returns what was set."""
    from core import person_settings
    from core.power_ready import PROPANE_LB_A_GALLON, SAID_AS

    arguments = dict(arguments or {})
    said, problems = [], []
    if arguments.get("generator_lb_per_hour") not in (None, ""):
        try:
            arguments["generator_gph"] = round(float(arguments["generator_lb_per_hour"]) / PROPANE_LB_A_GALLON, 3)
            arguments.setdefault("generator_fuel", "propane")
        except (TypeError, ValueError):
            problems.append("generator pounds an hour isn't a number")
    for name, (key, low, high, whole, words) in _PREPARED.items():
        if arguments.get(name) in (None, ""):
            continue
        try:
            value = float(arguments[name])
        except (TypeError, ValueError):
            problems.append(f"{words} isn't a number")
            continue
        if not low <= value <= high:
            problems.append(f"{words} should be {low:g} to {high:g}")
            continue
        value = int(round(value)) if whole else value
        person_settings.put(context, key, value)
        said.append(f"{words} {value:g}")
    fuel = str(arguments.get("generator_fuel", "") or "").strip().lower()
    if fuel:
        if fuel in SAID_AS:
            person_settings.put(context, "prepared.generator_fuel", SAID_AS[fuel])
            said.append(f"generator fuel {SAID_AS[fuel]}")
        else:
            problems.append("the generator's fuel is gasoline, diesel, kerosene or propane")
    if arguments.get("battery_volts") not in (None, ""):  # his bank's volts, for a windmill's cut-in and wire (S4)
        try:
            bank = int(float(arguments["battery_volts"]))
        except (TypeError, ValueError):
            bank = 0
        if bank in (12, 24, 48):
            person_settings.put(context, "power.battery_volts", bank)
            said.append(f"battery bank {bank} V")
        else:
            problems.append("the battery bank is 12, 24 or 48 V")
    battery = str(arguments.get("battery_type", "") or "").strip().lower()
    if battery:  # his bank's chemistry, for when to start the generator (core/power_picture.run_generator: the review)
        kind = ("lithium" if re.search(r"\b(?:lithium|lifepo4?|lfp|li-?ion)\b", battery) else  # "deep cycle lithium"
                "lead-acid" if re.search(r"\b(?:lead|agm|flooded|gel|deep cycle)\b", battery) else "")
        if kind:
            person_settings.put(context, "power.battery_type", kind)
            said.append(f"battery type {kind}")
        else:
            problems.append("the battery type is lithium or lead-acid")
    if not said and not problems:
        return "What should I set: how many people, the days to plan for, or your generator's burn rate?"
    return ("Set: " + ", ".join(said) + "." if said else "") + \
        ((" " if said else "") + "Not set: " + "; ".join(problems) + "." if problems else "")


_WATER = r"(\d+(?:\.\d+)?)\s*-?\s*(gallons?|gal|liters?|litres?|l|quarts?|qt)\b"
_STRENGTH = r"(\d+(?:\.\d+)?)\s*%"
COMMON_STRENGTHS = ("6 %", "8.25 %")  # most US household bleach is one of these


def _action_bleach_for_water(context, arguments: dict) -> str:
    """How much household bleach makes water safe to drink, worked out in code by the EPA's method
    (core/eng_calcs.py water_bleach), never from the model's memory. The amount of water and the bleach's strength
    are read from what he said ("per gallon" is one; a gallon's for water in general, his own water's amount asked); with no strength, both common
    strengths are said, to check against the label; how long bleach keeps when that's asked.
    Asked about cloudy water ("and if it's cloudy?"), the CDC's doubled dose after filtering leads."""
    import re

    from core import eng_calcs

    said = " ".join(str(arguments.get(k) or "") for k in ("question", "water", "strength"))
    water = re.search(_WATER, said, re.I)
    if not water:  # "per gallon", "a gallon of", "each liter": one of it (live check, 2026-11-25)
        one = re.search(r"\b(?:per|a|an|one|each|every)\s+(gallon|gal|liter|litre|quart)s?\b", said, re.I)
        if one:
            water = re.search(_WATER, f"1 {one.group(1)}", re.I)
    if not re.search(r"\b(?:counters?|sun|surfaces?|clothes|skin|mixed|diluted|spray)\b", said, re.I) and (re.search(
            r"\bhow (?:long|old)\b[^?]*\bbleach\b[^?]*\b(?:last|keep|good)\b|\bbleach\b[^?]*\b(?:shelf life|expire\w*|go "
            r"bad|lose\w* (?:its )?strength)\b", said, re.I)) and \
            re.search(r"\bbleach\b", said, re.I):  # bleach's own life (a sweep, 2026-12-03)
        return ("Household bleach loses strength with time: about a fifth a year after it's made, faster in heat, so "
                "for treating water use a bottle under a year old (the date code on the bottle says when), stored cool "
                "and dark. Older bleach needs more, which you can't measure: buy fresh for your kit each year, or keep "
                "pool shock (calcium hypochlorite), which keeps for years dry.")
    if not water and re.search(r"\b(?:purify|treat|disinfect|make)\w*\s+(?:drinking\s+)?water\b", said, re.I):
        water = re.search(_WATER, "1 gallon", re.I)  # water in general: a gallon's dose, the usual measure (a sweep)
    if not water:
        return "How much water: how many gallons or liters?"  # his own water ("my water"): its amount asked
    amount = f"{water.group(1)} {'gal' if water.group(2).lower().startswith(('g', 'q')) else 'L'}"
    if water.group(2).lower().startswith("q"):
        amount = f"{float(water.group(1)) / 4:g} gal"
    strength = re.search(_STRENGTH, said)
    cloudy = "cloud" in said.lower().split(" (after:")[0]  # a follow-up's own words: "and if it's cloudy?"
    try:
        if strength:
            result = eng_calcs.calculate("water_bleach", {"water": amount, "strength": f"{strength.group(1)} %"})
            lead = (f"Cloudy water: filter it through a clean cloth first; if it's still cloudy, use "
                    f"{int(result['values']['cloudy_drops'].si)} drops (twice the dose). " if cloudy else "")
            return f"{lead}{result['said']} (Basis: {result['basis']}.)"
        lines = [eng_calcs.calculate("water_bleach", {"water": amount, "strength": s}) for s in COMMON_STRENGTHS]
    except eng_calcs.CalcError as problem:
        return str(problem)
    first = lines[0]
    drops = [int(r["values"]["drops"].si) for r in lines]
    if cloudy:
        doubled = [int(r["values"]["cloudy_drops"].si) for r in lines]
        return (f"Cloudy water: filter it through a clean cloth first; if it's still cloudy, use twice the dose: "
                f"{doubled[0]} drops of 6% bleach or {doubled[1]} of 8.25% for {amount}. Then stir and let it stand "
                f"30 minutes. (Basis: {first['basis']}.)")
    return (f"Check the label for the bleach's strength: for 6% it's {drops[0]} drops, for 8.25% it's {drops[1]}. "
            f"{first['said']} (Basis: {first['basis']}.)")


def _action_firewood(context, arguments: dict) -> str:
    """Cords of firewood on hand against what a winter takes him (core/firewood.say)."""
    from core import firewood

    return firewood.say(context)


def _action_emergency_kit(context, arguments: dict) -> str:
    """Ready.gov's basic emergency kit against his inventory and pantry (core/ready_kit.say)."""
    from core import ready_kit

    return ready_kit.say(context)


def _action_where_were_we(context, arguments: dict) -> str:
    """Where he left off (core/left_off.say)."""
    from core import left_off

    return left_off.say(context)


def _action_anything_unusual(context, arguments: dict) -> str:
    """What in his records is far off its own normal (core/unusual.say)."""
    from core import unusual

    return unusual.say(context)


# Garden crops by name, for "should I water the tomatoes?" (each a stem, so "tomato" covers "tomatoes" and "tomato
# plants"); never a houseplant or an animal, and only asked ("should I", "do I"), never "remind me to water the
# tomatoes every 2 days" (a maintenance task).
GARDEN_CROPS = ("tomato", "pepper", "bean", "squash", "cucumber", "corn", "lettuce", "potato", "carrot", "onion",
                "garlic", "melon", "pumpkin", "pea", "kale", "cabbage", "broccoli", "strawberr", "zucchini", "okra",
                "spinach", "beet", "radish", "seedlings", "transplants")
_WATER_A_CROP = tuple(f"{verb} {crop}" for crop in GARDEN_CROPS
                      for verb in ("should i water the", "should i water my", "do i water the", "do i water my",
                                   "need to water the", "need to water my"))


def register_today_actions(registry: AssistantActionRegistry) -> None:
    """Registers food_for_a_year (core/preparedness.year_supply), debt_free (core/debt_math.say_debt_free), offgrid_next (core/self_reliance.offgrid_next), what_to_preserve (core/food_plan.say_preserve), homestead_spent
    (core/homestead_costs.say_spent), build_next and homestead_start
    (core/self_reliance), biggest_loads (core/power_picture),
    market_offer (what he has to sell, core/market_offer.py), set_preparedness (his battery bank's chemistry and volts too, and his land for salvage builds: his well's water depth, creek's fall and flow and average wind), homestead_paying (whether it paid for
    itself, core/production.paying), money_moves (how to make
    more money, core/money_moves.py), crop_rotation (next year's beds, core/crop_rotation.py), food_plan (what to plant for a year's
    vegetables, and on his ask its draft garden plan, core/food_plan.py), homestead_production (what
    the homestead made this month and its worth, core/production.py),
    get_today, get_week, get_weather (never the wind chill or heat index: those go to
    work_outside_wind_chill_heat_index, core/outdoor_work.py), should_i_water (core/weather_watch.say_watering, heard only of the
    garden or a garden crop by name, GARDEN_CROPS: "should I water the tomatoes?", never houseplants or the hens), log_rain (his rain gauge, which that answer counts; heard only when he reads it, never "is an inch of rain enough?"), weather_for_my_plans (the forecast against his garden, flock and pipes,
    core/weather_watch.py), anything_unusual (core/unusual.py), where_were_we (core/left_off.py), how_prepared (core/preparedness.py), emergency_kit (core/ready_kit.py), firewood_check (core/firewood.py), bleach_for_water (the EPA's dose, core/eng_calcs.py), set_preparedness (what those count with: people, days, the generator's rate in gallons or a propane
    rate in pounds an hour, the catchment roof the water budget counts, and the battery the power picture counts), evening_wrap (core/evening_wrap.py) and set_weather_place (domain today: the
    Dashboard's). Their trigger phrases cover the everyday ways he'd ask ("plan for 3 people", "how many days could my
    generator run?", "do I need to cover the tomatoes", "what was I in the middle of",
    "have I been spending more than normal?", "what's first tomorrow":
    tests/test_everyday_phrasing_routing.py).
    The battery size is reached by "battery bank is" or "kWh battery", never "my battery is" ("my battery is at 20
    percent").
    get_weather takes his words (its prompt_arg, so it's still answered in code) and says the day he names.
    firewood_check is reached by "how much firewood do I need for winter?" too.
    bleach_for_water takes his own words (`prompt_arg`).
    And morning_briefing: the briefing now (core/morning_briefing.py).
    emergency_kit is reached by "72 hour bag", "emergency bag" and "outage kit" too (sweep 454)."""
    registry.register(AssistantAction(
        name="get_today", domain="today",
        description=("Everything that needs the user today across all apps: overdue things, today's events, bills, "
                     "maintenance, tasks, birthdays, things waiting (inbox, drafts), and what's coming in 3 days."),
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_get_today,
        trigger_phrases=("what's on today", "whats on today", "what's on for today", "what do i have today",
                         "what's my day", "whats my day", "my day look like", "plan for today", "what's today",
                         "anything due today", "what needs me today", "what do i need to do today"),
    ))
    registry.register(AssistantAction(
        name="get_week", domain="today",
        description="What's due each day this week across all apps (bills, upkeep, events, tasks, birthdays): the "
                    "Dashboard's Your Week.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_get_week,
        trigger_phrases=("what's this week", "whats this week", "this week look", "due this week", "my week", "week ahead",
                         "rest of the week"),
    ))
    registry.register(AssistantAction(
        name="get_weather", domain="today",
        description="The weather in the user's town: now, today and tomorrow, or a day he names this week (Saturday, "
                    "the weekend, the day after tomorrow). Not for the wind chill or heat index, or whether it's safe "
                    "to work outside: those are work_outside_wind_chill_heat_index.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "his words, with the day if he named one"}}, "required": []},
        handler=_action_get_weather, prompt_arg="question",  # still answered in code, his words as the question
        trigger_phrases=("weather", "how hot", "how cold", "is it going to rain", "will it rain", "temperature outside",
                         "forecast"),
    ))
    registry.register(AssistantAction(
        name="log_rain", domain="today",
        description="Log the rainfall he read off his rain gauge (inches or millimeters), for the week's watering.",
        parameters={"type": "object", "properties": {
            "amount": {"type": "string", "description": "how much, as he said it: '0.6 inches', 'half an inch'"},
            "when": {"type": "string", "description": "the day it fell, if not today: 'yesterday', 'Saturday'"}},
            "required": ["amount"]},
        handler=_action_log_rain,
        trigger_phrases=("rain gauge says", "gauge says", "gauge read", "got an inch of rain", "inches of rain",
                         "mm of rain", "rained an inch", "rained half an inch", "in the rain gauge"),
    ))
    registry.register(AssistantAction(
        name="should_i_water", domain="today",
        description="Whether to water the garden today: rain now or likely tomorrow, a hot dry day, and the soil check.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_should_i_water,
        # garden words and garden crops by name (GARDEN_CROPS) only: never "should I water the houseplants?" or "do
        # I need to water the chickens?"
        trigger_phrases=("water the garden", "water the beds", "water the vegetables", "garden need water",
                         "garden need watering", "need watering", "need to be watered", "watering the garden",
                         *_WATER_A_CROP),
    ))
    registry.register(AssistantAction(
        name="weather_for_my_plans", domain="today",
        description="What the forecast means for what the user has going: frost tonight against the crops his "
                    "confirmed garden plans have in the ground, a cold night for seedlings hardening off, heat or "
                    "freezing water for his flock, a night cold enough to freeze the pipes or the well; or that "
                    "nothing in it threatens them.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_weather_for_my_plans,
        trigger_phrases=("frost tonight", "will it frost", "going to frost", "freeze tonight", "will it freeze",
                         "cover the garden", "cover my plants", "weather for my garden", "weather mean for",
                         "too hot for the chickens", "too cold for the chickens", "hens' water", "need to cover",
                         "rain tomorrow", "rain mess", "rain on the", "rain for the build", "pipes freeze",
                         "pipes to freeze", "frozen pipes", "pipes from freezing", "pipes going to freeze"),
    ))
    registry.register(AssistantAction(
        name="debt_free", domain="debts",
        description="When he'll be debt-free at the minimums, and how much sooner with extra a month.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_action_debt_free, prompt_arg="question",
        trigger_phrases=("debt free", "debt-free", "pay off my debts"),
    ))
    registry.register(AssistantAction(
        name="offgrid_next", domain="today",
        description="The next step toward getting off grid: his Water and power area's next step and the cheapest "
                    "first moves (loads, battery, solar, rain).",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_action_offgrid_next,
        trigger_phrases=("get off grid", "going off grid", "next step off grid"),
    ))
    registry.register(AssistantAction(
        name="what_to_preserve", domain="today",
        description="What to can, freeze, store or ferment for a year's food for his household: quarts and pounds "
                    "by crop, from the food plan.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_action_what_to_preserve,
        trigger_phrases=("what should i preserve", "what should i can", "put by for the year", "what to preserve"),
    ))
    registry.register(AssistantAction(
        name="homestead_spent", domain="today",
        description="What the homestead cost this year: building materials, tools and equipment, animals and feed, "
                    "and the builds it went to.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []}, handler=_action_homestead_spent,
        trigger_phrases=("spent on the homestead", "spend on the homestead", "homestead cost me", "homestead costs"),
    ))
    registry.register(AssistantAction(
        name="build_next", domain="today",
        description="What to build next on the homestead: the structures, one under way first, then planned, then the "
                    "next to come.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_action_build_next,
        trigger_phrases=("build next for the homestead", "next thing to build"),
    ))
    registry.register(AssistantAction(
        name="homestead_start", domain="today",
        description="How to start a self-reliant or off-grid homestead, cheapest first: skills, water, food, money in, "
                    "power last.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_action_getting_started,
        trigger_phrases=("start an off grid", "start a homestead", "get started homesteading", "with no money"),
    ))
    registry.register(AssistantAction(
        name="biggest_loads", domain="today",
        description="What's using the most power: his essential loads by kWh a day, most first.",
        parameters={"type": "object", "properties": {}, "required": []}, handler=_action_biggest_loads,
        trigger_phrases=("using the most power", "uses the most power", "most electricity", "biggest power draw"),
    ))
    registry.register(AssistantAction(
        name="market_offer", domain="today",
        description="What he has to sell at a farmers market or stand, from his records: homestead goods on hand, "
                    "workshop products in stock, eggs this month.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_market_offer,
        trigger_phrases=("sell at the market", "sell at the farmers market", "take to the market", "what can i sell",
                         "bring to the market"),
    ))
    registry.register(AssistantAction(
        name="homestead_paying", domain="today",
        description="Whether the homestead paid for itself over the last twelve months: its food at his store prices "
                    "and its sales, against the feed and the workshop's costs, and what that leaves.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_paying,
        trigger_phrases=("paying for itself", "pay for itself", "homestead worth it", "homestead pays",
                         "homestead making money"),
    ))
    registry.register(AssistantAction(
        name="money_moves", domain="today",
        description="How to make more money from the homestead and his businesses, from his own records: money owed, "
                    "quotes waiting, customers due to reorder, prices too low, his best-paying work, what to print.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_money_moves,
        trigger_phrases=("make more money", "earn more", "more income", "make money from", "bring in more money"),
    ))
    registry.register(AssistantAction(
        name="crop_rotation", domain="today",
        description="Next year's garden beds rotated from this year's plan: what plant family each bed should grow so "
                    "none follows itself, with why, and any bed already repeating a family.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_rotation,
        trigger_phrases=("rotate my beds", "crop rotation", "rotate the garden", "rotate my crops",
                         "what should go in each bed next year", "next year's beds"),
    ))
    registry.register(AssistantAction(
        name="food_plan", domain="today",
        description="How much to plant to grow a year's vegetables for his household: plants of each staple, fresh "
                    "and to put up, the square feet and beds it takes, the yield and the jars.",
        parameters={"type": "object", "properties": {
            "people": {"type": "number", "description": "how many people, when he says"},
            "make": {"type": "boolean", "description": "true when he asks to make it his garden plan"}},
            "required": []},
        handler=_action_food_plan,
        trigger_phrases=("how much should i plant", "how much to plant", "feed my family", "feed my household",
                         "make it my garden plan",
                         "year of food", "year's worth of food", "grow all our food", "grow enough food"),
    ))
    registry.register(AssistantAction(
        name="homestead_production", domain="today",
        description="What the homestead made this month (eggs, harvest, jars, prints, builds, fish), against last "
                    "month, what it's worth at his store prices, what sold and what it cost; or keep a store price "
                    "(kind eggs, harvest or jars; price) when he says one.",
        parameters={"type": "object", "properties": {
            "kind": {"type": "string", "description": "eggs, harvest or jars, when he says a store price"},
            "price": {"type": "number", "description": "what it costs at the store (a dozen eggs, a pound, a jar)"}},
            "required": []},
        handler=_action_production,
        trigger_phrases=("homestead produce", "did we produce", "did i produce", "produced this month",
                         "made this month", "worth of food", "store price", "a dozen at the store"),
    ))
    registry.register(AssistantAction(
        name="anything_unusual", domain="today",
        description="Whether anything in the user's own records is far off its usual (first: the hens laying much "
                    "less than their normal), with what to check; or that nothing looks off.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_anything_unusual,
        trigger_phrases=("anything unusual", "anything off", "anything weird", "anything out of the ordinary",
                         "notice anything", "anything wrong", "more than normal", "more than usual", "than usual",
                         "than normal"),
    ))
    registry.register(AssistantAction(
        name="where_were_we", domain="today",
        description="Where the user left off, from the records: missions worked on lately with their next step, "
                    "Planner drafts not yet confirmed, open promises and recent decisions.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_where_were_we,
        trigger_phrases=("where were we", "where did we leave off", "where did i leave off", "what was i working on",
                         "pick up where", "what was i doing", "remind me where i was", "in the middle of"),
    ))
    registry.register(AssistantAction(
        name="how_prepared", domain="today",
        description="How ready the user is if things go wrong: days of drinking water in the pantry at a gallon a "
                    "person a day against his target, what to use before it expires, and what isn't counted yet.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_how_prepared,
        trigger_phrases=("how prepared", "days of water", "how much water do i have", "emergency supplies",
                         "generator run", "generator last", "fuel last", "fuel for the generator",
                         "if the power goes out", "grid down", "prepared for an emergency", "what should i rotate"),
    ))
    registry.register(AssistantAction(
        name="food_for_a_year", domain="today",
        description="How much food a year's basic storage takes for his household (grains, beans, sugar, milk, oil, "
                    "salt by the pound), and how far his pantry's staples go toward it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_action_food_for_a_year,
        prompt_arg="question",
        trigger_phrases=("food for a year", "year's supply of food", "year of food", "food storage for a year"),
    ))
    registry.register(AssistantAction(
        name="set_preparedness", domain="today",
        description="Set what preparedness counts with: how many people to plan for, the days to plan for, and the "
                    "generator's burn rate (gallons an hour), hours a day and fuel; his land for salvage builds (how far "
                    "down the water is in his well, his creek's fall, his average wind, his battery bank's volts).",
        parameters={"type": "object", "properties": {
            "people": {"type": "number", "description": "How many people to plan for."},
            "target_days": {"type": "number", "description": "Days of water and food to aim for."},
            "generator_gph": {"type": "number", "description": "The generator's gallons an hour at its usual load."},
            "generator_lb_per_hour": {"type": "number", "description": "A propane generator's pounds an hour."},
            "generator_hours": {"type": "number", "description": "Hours a day he'd run it."},
            "generator_fuel": {"type": "string", "description": "gasoline, diesel, kerosene or propane."},
            "battery_type": {"type": "string", "description": "his battery bank's chemistry: lithium or lead-acid."},
            "firewood_cords": {"type": "number", "description": "Cords of firewood a winter takes him."},
            "roof_sqft": {"type": "number", "description": "The roof he catches rain from, in square feet."},
            "battery_kwh": {"type": "number", "description": "His battery bank's usable kilowatt-hours."},
            "battery_volts": {"type": "number", "description": "His battery bank's volts: 12, 24 or 48."},
            "well_depth_ft": {"type": "number", "description": "Feet down to the water in his well, at rest."},
            "creek_fall_ft": {"type": "number", "description": "Feet his creek falls across his land."},
            "creek_gpm": {"type": "number", "description": "Gallons a minute his creek runs in its driest month."},
            "average_wind_mph": {"type": "number", "description": "His site's average wind, mph."}},
            "required": []},
        handler=_action_set_preparedness,
        trigger_phrases=("cords a winter", "cords of wood a winter", "plan for people", "people to plan for", "plan for 2", "plan for 3", "plan for 4",
                         "plan for 5", "plan for 6", "plan for two", "plan for three", "plan for four",
                         "generator burns", "generator uses", "gallons an hour", "burn rate", "pounds an hour",
                         "plan for days", "prepare for days", "catchment roof is", "catch rain off",
                         "battery bank is", "kwh battery", "battery holds", "water in my well is",
                         "my creek drops", "my creek falls", "average wind is", "average wind here is"),
    ))
    registry.register(AssistantAction(
        name="bleach_for_water", domain="today",
        description="How much unscented household bleach makes water safe to drink (the EPA's method, worked out in "
                    "code): the amount of water, and the bleach's strength if they said it.",
        parameters={"type": "object", "properties": {
            "question": {"type": "string", "description": "Their words, with the amount of water and any strength."}},
            "required": ["question"]},
        handler=_action_bleach_for_water, prompt_arg="question",  # his own words, never the model's (live check 2026-11-25: it sent the tool's description)
        trigger_phrases=("bleach to purify", "how much bleach", "bleach in water", "bleach per gallon",
                         "drops of bleach", "purify water with bleach", "bleach to make water safe",
                         "disinfect water", "bleach for drinking water"),
    ))
    registry.register(AssistantAction(
        name="firewood_check", domain="today",
        description="Cords of firewood in his inventory against what a winter takes him (his own figure).",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_firewood,
        trigger_phrases=("enough firewood", "enough wood for the winter", "how much firewood", "firewood do i have",
                         "cords of wood", "cords of firewood", "wood for winter", "firewood do i need",
                         "firewood for winter", "firewood for the winter"),
        subjects=("firewood", "cords", "wood"),
    ))
    registry.register(AssistantAction(
        name="emergency_kit", domain="today",
        description="Check the user's 72-hour emergency kit: Ready.gov's basic kit against his inventory and pantry, "
                    "water and food against three days, and what isn't in his records.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_emergency_kit,
        trigger_phrases=("emergency kit", "outage kit", "power outage kit", "blackout kit", "72 hour kit", "72-hour kit", "go bag", "bug out bag", "bug-out bag",
                         "72 hour bag", "72-hour bag", "go-bag", "emergency bag", "bugout bag", "get home bag",
                         "disaster kit", "survival kit", "what am i missing for an emergency"),
    ))
    registry.register(AssistantAction(
        name="morning_briefing", domain="today",
        description="The morning briefing now: today's weather, how many things are on today's list and the first.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_morning_briefing,
        trigger_phrases=("morning briefing", "brief me", "morning rundown", "my morning summary"),
    ))
    registry.register(AssistantAction(
        name="evening_wrap", domain="today",
        description="The evening wrap now: what got done today, then tomorrow's first thing and tomorrow's weather.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=_action_evening_wrap,
        trigger_phrases=("wrap up my day", "evening wrap", "how did today go", "what's tomorrow", "end of day",
                         "first tomorrow", "first thing tomorrow", "tomorrow first"),
    ))
    registry.register(AssistantAction(
        name="set_weather_place", domain="today",
        description="Set which town the weather is for, by name (with the state or country if there are several).",
        parameters={"type": "object", "properties": {
            "place": {"type": "string", "description": "the town, e.g. 'Springfield, Illinois'."}}, "required": ["place"]},
        handler=_action_set_weather_place,
        trigger_phrases=("my town is", "set my town", "change my town", "weather town"),
    ))
