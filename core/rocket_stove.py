"""
core.rocket_stove
===================

A rocket cookstove from salvage (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5): steel cans, bricks or an old propane
tank made into an L-shaped stove that burns small sticks hot and clean. Its sizes and its fuel are worked out here,
never by the model:

- **The shape** (`sizes`): one tube size all the way through (the feed tube, the burn tunnel and the heat riser the
  same cross-section, 4 in for a family's pot); the burn tunnel about twice the tube across; the riser at least
  twice the tunnel's length (a taller riser draws harder); the feed tube shorter than the riser; a gap of about a
  quarter of the tube between the riser's top and the pot, all round, so the fire can breathe.
- **Insulation** around the riser (wood ash, perlite or vermiculite, or a clay and sawdust mix), never left bare:
  the hot riser is what makes it draw.
- **Fuel** (`wood_for_boil`): dry wood gives about 8,000 BTU a pound; a rocket stove gets about 30% of it into the
  pot, against about 10% for an open fire, and a gallon of water from 60°F to boiling takes about 1,270 BTU.

`rig_rocket(words)` is the whole answer: the safety stops first (`STOPS`: outdoors only, never galvanized steel or
concrete inside the fire, an old propane tank made safe before it's cut, its sharp edges, the pot's footing, water
at hand), what each part he named is for in it, the sizes for the tube he has (4 in unless said), and the fuel for a
boil. A rocket stove's general rule of thumb stays core/offgrid_rules'. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core import salvage_parts as sp

WOOD_BTU_A_LB = 8000.0
ROCKET_SHARE = 0.30
OPEN_FIRE_SHARE = 0.10
LB_A_GALLON = 8.34
START_F = 60.0
BOIL_F = 212.0

ROCKET = re.compile(r"\brocket (?:cook ?)?stoves?\b", re.I)
MAKING = re.compile(r"\b(?:build|building|make|making|made|rig|use|using|could|can (?:i|we)|would|out of|from|"
                    r"with|how (?:do|would|should) (?:i|we))\b", re.I)
NOT_THESE = re.compile(r"\b(?:mass heater|indoors?|inside the house|in (?:my|the) (?:house|cabin|shed|garage)|buy|"
                       r"cost|price|what is|what's a)\b", re.I)

STOPS = (
    ("outdoors", "A rocket cookstove is for outdoors only: it gives off carbon monoxide, which kills without a smell. "
                 "Heating a house with one (a rocket mass heater) needs a proper design, a chimney, a carbon monoxide "
                 "alarm and often a permit."),
    ("galvanized", "Nothing galvanized anywhere it gets hot: heated zinc gives off fumes that cause metal fume fever."),
    ("concrete", "No concrete or cinder blocks for the fire's own walls, and no river rocks near it: they hold water "
                 "and can crack or burst in the heat."),
    ("propane", "An old propane tank is emptied, its valve taken out, and filled to the brim with water before "
                "anything cuts or drills it: an 'empty' one still holds enough gas to explode."),
    ("edges", "Cut steel is razor sharp: gloves while cutting, and fold or file the edges."),
    ("footing", "A level, steady pot stand on stone or bare dirt, cleared 10 ft round of dry grass and anything that "
                "burns; water or a shovel of dirt at hand, and never left burning unwatched."),
)


def sizes(tube_in: float = 4.0) -> dict:
    """Pure logic. A rocket cookstove's sizes for a tube `tube_in` across, in inches: the burn tunnel (about twice
    the tube), the riser (at least twice the tunnel, so four times the tube; three times is the least that draws
    well), the feed tube (shorter than the riser) and the gap under the pot (about a quarter of the tube)."""
    tunnel = 2 * tube_in
    return {"tube": tube_in, "tunnel": tunnel, "riser": 2 * tunnel, "feed": tunnel, "gap": tube_in / 4}


def wood_for_boil(gallons: float, share: float = ROCKET_SHARE) -> float:
    """Pure logic. Pounds of dry wood to bring `gallons` of water from 60°F to a boil, getting `share` of the wood's
    heat into the pot."""
    btu = gallons * LB_A_GALLON * (BOIL_F - START_F)
    return btu / (WOOD_BTU_A_LB * share)


def _stops(parts: list[sp.Part]) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) these parts call for: outdoors, the pot's footing and no galvanized
    steel or concrete in the fire always (they're the usual mistakes), the propane tank's only when one is named, the
    sharp edges when cans or a tank are cut."""
    keys = {p.key for p in parts}
    applies = {"outdoors": True, "galvanized": True, "concrete": True, "propane": "propane_tank" in keys,
               "edges": bool(keys & {"steel_can", "propane_tank", "water_heater_tank"}), "footing": True}
    return [text for key, text in STOPS if applies[key]]


def rig_rocket(words: str) -> Optional[str]:
    """Pure logic. A rocket cookstove from the parts he named, or None when his words aren't about making one
    (`ROCKET` and `MAKING`), name no stove part and no tube size, or are about a heater indoors, buying one or what
    one is (`NOT_THESE`): those stay core/offgrid_rules' general answer. Otherwise the safety stops first, each
    part's place in the stove (or why it stays out of the fire), the sizes for the tube he said (4 in unless said),
    and the wood a gallon's boil takes against an open fire."""
    said = str(words or "")
    if not ROCKET.search(said) or not MAKING.search(said) or NOT_THESE.search(said):
        return None
    parts = [p for p in sp.find(said) if p.extras.get("stove")]
    tube = re.search(r"(\d+(?:\.\d+)?)\s*(?:in(?:ch(?:es)?)?\b|\")\s*(?:pipe|tube|can|stove pipe|stovepipe)?",
                     said.lower())
    if not parts and not tube:
        return None  # a bare "how do I build one?" is core/offgrid_rules' general answer
    out = ["Safety first: " + " ".join(_stops(parts))]
    size = sizes(float(tube.group(1)) if tube and 2 <= float(tube.group(1)) <= 8 else 4.0)
    for part in parts:
        role = part.extras["stove"]
        if role == "never_inside":
            out.append(f"{part.name[0].upper() + part.name[1:]}: {sp._list(part.good_for)} only, never "
                       f"{sp._list(part.never_for)}.")
        elif role == "tube":
            out.append(f"Cans make the tubes: an L of {size['tube']:g} in cans (one cut into the side of another for "
                       f"the elbow), set inside a bigger can or a bucket-sized can with wood ash or perlite packed "
                       f"round them. Burn off any paint first, outdoors and upwind.")
        elif role == "chamber":
            out.append(f"Bricks make the burn chamber: lay them dry in an L, {size['tube']:g} in square inside, "
                       f"stacked to the riser's {size['riser']:g} in; firebrick lasts, red clay brick does for cooking.")
        elif role == "body":
            out.append("An old propane tank, once it's made safe, is a stove's body: the L of pipe inside, "
                       "insulation round it, and the top cut for the pot.")
    out.append(f"The sizes for a {size['tube']:g} in tube: the same {size['tube']:g} in all the way through; the burn "
               f"tunnel about {size['tunnel']:g} in long, the riser at least {size['riser']:g} in tall and "
               f"insulated round, the feed tube about {size['feed']:g} in, and a gap of about {size['gap']:g} in "
               f"between the riser's top and the pot, all round. A shelf across the feed tube lets air in under "
               f"the sticks.")
    rocket, open_fire = wood_for_boil(1), wood_for_boil(1, OPEN_FIRE_SHARE)
    out.append(f"A gallon of water to a boil takes about {rocket:.1f} lb of dry sticks in it, against about "
               f"{open_fire:.1f} lb on an open fire; feed thumb-thick sticks a few at a time, the ends in the fire.")
    return " ".join(out)
