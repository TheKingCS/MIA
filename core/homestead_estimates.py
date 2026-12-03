"""
core.homestead_estimates
==========================

A sixth live sweep's questions, worked out in code (2026-12-01). Each had been answered from the model's memory or
by the wrong tool: "how many tomato plants for canning?" asked which asset he meant, "what size generator?" asked how
much fuel, "how much battery storage?" had no answer, raising a pig got the product-pricing template. Each answer
names its figures as the usual extension or trade figures they are, and uses his own records where MIA has them:

- **Plants for canning** (`plants_for_canning`): the food plan's canning crops (core/food_plan.PER_PERSON: tomatoes,
  green beans, cucumbers for pickles: about 2 lb a quart, `PICKLE_LB_A_QUART`), the plants for the quarts his words
  want or a year's put-by for his household, at each plant's yield and the pounds a quart.
- **Generator size** (`generator_size`): his essential loads (core/power_picture.loads) running together, or the one
  load his words name, 25% headroom, and the biggest motor's start (about three times its running watts: `SURGE`);
  with the carbon monoxide rule and a transfer switch.
- **A generator's own watts** (`generator_can`): whether one of so many watts runs the loads his words name
  (running with headroom, and a motor's start), or how long it runs a light load like a freezer.
- **Battery storage** (`battery_size`; one appliance named alone, `appliance_battery`: a day and two sunless days,
  in kWh and 12 V amp-hours, with the inverter it takes): his essentials' kWh a day, for the days without sun his words say (two unless
  said), with the inverter's loss (`INVERTER`, about 10%), over the share a battery can give (`USABLE`: about 90% for
  lithium iron phosphate, 50% for lead-acid).
- **A wood stove's winter** (`cords_a_winter`): a house's heat a winter (40 to 80 million BTU) over a seasoned
  hardwood cord's 20 million at an EPA stove's 70%: about 3 to 6 cords; for a house's square feet, 20,000 to 40,000
  BTU a square foot (`HEAT_BTU_A_SQFT`); and the weeks a cord lasts at his own cords a winter (`_cord_lasts`).
- **A propane tank** (`propane_tank`): filled to 80%, its gallons at 91,500 BTU and an 80 to 95% furnace, against a
  house's winter heat; a tank under 100 gallons (a grill's or a heater's) in burner hours instead; and his generator's
  hours only when it burns propane (`prepared.generator_fuel`) at his burn rate (`prepared.generator_gph`).
- **Hens in winter** (`winter_eggs`): the hens his words say, else his flock's (core/flock), about 5 eggs a hen a
  week in the long days and about half that in winter's short ones, or near the summer rate with 14 to 16 hours of
  light.
- **A pig** (`pig_cost`): a feeder pig, about 725 lb of hog feed to about 250 lb (about 3.5 to 1), and custom cut and
  wrap, at typical late-2026 prices (or the feed price his words say, "feed is $0.40 a pound"), and the meat a pound.
- **Raising pigs** (`pig_plan`, the nineteenth sweep: "how much feed will 2 pigs eat?" had been the model's "USDA
  canning guide"): for the pigs his words say, the feed in all and a month, about 16 to 20 weeks from an 8-week
  feeder to about 250 lb dated from today, and the cost.
- **A wood stove** (`stove_size`): about 25 BTU an hour a square foot in a mild winter, 40 in a cold one, for the
  square feet his words say, and the firebox that takes.
- **A well** (`well_cost`): drilled about $25 to $65 a foot, plus the pump, wiring and pressure tank, for the depth
  his words say or a typical 150 to 300 ft; and how deep its water line is buried (`water_line_depth`: below the
  frost line his building department sets, with the usual depths by climate).
- **Chickens on an acre** (`chickens_an_acre`): free-ranging layers about 100 to 200 an acre moved around it, a
  chicken tractor's broilers more; a fixed run's 10 square feet a bird.
"""

from __future__ import annotations

import math
import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SURGE, HEADROOM = 3.0, 1.25
USABLE = {"lithium": 0.9, "lead-acid": 0.5}
INVERTER = 0.9  # an inverter's and the battery's round trip
PICKLE_LB_A_QUART = 2.0
SMALL_TANK = 100  # gallons: under it, a grill's or a heater's tank
HOUSE_MMBTU = (40, 80)
CORD_BTU, STOVE_EFF = 20_000_000, 0.70
PROPANE_BTU, FURNACE_EFF, TANK_FILL = 91_500, (0.80, 0.95), 0.80
BURNERS = (("a grill", 30_000), ("a portable heater", 18_000))  # BTU an hour
EGGS_A_WEEK, WINTER_SHARE = 5.0, 0.5
PIG = {"piglet": (75, 150), "feed_lb": 725, "feed_price": 0.35, "processing": (250, 450), "meat_lb": 130}
WELL_FOOT, WELL_PUMP, WELL_DEPTH = (25, 65), (2_000, 4_500), (150, 300)


def _num(words: str, unit: str) -> Optional[float]:
    """Pure logic. The number said before a unit ("40 quarts", "300 feet", "3 days"), or None."""
    found = re.search(rf"\b(\d[\d,]*(?:\.\d+)?)\s*(?:{unit})\b", str(words or "").lower())
    return float(found.group(1).replace(",", "")) if found else None


def _setting(context, key: str) -> Optional[float]:
    """One of his settings as a number, or None."""
    try:
        from core import person_settings

        got = person_settings.get(context, key, None)
        return float(got) if got not in (None, "") else None
    except (TypeError, ValueError, AttributeError):
        return None


def _money(value: float) -> str:
    """An amount in his currency (core/region.money), whole."""
    from core.region import money

    return money(round(value)).replace(".00", "")


def _cents(value: float) -> str:
    """An amount in his currency with its cents (a price a pound)."""
    from core.region import money

    return money(value)


def plants_for_canning(context, words: str = "") -> str:
    """Plants of a canning crop for the quarts his words want, or a year's put-by for his household."""
    from core import food_plan

    said = str(words or "").lower()
    crops = {"tomato": r"tomato", "bean_bush": r"beans?", "cucumber": r"cucumbers?|pickles?"}
    crop = next((c for c, p in crops.items() if re.search(rf"\b(?:{p})", said)), "tomato")
    staple = next(s for s in food_plan.PER_PERSON if s.crop == crop)
    per_quart = staple.lb_per_quart or PICKLE_LB_A_QUART  # pickles: the food plan counts them as pickled, not canned
    name = {"tomato": "tomato", "bean_bush": "bush bean", "cucumber": "cucumber"}[crop]
    quarts = _num(said, r"quarts?|jars?")
    if quarts:
        plants = math.ceil(quarts * per_quart / staple.yield_lb)
        return (f"For {quarts:g} quarts, about {plants} {name} plants: a plant gives about {staple.yield_lb:g} lb and a "
                f"quart takes about {per_quart:g} lb. Plant a few more for a poor year.")
    people = food_plan._people(context, food_plan.people_in(said))
    plants = staple.put_by * people
    quarts = math.floor(plants * staple.yield_lb / per_quart)
    who = "you" if people == 1 else f"{people} people"
    return (f"To put up a year's worth for {who}: about {plants} {name} plants for canning (on top of what you eat "
            f"fresh), about {quarts} quarts, at about {staple.yield_lb:g} lb a plant and {per_quart:g} lb a "
            "quart (USDA). Paste varieties (Roma, San Marzano) can down with less cooking." if crop == "tomato" else
            f"To put up a year's worth for {who}: about {plants} {name} plants, about {quarts} quarts, at about "
            f"{staple.yield_lb:g} lb a plant and {per_quart:g} lb a quart.")


def generator_size(context, words: str = "") -> str:
    """The generator his essentials take running together, or the one load his words name
    (core/power_picture.load_named), with headroom and the biggest motor's start; a generator's own watts said
    ("can a 3500 watt generator run my well pump?"), whether it does or how long (`generator_can`; "my house" its
    essentials); a motor's surge only on a motor's load (`_biggest_motor`), never a heater's or the lights'."""
    from core import power_picture

    rows, mine = power_picture.loads(context)
    if not rows:
        return "Tell me what it has to run, like \"the well pump draws 1000 watts\"."
    said = str(words or "").lower()
    rated = re.search(r"\b(\d[\d,]*)\s*-?\s*(?:watts?|w)\s+(?:inverter\s+|portable\s+|gas\s+|dual[- ]fuel\s+)?generator\b",
                      said)
    if rated:  # "can a 3500 watt generator run my well pump?" (a sweep, 2026-12-02: it went to the model)
        named = power_picture.loads_named(rows, said)
        if not named and re.search(r"\b(?:house|home|homestead|everything|essentials)\b", said):
            named = rows  # "run my house": his essentials together (the review)
        return generator_can(float(rated.group(1).replace(",", "")), named, mine, said)
    named = power_picture.loads_named(rows, said)  # "my freezer and well pump": both
    if named and not re.search(r"\b(?:house|home|homestead|everything|essentials)\b", said):
        rows = named  # "for my freezer": that load alone
    running = sum(r["watts"] for r in rows)
    biggest = _biggest_motor(rows)
    start = running + (biggest["watts"] * (SURGE - 1) if biggest else 0)
    whose = "your" if mine else "a typical homestead's"
    what = (f"{whose} essentials running together ({', '.join(r['name'] for r in rows)})" if len(rows) > 1 else
            f"the {rows[0]['name']}" + ("" if mine else " (a typical one's watts)"))
    return (f"For {what}: about "
            f"{running:,.0f} watts running, {running * HEADROOM:,.0f} with 25% headroom"
            + (f", and about {start:,.0f} for a moment while the {biggest['name']} starts (a motor takes about three "
               "times its running watts to start). " if biggest else ". ") +
            f"So a generator rated about {math.ceil(running * HEADROOM / 500) * 500:,.0f} running and "
            f"{math.ceil(start / 500) * 500:,.0f} starting watts; stagger the big loads and a smaller one will do. "
            + ("" if mine else "Tell me your own loads and it's your number. ")
            + "A transfer switch or interlock, never a backfeed cord; run it outdoors, 20 ft from windows and doors, "
              "never in a garage or under a porch (carbon monoxide kills), with a CO alarm inside.")


TANK_HOURS_LIGHT = (8, 12)  # a small inverter generator's tank at a light load, the usual makers' figures
# a load with a motor, whose start takes about `SURGE` times its running watts; a heater or a light never does
_MOTOR = re.compile(r"\b(?:pump|freezer|fridge|refrigerator|compressor|air condition\w*|a/?c|motor|fan|blower|saw|"
                    r"drill|washer|dryer|dehumidifier|furnace|mixer|grinder|welder)s?\b", re.I)


def _biggest_motor(rows: list):
    """Pure logic. The load with the biggest motor (`_MOTOR`), or None when none has one."""
    motors = [r for r in rows if _MOTOR.search(r["name"])]
    return max(motors, key=lambda r: r["watts"]) if motors else None


def _names(rows: list) -> tuple[str, str]:
    """Pure logic. The loads' names said together ("the well pump and the chest freezer") and the verb for them."""
    names = [r["name"] for r in rows]
    joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    many = len(names) > 1 or names[0].endswith("s")
    return joined, "take" if many else "takes"


def generator_can(rated: float, named: list, mine: bool, said: str) -> str:
    """Pure logic. Whether a generator of `rated` watts runs the loads his words name (their running watts, with
    `HEADROOM`, and the biggest motor's start at `SURGE`: `_biggest_motor`), or how long it runs them ("how long will a
    2000 watt generator run a freezer?": a light load's tank; a freezer only needs a few hours' running a day). A
    rating of 0, or no load it knows the watts of, is asked for (the review, 2026-12-02)."""
    named = [r for r in named if r.get("watts", 0) > 0]
    if rated <= 0:
        return "How many watts is the generator? Its running watts are on its label, like \"a 3500 watt generator\"."
    if not named:
        return (f"I don't know that load's watts. Tell me (\"the microwave draws 1000 watts\") and ask again, or name one "
                f"I know, like \"can a {rated:,.0f} watt generator run my well pump?\"")
    running = sum(r["watts"] for r in named)
    motor = _biggest_motor(named)
    start = running + (motor["watts"] * (SURGE - 1) if motor else 0)
    whose = "your" if mine else "a typical"
    what, verb = _names(named)
    note = "" if mine else " (A typical one's watts; tell me yours, like \"the well pump draws 1000 watts\".)"
    if re.search(r"\bhow long\b", said):
        if running > rated:
            return (f"It can't run it: the {what} {verb} about {running:,.0f} watts running, more than a "
                    f"{rated:,.0f} watt generator gives.{note}")
        share = running / rated
        load = "a light load" if share <= 0.3 else "a medium load" if share <= 0.6 else "a heavy load"
        tank = (f"A small inverter generator's tank runs about {TANK_HOURS_LIGHT[0]} to {TANK_HOURS_LIGHT[1]} hours at a "
                "light load" if share <= 0.3 else "A tank runs well under its light-load hours at that load")
        freezer = (" A freezer only needs running about 2 to 3 hours, 3 or 4 times a day, to stay frozen with the "
                   "door shut, so a tank can go a day or more that way." if re.search(r"\bfreezer\b", what) else "")
        return (f"The {what} ({whose} {running:,.0f} watts running) {'is' if verb == 'takes' else 'are'} {load} for a "
                f"{rated:,.0f} watt generator. {tank} (its manual has the figure; a bigger open-frame one burns "
                f"more).{freezer} Outdoors, 20 ft from windows and doors, never in a garage (carbon monoxide).{note}")
    if running > rated:
        verdict = (f"No: the {what} {verb} about {running:,.0f} watts running, more than a {rated:,.0f} watt generator "
                   "gives.")
    elif start > rated:
        verdict = (f"Running, yes ({running:,.0f} watts), but starting the {motor['name']} takes about {start:,.0f} "
                   f"for a moment, more than {rated:,.0f}: check the generator's starting (surge) watts, often higher "
                   "than its running rating, and start the motor with nothing else on.")
    elif running * HEADROOM > rated:
        verdict = (f"Just: the {what} {verb} about {running:,.0f} watts running, close to the {rated:,.0f} watts, with "
                   "little headroom; nothing else on at the same time.")
    else:
        verdict = (f"Yes: the {what} {verb} about {running:,.0f} watts running" + (f" and about {start:,.0f} for a "
                   "moment to start" if motor else "") + f", within the {rated:,.0f} watts.")
    well = (" A 240 V well pump needs a generator with a 240 V outlet, wired through a transfer switch or interlock."
            if re.search(r"\bwell pump\b", what) else "")
    return verdict + note + well


# the whole place or his essentials, never one appliance of it ("the house freezer" is a freezer: the review)
_WHOLE = re.compile(r"\b(?:essentials|(?:the|my|our|a|whole) (?:house|home|cabin)(?!\s+(?:freezer|fridge|refrigerator|"
                    r"pump|well))|everything|whole|off[- ]?grid|backup system|solar system)\b", re.I)
_DAY_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
# kinds a battery's sizing tells apart, never a full fridge or a chest freezer (the review): (name, watts, hours a day)
_OWN_KINDS = (("mini fridge", 60, 10.0), ("upright freezer", 120, 10.0))


def _days_said(words: str) -> Optional[float]:
    """Pure logic. The days his words say: "3 days", "three nights", "a week" (7), "a weekend" (2); None for none."""
    if re.search(r"\ba weekend\b", words, re.I):
        return 2.0
    week = re.search(r"\b(a|one|two|\d+)\s+weeks?\b", words, re.I)
    if week:
        raw = week.group(1).lower()
        return 7.0 * (float(raw) if raw.isdigit() else _DAY_WORDS[raw])
    found = re.search(r"\b(\d+(?:\.\d+)?|a|one|two|three|four|five|six|seven)\s+(?:full )?(?:days?|nights?)\b", words,
                      re.I)
    if not found:
        return None
    raw = found.group(1).lower()
    return float(raw) if raw[0].isdigit() else float(_DAY_WORDS[raw])


def _appliances_named(context, words: str) -> list:
    """The appliances his words name, one for each named ("the fridge and the freezer" is two, split on "and" and
    commas): the best-named load of his own and the typical and common ones (core/power_picture), so "a heat lamp" is
    never the lights too, "a fish tank heater" never the stock tank's, "a mini fridge" never a full one and "the freezer
    in the shop" only the shop freezer (the review); each with `mine`."""
    from core import power_picture

    if getattr(context, "config", None) is not None:
        own, mine = power_picture.loads(context)
    else:
        own, mine = [], False
    rows = [dict(r, mine=mine) for r in own]
    names = {r["name"].lower() for r in rows}
    rows += [dict(r, mine=False) for r in power_picture.common_rows() if r["name"].lower() not in names]
    rows += [{"name": n, "watts": w, "hours": h, "kwh_day": round(w * h / 1000, 2), "mine": False}
             for n, w, h in _OWN_KINDS if n not in names]
    picked = []
    for part in re.split(r",|\band\b|\bplus\b|&", words, flags=re.I):
        said = power_picture._said(part)
        scored = [(power_picture._named(r, said), r) for r in rows]
        scored = [(n, r) for n, r in scored if n]
        if not scored:
            continue

        def whole(row):
            """Whether every word of the load's name was said."""
            return all(w in said or w.rstrip("s") in said for w in re.findall(r"[a-z]+", row["name"].lower()))

        # the most words said, then every word of its name said ("a fridge" is a refrigerator, never a mini fridge)
        best = max(scored, key=lambda x: (x[0], whole(x[1])))[1]
        if best not in picked:
            picked.append(best)
    return [r for r in picked if r["kwh_day"] > 0]


def appliance_battery(context, words: str = "") -> Optional[str]:
    """For "how big a battery do I need for a fridge?": the battery for the appliances his words name
    (`_appliances_named`: his own loads, else a typical one's, said one by one), for the days his words say
    (`_days_said`), else a day and two days without sun, in kWh and amp-hours at 12 V, lithium and lead-acid
    (`INVERTER`, `USABLE`), with the inverter their running watts together and a motor's start-up take (about three
    times the running watts, never less than 1,000 W for a compressor); None when his words name none, or the whole
    house or his essentials."""
    said = str(words or "")
    if _WHOLE.search(said):
        return None
    rows = _appliances_named(context, said)
    if not rows:
        return None
    need = sum(r["kwh_day"] for r in rows)
    names = " and ".join(("your " if r["mine"] else "typical " if r["name"].lower().endswith("lights") else
                          "a typical ") + r["name"] for r in rows)
    plural = len(rows) > 1 or rows[0]["name"].lower().endswith("lights")
    said_days = _days_said(said)

    def sized(days):
        """The lithium and lead-acid kWh and 12 V amp-hours for `days`."""
        lfp = need * days / INVERTER / USABLE["lithium"]
        lead = need * days / INVERTER / USABLE["lead-acid"]
        return (f"about {lfp:.1f} kWh of lithium iron phosphate ({lfp * 1000 / 12:,.0f} Ah at 12 V) or {lead:.1f} kWh "
                f"of lead-acid ({lead * 1000 / 12:,.0f} Ah)")

    if said_days:
        span = f"For {said_days:g} day{'' if said_days == 1 else 's'}: {sized(said_days)}"
    else:
        span = f"For a day: {sized(1)}; for 2 days without sun: {sized(2)}"
    motor = any(re.search(r"\b(?:fridge|refrigerator|freezer|pump|compressor|air condition\w*|dehumidifier)\b",
                          r["name"], re.I) for r in rows)
    running = sum(r["watts"] for r in rows)  # all of them at once
    if motor:
        size = max(1000, math.ceil(running * 3 / 500) * 500)  # a compressor's or motor's start, about 3 times
        inverter = (f" The inverter has to carry {running:,.0f} W running and a compressor's or motor's start-up, about "
                    f"3 times that for a moment: a pure sine inverter of about {size:,} W or more.")
    else:
        inverter = f" The inverter has to carry {running:,.0f} W running, with some room to spare."
    typical = next((r for r in rows if not r["mine"]), None)
    tell = ""
    if typical is not None:
        name = typical["name"] if typical["name"] == "CPAP" else typical["name"].lower()
        verb = "draw" if name.endswith("lights") else "draws"
        tell = (f" Tell me yours, like \"my {name} {verb} {typical['watts']:g} watts for {typical['hours']:g} hours a "
                "day\", and it's your number.")
    return (f"{names[0].upper()}{names[1:]} use{'' if plural else 's'} about {need:.2g} kWh a day. {span}."
            + inverter + tell)



def battery_size(context, words: str = "") -> str:
    """The battery his essentials take for the days without sun his words say (two unless said); one or two
    appliances named alone ("for a fridge") are `appliance_battery`'s (a sweep, 2026-12-02)."""
    from core import power_picture

    alone = appliance_battery(context, words)
    if alone:
        return alone
    rows, mine = power_picture.loads(context)
    need = sum(r["kwh_day"] for r in rows)
    if not need:
        return "Tell me what it has to run, like \"the freezer draws 150 watts for 8 hours a day\"."
    days = _num(words, r"days?") or 2
    lfp = need * days / INVERTER / USABLE["lithium"]
    lead = need * days / INVERTER / USABLE["lead-acid"]
    whose = "your" if mine else "a typical homestead's"
    return (f"For {whose} essentials ({need:g} kWh a day) through {days:g} days without sun: about {lfp:.0f} kWh of "
            f"lithium iron phosphate (it gives about 90%, after the inverter's 10%), or {lead:.0f} kWh of lead-acid "
            "(about half, to last). "
            "Ask \"how much solar do I need?\" for the panels that fill it."
            + ("" if mine else " Tell me your own loads and it's your number."))


HEAT_BTU_A_SQFT = (20_000, 40_000)  # a house's winter heat a square foot: mild and tight to cold and drafty
WINTER_DAYS = 150


def _cord_lasts(words: str, mine: Optional[float]) -> str:
    """For "how long does a cord of wood last?": the weeks his cords (one unless said; a face cord a third) heat the
    house at his own cords a winter (`prepared.firewood_cords`) over a 150-day winter, else the typical 3 to 6."""
    said = str(words or "").lower()
    count = re.search(r"\b(\d+(?:\.\d+)?)\s+(?:full |face )?cords?\b", said)
    cords = float(count.group(1)) if count else 1.0
    face = bool(re.search(r"\bface cords?\b", said))
    burned = cords / 3 if face else cords
    what = f"{cords:g} face cord{'s' if cords != 1 else ''}" if face else f"{cords:g} cord{'s' if cords != 1 else ''}"
    lasts = "lasts" if cords == 1 else "last"
    if mine:
        weeks = WINTER_DAYS * burned / mine / 7
        return (f"At your {mine:g} cords a winter, {what} {lasts} about {weeks:.0f} weeks of steady burning (a winter "
                f"counted as {WINTER_DAYS} days); colder weeks burn it faster.")
    low, high = (WINTER_DAYS * burned / n / 7 for n in (6, 3))
    return (f"Heating the whole house full time, {what} {lasts} about {low:.0f} to {high:.0f} weeks (a house burns 3 to "
            f"6 cords over a {WINTER_DAYS}-day winter); as extra heat on evenings and weekends, much longer. Tell me "
            "yours (\"I burn 4 cords a winter\") and it's your number.")


def cords_a_winter(context, words: str = "") -> str:
    """The cords a wood stove burns heating a house a winter: for the square feet his words give (20,000 to 40,000
    BTU a square foot a winter), else a typical house's; "how long does a cord last?" in weeks (`_cord_lasts`)."""
    said = str(words or "")
    mine = _setting(context, "prepared.firewood_cords")
    if re.search(r"\bhow long (?:does|will|would|do)\b.*\bcords?\b", said, re.I):
        return _cord_lasts(said, mine)
    sqft = _num(said, r"sq\.? ?ft\.?|square[- ]f(?:oo|ee)t|sqft")
    if sqft:
        low, high = (sqft * b / (CORD_BTU * STOVE_EFF) for b in HEAT_BTU_A_SQFT)
        out = (f"For a {sqft:,.0f} square foot house: about {low:.0f} to {high:.0f} cords of seasoned hardwood a winter "
               f"in an EPA stove. A house takes about 20,000 to 40,000 BTU a square foot a winter (mild and tight to cold "
               "and drafty), and a cord gives about 20 million, 70% of it in the stove; softwood or wet wood, more.")
        return out + (f" Your own figure is {mine:g} cords a winter." if mine else "")
    low, high = (m * 1_000_000 / (CORD_BTU * STOVE_EFF) for m in HOUSE_MMBTU)
    return (f"Heating a whole house with a wood stove takes about {low:.0f} to {high:.0f} cords a winter: a house uses "
            "40 to 80 million BTU, and a cord of seasoned hardwood gives about 20 million, 70% of it in an EPA stove "
            "(softwood or wet wood, less). A small, tight house in a mild winter takes 2; an old drafty one up north, "
            "8 or more. Tell me yours (\"I burn 4 cords a winter\") and I'll keep count of your woodpile against it.")


def propane_tank(context, words: str = "") -> str:
    """How long a propane tank lasts: a big one heating a house a winter, a small one in burner hours; and on his
    generator when it burns propane. The generator with gasoline or diesel said (and no propane) is its runtime
    instead; a gas grill or furnace stays propane's."""
    from core import person_settings

    if re.search(r"\bgenerator\b", str(words or ""), re.I) and \
            re.search(r"\b(?:gas|gasoline|diesel|petrol)\b", str(words or ""), re.I) and \
            not re.search(r"\b(?:propane|lp|lpg)\b", str(words or ""), re.I):
        from core.homestead_sums import generator_runtime

        return generator_runtime(context, words)  # "filled the generator with 5 gallons of gas" is never propane
    size = _num(words, r"gallons?|gal")
    pounds = _num(words, r"lb|lbs|pounds?")
    if size is None and pounds:
        size = pounds / 4.24  # a gallon of propane weighs about 4.24 lb
    said_size = size is not None
    size = size or 500
    if size < SMALL_TANK:
        btu = size * PROPANE_BTU
        hours = "; ".join(f"about {btu / rate:.0f} hours on {what} ({rate:,} BTU an hour)" for what, rate in BURNERS)
        return (f"A {size:.1f} gallon tank ({size * 4.24:.0f} lb) holds about {btu / 1_000_000:.1f} million BTU: {hours}. "
                "Indoors only with a heater rated for it, a window cracked and a CO alarm.")
    gallons = size * TANK_FILL
    low, high = (gallons * PROPANE_BTU * eff / 1_000_000 for eff in FURNACE_EFF)
    said = (f"A {size:g} gallon tank" + ("" if said_size else " (the usual home size; say yours)") +
            f" is filled to 80%, {gallons:g} gallons: about {low:.0f} to {high:.0f} million BTU of heat in an 80 to 95% "
            f"furnace, {low / HOUSE_MMBTU[1]:.0%} to {high / HOUSE_MMBTU[0]:.0%} of a house's winter (40 to 80 million "
            "BTU).")
    try:
        fuel = str(person_settings.get(context, "prepared.generator_fuel", "") or "").lower()
    except AttributeError:
        fuel = ""
    gph = _setting(context, "prepared.generator_gph")
    if gph and fuel in ("propane", "lp", "lpg"):
        said += f" On your generator at {gph:g} gallons an hour, about {gallons / gph:,.0f} hours of running."
    return said


def winter_eggs(context, words: str = "") -> str:
    """The hens his words say (else his flock's) eggs a week in winter, against the long days, and with light;
    with no hens known, the light and care that keep any flock laying."""
    hens = int(_num(words, r"hens?|chickens?") or 0)  # the hens he names first
    whose = "" if hens else "Your "
    if not hens:
        book = getattr(context, "flock", None)
        hens = sum(int(getattr(f, "hens", 0) or 0) for f in (getattr(book, "flocks", []) or []))
    if not hens:  # the light and the care hold for any flock: never only a question back (the twentieth sweep)
        return ("Hens slow or stop laying under about 14 hours of light, and the fall molt stops them a few weeks. "
                "To keep eggs coming: a light on a timer to 14 to 16 hours a day, added in the early morning so they "
                "still go to roost at dusk (a warm-white LED of about 9 watts, a 60-watt equivalent, lights a small "
                "coop); layer feed at 16% protein or more; water that doesn't freeze; and younger hens, since each "
                "lays a bit less every year after her second. Add your flock on the Flock page and I'll say how many "
                "eggs yours should give this winter.")
    summer = hens * EGGS_A_WEEK
    return (f"{whose}{hens} hens: about {summer:.0f} eggs a week in the long days, and about {summer * WINTER_SHARE:.0f} "
            "in winter's short ones (hens slow or stop under about 14 hours of light, and the molt stops them a few "
            "weeks in fall). A light on a timer to 14 to 16 hours keeps them near summer's rate; older hens lay less "
            "either way. Your egg log will show what yours really do.")


def pig_cost(context, words: str = "") -> str:
    """Raising a feeder pig to butcher, at typical prices or the feed price his words say, and the meat a pound."""
    said = re.search(r"\$\s?(\d+(?:\.\d+)?)\s*(?:a|per|/)\s*(?:lb|pound)", str(words or "").lower())
    price = float(said.group(1)) if said and 0.05 <= float(said.group(1)) <= 2 else PIG["feed_price"]
    feed = PIG["feed_lb"] * price
    low = PIG["piglet"][0] + feed + PIG["processing"][0]
    high = PIG["piglet"][1] + feed + PIG["processing"][1]
    return (f"A feeder pig to about 250 lb: the piglet {_money(PIG['piglet'][0])} to {_money(PIG['piglet'][1])}, about "
            f"{PIG['feed_lb']} lb of hog feed ({_money(feed)} at {_cents(price)} a pound), and cut and wrap "
            f"{_money(PIG['processing'][0])} to {_money(PIG['processing'][1])}: about {_money(low)} to "
            f"{_money(high)}, for about {PIG['meat_lb']} lb of meat to take home, {_cents(low / PIG['meat_lb'])} to "
            f"{_cents(high / PIG['meat_lb'])} a pound. Garden scraps, whey and pasture cut the feed. Two are easier "
            "than one (they're company and they grow faster); sell the second's halves to cover yours.")


PIG_WEEKS = (16, 20)  # an 8-week, 40 to 50 lb feeder to about 250 lb, gaining about 1.5 to 1.8 lb a day
_PIG_COUNT = re.compile(r"\b(\d{1,3}|a couple(?: of)?|a few|a|one|two|three|four|five|six|seven|eight|nine|ten|eleven|"
                        r"twelve) (?:feeder )?(?:pigs?|hogs?|piglets?|feeders)\b", re.I)
_COUNT_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
                "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "a couple": 2, "a couple of": 2, "a few": 3}


def pig_plan(context, words: str = "", part: str = "all", today: Optional[date] = None) -> str:
    """Raising feeder pigs, for the number his words say (one when none is said): `part` "feed" is the feed they eat
    in all and a month, "ready" how long until they're butcher weight and about when from today, "all" both and the
    cost (`pig_cost`)."""
    today = today or date.today()
    found = _PIG_COUNT.search(str(words or ""))
    pigs = (int(found.group(1)) if found.group(1).isdigit() else _COUNT_WORDS[found.group(1).lower()]) if found else 1
    pigs = max(1, min(pigs, 999))
    each = PIG["feed_lb"]
    months = (PIG_WEEKS[0] + PIG_WEEKS[1]) / 2 / 4.35
    who = "a pig" if pigs == 1 else f"{pigs} pigs"
    feed = (f"{who.capitalize()} raised from an 8-week feeder to about 250 lb eat{'s' if pigs == 1 else ''} about "
            f"{each * pigs:,} lb of hog feed in all ({each:,} lb a pig, about 3.5 lb of feed for each pound gained): "
            f"about {round(each * pigs / months / 50) * 50:,} lb a month on average, from about 3 lb a pig a day at the "
            f"start to 7 or 8 at the end. That's about {_money(each * pigs * PIG['feed_price'])} at "
            f"{_cents(PIG['feed_price'])} a pound; garden scraps, whey and pasture cut it.")
    first, last = today + timedelta(weeks=PIG_WEEKS[0]), today + timedelta(weeks=PIG_WEEKS[1])
    ready = (f"Feeder pigs bought at about 8 weeks (40 to 50 lb) reach butcher weight, about 250 lb, in about "
             f"{PIG_WEEKS[0]} to {PIG_WEEKS[1]} weeks, near 6 months old: brought home now, that's about "
             f"{first:%B} {first.day} to {last:%B} {last.day}. Book the butcher early; their slots fill months ahead.")
    if part == "feed":
        return feed
    if part == "ready":
        return ready
    return feed + " " + ready + " " + pig_cost(context, words)


STOVE_BTU_SQFT = (25, 40)  # heat a square foot of a house needs, a mild winter to a cold one


def stove_size(context, words: str = "") -> str:
    """For "what size wood stove do I need?": the stove's heat for the square feet his words say, a mild winter to a
    cold one, and the firebox it takes; a question back without a size."""
    sqft = _num(words, r"sq(?:uare)?\.?\s*(?:ft|feet|foot)")
    if not sqft:
        return ("How big is the space it heats? Like \"a wood stove for 1,500 square feet\". As a guide, a house "
                "takes about 25 BTU an hour a square foot in a mild winter, 40 in a cold one.")
    low, high = sqft * STOVE_BTU_SQFT[0], sqft * STOVE_BTU_SQFT[1]
    box = "a small stove (under 2 cubic feet of firebox)" if high <= 40_000 else (
        "a medium stove (2 to 3 cubic feet)" if high <= 75_000 else "a large stove (3 cubic feet or more)")
    return (f"For {sqft:,g} square feet: about {low:,.0f} to {high:,.0f} BTU an hour (25 a square foot in a mild "
            f"winter, 40 in a cold one), {box}. An open floor plan spreads it; closed-off rooms or poor insulation need "
            "more. Makers' square-foot ratings run high: pick by the BTU range on its EPA label, and a stove a little big "
            "burns better than one run flat out.")


WATER_LINE = "Below your frost line: water in a buried line freezes and splits it above that."


def water_line_depth() -> str:
    """Pure logic. How deep a buried water line goes: below the frost line, which his building department or water
    utility sets; the usual depths by climate, never one for his place."""
    return (WATER_LINE + " Your building department or water utility has the required depth for your county (call "
            "before you dig: 811 in the US marks buried lines for free). As a rough guide: about 12 inches in the "
            "deep south, 24 to 36 inches across the middle of the US, 42 to 60 inches in the northern states, and 6 "
            "feet or more in the coldest places. Bury it a few inches deeper than the frost line, bed it in sand with "
            "no rocks against it, slope it to drain at a frost-free hydrant, and where it comes up to a barn or coop, "
            "use a frost-free hydrant or insulate and heat-tape the exposed run.")


def well_cost(context, words: str = "") -> str:
    """A drilled well's cost for the depth his words say or a typical range; "how deep do I bury a water line?" is
    `water_line_depth` (burying, or "how deep" with a line or pipe; never "how deep should my well be?")."""
    said = str(words or "")
    if re.search(r"\b(?:bury|buried|trench)\b", said, re.I) or re.search(r"\bhow deep\b.*\b(?:line|pipe)s?\b", said,
                                                                         re.I):  # never "how deep should my well be?"
        return water_line_depth()
    depth = _num(words, r"feet|ft|foot")
    low_d, high_d = (depth, depth) if depth else WELL_DEPTH
    low = low_d * WELL_FOOT[0] + WELL_PUMP[0]
    high = high_d * WELL_FOOT[1] + WELL_PUMP[1]
    span = f"{depth:g} ft" if depth else f"a typical {WELL_DEPTH[0]} to {WELL_DEPTH[1]} ft"
    return (f"A drilled well at {span}: about {_money(WELL_FOOT[0])} to {_money(WELL_FOOT[1])} a foot drilled and cased, "
            f"plus {_money(WELL_PUMP[0])} to {_money(WELL_PUMP[1])} for the pump, wiring and pressure tank: about "
            f"{_money(low)} to {_money(high)}. Ask local drillers how deep neighbors' wells are (your state's well "
            "records often show it), and get two quotes; a solar pump lets it run off grid.")


def chickens_an_acre(context, words: str = "") -> str:
    """How many chickens an acre carries, by how they're kept."""
    return ("Free-ranging layers: about 100 to 200 an acre if you move them around it so the ground recovers (fewer "
            "keeps the grass). Broilers in a chicken tractor moved daily: a few hundred a season. In a fixed run, "
            "about 10 square feet a bird, so the run, not the acre, is the limit; a coop needs 3 to 4 square feet a "
            "bird inside.")


def _tool(fn):
    """A tool handler around one estimate that reads his words."""
    def handler(context, arguments: dict) -> str:
        """Tool: the estimate on his words."""
        return fn(context, str(arguments.get("question") or ""))
    return handler


TOOLS = (
    ("plants_for_canning", "today", plants_for_canning, "How many tomato (or bean, cucumber) plants for canning.",
     ("plants for canning", "tomatoes for canning", "plants to can")),
    ("generator_size", "power", generator_size, "What size generator his essentials need.",
     ("size generator", "generator do i need", "how big a generator")),
    ("battery_size", "power", battery_size, "How much battery storage his essentials need.",
     ("battery storage", "how big a battery", "battery bank do i need")),
    ("cords_a_winter", "power", cords_a_winter, "How much wood a wood stove burns a winter.",
     ("wood stove burn", "how much wood will i burn", "wood stove use a winter")),
    ("propane_tank", "power", propane_tank, "How long a propane tank lasts heating and running a generator.",
     ("propane tank last", "gallon propane tank", "tank of propane last")),
    ("winter_eggs", "flock", winter_eggs, "How many eggs his hens will lay in winter.",
     ("lay this winter", "eggs in winter", "winter eggs")),
    ("pig_cost", "today", pig_cost, "What raising a pig costs, and the meat a pound.",
     ("cost to raise a pig", "raise a pig", "raising pigs cost")),
    ("pig_plan", "today", lambda c, w: pig_plan(c, w, "feed" if re.search(r"\bfeed\b", w or "", re.I) else
                                                "ready" if re.search(r"\bready\b|\bbutcher\b", w or "", re.I) else "all"),
     "Raising feeder pigs: the feed they eat, how long until they're butcher weight, and the cost.",
     ("raise pigs", "feed will pigs eat", "pigs ready", "pigs eat")),
    ("stove_size", "power", stove_size, "What size wood stove heats his square feet.",
     ("size wood stove", "wood stove do i need", "how big a wood stove")),
    ("well_cost", "today", well_cost, "What drilling a well costs, and how deep a water line is buried.",
     ("cost to drill a well", "well cost", "drill a well")),
    ("chickens_an_acre", "flock", chickens_an_acre, "How many chickens an acre carries.",
     ("chickens on an acre", "chickens per acre", "chickens an acre")),
)


def register_estimate_actions(registry) -> None:
    """Registers the sixth sweep's estimates (`TOOLS`): read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, domain, fn, description, phrases in TOOLS:
        registry.register(AssistantAction(name=name, domain=domain, description=description, parameters=words,
                                          handler=_tool(fn), prompt_arg="question", trigger_phrases=phrases))
