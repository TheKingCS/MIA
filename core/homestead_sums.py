"""
core.homestead_sums
=====================

Three everyday homestead sums worked out in code, never from the model's memory (live sweep, 2026-11-25: each was
answered from memory, "around 2 chickens" for a dozen eggs a week among them):

- **Water to store** (`water_to_store`): one gallon a person a day, for drinking and washing (FEMA's Ready.gov and the
  Red Cross), for the days his words say ("two weeks", "3 days", "a month"; else his preparedness target,
  `prepared.target_days`, 14 unless set) and the people they say ("for 4 people", "a family of 5"; else
  `prepared.people`, 1 unless set), with what needs more.
- **Generator runtime** (`generator_runtime`): the fuel his words give ("5 gallons", "20 lb of propane": about 4.24 lb a
  gallon, core/power_ready.py) over his generator's burn rate (`prepared.generator_gph`, from its manual at the load he
  runs it), in hours and in days at his hours a day (`prepared.generator_hours`, 8 unless set). With no burn rate kept,
  where to find it and how to tell MIA, never a typical figure passed off as his.
  Its fuel an hour and running cost (`generator_use`: "how much does it cost to run a generator?", "how much
  propane does it use?") from his burn rate, its watts or a typical 5,000 watt portable's, said as such.
- **Hens for eggs** (`hens_for_eggs`): the eggs a week his words want ("a dozen eggs a week", "2 eggs a day") over a
  hen's lay: a production layer in her first year or two lays about 5 eggs a week, a Leghorn or a sex-link nearer 6,
  a heritage breed nearer 4 (land-grant extension backyard-poultry guides), then one or two more for winter's short
  days and the molt, when they lay less or stop (core/hen_laying.py).

- **Meat animals** (`meat_animals`): rabbits or meat chickens for his household (live sweep 2026-12-01: "how many
  rabbits for meat for a family of 4?" got "2-3 rabbits"). One animal is a meal for about four (a fryer rabbit dresses
  about 2.5 lb at 10 to 12 weeks, a Cornish Cross about 4 to 5 lb at 8 weeks); the meals a week his words say (one
  unless said) times the people's share of one (two people eat half of one a meal) is the year's count. Rabbits: a doe raises about 4 litters of 6 a year at a
  backyard pace (more is possible, harder on her), so the does it takes, a buck for up to ten, and a spare doe.
  Chickens: raised in batches of up to 50, with the freezer room it takes. Land-grant extension figures.
  A meat bird's feed and weeks to butcher (`broiler_raise`), for one or the birds counted.

- **Feeding a grazer** (`feed_cost`, a sweep 2026-12-03): its hay a month and a year priced by the ton and by the
  bale (`HAY_TON`, `HAY_BALE_LB`), said as hay only.
- **Hay** (`hay_needed`): for "how much hay do I need for 2 goats for the winter?" (a live sweep: "8-10 cuttings"):
  every animal he names counted (`herd_in`: "2 goats and a horse", "20 head of cattle"), pounds a head a day
  (`HAY_LB_A_DAY`: a standard goat or a sheep about 4, a mini goat 2, a horse 20, a cow 25, a donkey 8, from the usual
  1.5 to 2.5% of body weight a day; or his own rate, "4 lb a day"), the days his words say (`hay_days`; a winter is 150
  unless said), 15% more for what's wasted, in 50 lb small squares and 1,000 lb round bales.
- **When to cut hay** (`hay_cut`): the plant's stage, the dry days curing takes, and the first 3 dry days in his
  forecast (a sweep, 2026-12-01: it went to the model).

Each is a read-only tool that takes his own words (`prompt_arg`, core/tool_loop.his_words) and is said as it is
(core/tool_loop.SAID_AS_IS). Nothing is kept.
"""

from __future__ import annotations

import math
import re
from typing import Optional

GALLON_A_PERSON_A_DAY = 1.0  # FEMA (Ready.gov) and the Red Cross
EGGS_A_WEEK = {"production": 5.0, "high": 6.0, "heritage": 4.0}  # a hen in her first year or two
_NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
                 "eight": 8, "nine": 9, "ten": 10, "a couple": 2, "a couple of": 2, "half a": 0.5, "a half": 0.5}
_NUM = r"(\d+(?:\.\d+)?|a couple(?: of)?|half a|an?|one|two|three|four|five|six|seven|eight|nine|ten)"


def _number(word: str) -> float:
    """Pure logic. A number said in figures or words."""
    word = word.strip().lower()
    return float(word) if re.match(r"^\d", word) else float(_NUMBER_WORDS.get(word, 1))


def _setting(context, key: str, default: float) -> float:
    """One of his number settings, or the default."""
    try:
        from core import person_settings

        value = person_settings.get(context, key, default)
        return float(value) if value not in (None, "") else default
    except (TypeError, ValueError, AttributeError):
        return default


def days_in(words: str) -> Optional[float]:
    """Pure logic. The days his words give: "two weeks", "3 days", "72 hours", "a month" (30), "a year"; None for
    none.
    Hours only when no days, weeks or months are said.
    A rate ("a gallon a day") never cancels the hours.
    A span said ("for a week", "one week") wins over hours.
    A rate ("a gallon a day") is never the span, nor "about a day"."""
    said = str(words or "").lower()
    hours = re.search(rf"\b{_NUM}\s+hours?\b", said)
    span = re.search(r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|a couple of)\s+(?:days?|weeks?|"
                     r"months?|years?)\b|\bfortnight\b|\b(?:for|enough for|last\w*)\s+(?:a|an)\s+"
                     r"(?:day|week|month|year)\b", said)
    if hours and not span:  # "72 hours": 3 days; "a gallon a day each" is a rate, "for a week" a span (ninth review)
        return _number(hours.group(1)) / 24
    # a rate ("a gallon a day", "twice a week") is never the span: the tenth review's "we drink a gallon a day, how
    # much water for a week?" had been 1 day
    spans = [m for m in re.finditer(rf"\b{_NUM}\s+(day|week|month|year)s?\b", said)
             if not (m.group(1) in ("a", "an") and re.search(r"(?:gallons?|liters?|litres?|quarts?|cups?|times|once|"
                                                              r"twice|eggs?|hours?|each|per)\s*$", said[:m.start()]))]
    found = spans[0] if spans else None
    if not found:
        found = re.search(r"\b(?:a|one)?\s*(fortnight)\b", said)
        return 14.0 if found else None
    per = {"day": 1, "week": 7, "month": 30, "year": 365}[found.group(2)]
    return _number(found.group(1)) * per


def people_in(words: str) -> Optional[int]:
    """Pure logic. The people his words give: "for 4 people", "for 1 person", "a family of 5", "the two of us", and
    every group said added up ("2 adults and 2 kids" is 4: the sixth review); None for none.
    A total said (a family of 4, 4 people) wins over its breakdown.
    A family of 4 is the whole; "2 people and 2 kids" adds up, a breakdown with adults doesn't.
    Kids are added only with "and", "plus" or "with": "including 2 kids" is a breakdown.
    "With 2 kids" is a breakdown too."""
    said = str(words or "").lower()
    family = re.search(rf"\bfamily of\s+{_NUM}\b", said)
    if family:  # a family of 4 is the whole of it
        return max(1, int(_number(family.group(1))))
    whole = re.search(rf"\bthe\s+{_NUM}\s+of us\b", said) or re.search(rf"\b{_NUM}\s+(?:people|persons?)\b", said)
    adults = re.findall(rf"\b{_NUM}\s+(?:adults?)\b", said)
    kids = re.findall(rf"\b{_NUM}\s+(?:kids?|children|child|teens?)\b", said)
    if whole:  # "4 people, 2 adults and 2 kids" or "4 people including 2 kids" is a breakdown; "2 people and 2 kids",
        # "the 2 of us and 3 kids" add up (the ninth review)
        added = re.search(re.escape(whole.group(0)) + rf"\s*,?\s*(?:and|plus|\+)\s+{_NUM}\s+(?:kids?|children|"
                          r"child|teens?)\b", said)
        return max(1, int(_number(whole.group(1)) + (_number(added.group(1)) if added and not adults else 0)))
    groups = adults + kids
    return max(1, int(sum(_number(g) for g in groups))) if groups else None


WATER_STORED = ("Storing water long term: food-grade containers only (blue water drums, sealed jugs; never milk jugs, "
                "which leak, or anything that held chemicals), cleaned and filled from a treated tap, kept cool, dark "
                "and off concrete. Tap water stored that way is good about 6 months; rotate it, or add about 8 drops of "
                "fresh unscented bleach a gallon if it's from a well. Commercially bottled water keeps until its date. "
                "Keep a siphon or pump for a drum, and a way to treat more (bleach or a filter).")


def water_to_store(context, words: str) -> str:
    """The water to store for the days and people his words give (or his settings), at a gallon a person a day; asked
    "per day" or what one needs "a day", the day's need first and then his target's store; how to store it long term
    (`WATER_STORED`) when "how do I store" is asked (a sweep, 2026-12-03), never for an amount said long term."""
    if re.search(r"\bhow (?:do|should|can) (?:i|we)\s+store\b|\bhow long (?:does|will|can)\b[^?]*\bstored\b",
                 str(words or ""), re.I):
        return WATER_STORED
    days = days_in(words)
    a_day = re.search(r"\b(?:need|use|drink)\w*\b[^?]*\b(?:a|per|each|every) day\b|\bdaily\b", str(words or ""), re.I)
    if a_day and days == 1:  # "need a day" is a rate, never one day's store (the review)
        days = None
    target = days is None
    days = days if days is not None else _setting(context, "prepared.target_days", 14)
    said_people = people_in(words)
    people = said_people or int(_setting(context, "prepared.people", 1))
    who = f"{people} {'person' if people == 1 else 'people'}"
    whose = "" if said_people else " (if there are more of you, say how many)"
    if target and re.search(r"\b(?:a|per|each|every) day\b|\bdaily\b", str(words or ""), re.I):
        # "how much water does a family need per day?" (a sweep, 2026-12-01): a day's, then his target's store
        return (f"A gallon a person a day, FEMA's and the Red Cross's figure for drinking and washing: "
                f"{GALLON_A_PERSON_A_DAY * people:g} gallon{'' if GALLON_A_PERSON_A_DAY * people == 1 else 's'} a day "
                f"for {who}{whose}, more in hot weather and for "
                f"anyone nursing or sick, plus pets. For your {days:g}-day target that's "
                f"{GALLON_A_PERSON_A_DAY * people * days:g} gallons to store. A household uses far more with running "
                "water (about 80 gallons a person a day in the US).")
    gallons = GALLON_A_PERSON_A_DAY * people * days
    span = f"{days:g} day{'' if days == 1 else 's'}" + (" (your preparedness target)" if target else "")
    return (f"Store {gallons:g} gallon{'' if gallons == 1 else 's'}: a gallon a person a day, for {who}{whose}, for {span}. That's FEMA's and the "
            "Red Cross's figure, for drinking and washing. Store more in hot weather, for anyone nursing or sick, and "
            "for pets. Keep it in food-grade containers, sealed, in a cool dark place; replace stored tap water every "
            "6 months.")


_FUEL = re.compile(rf"\b{_NUM}\s*(gallons?|gal|lbs?|pounds?|liters?|litres?)\b(?:\s+of\s+(propane|lp|gas|gasoline|"
                   r"diesel))?", re.I)


def fuel_in(words: str) -> Optional[tuple]:
    """Pure logic. (gallons, what was said) for the fuel his words give: gallons or liters, cans of a size ("two
    5-gallon cans"), or pounds of propane (about 4.24 lb a gallon); None for none.
    Said as containers, whatever they are; one of a unit said singular ("1 gallon")."""
    from core.power_ready import PROPANE_LB_A_GALLON

    cans = re.search(rf"\b{_NUM}\s*(?:x\s*)?(\d+(?:\.\d+)?)[\s-]*(?:gallon|gal)\b", str(words or ""), re.I)
    if cans and re.match(r"\s*\d", cans.group(2)):  # "two 5-gallon cans", "2 x 5 gallon" (the sixth review)
        count, size = _number(cans.group(1)), float(cans.group(2))
        return count * size, f"{count:g} {size:g}-gallon containers ({count * size:g} gallons)"
    found = _FUEL.search(str(words or ""))
    if not found:
        return None
    amount, unit = _number(found.group(1)), found.group(2).lower()
    if unit.startswith(("lb", "pound")):
        return amount / PROPANE_LB_A_GALLON, f"{amount:g} lb of propane"
    if unit.startswith("lit"):
        return amount / 3.785, f"{amount:g} liter{'' if amount == 1 else 's'}"
    return amount, f"{amount:g} gallon{'' if amount == 1 else 's'}"  # "1 gallon", never "1 gallons" (a sweep)


# gallons an hour per kW of rating at a quarter and a half load, a portable gasoline generator's rough figures
GPH_PER_KW = (0.06, 0.1)
FUEL_KEEPS = ("Gasoline keeps about 3 to 6 months in a sealed can (ethanol blends go stale and draw water sooner); with a "
              "fuel stabilizer added when it's fresh, 1 to 2 years, and ethanol-free gas with stabilizer the longest. "
              "Diesel keeps about a year, longer with a biocide and kept full and cool. Propane doesn't go bad. Rotate "
              "stored gas into the truck or mower every few months and refill; run a generator dry or with stabilized "
              "fuel before storing it. Store fuel in approved cans, away from the house and any flame.")


GAS_ON_HAND = ("For outages, keep enough to run the generator 8 to 12 hours a day for 3 to 7 days: its gallons an "
               "hour times those hours (a mid-size portable burns about half a gallon an hour at half load, so 15 to 40 "
               "gallons). Stabilize it, rotate it into the vehicles every few months, and keep it in approved cans away "
               "from the house; many towns cap home storage at about 25 gallons, so check yours.")


FUEL_STORE = ("Storing gasoline: in approved, sealed cans filled to about 95% (it expands), in a cool, shaded, "
              "ventilated shed or detached garage, never in the house, a basement or near a pilot light, water heater "
              "or furnace. Add stabilizer when it's fresh, and label each can with the date.")
DIESEL_KEEPS = ("Diesel keeps about a year, longer with a stabilizer and a biocide, kept cool and the tank or drum full "
                "so it gathers less water; check for water and growth at the bottom now and then. It's a combustible, "
                "safer to store than gasoline: keep it in approved yellow cans or a proper tank, away from the house, and "
                "rotate it through the tractor or truck.")
PROPANE_KEEPS = ("Propane doesn't go bad. Store cylinders outside, upright, with the valve closed and capped, in shade "
                 "and away from doors and windows; never in the house, a basement or an attached garage. A 20 lb "
                 "cylinder runs a typical portable generator about 5 to 10 hours at half load (propane gives about 10% "
                 "less power than gasoline in a dual-fuel set); ask \"how long will my generator run on a 20 lb tank\" "
                 "with your burn rate set for yours.")


# a typical mid-size portable when neither his words nor his settings size it; propane carries about 91,500 BTU a
# gallon to gasoline's 114,000, so it burns about 1.25 gallons for each of gasoline's
TYPICAL_KW = 5.0
PROPANE_PER_GAS = 1.25
_USE_ASK = re.compile(r"\b(?:cost|costs)\b[^?]*\b(?:run|running|operate)\b[^?]*\bgenerator\b|\bgenerator\b[^?]*\b(?:cost|"
                      r"costs)\b[^?]*\b(?:run|running|an hour|a day|per hour|per day)\b|\bhow much (?:gas|gasoline|fuel|"
                      r"propane)\b[^?]*\b(?:use|uses|burn|burns)\b[^?]*\bgenerator\b|\bhow much (?:gas|gasoline|fuel|"
                      r"propane)\b[^?]*\bgenerator\b[^?]*\b(?:use|uses|burn|burns)\b|\bgenerator\b[^?]*\b(?:use|uses|"
                      r"burn|burns)\b[^?]*\b(?:an|a|per) (?:hour|day)\b", re.I)


def generator_use(context, words: str) -> str:
    """For "how much does it cost to run a generator?" or "how much propane does a generator use?": its fuel an hour
    (its watts in his words at half load, `GPH_PER_KW`, else his kept burn rate, else a typical 5,000 watt portable's,
    said as such) and a day at his hours (`prepared.generator_hours`, 8 unless set); on propane in pounds (about
    `PROPANE_PER_GAS` gallons for each of gasoline's) and how long a 20 lb cylinder lasts, else gasoline's cost at his
    fuel price (`procurement.fuel_price`) or a typical late-2026 US gallon (core/offgrid_cost.GAS_PRICE, US dollars
    written as such outside the US)."""
    from core.buying_prices import _m, _where
    from core.offgrid_cost import GAS_PRICE
    from core.power_ready import PROPANE_LB_A_GALLON
    from core.region import money

    said = str(words or "")
    kept = _setting(context, "prepared.generator_gph", 0) or None
    rated = re.search(r"\b(\d[\d,]*)\s*-?\s*(?:watts?|w)\b", said, re.I)
    kw = float(rated.group(1).replace(",", "")) / 1000 if rated else 0
    if kept and not 0.5 <= kw <= 30:  # a size he names is that generator, not his kept one's rate (the review)
        who, gph, aside = "your generator", kept, " (the rate you told me)"
    elif 0.5 <= kw <= 30:
        gph = kw * GPH_PER_KW[1]
        who = f"a {kw * 1000:,.0f} watt generator at half load"
        aside = " (an estimate from its size; its manual's rate is the real one)"
    else:
        gph = TYPICAL_KW * GPH_PER_KW[1]
        who = f"a typical {TYPICAL_KW * 1000:,.0f} watt portable at half load"
        aside = " (say its watts, or tell me its rate: \"my generator burns half a gallon an hour\")"
    a_day = _setting(context, "prepared.generator_hours", 8) or 8
    if re.search(r"\bpropane\b", said, re.I):
        lb = gph * PROPANE_PER_GAS * PROPANE_LB_A_GALLON
        return (f"On propane, {who} burns about {lb:.1f} lb an hour{aside}: a 20 lb cylinder lasts "
                f"about {20 / lb:.0f} hours, and {a_day:g} hours a day takes about {lb * a_day:.0f} lb (a 20 lb cylinder "
                f"every {20 / (lb * a_day):.1f} days). Propane gives about 10% less power than gasoline in a dual-fuel "
                "set. Run it outside, 20 feet from the house.")
    try:
        from core import person_settings

        mine = float(person_settings.get(context, "procurement.fuel_price", 0) or 0)
    except (AttributeError, TypeError, ValueError):
        mine = 0.0
    if mine:
        priced = f"at your {money(mine, ',.2f')} a gallon"
        hour, day = money(gph * mine, ",.2f"), money(gph * mine * a_day, ",.2f")
    else:
        priced = f"at about {_m(context, GAS_PRICE)} a gallon ({_where(context)})"
        hour, day = _m(context, round(gph * GAS_PRICE, 2)), _m(context, round(gph * GAS_PRICE * a_day, 2))
    return (f"Running {who}, about {gph:.2g} gallons of gasoline an hour{aside}: about {hour} an hour {priced}, {day} "
            f"for {a_day:g} hours a day "
            f"({gph * a_day:.1f} gallons). A lighter load burns less, a full one about half again more; an inverter "
            "model idles down and saves the most. Run it outside, 20 feet from the house.")


# the freezer and the fridge kept cold on a generator in an outage (a whole-turn sweep, 2026-12-03: it went to the model)
FREEZER_ON_GENERATOR = (
    "You don't need to run it nonstop for the freezer: a full freezer kept shut holds about 48 hours (24 half full) and "
    "a fridge about 4. Run the generator 1 to 2 hours, two or three times a day, with the freezer and fridge plugged "
    "in (and the well pump, if you need water then); a portable on its own tank does that for 2 to 4 days. A "
    "thermometer in each tells you: the freezer at 0 F, the fridge under 40 F. Never run the generator indoors, in "
    "the garage or near a window: carbon monoxide.")


def generator_runtime(context, words: str) -> str:
    """How long his generator runs on the fuel his words give, at his burn rate (or how to tell MIA his rate, with
    the usual tank's hours); "how long does gasoline last?" is how long stored fuel keeps (`FUEL_KEEPS`), how to store
    it its practice too (`FUEL_STORE`), how much to keep on hand its own (`GAS_ON_HAND`, never a truck's tank or
    winter's heat), and diesel and propane theirs (`DIESEL_KEEPS`, `PROPANE_KEEPS`: the review, 2026-12-02); with no
    burn rate kept, a rough figure from its size when his words give its watts (`GPH_PER_KW`). Its fuel an hour or
    its running cost is `generator_use`'s; how long to run it for the freezer is `FREEZER_ON_GENERATOR`."""
    said = str(words or "")
    if re.search(r"\b(?:freezer|fridge|refrigerator|food (?:cold|frozen))\b", said, re.I) and not fuel_in(words):
        return FREEZER_ON_GENERATOR  # how long to run it for the cold (`FREEZER_ON_GENERATOR`, a sweep, 2026-12-03)
    if _USE_ASK.search(said) and not fuel_in(words):
        return generator_use(context, words)  # its fuel an hour and its cost (a sweep, 2026-12-02)
    if re.search(r"\bpropane\b", said, re.I) and not fuel_in(words):
        return PROPANE_KEEPS  # a cylinder, never a gas generator's own tank (the review)
    if re.search(r"\bdiesel\b", said, re.I) and re.search(r"\b(?:how much|store|keep|on hand)\b", said, re.I) and \
            not fuel_in(words):
        return DIESEL_KEEPS
    if re.search(r"\b(?:how much|how many gallons)\b[^?]*\b(?:gas|gasoline|fuel)\b[^?]*\b(?:should (?:i|we)|on hand|"
                 r"stock ?pile)\b", said, re.I) and not re.search(r"\b(?:winter|heat\w*|truck|car|tractor|mower)\b", said,
                                                                  re.I):
        return GAS_ON_HAND
    if re.search(r"\b(?:how (?:do|should|can) (?:i|we) store|storing)\b[^?]*\b(?:gas|gasoline|fuel)\b", said, re.I):
        return FUEL_STORE + " " + FUEL_KEEPS
    if (re.search(r"\bhow long (?:does|do|will|can|is)\b[^?]*\b(?:gas|gasoline|diesel|fuel|petrol)\b[^?]*\b(?:last|"
                  r"keep|good|stay good|go bad|store)\b", said, re.I)
            or re.search(r"\bstor(?:e|ing|age)\b[^?]*\b(?:gas|gasoline|diesel|fuel|petrol)\b", said, re.I)) and \
            not re.search(r"\b(?:generator|run|runs|running|tank of)\b", said, re.I):
        return FUEL_KEEPS
    fuel = fuel_in(words)
    if fuel is None:
        return ("How much fuel? Say it in gallons, or pounds of propane, like \"5 gallons\". As a rule, a portable "
                "generator runs about 8 to 12 hours on its own tank at half load, less near full.")
    gallons, said = fuel
    gph = _setting(context, "prepared.generator_gph", 0) or None
    rated = re.search(r"\b(\d[\d,]*)\s*-?\s*(?:watts?|w)\b", str(words or ""), re.I)
    kw = float(rated.group(1).replace(",", "")) / 1000 if rated else 0
    if gph is None and 0.5 <= kw <= 30:
        # its size gives a rough burn (a sweep's review, 2026-12-02: "a 2000 watt generator ... on a gallon" was
        # answered with no figure at all): about GPH_PER_KW at a quarter and a half load
        light, half = kw * GPH_PER_KW[0], kw * GPH_PER_KW[1]
        return (f"Roughly {gallons / half:.1f} to {gallons / light:.1f} hours on {said} for a {kw * 1000:,.0f} watt "
                "gasoline generator, from half load down to a quarter (an estimate from its size: an inverter model "
                "is at the long end, an open-frame one shorter, and its manual's gallons an hour is the real figure; "
                "tell me it, like \"my generator burns half a gallon an hour\", and I'll keep it). Run it outside, "
                "20 feet from the house, exhaust away from windows.")
    if gph is None:
        return (f"I need your generator's burn rate to work out {said}: its manual gives gallons an hour at a load "
                "(often at 25% and 50%). Tell me, like \"my generator burns half a gallon an hour\", and I'll keep it.")
    hours = gallons / gph
    a_day = _setting(context, "prepared.generator_hours", 8) or 8
    return (f"About {hours:.1f} hours on {said}, at the {gph:g} gallons an hour you told me: "
            f"{hours / a_day:.1f} days running it {a_day:g} hours a day. A bigger load burns faster; check the manual's "
            "rate for the load you'll run. Run it outside, 20 feet from the house, exhaust away from windows.")


_PER_WEEK = {"day": 7, "daily": 7, "week": 1, "weekly": 1, "month": 7 / 30.4, "monthly": 7 / 30.4}


def eggs_wanted(words: str) -> Optional[float]:
    """Pure logic. The eggs a week his words want: "a dozen eggs a week", "2 eggs a day", "18 eggs weekly", "a dozen
    eggs every week", and a dozen with no time said is a week's (the sixth review: its own trigger had asked back).
    A month's eggs are a week's share of them."""
    said = str(words or "").lower()
    period = r"(?:\s+(?:a|per|each|every)\s+(day|week|month)\b|\s+(daily|weekly|monthly)\b)?"  # none: a week
    found = re.search(rf"\b(?:(\d+(?:\.\d+)?|a|one|two|three|half a)\s+)?dozen(?:\s+eggs?)?{period}", said)
    if found:
        many = 12 * (_number(found.group(1)) if found.group(1) else 1)
        return many * _PER_WEEK.get(found.group(2) or found.group(3) or "", 1)
    found = re.search(rf"\b{_NUM}\s+eggs?{period}", said)
    if found and (found.group(2) or found.group(3)):
        return _number(found.group(1)) * _PER_WEEK.get(found.group(2) or found.group(3), 1)
    return None


def hens_for_eggs(context, words: str) -> str:
    """The hens it takes for the eggs a week his words want, at a hen's lay in her prime, with the winter allowance.
    The eggs a week rounded to a tenth."""
    eggs = eggs_wanted(words)
    if eggs is None:
        return "How many eggs a week (or a day) do you want? Like \"a dozen a week\"."
    eggs = round(eggs, 1)
    typical = math.ceil(eggs / EGGS_A_WEEK["production"])
    high, low = math.ceil(eggs / EGGS_A_WEEK["high"]), math.ceil(eggs / EGGS_A_WEEK["heritage"])
    return (f"For {eggs:g} eggs a week, about {typical} hens: a laying hen in her first year or two lays about 5 a week "
            f"({high} would do it with Leghorns or sex-links, near 6 a week; heritage breeds, near 4, take {low}). Keep "
            "one or two more for winter's short days and the molt, when they lay less or stop, and expect each hen to "
            "lay a bit less every year after her second. Your own egg log shows what yours actually lay.")


RABBIT_LITTERS_A_YEAR, RABBIT_KITS_RAISED = 4, 6  # a backyard pace; extension guides give 4 to 6 litters of 6 to 8
RABBIT_DRESSED_LB, BROILER_DRESSED_LB = 2.5, 4.5
PEOPLE_A_MEAL = 4  # one fryer or one meat bird is a meal for about four


def meals_a_week(words: str) -> float:
    """Pure logic. The meals a week his words want ("twice a week", "3 meals a week", "once a month"), else 1."""
    said = str(words or "").lower()
    if re.search(r"\btwice a week\b", said):
        return 2.0
    if re.search(r"\bonce a month\b|\ba meal a month\b", said):
        return 12 / 52
    found = re.search(rf"\b{_NUM}\s+(?:meals?|times|dinners?)\s+(?:a|per)\s+week\b", said)
    return max(0.25, _number(found.group(1))) if found else 1.0


# a meat bird's weeks and feed to butcher (land-grant extension broiler guides): a Cornish Cross about 2 lb of feed a
# pound gained to about 6 lb live, a slower Freedom Ranger more
BROILER_FEED_LB = {"cornish": (12, 15), "ranger": (16, 20)}


def broiler_raise(words: str) -> str:
    """Pure logic. For "how much feed does a meat chicken eat?" or "how long to raise meat chickens?": a Cornish
    Cross's and a slower bird's weeks and feed to butcher (`BROILER_FEED_LB`), for the birds his words count (one
    when none), in pounds and 50 lb bags."""
    # the birds counted, never an age ("a 6 week old broiler"); "2 dozen" is 24 (the review)
    found = re.search(r"\b(\d{1,4}|a)( dozen)? (?:meat |cornish (?:cross )?)?(?:chickens?|birds?|broilers?|cornish)\b",
                      str(words or ""), re.I)
    birds = 1
    if found:
        birds = (1 if found.group(1).lower() == "a" else int(found.group(1))) * (12 if found.group(2) else 1)
        birds = max(1, birds)
    low, high = BROILER_FEED_LB["cornish"]
    slow_low, slow_high = BROILER_FEED_LB["ranger"]
    lot = ""
    if birds > 1:
        few, many = math.ceil(birds * low / 50), math.ceil(birds * high / 50)
        bags = f"{few} bag" if few == many == 1 else f"{few} bags" if few == many else f"{few} to {many} bags"
        lot = f" For {birds}: about {birds * low:,} to {birds * high:,} lb of feed, {bags} of 50 lb, for Cornish Cross."
    return (f"A Cornish Cross reaches butcher weight, about 6 lb live and 4 to 5 lb dressed, in 7 to 9 weeks, eating "
            f"about {low} to {high} lb of feed (about 2 lb of feed a pound gained, on a 20 to 22% protein broiler "
            f"feed); a Freedom Ranger or other slower bird takes 10 to 12 weeks and about {slow_low} to {slow_high} lb, "
            "foraging more and walking better." + lot + " Past 9 weeks a Cornish Cross risks its legs and heart; "
            "book the processing date when you order the chicks.")


def meat_animals(context, words: str) -> str:
    """Rabbits or meat chickens for his household for a year: the animals a year from the meals a week and the
    people (his words, else his household, `prepared.people`), and for rabbits the breeding stock that raises them.
    "My family" with no count in his words or settings is worked for one, and he's asked how many. A meat bird's
    feed or weeks to butcher, asked "how much" or "how long" with no "how many" and no household, is
    `broiler_raise`'s (a sweep, 2026-12-02; the review)."""
    said = str(words or "").lower()
    # a feed or time question, never a household's year ("meat chickens to feed my family", the review)
    if re.search(r"\bhow (?:much|long)\b", said) and re.search(r"\b(?:feed|eat|eats|how long|weeks?)\b", said) and \
            not re.search(r"\bhow many\b|\brabbits?\b|\b(?:family|household|people|kids|us)\b", said):
        return broiler_raise(words)
    people = people_in(words) or int(_setting(context, "prepared.people", 0) or 0)
    unknown = not people and bool(re.search(r"\b(?:family|household|us|we|kids)\b", said))
    people = people or 1
    ask = (" That's for one: how many of you are there? (\"for a family of 4\")" if unknown else "")
    meals = meals_a_week(words)
    a_year = math.ceil(52 * meals * people / PEOPLE_A_MEAL)  # one feeds four: one or two of you share it
    often = {1: "once a week", 2: "twice a week"}.get(meals) or (f"{meals:g} times a week" if meals >= 1 else
                                                                 "now and then")
    who = f"{people} {'person' if people == 1 else 'people'}"
    if "rabbit" in said:
        does = max(1, math.ceil(a_year / (RABBIT_LITTERS_A_YEAR * RABBIT_KITS_RAISED)))
        bucks = math.ceil(does / 10)
        return (f"For {who} eating rabbit {often}: about {a_year} fryers a year, {a_year * RABBIT_DRESSED_LB:g} lb "
                f"dressed (a fryer is about 2.5 lb at 10 to 12 weeks, a meal for about four). That takes {does} "
                f"{'doe' if does == 1 else 'does'} and {bucks} {'buck' if bucks == 1 else 'bucks'}: a meat doe "
                f"(New Zealand or Californian) raises about {RABBIT_LITTERS_A_YEAR} litters of "
                f"{RABBIT_KITS_RAISED} a year at an easy pace. Keep one more doe than that, for a missed breeding or "
                "a poor mother. Each needs her own cage or hutch, about 30 by 36 inches, plus grow-out space for the "
                "litters." + ask)
    if re.search(r"\b(?:chickens?|broilers?|meat birds?|cornish)\b", said):
        batches = max(1, math.ceil(a_year / 50))  # up to 50 a batch, a backyard brooder's
        return (f"For {who} eating chicken {often}: about {a_year} meat birds a year, {a_year * BROILER_DRESSED_LB:g} lb "
                f"dressed (a Cornish Cross is about 4 to 5 lb at 8 weeks, a meal for about four). Raise them in "
                f"{batches} {'batch' if batches == 1 else 'batches'} of about {math.ceil(a_year / batches)}"
                f"{', spring and fall' if batches == 2 else ', a few weeks apart from spring to fall' if batches > 2 else ''}"
                f", and plan the freezer: about {a_year * BROILER_DRESSED_LB / 25:.0f} cubic feet for the "
                "year's birds (25 lb a cubic foot). Slower breeds (Freedom Rangers) take 10 to 12 weeks and forage "
                "more." + ask)
    return "Rabbits or meat chickens? Tell me which, like \"how many rabbits for meat for a family of 4?\"."


HAY_LB_A_DAY = {"mini goat": 2.0, "pygmy goat": 2.0, "nigerian dwarf": 2.0, "goat": 4.0, "sheep": 4.0, "alpaca": 3.0,
                "llama": 6.0, "donkey": 8.0, "horse": 20.0, "pony": 12.0, "cow": 25.0, "steer": 25.0, "cattle": 25.0,
                "rabbit": 0.3}
_HAY_SAID = {"mini goat": r"mini goats?", "pygmy goat": r"pygmy goats?", "nigerian dwarf": r"nigerian dwarfs?(?: goats?)?",
             "goat": r"goats?", "sheep": r"sheep|ewes?|lambs?", "alpaca": r"alpacas?", "llama": r"llamas?",
             "donkey": r"donkeys?", "horse": r"horses?", "pony": r"pon(?:y|ies)", "cow": r"cows?",
             "steer": r"steers?", "cattle": r"(?:head of )?cattle|head", "rabbit": r"rabbits?"}
_PLURAL = {"sheep": "sheep", "cattle": "head of cattle", "pony": "ponies", "nigerian dwarf": "Nigerian Dwarfs"}
WINTER_DAYS, HAY_WASTE = 150, 0.15


def herd_in(words: str) -> list:
    """Pure logic. Each kind of animal his words count, with how many: [(kind, head)] ("2 goats and a horse",
    "20 head of cattle"); a kind named with no number is one. A longer name wins ("mini goats" over "goats")."""
    said = str(words or "").lower()
    out, taken = [], []
    for kind in sorted(_HAY_SAID, key=len, reverse=True):
        for m in re.finditer(rf"(?:\b{_NUM}\s+)?\b(?:{_HAY_SAID[kind]})\b", said):
            if any(m.start() < e and s < m.end() for s, e in taken):
                continue  # already counted as a longer name
            taken.append((m.start(), m.end()))
            head = _number(m.group(1)) if m.group(1) else 1
            out.append((kind, max(1, int(head))))
    return out


def hay_days(words: str) -> tuple:
    """Pure logic. (days, said) from "for 5 months", "for 90 days", "for 6 weeks", "for a year", "half a year"; else a
    winter (`WINTER_DAYS`, said False). A rate ("4 lb a day") is never a span."""
    said = str(words or "").lower()
    if re.search(r"\bhalf a year\b|\bsix months\b", said):
        return 182, True
    if re.search(r"\b(?:a|the|one) (?:whole )?year\b|\b12 months\b", said):
        return 365, True
    found = re.search(rf"\b(?:for|over|through)\s+(?:the next\s+)?{_NUM}\s+(days?|weeks?|months?)\b", said)
    if found:
        n, unit = _number(found.group(1)), found.group(2)
        return n * (30 if unit.startswith("month") else 7 if unit.startswith("week") else 1), True
    return WINTER_DAYS, False


def hay_needed(context, words: str) -> str:
    """The hay his animals need for the days his words say: pounds a head a day by kind (or the rate he says, "4 lb a
    day", for one kind), plus waste, in bales; every kind he names counted. Asked a day ("how much hay does a cow eat
    a day?"), the day's pounds first, then a winter's."""
    said = str(words or "").lower()
    herd = herd_in(said)
    if not herd:
        return "Hay for which animals? Like \"how much hay for 2 goats for the winter?\""
    days, days_said = hay_days(said)
    rate = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:lb|lbs|pounds?)\s+(?:a|per|each)\s+day\b", said)
    parts, lb = [], 0.0
    for kind, head in herd:
        a_day = float(rate.group(1)) if rate and len(herd) == 1 else HAY_LB_A_DAY[kind]
        lb += a_day * head * days * (1 + HAY_WASTE)
        name = kind if head == 1 else _PLURAL.get(kind, kind + "s")
        parts.append(f"{head} {name} at {a_day:g} lb a day")
    note = "" if days_said else f" I counted a winter as {WINTER_DAYS} days; say yours if it runs longer."
    a_day_total = lb / (days * (1 + HAY_WASTE)) if days else 0
    lead = ""
    if re.search(r"\b(?:a|per|each|in a) day\b|\bdaily\b", said) and not rate:  # "how much hay does a cow eat a day?"
        lead = f"About {a_day_total:,.0f} lb of hay a day ({', '.join(parts)}). "
        note = ""
        days, lb = WINTER_DAYS, a_day_total * WINTER_DAYS * (1 + HAY_WASTE)
        return (lead + f"For a {WINTER_DAYS}-day winter: about {lb:,.0f} lb with {HAY_WASTE:.0%} added for what's "
                f"wasted, {lb / 50:,.0f} small square bales at 50 lb or {lb / 1000:.1f} round bales at 1,000 lb. Weigh "
                "a few of your own bales: they vary a lot.")
    return (f"For {', '.join(parts)}, for {days:g} days: about {lb:,.0f} lb of hay, with {HAY_WASTE:.0%} added for "
            f"what's wasted: {lb / 50:,.0f} small square bales at 50 lb or {lb / 1000:.1f} round bales at 1,000 lb."
            f"{note} Weigh a few of your own bales: they vary a lot.")


HAY_TON = (120, 200)  # hay bought by the ton, late 2026 (core/livestock_sums.STEER's), at the barn
HAY_BALE_LB = (0.10, 0.18)  # by the small square bale ($5 to $9 for 50 lb, core/land_sums.HAY_PRICE), a pound


def feed_cost(context, words: str) -> str:
    """For "how much does it cost to feed a goat?" (a whole-turn sweep, 2026-12-03: it went to the model): the hay his
    animals eat (`HAY_LB_A_DAY`, with `HAY_WASTE`) priced by the ton and by the small bale, a month and a year (or the
    winter, or a day and a month, when he says it; each range in one form, cents when its top is under ten), said as hay only: minerals, grain for a milker and the vet are on top."""
    from core.region import money

    said = str(words or "").lower()
    herd = herd_in(said)
    if not herd:
        return "Feed for which animals? Like \"how much does it cost to feed 2 goats?\""
    a_day = sum(HAY_LB_A_DAY[kind] * head for kind, head in herd) * (1 + HAY_WASTE)
    names = ", ".join(f"{head} {kind if head == 1 else _PLURAL.get(kind, kind + 's')}" for kind, head in herd)
    spans = ([("a winter", WINTER_DAYS)] if re.search(r"\bwinter\b", said) else
             [("a day", 1), ("a month", 30)] if re.search(r"\b(?:a|per|each) day\b|\bdaily\b", said) else
             [("a month", 30), ("a year", 365)])

    def span(low: float, high: float) -> str:
        """A range of money in one form: cents when its top is under ten (a day's hay is never "$0"), else whole."""
        if high < 10:
            return f"{money(low)} to {money(high)}"
        return f"{money(round(low), ',.0f')} to {money(round(high), ',.0f')}"

    def priced(days: float) -> str:
        """The hay for so many days, by the ton and by the bale."""
        lb = a_day * days
        return (f"about {span(lb / 2000 * HAY_TON[0], lb / 2000 * HAY_TON[1])} by the ton, "
                f"{span(lb * HAY_BALE_LB[0], lb * HAY_BALE_LB[1])} by the small bale")

    each = "; ".join(f"{label} {priced(days)} ({a_day * days:,.0f} lb)" for label, days in spans)
    return (f"Hay for {names} (about {a_day:,.0f} lb a day with {HAY_WASTE:.0%} wasted): {each}, at typical prices. "
            "That's the hay only: loose minerals, grain for a milker or a growing animal, and the vet are on top, and "
            "pasture in season cuts the hay.")


def _hay_tool(context, arguments: dict) -> str:
    """Tool hay_needed; its cost asked ("how much does it cost to feed a goat?") is `feed_cost`'s."""
    asked = str(arguments.get("question") or "")
    if re.search(r"\b(?:cost|costs|spend|price)\b", asked, re.I):
        return feed_cost(context, asked)
    return hay_needed(context, asked)


def _meat_tool(context, arguments: dict) -> str:
    """Tool meat_animals."""
    return meat_animals(context, str(arguments.get("question") or ""))


def _water_tool(context, arguments: dict) -> str:
    """Tool water_to_store."""
    return water_to_store(context, str(arguments.get("question") or ""))


def _generator_tool(context, arguments: dict) -> str:
    """Tool generator_runtime."""
    return generator_runtime(context, str(arguments.get("question") or ""))


def _hens_tool(context, arguments: dict) -> str:
    """Tool hens_for_eggs."""
    return hens_for_eggs(context, str(arguments.get("question") or ""))


def register_homestead_sum_actions(registry) -> None:
    """Registers water_to_store, generator_runtime, hens_for_eggs, meat_animals, hay_needed and hay_cut: read only, his
    own words
    (`prompt_arg`)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": ["question"]}
    registry.register(AssistantAction(
        name="water_to_store", domain="today",
        description="How much drinking water to store for a number of days and people (a gallon a person a day). "
                    "How many days of water he has now is the preparedness answer.",
        parameters=words, handler=_water_tool, prompt_arg="question",
        trigger_phrases=("water should i store", "water to store", "water do i need to store", "how much water for",
                         "gallons of water for", "water should we store", "water storage for")))
    registry.register(AssistantAction(
        name="generator_runtime", domain="power",
        description="How long his generator runs on an amount of fuel (gallons, or pounds of propane), at the burn "
                    "rate he's told MIA.",
        parameters=words, handler=_generator_tool, prompt_arg="question",
        trigger_phrases=("generator run on", "generator last on", "generator go on", "run the generator on",
                         "hours on a tank", "gallons last the generator")))
    registry.register(AssistantAction(
        name="hens_for_eggs", domain="flock",
        description="How many hens it takes for a number of eggs a week or a day.",
        parameters=words, handler=_hens_tool, prompt_arg="question",
        trigger_phrases=("chickens do i need for", "hens do i need for", "how many hens for", "how many chickens for",
                         "hens for a dozen", "chickens for a dozen", "hens to get", "chickens to get")))
    registry.register(AssistantAction(
        name="meat_animals", domain="flock",
        description="How many meat rabbits (and the does and bucks to raise them) or meat chickens a household "
                    "needs for a year.",
        parameters=words, handler=_meat_tool, prompt_arg="question",
        trigger_phrases=("rabbits for meat", "meat rabbits", "meat chickens do i need", "meat birds do i need",
                         "broilers do i need", "how many rabbits")))
    registry.register(AssistantAction(
        name="hay_needed", domain="flock",
        description="How much hay goats, sheep, horses or cattle need for a winter or a number of days or months.",
        parameters=words, handler=_hay_tool, prompt_arg="question",
        trigger_phrases=("how much hay", "bales of hay", "hay for the winter", "hay do i need")))
    registry.register(AssistantAction(
        name="hay_cut", domain="flock",
        description="When to cut hay: the plant's stage, the dry days curing takes, and the first 3 dry days in his "
                    "forecast.",
        parameters=words, handler=lambda c, a: hay_cut(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("cut hay", "cut my hay", "mow hay", "hay window", "time to cut hay")))



def hay_cut(context, words: str = "", today=None) -> str:
    """For "when should I cut hay?": the stage to cut at (grass at boot to early head, alfalfa and clover at early
    bloom), the dry days curing takes (4 for alfalfa his words name, else 3), and the first run of them in his forecast
    from today on (core/weather's card, a wet day by question_plans.is_wet), only in the haying months (April to
    September); out of season, when the first cutting comes; a forecast still loading said as that."""
    from datetime import date as _date

    from core.build_sequence import _day_name, _forecast
    from core.question_plans import is_wet

    today = today or _date.today()
    need = 4 if re.search(r"\b(?:alfalfa|lucerne|clover)\b", str(words or ""), re.I) else 3
    rule = ("Cut grass hay when the heads are just coming out (boot to early head) and alfalfa or clover at early bloom "
            "(about a tenth of the plants flowering): later is more bales but less feed. It needs about 3 dry days to "
            "cure (4 for alfalfa or heavy hay): cut in the morning once the dew is off, ted or rake to turn it, and "
            "bale when a stem snaps instead of bending, around 15 to 18% moisture. Baled too wet it molds and can heat "
            "enough to catch fire.")
    if not 4 <= today.month <= 9:
        return rule + " It isn't haying season now: the first cutting comes in late spring, when the grass heads out."
    days, _unit = _forecast(context)
    days = [d for d in days if str(d.get("date")) >= today.isoformat()]  # never a day already gone
    if not days:
        try:
            from core.weather import card

            got = card(context) or {}
        except Exception:  # noqa: BLE001 - the rule still stands
            got = {}
        if got.get("loading"):
            return rule + " Your forecast is still loading: ask me again in a minute for the dry stretch."
        return rule + " Set your town in Weather and I'll find the dry stretch in your forecast."
    run = []
    for day in days:
        if is_wet(day):
            run = []
            continue
        run.append(day)
        if len(run) == need:
            break
    if len(run) >= need:
        return rule + f" Your forecast has {need} dry days from {_day_name(str(run[0]['date']), today)}: that's your window."
    return rule + f" Your forecast ({len(days)} days) has no {need} dry days in a row yet: wait for one."
