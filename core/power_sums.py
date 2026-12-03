"""
core.power_sums
=================

Off-grid power's everyday sizing said in his words, in code (an off-grid sweep, 2026-12-02: each went to the model):

- **A battery's runtime** (`battery_run`): the hours a battery of so many amp-hours (at 12 V unless said) runs a load
  of so many watts, through an inverter at about 90% for AC loads, at the usable share for its chemistry (lithium
  iron phosphate about 90%, lead-acid 50% so it lasts).
- **A charge controller** (`charge_controller`): an MPPT controller's amps for so many watts of panels at the
  battery's voltage (watts over volts, plus 25% for cold, bright days), at 12, 24 and 48 V when the bank's voltage
  isn't said.
- **An inverter** (`inverter_size`): the running watts of the loads said plus 25%, and the starting surge a motor
  takes (about three times its running watts); asked for the loads when there are none.
- **A battery bank's amp-hours** (`amp_hours_needed`): a day's watt-hours (or kWh) said, over the battery's voltage
  and its usable share, for the days of autonomy said (1 unless said).
- **A panel for a battery** (`panel_for_battery`): the panel watts that refill a battery's usable charge in one
  sunny day (`SUN_HOURS` at `PANEL_DERATE`), and in two; lithium taken and said so unless lead-acid is said.
- **Other sources and a battery's life** (a sweep, 2026-12-02): a creek's micro hydro (`micro_hydro`: head times
  flow over 10, in watts), a small wind turbine's month at its site's average wind (`wind_power`, `WIND_FACTOR`), and
  a deep-cycle battery's years and cycles by its kind (`battery_life`).

Figures are the usual rules of thumb, said as such. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

INVERTER_EFF = 0.9
USABLE = {"lithium": 0.9, "lead": 0.5}
MOTOR_SURGE = 3


def _clean(words: str) -> str:
    """Pure logic. His words with thousands commas dropped."""
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", str(words or ""))


def _volts(said: str) -> Optional[float]:
    """Pure logic. The battery's voltage his words give ("24 volt", "48v", a 6 V golf-cart battery, a 12.8 V lithium
    one as 12), or None."""
    # "12.8v" is a 12 V lithium battery, never 8 V (the review, 2026-12-02)
    found = re.search(r"(?<![\d.])(6|8|12|24|36|48)(?:\.\d)?\s*-?\s*(?:v|volts?)\b", said, re.I)
    return float(found.group(1)) if found else None


_COUNT_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10,
                "twelve": 12}
_COUNT = r"(?:\b(\d+|a|an|one|two|three|four|five|six|eight|ten|twelve)(?:\s+x?\s*|\s*x\s*))?"


def _count(word: Optional[str]) -> int:
    """Pure logic. A count as said ("3", "three", "a"), 1 when none."""
    if not word:
        return 1
    return _COUNT_WORDS.get(word.lower()) or int(word)


def _loads(said: str) -> float:
    """Pure logic. The watts of every load his words name, each times its count ("a 50 watt light and a 100 watt tv"
    is 150, "3 50w lights" 150), never a panel's watts or a kilowatt-hour (the review, 2026-12-02: only the first
    load had been counted)."""
    total = 0.0
    for m in re.finditer(_COUNT + r"(\d+(?:\.\d+)?)\s*-?\s*(kw|kilowatts?|w|watts?)\b(?!\s*(?:of\s+)?(?:solar\s+)?"
                         r"panels?)(?!\s*(?:of\s+)?solar\b)", said, re.I):
        watts = float(m.group(2)) * (1000 if m.group(3).lower().startswith("k") else 1)
        total += watts * _count(m.group(1))
    return total


_PAST = re.compile(r"\b(?:did|has been|have been|had|was|were|yesterday|last night|ran|lasted)\b", re.I)


def _chemistry(said: str) -> str:
    """Pure logic. "lead" for lead-acid, AGM, gel, flooded or deep-cycle batteries (unless lithium is said too),
    else "lithium"."""
    # "deep cycle" alone is usually lead-acid (the review, 2026-12-02)
    return "lead" if re.search(r"\b(?:lead|agm|gel|flooded|deep[- ]cycle|golf cart|wet cell)\b", said, re.I) and not \
        re.search(r"\b(?:lithium|lifepo4?)\b", said, re.I) else \
        "lithium"


def _appliances(context, said: str) -> list:
    """The appliances his words name, as load rows with `mine` and `draw` (the watts a battery feeds): his own loads
    first, else the typical homestead's and the common ones (core/power_picture); an appliance a thermostat cycles (a
    fridge, a freezer, a waterer) at its day's average, anything else at its running watts (a space heater runs at
    1,500 W while it's on: the review); one his words gave watts for ("a 50 watt light") left to those watts."""
    from core import power_picture

    if getattr(context, "config", None) is not None:
        rows, mine = power_picture.loads(context)
    else:
        rows, mine = power_picture.typical_rows(), False
    picked = [dict(r, mine=mine) for r in power_picture.loads_named(rows, said)]
    have = {r["name"].split()[-1].lower() for r in picked}
    picked += [dict(r, mine=False) for r in power_picture.loads_named(power_picture.common_rows(), said)
               if r["name"].split()[-1].lower() not in have]
    stated = {w.rstrip("s") for pair in re.findall(r"\b\d+(?:\.\d+)?\s*-?\s*(?:w|watts?)\s+([a-z]+)(?:\s+([a-z]+))?",
                                                  said.lower()) for w in pair if w}  # "a 50 watt light", "100 w led bulb"
    picked = [r for r in picked if r["name"].split()[-1].lower().rstrip("s") not in stated]
    for r in picked:
        r["cycles"] = power_picture.cycles(r["name"])
        r["draw"] = r["kwh_day"] * 1000 / 24 if r["cycles"] and r["kwh_day"] > 0 else float(r["watts"])
    return [r for r in picked if r["draw"] > 0]


def battery_run(context, words: str = "") -> Optional[str]:
    """For "how long will a 100ah battery run a 50 watt light?": the hours (see the module's opening), every load
    named summed (`_loads`), with any appliance named added (`_appliances`: "a 100ah battery run a fridge and a
    freezer", a sweep 2026-12-02; a cycling one at its day's average, anything else at its running watts, and the
    current a 12 V battery can't give said); None without the amp-hours and a load, or for a run that's past ("how
    long did it run yesterday": what happened, never a sum)."""
    said = _clean(words)
    if _PAST.search(said):
        return None
    ah = re.search(r"\b(\d+(?:\.\d+)?)\s*-?\s*(?:ah|amp ?hours?|amp-hours?)\b", said, re.I)
    if not ah:
        return None
    named = _appliances(context, said)
    stated = _loads(said) or 0
    load = stated + sum(r["draw"] for r in named)
    if load <= 0:
        return None
    count = re.search(r"\b(\d+|two|three|four|six|eight)\s+(?:[\w-]+\s+){0,4}?batteries\b", said, re.I)
    n = ({"two": 2, "three": 3, "four": 4, "six": 6, "eight": 8}.get(count.group(1).lower()) or int(count.group(1))
         if count else 1)
    volts = _volts(said) or 12.0
    kind = _chemistry(said)
    dc = re.search(r"\b(?:dc|12 ?v (?:light|fan|fridge|pump)|usb)\b", said, re.I)
    eff = 1.0 if dc else INVERTER_EFF
    stored = float(ah.group(1)) * n * volts
    usable = stored * USABLE[kind] * eff
    hours = usable / load
    bank = (f"{n} x {float(ah.group(1)):g} Ah batteries" if n > 1 else f"A {float(ah.group(1)):g} Ah battery")
    chem = ("lithium (LiFePO4), about 90% usable" if kind == "lithium"
            else "lead-acid, 50% used so it lasts")
    through = "" if dc else ", through an inverter at about 90%"
    span = f"{hours:,.1f} hours" if hours < 48 else f"{hours:,.0f} hours ({hours / 24:,.1f} days)"
    assumed = [what for what, given in (("the voltage", _volts(said)), ("lead-acid", kind == "lead"))
               if not given]
    tail = f" (I took 12 V and lithium; say {' or '.join(assumed)} if yours differs.)" if len(assumed) == 2 else (
        " (I took 12 V; say the voltage if yours differs.)" if "the voltage" in assumed and kind == "lead" else "")
    parts = []
    for r in named:
        typical = "" if r.get("mine") else ", a typical one"
        if r["cycles"]:
            parts.append(f"the {r['name']} at its average of about {r['draw']:.0f} W ({r['kwh_day']:g} kWh a day"
                         f"{typical}; the inverter still carries its {r['watts']:g} W running and its start-up surge)")
        else:
            use = (f", about {hours / r['hours']:.1f} days at its {r['hours']:g} hours a day" if 0 < r["hours"] < 20
                   and len(named) == 1 and not stated and hours / r["hours"] >= 1 else "")
            parts.append(f"the {r['name']} at its {r['draw']:.0f} W while it runs{typical}{use}")
    if stated:
        parts.append(f"{stated:g} W")
    what = " and ".join(parts) if parts else f"{load:g} W"
    out = (f"{bank} at {volts:g} V hold{'s' if n == 1 else ''} {stored:,.0f} Wh; as {chem}{through}: about {span} "
           f"for {what}.{tail}")
    running = stated + sum(float(r["watts"]) for r in named)
    amps = running / volts / (1.0 if dc else INVERTER_EFF)
    if amps > 100 * n:  # past what a battery's BMS gives (the review: a space heater on a 100 Ah 12 V battery)
        out += (f" At {running:,.0f} W that pulls about {amps:,.0f} A from a {volts:g} V bank, more than most batteries "
                "of that size can give: a bigger, higher-voltage bank or a generator for it.")
    return out


SUN_HOURS = 4.0  # a usual day's full-sun hours, the year round in much of the US (NREL's maps give his own)
PANEL_DERATE = 0.75  # a panel's real output against its rating: heat, angle, wiring, the controller


def panel_for_battery(context, words: str = "") -> Optional[str]:
    """For "what size solar panel to charge a 100ah battery?": the panel watts that refill its usable charge (lead
    50%, lithium 90%) in one day of `SUN_HOURS` at `PANEL_DERATE`, and the smaller one that does it in two; None
    without the amp-hours (or 0 of them) asked for with a typical one's range (a sweep, 2026-12-02: it went to the
    model, or to the house's own panels)."""
    said = _clean(words)
    ah = re.search(r"\b(\d+(?:\.\d+)?)\s*-?\s*(?:ah|amp ?hours?|amp-hours?)\b", said, re.I)
    volts = _volts(said) or 12.0
    if not ah or float(ah.group(1)) <= 0:
        return ("How big is the battery? Its amp-hours and volts, like \"a 100Ah 12V battery\"; a typical 100Ah 12 V "
                "one takes about 200 W of panel (lead-acid) to 400 W (lithium) to refill in a sunny day.")
    kind = _chemistry(said)
    wh = float(ah.group(1)) * volts * USABLE[kind]
    one_day = wh / (SUN_HOURS * PANEL_DERATE)
    size = lambda w: max(50, math.ceil(w / 50) * 50)  # noqa: E731  panels come in about 50 W steps
    chem = "lithium, about 90% used" if kind == "lithium" else "lead-acid, used to half"
    return (f"A {float(ah.group(1)):g} Ah {volts:g} V battery ({chem}) holds about {wh:,.0f} Wh to refill: about "
            f"{size(one_day):,} W of panel refills it in one sunny day ({SUN_HOURS:g} full-sun hours, panels giving about "
            f"{PANEL_DERATE:.0%} of their rating), about {size(one_day / 2):,} W in two. Add a charge controller "
            "between them (ask \"what size charge controller for ...\"); short winter days take more."
            + ("" if re.search(r"\b(?:lithium|lifepo4?|lead|agm|flooded|gel|wet cell|golf cart|deep[- ]cycle)\b", said,
                         re.I)
               else " (I took lithium; say lead-acid if yours is, and it's about half that.)"))


def charge_controller(context, words: str = "") -> Optional[str]:
    """For "what size charge controller for 1200 watts of panels?": an MPPT controller's amps at the bank's voltage
    (watts over volts plus 25%), at 12, 24 and 48 V when it isn't said, the panels counted ("four 300 watt
    panels" is 1,200 W) and past 200 A said as more than one controller; None without the panels' watts."""
    said = _clean(words)
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*(kw|kilowatts?|w|watts?)\b", said, re.I)
    if not found:
        return None
    watts = float(found.group(1)) * (1000 if found.group(2).lower().startswith("k") else 1)
    panels = re.search(r"\b(\d+|two|three|four|five|six|eight|ten|twelve)\s*(?:x\s*)?(\d+)\s*-?\s*(?:w|watts?)\s+"
                       r"(?:solar\s+)?panels?\b", said, re.I)
    if panels:  # "four 300 watt panels", "4 x 300w panels": the count times each (the review)
        watts = _count(panels.group(1)) * float(panels.group(2))
    volts = _volts(said)
    sizes = [volts] if volts else [12.0, 24.0, 48.0]
    parts = []
    for v in sizes:
        amps = watts / v * 1.25
        if amps > 200:
            parts.append(f"{v:g} V: {amps:,.0f} A (more than one controller, each on its own share of the panels)")
            continue
        size = _next_size(amps)
        parts.append(f"{v:g} V: {amps:,.0f} A ({'an' if str(size).startswith('8') else 'a'} {size} A controller)")
    return (f"For {watts:,.0f} W of panels, an MPPT controller sized at the panels' watts over the battery's volts plus "
            "25%: " + "; ".join(parts) + ". Check its PV input voltage too: the panels' open-circuit voltage in "
            "series, raised for your coldest morning, must stay under the controller's limit. A higher battery voltage "
            "means a smaller controller and thinner wire.")


def _next_size(amps: float) -> int:
    """Pure logic. The next common controller size up from so many amps."""
    return next((s for s in (10, 20, 30, 40, 50, 60, 80, 100, 150, 200) if s >= amps), math.ceil(amps / 50) * 50)


def inverter_size(context, words: str = "") -> str:
    """For "what size inverter do I need for 1500 watts?": the running watts said (every load and its count, never
    the panels', `_loads`) plus 25%, and the surge a motor (a well pump, a fridge, a compressor) takes; asks for the
    loads when no watts are said."""
    said = _clean(words)
    running = _loads(said)
    if not running:
        return ("What will it run at once? Add up the running watts of what's on together (on the labels, or ask me "
                "\"how many watts does a fridge use?\"), then add 25%; a pump, fridge or compressor also needs about "
                "three times its running watts for a moment to start. Pure sine wave for anything with a motor or "
                "electronics.")
    size = running * 1.25
    motor = re.search(r"\b(?:well pump|pump|fridge|refrigerator|freezer|compressor|motor|saw|ac|air conditioner)\b",
                      said, re.I)
    surge = (f" The motor ({motor.group(0)}) needs about {MOTOR_SURGE} times its running watts for a moment to start: "
             "pick one whose surge rating covers that.") if motor else ""
    return (f"For {running:,.0f} W running at once: about a {size:,.0f} W inverter (25% over), pure sine wave."
            f"{surge} At 12 V, much past 2,000 to 3,000 W the cables get very heavy: 24 or 48 V is better there.")


def amp_hours_needed(context, words: str = "") -> str:
    """For "how many amp hours do I need for 3 kWh a day?": the bank's amp-hours at its voltage (12 V unless said),
    for the days said (1 unless said), at its chemistry's usable share, through an inverter unless the loads are DC;
    a week's use made a day's, a load's watts times its hours read as its watt-hours; asks for the day's use when none
    is said."""
    said = _clean(words)
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*(kwh|kilowatt ?hours?|wh|watt ?hours?)\b", said, re.I)
    load_hours = re.search(r"\b(\d+(?:\.\d+)?)\s*-?\s*(?:w|watts?)\b[^?]{0,30}?\b(\d+(?:\.\d+)?)\s*hours?\b", said,
                           re.I)
    if not found and load_hours:  # "a 500 watt load for 10 hours": its watt-hours
        found = re.search(r"(.*)", f"{float(load_hours.group(1)) * float(load_hours.group(2)):g} wh")
        found = re.search(r"\b(\d+(?:\.\d+)?)\s*(wh)\b", found.group(1))
    if not found:
        return ("How much do you use a day, in kWh or watt-hours? Add up each thing's watts times its hours (or "
                "ask me about one, like \"how many watts does a freezer use?\"), then I'll size the bank: the day's "
                "watt-hours over the battery's volts, over its usable share (about 90% lithium, 50% lead-acid).")
    wh = float(found.group(1)) * (1000 if found.group(2).lower().startswith("k") else 1)
    if re.search(r"\b(?:a|per|each|every) week\b|\bweekly\b", said, re.I):
        wh /= 7  # a week's use, said as a day's (the review)
    days = re.search(r"\b(\d+|two|three|four|five)\s+days?\b", said, re.I)
    d = ({"two": 2, "three": 3, "four": 4, "five": 5}.get(days.group(1).lower()) or int(days.group(1))) if days else 1
    volts = _volts(said) or 12.0
    kind = _chemistry(said)
    dc = re.search(r"\bdc\b", said, re.I)
    ah = wh * d / volts / USABLE[kind] / (1.0 if dc else INVERTER_EFF)
    chem = "lithium (90% usable)" if kind == "lithium" else "lead-acid (50% used)"
    alts = "" if _volts(said) else (f" At 24 V that's {ah * 12 / 24:,.0f} Ah; at 48 V {ah * 12 / 48:,.0f} Ah.")
    return (f"{wh:,.0f} Wh a day for {d} day{'s' if d != 1 else ''}, at {volts:g} V {chem}"
            f"{', on DC' if dc else ', through an inverter'}: "
            f"about {ah:,.0f} Ah.{alts}")


_HEAD = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\s*(?:of\s*)?(?:head|drop|fall|vertical)\b|\b(?:head|drop|fall)\s*"
                   r"(?:of|is)?\s*(\d+(?:\.\d+)?)\s*(?:ft|feet|foot)\b", re.I)
_FLOW = re.compile(r"\b(\d+(?:\.\d+)?)\s*(?:gpm|gallons?\s*(?:a|per|each)\s*min(?:ute)?)\b", re.I)


def micro_hydro(context, words: str = "") -> str:
    """For "how much power can I get from my creek?" or "a micro hydro with 50 feet of head and 30 gpm": its watts
    about the feet of head times the gallons a minute over 10 (about half the water's power reaches the wire, a
    small turbine's usual), and its kWh a day running round the clock; the rule and how to measure both when his words
    give neither."""
    said = str(words or "")
    head, flow = _HEAD.search(said), _FLOW.search(said)
    measure = ("Measure the flow by timing how long the creek takes to fill a 5-gallon bucket at a narrow spot (in "
               "its driest month), and the head as the fall from the intake down to the turbine (a level and a pole, or "
               "a long hose and a pressure gauge: 1 psi is 2.31 ft). Check your state's water-rights rules first.")
    if not (head and flow):
        return ("Micro hydro makes about the feet of head (the fall) times the gallons a minute, over 10, in watts, "
                "round the clock: 50 ft of head and 30 gallons a minute is about 150 W, 3.6 kWh a day, more than most "
                "solar arrays for its cost; a few feet of fall needs a lot of water. " + measure)
    feet = float(head.group(1) or head.group(2))
    gpm = float(flow.group(1))
    watts = feet * gpm / 10
    return (f"At {feet:g} ft of head and {gpm:g} gallons a minute: about {watts:,.0f} W, {watts * 24 / 1000:.1f} kWh a "
            f"day running round the clock (about {watts * 24 * 30 / 1000:,.0f} kWh a month), at about half the water's "
            "power reaching the wire, a small turbine's usual. Use the driest month's flow, and leave water in the "
            "creek for its life. " + measure.split(". ", 1)[1])


# a small turbine's capacity factor by the site's average wind, mph (the usual small-wind figures)
WIND_FACTOR = ((8, 0.05), (10, 0.10), (12, 0.15), (99, 0.20))


def wind_power(context, words: str = "") -> str:
    """For "how much power does a wind turbine make?": a turbine's month and year at the site's average wind his words
    give (its rated watts, 1,000 W unless said, times the hours at a capacity factor by the wind: `WIND_FACTOR`), and
    what to know first (an average under about 10 mph makes little; a tower above the trees)."""
    said = str(words or "")
    rated = re.search(r"\b(\d+(?:\.\d+)?)\s*(kw|kilowatt|w|watts?)\b", said, re.I)
    watts = (float(rated.group(1)) * (1000 if rated.group(2).lower().startswith("k") else 1)) if rated else 1000.0
    speed = re.search(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:mph|miles an hour|miles per hour)\b", said, re.I)
    first = ("Wind needs a steady average: under about 10 mph a small turbine makes little, and it needs a tower 30 ft "
             "above anything within 300 ft (trees, the house). A year of an anemometer on site, or your area's wind "
             "map, tells you; in many places solar makes more for the money.")
    if not speed:
        rows = []
        for mph in (8, 10, 12):
            factor = next(f for top, f in WIND_FACTOR if mph <= top)
            rows.append(f"at a {mph} mph average about {watts * 730 * factor / 1000:,.0f} kWh a month")
        return f"A {watts:,.0f} W turbine makes " + ", ".join(rows) + ". " + first
    mph = float(speed.group(1))
    factor = next(f for top, f in WIND_FACTOR if mph <= top)
    month = watts * 730 * factor / 1000
    return (f"A {watts:,.0f} W turbine at a {mph:g} mph average makes about {month:,.0f} kWh a month, about "
            f"{month * 12:,.0f} a year (about {factor:.0%} of its rating, a small turbine's usual at that wind). " + first)


def battery_life(context, words: str = "") -> str:
    """For "how long does a deep cycle battery last?": a battery's years and cycles by its chemistry (the one his
    words name, else each), at the depth it's used to, and what makes it last."""
    said = str(words or "")
    rows = (("lithium", r"\b(?:lithium|lifepo4?|lfp)\b",
             "Lithium iron phosphate (LiFePO4): about 3,000 to 6,000 cycles at 80% depth, 10 to 15 years; keep it above "
             "freezing to charge, and never below about 10%."),
            ("agm", r"\b(?:agm|gel|sealed)\b",
             "AGM or gel: about 400 to 800 cycles at 50% depth, 4 to 7 years; never leave it low, and charge at its own "
             "voltages."),
            ("flooded", r"\b(?:flooded|wet|golf cart|lead[- ]acid|l16|6 ?v(?:olt)?)\b",
             "Flooded lead-acid (golf cart, L16): about 500 to 1,200 cycles at 50% depth, 5 to 8 years (longer for the "
             "big L16s); top up the water monthly, equalize now and then, and recharge fully each day."))
    named = [text for _name, pattern, text in rows if re.search(pattern, said, re.I)]
    tail = (" Going deeper shortens any of them (a lead-acid bank run to 80% lasts about half as many cycles), heat "
            "shortens them, and a car's starting battery isn't one: drained deep every day, it wears out in months.")
    return (" ".join(named) if named else "A deep-cycle battery's life by its kind: " + " ".join(t for *_, t in rows)) \
        + tail


def register_power_sum_actions(registry) -> None:
    """Registers battery_run, charge_controller, inverter_size, amp_hours_needed, panel_for_battery, micro_hydro,
    wind_power and battery_life (Power's): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases, ask in (
        ("battery_run", battery_run, "How long a battery of so many amp-hours runs a load of so many watts.",
         ("how long will a battery run", "battery run a"), "How many amp-hours, and how many watts does it run?"),
        ("charge_controller", charge_controller, "The MPPT charge controller's amps for so many watts of panels.",
         ("charge controller", "what size controller"), "How many watts of panels?"),
        ("inverter_size", inverter_size, "The inverter size for the loads said, with a motor's surge.",
         ("what size inverter", "inverter do i need"), ""),
        ("amp_hours_needed", amp_hours_needed, "A battery bank's amp-hours for a day's use.",
         ("how many amp hours", "amp hours do i need"), ""),
        ("panel_for_battery", panel_for_battery, "The solar panel watts that recharge a battery of so many amp-hours.",
         ("solar panel to charge", "panel for a battery"), ""),
        ("micro_hydro", micro_hydro, "The watts and kWh a day a creek's micro hydro makes from its head and flow.",
         ("micro hydro", "power from my creek"), ""),
        ("wind_power", wind_power, "What a small wind turbine makes a month at the site's average wind.",
         ("wind turbine make", "wind power"), ""),
        ("battery_life", battery_life, "How many years and cycles a deep-cycle battery lasts, by its kind.",
         ("how long does a deep cycle battery last", "battery lifespan"), ""),
    ):
        registry.register(AssistantAction(name=name, domain="power", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn, ask=ask: fn(c, str(a.get("question") or "")) or ask,
                                          prompt_arg="question", trigger_phrases=phrases))
