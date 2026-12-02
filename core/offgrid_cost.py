"""
core.offgrid_cost
===================

"What would it cost to go fully off grid?" added up in code (a sweep, 2026-12-01: it went to the model, which can only
guess). Each part is one MIA already works out, priced at typical late-2026 figures and said as typical:

- **Power**: the panels and battery for what the house uses a day, sized by core/eng_calcs' solar array (two days
  without sun, 80% of the battery usable). The day's use comes from his words ("we use 900 kWh a month"), else his
  meter's last months (core/solar_size.house_kwh_day), else his essentials (core/power_picture.loads), said as only
  the essentials with the question that makes it the whole house's.
- **Backup**: a portable generator with a transfer switch (core/follow_on's GENERATOR), for the dark weeks.
- **Water**: a drilled well at a typical depth (core/homestead_estimates' WELL_*), with roof catchment as the
  alternative where it rains enough.
- **Heat**: a wood stove with its chimney and hearth.

A part he says he already has ("we already have a well") is left out of the total. The total runs from doing it
yourself to having it installed. "Should I get solar or a generator?" is `solar_or_generator`: both sized for his
essentials, the generator's gas a day (`GEN_KWH_A_GALLON`, `GAS_PRICE` or his own fuel price) and solar's payback at
his electric rate. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

BATTERY_KWH = {"diy": (200.0, 400.0), "installed": (700.0, 1100.0)}  # lithium iron phosphate a kWh, late 2026
STOVE_INSTALLED = (2500.0, 6000.0)  # a wood stove with its chimney and hearth, put in, late 2026
SUN_HOURS = 4.0  # much of the US gets about 4 to 5 peak sun hours a day over a year
DAYS = 2  # two days without sun, as core/solar_size sizes the essentials
_HAVE = {key: re.compile(r"\b(?:have|got|has|own)\b(?P<before>.*?)\b" + names, re.I) for key, names in (
    ("well", r"(?:a|the|our|my|own|drilled|dug) well\b"),  # never "we have solar as well"
    ("heat", r"(?:wood ?stove|wood burner)"),
    ("generator", r"generator"),
    ("solar", r"(?:solar|panels)\b"),
)}
# a clause asking whether he needs it, or wishing: "do I have to have a well", "if we had a well"
_ASKING = re.compile(r"\b(?:do i|do we|does it|need|have to|if (?:i|we) had|i wish)\b", re.I)
# said of the one thing: "I don't have a well", "we have no generator", "we have a well and no generator"
_NOT = re.compile(r"\b(?:don'?t|do not|doesn'?t|does not|haven'?t|have not|hasn'?t|has not|no|not|without|never)\b",
                  re.I)
_NOT_BEFORE = re.compile(r"\b(?:no|not|without|never)\s+(?:a |an |the |any |our |my )?$", re.I)


def has(words: str) -> set:
    """Pure logic. The parts his words say he already has ("we already have a well and a wood stove" -> {"well",
    "heat"}), clause by clause; never one a clause asks about, one his "have" is denied for ("I don't have a well"),
    or one named with "no" before it ("we have a well and no generator": the well only)."""
    found = set()
    for clause in re.split(r"[,.;?!]|\bbut\b|(?=\b(?:we|i) (?:already )?(?:have|own|got)\b)", str(words or ""),
                           flags=re.I):
        if _ASKING.search(clause):
            continue
        for key, pattern in _HAVE.items():
            match = pattern.search(clause)
            if not match:
                continue
            opening = clause[:match.start()].split()[-2:]  # "I don't" / "we haven't" just before his "have"
            if _NOT.search(" ".join(opening)) or re.match(r"\s*(?:no|not)\b", match.group("before")):
                continue
            if _NOT_BEFORE.search(clause[:match.end("before")]):
                continue
            found.add(key)
    return found


def _money(value: float) -> str:
    """An amount in his currency (core/region.money), to the hundred from a thousand up: these are estimates."""
    from core.region import money

    return money(round(value, -2) if value >= 1000 else round(value)).replace(".00", "")


def _number(words: str, pattern: str) -> Optional[float]:
    """Pure logic. The number before `pattern` in his words ("900 kWh a month" -> 900.0), or None."""
    found = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*" + pattern, str(words or ""), re.I)
    return float(found.group(1).replace(",", "")) if found else None


def daily_use(context, words: str = "") -> tuple[Optional[float], str, bool]:
    """(kWh a day, where it came from, the whole house's?): his words', else his meter's, else his essentials'."""
    from core import power_picture, solar_size

    month = _number(words, r"kwh\s*(?:/|a|per|each|an?)?\s*(?:month|monthly|mo)\b")  # "1,200 kWh/month", "monthly"
    day = _number(words, r"kwh\s*(?:(?:/|a|per|each)\s*day|daily)\b")
    if day:
        return day, f"the {day:g} kWh a day you said", True
    if month:
        return round(month / 30.4, 1), f"the {month:g} kWh a month you said", True
    try:
        metered = solar_size.house_kwh_day(context)
    except Exception:  # noqa: BLE001 - no bills kept: the essentials
        log.debug("No meter figures for the off-grid cost", exc_info=True)
        metered = None
    if metered:
        months = f"{metered[1]} month{'s' if metered[1] != 1 else ''}"
        return metered[0], f"your meter's last {months} ({metered[0]:g} kWh a day)", True
    rows, mine = power_picture.loads(context)
    need = round(sum(r["kwh_day"] for r in rows), 1)
    if not need:
        return None, "", False
    whose = "your essentials" if mine else "typical homestead essentials"
    return need, f"{whose} ({need:g} kWh a day: {', '.join(r['name'] for r in rows)})", False


def say(context, words: str = "") -> str:
    """The answer (see the module's opening): each part priced, the parts he has left out, and the total; solar or a
    generator asked, that comparison (`solar_or_generator`)."""
    from core import eng_calcs
    from core.follow_on import GENERATOR, SOLAR_WATT
    from core.homestead_estimates import WELL_DEPTH, WELL_FOOT, WELL_PUMP

    words = str(words or "")
    if re.search(r"\bsolar\b[^?]*\b(?:or|vs\.?|versus|than)\b[^?]*\bgenerator\b|\bgenerator\b[^?]*\b(?:or|vs\.?|"
                 r"versus|than)\b[^?]*\bsolar\b", words, re.I):
        return solar_or_generator(context, words)  # which of the two (a sweep of decisions, 2026-12-01)
    have = has(words)
    daily, source, house = daily_use(context, words)
    sun = _number(words, r"(?:(?:peak\s*)?sun\s*hours?|hours?\s*of\s*(?:peak\s*)?sun)") or SUN_HOURS
    lines, low, high = [], 0.0, 0.0
    if "solar" in have:
        lines.append("Power: you have solar already, so it's left out; ask \"is my solar enough?\" to check it.")
    elif daily:
        try:
            sized = eng_calcs.calculate("solar_array", {"daily": f"{daily:g} kWh", "sun": f"{sun:g} h",
                                                        "days": str(DAYS)})
        except eng_calcs.CalcError as problem:
            return str(problem)
        watts = sized["values"]["array"].si
        battery = sized["values"]["battery"].si / 3.6e6
        panels = (watts * SOLAR_WATT["diy"][0], watts * SOLAR_WATT["installed"][1])
        store = (battery * BATTERY_KWH["diy"][0], battery * BATTERY_KWH["installed"][1])
        lines.append(f"Power, from {source} at {sun:g} peak sun hours: about {watts / 1000:.1f} kW of panels, "
                     f"{_money(watts * SOLAR_WATT['diy'][0])} to {_money(watts * SOLAR_WATT['diy'][1])} put up yourself "
                     f"or {_money(watts * SOLAR_WATT['installed'][0])} to {_money(panels[1])} installed; and about "
                     f"{battery:.0f} kWh of lithium iron phosphate battery for {DAYS} days without sun, "
                     f"{_money(store[0])} to {_money(battery * BATTERY_KWH['diy'][1])} yourself or "
                     f"{_money(battery * BATTERY_KWH['installed'][0])} to {_money(store[1])} installed.")
        low, high = low + panels[0] + store[0], high + panels[1] + store[1]
    else:
        lines.append("Power: tell me what the house uses (\"we use 900 kWh a month\", from your bill) and I'll size it.")
    if "generator" not in have:
        gen = (GENERATOR["portable"][0] + GENERATOR["switch"][0], GENERATOR["large"][1] + GENERATOR["switch"][1])
        lines.append(f"Backup: a generator with a transfer switch for the dark weeks, about {_money(gen[0])} to "
                     f"{_money(gen[1])}.")
        low, high = low + gen[0], high + gen[1]
    if "well" in have:
        lines.append("Water: you have a well; a solar pump keeps it running off grid.")
    else:
        well = (WELL_DEPTH[0] * WELL_FOOT[0] + WELL_PUMP[0], WELL_DEPTH[1] * WELL_FOOT[1] + WELL_PUMP[1])
        lines.append(f"Water: a drilled well at a typical {WELL_DEPTH[0]} to {WELL_DEPTH[1]} ft, about "
                     f"{_money(well[0])} to {_money(well[1])} with its pump; or roof catchment and a tank where it "
                     "rains enough (ask \"how much water can my roof catch?\").")
        low, high = low + well[0], high + well[1]
    if "heat" in have:
        lines.append("Heat: you have a wood stove; ask \"how many cords a winter?\" for its wood.")
    else:
        lines.append(f"Heat: a wood stove with its chimney and hearth, about {_money(STOVE_INSTALLED[0])} to "
                     f"{_money(STOVE_INSTALLED[1])} put in.")
        low, high = low + STOVE_INSTALLED[0], high + STOVE_INSTALLED[1]
    shallow, deep = ("", "") if "well" in have else (", a shallow well", ", a deep well")
    total = (f"All in: about {_money(low)} (doing it yourself{shallow}) to {_money(high)} (installed{deep}). "
             if high else "")
    whole = "" if house or not daily or "solar" in have else (" That's sized for the essentials only; tell me your bill's kWh a month "
                                           "and it's the whole house.")
    return ("Going off grid, at typical late-2026 prices:\n- " + "\n- ".join(lines) + "\n" + total
            + "Check what tax credits or rebates apply where you are." + whole)


GEN_KWH_A_GALLON = 7.0  # a portable gasoline generator at a moderate load: about 6 to 8 kWh a gallon
GAS_PRICE = 3.20  # a typical late-2026 gallon of gasoline, when he hasn't said his


def solar_or_generator(context, words: str = "") -> str:
    """For "should I get solar or a generator?": both sized for his essentials' kWh a day (`daily_use`): the
    generator and its switch, with its gasoline a day of running them; solar panels and battery for two sunless days,
    and what they save a year at his electric rate (core/heat_cost's, else typical), so the years to pay back; and
    which suits what."""
    from core import eng_calcs, heat_cost, person_settings
    from core.follow_on import GENERATOR, SOLAR_WATT
    from core.region import money

    daily, source, _house = daily_use(context, words)
    if not daily:
        return ("What has to run? Tell me your essentials (\"the well pump draws 1000 watts for an hour a day\") or "
                "your bill's kWh a month, and I'll size both.")
    electric = next(f for f in heat_cost.FUELS if f.id == "electric")
    rate = (heat_cost._his_price(context, electric) if context is not None else None) or electric.price
    try:
        gas = float(person_settings.get(context, "procurement.fuel_price", 0) or 0) or GAS_PRICE
    except (AttributeError, TypeError, ValueError):
        gas = GAS_PRICE
    try:
        sized = eng_calcs.calculate("solar_array", {"daily": f"{daily:g} kWh", "sun": f"{SUN_HOURS:g} h",
                                                    "days": str(DAYS)})
    except eng_calcs.CalcError as problem:
        return str(problem)
    watts = sized["values"]["array"].si
    battery = sized["values"]["battery"].si / 3.6e6
    solar = (watts * SOLAR_WATT["diy"][0] + battery * BATTERY_KWH["diy"][0],
             watts * SOLAR_WATT["installed"][1] + battery * BATTERY_KWH["installed"][1])
    gen = (GENERATOR["portable"][0] + GENERATOR["switch"][0], GENERATOR["large"][1] + GENERATOR["switch"][1])
    fuel_day = daily / GEN_KWH_A_GALLON * gas
    saved_year = daily * 365 * rate
    payback = (solar[0] / saved_year, solar[1] / saved_year) if saved_year else None
    out = (f"For {source}: a generator with a transfer switch is about {_money(gen[0])} to {_money(gen[1])}, then about "
           f"{daily / GEN_KWH_A_GALLON:.1f} gallons of gas ({_money(fuel_day)}) for each day it runs them, loud, with "
           "fuel to store and rotate. Solar for the same, about "
           f"{watts / 1000:.1f} kW of panels and {battery:.0f} kWh of battery for {DAYS} sunless days, is about "
           f"{_money(solar[0])} (yourself) to {_money(solar[1])} (installed), then nothing a day; run every day, it "
           f"saves about {_money(saved_year)} a year at {money(rate)} a kWh")
    if payback:
        out += f", paying for itself in about {payback[0]:.0f} to {payback[1]:.0f} years"
    return (out + ". A generator suits power outages a few days a year; solar suits running off grid every day, and "
            "most off-grid homesteads keep a small generator too, for the dark weeks. Typical late-2026 prices; check "
            "the tax credits where you are.")


def register_offgrid_cost_actions(registry) -> None:
    """Registers offgrid_cost (read only, his own words)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="offgrid_cost", domain="power",
        description="What going fully off grid would cost at his place: power and battery, backup, water and heat, "
                    "priced and totalled.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("cost to go off grid", "cost to go off the grid", "going off grid cost", "off grid cost")))
