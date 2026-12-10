"""
core.root_cellar
==================

A root cellar from salvage (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5): a 55-gallon drum, a plastic trash can or
an old chest freezer buried on its side or lid-up, below the frost, keeping potatoes, carrots, beets, cabbage and
apples cold and damp through the winter without power. Its numbers are worked out here, never by the model:

- **What it holds** (`bushels`): a container's cubic feet (gallons ÷ 7.48) over a bushel's 1.24 cubic feet, about
  half of it food once it's layered in straw, sand or leaves.
- **What keeps where** (`KEEPS`): the usual storage figures for each crop (the temperature, the dampness and the
  months), and which crops can't share a cellar (apples and pears give off ethylene, which sprouts potatoes and
  makes carrots bitter), and which never go in one (onions, garlic, winter squash and sweet potatoes want it dry
  and warmer).
- **How deep**: the top below his frost line, when he says it; otherwise his county's frost depth is the thing to
  look up.

`rig_cellar(words)` is the whole answer: the safety stops first (`STOPS`: 811 before digging, a trench never deeper
than his waist without shoring and never dug alone, an old freezer's refrigerant recovered and its latch off so no
child is ever shut in, drainage, rodents), what each container is for in it, what it holds, the depth, and how to
keep the crops he names. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core import salvage_parts as sp

CU_FT_A_GALLON = 1 / 7.48
CU_FT_A_BUSHEL = 1.24
FOOD_SHARE = 0.5
FREEZER_CU_FT = 15.0

# crop: (name, °F, damp %, months, kind) — kind "cold" for a cellar, "ethylene" for a fruit kept apart, "dry" for one
# that never goes in a cellar (University of Minnesota and Penn State extension storage tables, rounded)
KEEPS = {"potato": ("potatoes", "38 to 40", "90 to 95", "4 to 6", "cold"),
         "carrot": ("carrots", "32 to 35", "95", "6 to 8", "cold"),
         "beet": ("beets", "32 to 35", "95", "3 to 5", "cold"),
         "turnip": ("turnips", "32 to 35", "95", "4 to 5", "cold"),
         "parsnip": ("parsnips", "32 to 35", "95", "4 to 6", "cold"),
         "cabbage": ("cabbage", "32 to 35", "90 to 95", "3 to 4", "cold"),
         "apple": ("apples", "30 to 35", "90", "2 to 6", "ethylene"),
         "pear": ("pears", "30 to 35", "90", "2 to 3", "ethylene"),
         "onion": ("onions", "32 to 40", "65 to 70", "6 to 8", "dry"),
         "garlic": ("garlic", "32 to 40", "60 to 70", "6 to 7", "dry"),
         "squash": ("winter squash", "50 to 55", "50 to 70", "2 to 6", "dry"),
         "pumpkin": ("pumpkins", "50 to 55", "50 to 70", "2 to 3", "dry"),
         "sweet potato": ("sweet potatoes", "55 to 60", "85", "4 to 7", "dry")}

CELLAR = re.compile(r"\broot ?cellars?\b|\b(?:bury|buried|burying)\b.{0,40}\b(?:drum|barrel|trash ?can|garbage can|"
                    r"freezer|fridge|refrigerator)\b.{0,40}\b(?:store|storage|keep|cellar|potatoes|vegetables|"
                    r"veggies|food|carrots|apples)\b|\b(?:in-?ground|underground) (?:food |vegetable )?storage\b",
                    re.I)
MAKING = re.compile(r"\b(?:build|building|make|making|made|dig|digging|bury|burying|rig|use|using|could|can (?:i|we)|"
                    r"would|out of|from|with|how (?:do|would|should) (?:i|we)|how (?:many|much|deep|big)|what "
                    r"(?:size|depth)|keep|store)\b", re.I)
NOT_THESE = re.compile(r"\b(?:buy|cost|price|what is|what's a|basement|kit)\b", re.I)

STOPS = (
    ("811", "Call 811 (or your country's dig-safe line) a few days before digging, so buried power, gas and water "
            "lines are marked."),
    ("trench", "Never dig alone, and never stand in a hole deeper than your waist without shoring or the sides "
               "sloped back: a cave-in of wet soil weighs like a car and can pin you before you can shout."),
    ("freezer", "An old freezer or fridge: its refrigerant recovered by a certified technician before anything is "
                "cut, and its latch and lock taken off (or the door off) so no child can ever be shut inside. A child "
                "shut in one suffocates."),
    ("drain", "Never in a low spot where water stands: set it in gravel on a slope or high ground, with the lid "
              "sealed and mounded with soil, so it can't fill or float up."),
    ("vent", "A screened vent pipe for air, and hardware cloth round anything a rodent could chew into."),
)


def bushels(gallons: float) -> float:
    """Pure logic. Bushels of crops a container of `gallons` holds, about half of it food once layered in straw,
    sand or leaves."""
    return gallons * CU_FT_A_GALLON / CU_FT_A_BUSHEL * FOOD_SHARE


def crops_in(words: str) -> list[str]:
    """Pure logic. The `KEEPS` keys his words name, in `KEEPS`' order."""
    low = str(words or "").lower()
    return [key for key in KEEPS if re.search(r"\b" + key, low)]


def _stops(parts: list[sp.Part]) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) these parts call for: 811, the trench, drainage and the vent always;
    the freezer's when an old freezer or fridge is named."""
    keys = {p.key for p in parts}
    applies = {"811": True, "trench": True, "freezer": "old_freezer" in keys, "drain": True, "vent": True}
    return [text for key, text in STOPS if applies[key]]


def rig_cellar(words: str) -> Optional[str]:
    """Pure logic. A root cellar from what he named, or None when his words aren't about making or using one
    (`CELLAR` and `MAKING`), are about buying one, a kit, a basement or what one is (`NOT_THESE`), or name no
    container to bury (a walk-in cellar is core/offgrid_rules' general answer). Otherwise the
    safety stops first, each container's place and what it holds, how deep (his frost line when he gives it), and
    how to keep the crops he names: their temperature, dampness and months, apples and pears kept apart, and the
    crops that never go in a cellar."""
    said = str(words or "")
    if not CELLAR.search(said) or not MAKING.search(said) or NOT_THESE.search(said):
        return None
    parts = [p for p in sp.find(said) if p.extras.get("cellar")]
    if not parts:
        return None  # a walk-in cellar, or a bare "how do I build one?", is core/offgrid_rules' general answer
    out = ["Safety first: " + " ".join(_stops(parts))]
    for part in parts:
        if part.extras["cellar"] == "freezer":
            held = bushels(FREEZER_CU_FT / CU_FT_A_GALLON)
            out.append(f"An old chest freezer, buried with its lid at ground level, its drain plug open over gravel, and "
                       f"soil and straw mounded over the lid: a 15 cu ft one holds about {held:.0f} bushels; insulate the lid with a bale of straw "
                       f"or foam board in the deep cold.")
        else:
            gallons = part.extras["gallons"]
            out.append(f"{part.name[0].upper() + part.name[1:]}: buried on its side, the opening a little above "
                       f"ground and facing away from the wind, the lid sealed and covered with straw; it holds about "
                       f"{bushels(gallons):.1f} bushels.")
    frost = re.search(r"(\d+(?:\.\d+)?)\s*(?:in(?:ch(?:es)?)?|\")\s*(?:frost|deep)|frost (?:line|depth)\D{0,20}"
                      r"(\d+(?:\.\d+)?)\s*(?:in|inch)", said.lower())
    if frost:
        depth = float(frost.group(1) or frost.group(2))
        out.append(f"With your frost line at {depth:g} in, the food has to sit below that much cover: bury the "
                   f"container deep enough, or mound soil and straw over its lid until there's {depth:g} in above "
                   f"the food.")
    else:
        out.append("Bury it so the food sits below your frost line (look up your county's frost depth: 12 in in the "
                   "warm south, 4 ft or more in the far north), or mound soil and straw over it to that depth.")
    crops = crops_in(said)
    for key in crops:
        name, temp, damp, months, kind = KEEPS[key]
        if kind == "dry":
            out.append(f"{name[0].upper() + name[1:]} never go in a root cellar: they want it dry and "
                       f"{temp}°F ({damp}% damp), and keep {months} months that way, in a pantry or a cool room.")
        else:
            out.append(f"{name[0].upper() + name[1:]}: {temp}°F at {damp}% damp, about {months} months; "
                       + ("layered in damp sand or sawdust, unwashed, tops cut an inch above the root."
                          if key in ("carrot", "beet", "turnip", "parsnip") else
                          "each one wrapped in paper or kept apart from the vegetables." if kind == "ethylene" else
                          "unwashed, cured a week or two first, in the dark so they don't turn green."
                          if key == "potato" else "outer leaves on, stem down, or hung by the root."))
    if any(KEEPS[k][4] == "ethylene" for k in crops) and any(KEEPS[k][4] == "cold" for k in crops):
        out.append("Keep the apples or pears in a separate container: the gas they give off sprouts potatoes and "
                   "makes carrots and cabbage bitter.")
    out.append("Store only sound, unbruised crops; check every couple of weeks and take out anything soft or "
               "rotting, since one bad one spreads.")
    return " ".join(out)
