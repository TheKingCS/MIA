"""
core.water_filter
===================

A gravity sand filter from salvage (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5): a food-grade drum or a bucket filled
with gravel and washed sand that clears cloudy water slowly, and, once a living layer has grown on the sand, takes
out much of what makes people sick. What it never does is make water safe by itself: the answer always ends in
disinfecting it. Worked out here, never by the model:

- **The layers** (`LAYERS`): from the bottom, coarse gravel round the outlet, fine gravel, then about 20 in of
  washed fine sand (a bucket has room for about 8, so it mostly clears), with about 2 in of water kept standing on it so the living layer (the "schmutzdecke") stays wet,
  and a plate with holes on top so pouring doesn't dig the sand. Charcoal from a fire helps the taste a little; it
  isn't activated carbon and takes out no chemicals.
- **How fast it runs** (`gallons_an_hour`): a slow sand filter runs about 0.1 m an hour through its sand (about
  0.04 gallons a minute a square foot); faster and it stops working. A 55-gallon drum (about 2.8 sq ft) gives about
  6 gallons an hour, a 5-gallon bucket (about 0.7 sq ft) under 2.
- **What it needs** (`DAILY_GALLONS`): about 1 gallon a person a day to drink and cook (more in heat).
- **Ripening** (`RIPEN_DAYS`): the living layer takes 2 to 3 weeks of daily use to grow; until then it only clears.

`rig_filter(words)` is the whole answer: the safety stops first (`STOPS`: disinfect everything it gives, boil or
bleach, before drinking; never water near fuel, chemicals, a road's runoff or a flooded farm, which no sand takes
out; a container that held only food; the outlet higher than the sand), the build for what he has (a drum unless he
says a bucket), how much it gives against his people's need, and the weeks it takes to ripen. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional


RATE_GPM_SQFT = 0.04  # a slow sand filter's loading, about 0.1 m an hour
DRUM_IN, BUCKET_IN = 22.5, 11.0  # inside diameters
DAILY_GALLONS = 1.0  # to drink and cook, a person a day
RIPEN_DAYS = (14, 21)
LAYERS = (
    "a tap or a pipe out at the bottom, in a bed of about 2 in of coarse gravel (washed, thumb-sized)",
    "about 2 in of fine gravel (pea-sized) on it, so the sand can't wash down",
    "about {sand} in of washed fine sand (rinsed until the water runs clear)",
    "the outlet pipe run up the outside to end just above the sand's top, so about 2 in of water always stands on it",
    "a plate or lid with small holes resting above the sand, so poured water doesn't dig it",
)

FILTER = re.compile(r"\b(?:(?:sand|gravel|charcoal|biosand|bio-sand|gravity|barrel|bucket|drum|homemade|diy|"
                    r"survival) (?:water )?filters?|filter(?:ing)? (?:the |my |some |creek |pond |rain |dirty )?water"
                    r"|water filter)\b", re.I)
MAKING = re.compile(r"\b(?:build|building|make|making|rig|use|using|could|can (?:i|we)|how (?:do|would|should) "
                    r"(?:i|we)|out of|from)\b", re.I)
NOT_THESE = re.compile(r"\b(?:replace|change|changing|cartridge|brita|berkey|whole[- ]house|fridge|refrigerator|"
                       r"buy|cost|price|reminder|remind|uv|ultraviolet|reverse osmosis|ro|softener|iron|sediment)\b",
                       re.I)  # a bought UV, RO, softener or iron filter is core/offgrid_rules' (a water sweep, 2026-12-12)

STOPS = (
    "A sand filter clears water and takes out much of what makes people sick, but never all of it: boil what it "
    "gives a full minute, or add 8 drops of plain unscented 6% bleach a gallon and wait 30 minutes, before anyone "
    "drinks it.",
    "No sand takes out fuel, farm chemicals or metals: never filter water from near a road, a dump, a mine, a "
    "sprayed field or a flood, or that smells of fuel; find other water.",
    "The drum or bucket held only food or drinking water before (food-grade, recycling number 2), never chemicals.",
)


def gallons_an_hour(diameter_in: float) -> float:
    """Pure logic. What a slow sand filter `diameter_in` across gives in an hour, run at its proper slow rate
    (`RATE_GPM_SQFT`)."""
    area_sqft = math.pi * (diameter_in / 24.0) ** 2
    return area_sqft * RATE_GPM_SQFT * 60


def rig_filter(words: str, people: int = 1) -> Optional[str]:
    """Pure logic. A gravity sand filter from what he has, or None when his words aren't about making one (`FILTER`
    and `MAKING`) or are about a bought filter, its cartridge or a reminder (`NOT_THESE`): the safety stops first
    (always disinfect after it), the layers (`LAYERS`) in a drum or a bucket (a drum unless he says a bucket; a
    bucket's 8 in of sand said to mostly clear), what
    it gives in an hour and a day against `people`'s need (or the people his words say), how long it ripens, and
    that fire charcoal is for taste, not chemicals."""
    said = str(words or "")
    if not FILTER.search(said) or not MAKING.search(said) or NOT_THESE.search(said):
        return None
    low = said.lower()
    many = re.search(r"\b(?:for|feed|serve) (\d+) (?:people|of us|persons?)\b|\bfamily of (\d+)\b", low)
    people = int(many.group(1) or many.group(2)) if many else people
    bucket = bool(re.search(r"\bbuckets?\b", low)) and not re.search(r"\b(?:drums?|barrels?)\b", low)
    what, across, sand = ("a 5-gallon bucket", BUCKET_IN, 8) if bucket else ("a 55-gallon drum", DRUM_IN, 20)
    hour = gallons_an_hour(across)
    day = hour * 24
    need = people * DAILY_GALLONS
    out = ["Safety first: " + " ".join(STOPS)]
    out.append(f"In {what}, from the bottom up: " + "; ".join(LAYERS).format(sand=sand) + ".")
    if bucket:
        out.append("A bucket only has room for about 8 in of sand, so it mostly clears the water; two buckets "
                   "stacked, or a drum, give the living layer the depth to work.")
    out.append(f"Run slowly, as it must be to work, {what} gives about {hour:.1f} gallons an hour, about {day:.0f} a "
               f"day if it's kept topped up, against about {need:g} gallon{'s' if need != 1 else ''} a day to drink "
               f"and cook for {people} {'person' if people == 1 else 'people'}. Never open the tap wider to hurry it.")
    out.append(f"It takes {RIPEN_DAYS[0] // 7} to {RIPEN_DAYS[1] // 7} weeks of daily use for the living layer on the "
               f"sand to grow: until then it only clears the water. Pour in the clearest water you have (let muddy "
               f"water settle in another bucket first), and when it slows to a trickle, stir and scoop off the top "
               f"inch of sand, then let it ripen again.")
    if "charcoal" in low:
        out.append("Charcoal from a fire, crushed and rinsed, helps the taste a little; it isn't activated carbon and "
                   "takes out no chemicals.")
    return " ".join(out)
