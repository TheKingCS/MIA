"""
core.solar_heat
=================

Hot water from the sun out of salvaged parts (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5's first build): an old water
heater's tank stripped and painted black in a glazed box (a batch heater), a black drum for a solar shower, a
radiator or old glass worked in. The heat is worked out here, never by the model:

- **The sun's heat in a day** (`SUN_KWH_M2`): on a clear day, about 6 kWh on each square metre facing the sun in
  summer and about 3 in winter (US figures, NREL's averages for a south-facing tilt; cloudy days far less).
- **What a homemade collector keeps** (`EFFICIENCY`): about 45% for a batch heater in a glazed, insulated box with
  reflectors, 30% for a bare black drum, 30% for a glazed radiator (its fins were made to shed heat, not catch it).
- **The water's rise** (`rise_f`): the heat kept over the water's weight (8.34 lb a gallon, 1 BTU a pound a degree).
- **Scalding** (`SCALD_F`): water above about 120°F burns; a batch heater can pass 140°F on a summer afternoon.

`rig_hot_water(words)` is the whole answer: the safety stops first (`STOPS`: a relief valve on any tank under
pressure and never a sealed one heated; a mixing valve against scalding; the weight on a roof; draining or
protecting it from frost; what it's never used for, like drinking water through a radiator), then what each part
he named is for, the rise in a clear summer's and winter's day for the size he said (a 40-gallon tank and about 16
square feet of glass unless said), and that a batch heater loses much of its heat overnight. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core import salvage_parts as sp

SUN_KWH_M2 = {"summer": 6.0, "winter": 3.0}  # a clear day on a south-facing tilt
EFFICIENCY = {"batch": 0.45, "drum": 0.30, "radiator": 0.30}
BTU_A_KWH = 3412.0
LB_A_GALLON = 8.34
SQFT_A_M2 = 10.764
SCALD_F = 120
START_F = 60  # cold water from a well or a tank, about
BATCH_GLASS_SQFT = 16.0  # a box about 4 by 4 ft for one 40-gallon tank, with reflectors
DRUM_SQFT = 8.0  # a 55-gallon drum lying in the sun: about 2 ft by 4 ft facing it

HEAT = re.compile(r"\b(?:solar (?:water )?heat(?:er|ing)|batch (?:water )?heater|solar shower|(?:hot|warm) water from "
                  r"the sun|heat(?:ing)? (?:my |the |some )?water with (?:the )?sun|sun to heat (?:my |the )?water|"
                  r"breadbox heater)\b", re.I)
NOT_THESE = re.compile(r"\b(?:how much (?:does|do|is|would)[^?]{0,40}\b(?:cost|run)|replace|repair|fix|broke|broken|"
                       r"leak\w*|stopped)\b", re.I)

STOPS = (
    ("pressure", "A tank on the house's water pressure keeps a temperature-and-pressure relief valve, piped down to "
                 "where its water can't hurt anyone; never seal a tank and let the sun heat it: it can burst like a "
                 "bomb."),
    ("scald", f"Sun-heated water can pass 140°F on a summer afternoon, and above {SCALD_F}°F it burns skin in "
              f"seconds: a mixing (tempering) valve after it, and test it with your hand before a child or a shower "
              f"gets it."),
    ("weight", "Water weighs about 8.3 lb a gallon: {gallons:g} gallons are about {pounds:,.0f} lb before the tank and "
               "box, so it goes on the ground or a stand built for it, never on a roof that wasn't framed for the "
               "load."),
    ("frost", "Water left in it freezes and splits the tank or the pipes: drain it before a hard frost, or build it "
              "so it drains."),
    ("glass", "Only tempered glass (a sliding door's or a storm door's, marked in a corner) faces the weather: plain "
              "window glass breaks into knife-edged shards."),
)


def rise_f(gallons: float, glass_sqft: float, season: str = "summer", kind: str = "batch") -> float:
    """Pure logic. How many °F the sun raises `gallons` of water in a clear day through `glass_sqft` of collector:
    the sun's kWh on it (`SUN_KWH_M2`), what this kind of collector keeps (`EFFICIENCY`), in BTU, over the water's
    pounds."""
    kept_btu = glass_sqft / SQFT_A_M2 * SUN_KWH_M2[season] * EFFICIENCY[kind] * BTU_A_KWH
    return kept_btu / (max(gallons, 0.1) * LB_A_GALLON)


def _number(said: str, pattern: str) -> Optional[float]:
    """Pure logic. The number just before what `pattern` matches in `said`, or None."""
    found = re.search(r"(\d+(?:\.\d+)?)\s*" + pattern, said)
    return float(found.group(1)) if found else None


def stops(parts: list[sp.Part], pressurised: bool, gallons: float = 40.0) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) these parts and this rig call for, in their order: pressure only for a
    tank on the house's pressure or a tank he named, glass only when he named glass, the rest always; the weight
    worked out for his `gallons`."""
    keys = {p.key for p in parts}
    applies = {"pressure": pressurised or "water_heater_tank" in keys, "scald": True, "weight": True, "frost": True,
               "glass": "glass_door" in keys}
    return [text.format(gallons=gallons, pounds=gallons * LB_A_GALLON) for key, text in STOPS if applies[key]]


def rig_hot_water(words: str) -> Optional[str]:
    """Pure logic. Hot water from the sun out of the parts he named, or None when his words aren't about heating
    water with the sun (`HEAT`) and making or using one (core/improvise.RIGGING, or "how do I…"), or are about a bought heater's
    cost or a repair (`NOT_THESE`): the safety stops
    first, each part's use and limits, then the rise on a clear summer's and winter's day for the tank and glass
    he said (a 40-gallon tank under about 16 sq ft of glass unless said; a drum as a solar shower), and the night's
    loss."""
    said = str(words or "")
    from core.improvise import RIGGING

    if not HEAT.search(said) or NOT_THESE.search(said) or not (
            re.search(RIGGING, said, re.I) or re.search(r"\bhow (?:do|would|can|could|should) (?:i|we)\b", said, re.I)):
        return None
    low = said.lower().replace(",", "")
    parts = sp.find(HEAT.sub(" ", said))  # "solar water heater" isn't an old water heater's tank
    keys = {p.key for p in parts}
    pressurised = bool(re.search(r"\b(?:house|well|city|mains) (?:water )?pressure|pressure tank|plumb(?:ed)? (?:it )?"
                                 r"into|on (?:the|my) (?:house|plumbing)", low))
    drum = "barrel" in keys and "water_heater_tank" not in keys
    kind = "drum" if drum else "batch"
    gallons = _number(low, r"-?\s*(?:gal(?:lon)?s?)\b") or (55.0 if drum else 40.0)
    out = ["Safety first: " + " ".join(stops(parts, pressurised, gallons))]
    glass = _number(low, r"(?:sq(?:uare)?\.? ?(?:ft|feet|foot)|square feet)\b(?: of glass)?") or \
        (DRUM_SQFT if drum else BATCH_GLASS_SQFT)
    summer, winter = rise_f(gallons, glass, "summer", kind), rise_f(gallons, glass, "winter", kind)
    if drum:
        out.append(f"A black {gallons:g}-gallon drum lying in the sun is a solar shower: on a clear summer day it "
                   f"warms about {summer:.0f}°F (from {START_F}°F to about {START_F + summer:.0f}°F); in winter "
                   f"only about {winter:.0f}°F. Glazing it in a box with the sides insulated keeps far more, and for a "
                   f"shower a smaller black container (5 gallons, or a hose coiled on a dark roof) gets hot in an "
                   f"afternoon.")
    else:
        out.append(f"A batch heater: the tank stripped of its jacket and insulation, painted flat black, in a box "
                   f"insulated on the back and sides with tempered glass on the front, facing south (north of the "
                   f"equator) and tilted about to your latitude, with shiny reflectors around it. {gallons:g} "
                   f"gallons under about {glass:g} sq ft of glass warms about {summer:.0f}°F on a clear summer day "
                   f"(from {START_F}°F to about {START_F + summer:.0f}°F) and about {winter:.0f}°F on a clear winter "
                   f"day. It loses much of that overnight: use it the same afternoon and evening, or as a "
                   f"preheater feeding a regular water heater, which then has little left to do.")
    if "radiator" in keys:
        radiator = next(p for p in sp.PARTS if p.key == "radiator")
        out.append("A radiator is a poor collector on its own: its fins were made to shed heat. Painted black in a "
                   "glazed box it helps, about two-thirds as well as a batch heater for its size, and it needs a pump "
                   "or a tank above it for the water to circulate. Never use one for " + sp._list(radiator.never_for) + ".")
    if "glass_door" in keys:
        out.append("A sliding glass door's panel is ideal glazing: tempered, big and usually double-glazed.")
    if "water_heater_tank" in keys or not keys:
        out.append("For drinking water, a tank that held only drinking water before is fine once flushed; anything "
                   "else is for washing and showers only.")
    return " ".join(out)
