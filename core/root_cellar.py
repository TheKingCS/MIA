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
keep the crops he names. `keep_said(words)` answers keeping crops without power (what goes in a cellar, two
crops together, all winter or underground, sprouting potatoes, a cellar too warm, wet, dry or cold) from the same
table, when no container is named. Read only.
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

CELLAR = re.compile(r"\broot ?cellars?\b|\bburi(?:ed)? (?:an? )?(?:old )?(?:chest )?(?:freezer|fridge|refrigerator|drum|"
                    r"barrel)s?\b|\bbury (?:an? |my |the )?(?:old )?(?:chest )?(?:freezer|fridge|refrigerator)s?\b|\b(?:bury|buried|burying)\b.{0,40}\b(?:drum|barrel|trash ?can|garbage can|"
                    r"freezer|fridge|refrigerator)\b.{0,40}\b(?:store|storage|keep|cellar|potatoes|vegetables|"
                    r"veggies|food|carrots|apples)\b|\b(?:in-?ground|underground) (?:food |vegetable )?storage\b",
                    re.I)
MAKING = re.compile(r"\b(?:build|building|make|making|made|dig|digging|bury|burying|rig|use|using|could|can (?:i|we)|"
                    r"would|out of|from|with|how (?:do|would|should) (?:i|we)|how (?:many|much|deep|big)|what "
                    r"(?:size|depth)|keep|store)\b", re.I)
NOT_THESE = re.compile(r"\b(?:buy|cost|price|what is|what's a|(?<!without a )(?<!without )basement|kit)\b", re.I)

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
    container to bury (a walk-in cellar is core/offgrid_rules' general answer), unless his words ask how to keep
    crops (`keep_said`: what goes in one, sprouting, a cellar too warm). Otherwise the
    safety stops first, each container's place and what it holds, how deep (his frost line when he gives it), and
    how to keep the crops he names: their temperature, dampness and months, apples and pears kept apart, and the
    crops that never go in a cellar."""
    said = str(words or "")
    if not (CELLAR.search(said) and MAKING.search(said)) or NOT_THESE.search(said):
        return keep_said(said) if not NOT_THESE.search(said) else None
    parts = [p for p in sp.find(said) if p.extras.get("cellar")]
    if not parts:  # "a buried freezer", "bury a fridge": the part said without "old" or "chest"
        kind = re.search(r"\b(?:(freezer|fridge|refrigerator)|(drum|barrel))s?\b", said, re.I)
        parts = [p for p in sp.PARTS if kind and p.key == ("old_freezer" if kind.group(1) else "barrel")]
    if not parts:
        # a walk-in cellar, or a bare "how do I build one?", is core/offgrid_rules' general answer
        return keep_said(said)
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


KEEP_ASK = re.compile(
    r"\bwhat (?:can|should|do) (?:i|we|you) (?:store|keep|put) in (?:a|my|the|our) root ?cellar\b|"
    r"\bcan (?:i|we|you) (?:put|store|keep) (?P<one>[a-z ]{3,20}?) in (?:a|my|the|our) root ?cellar\b|"
    r"\b(?:can|should) (?P<a>apples|pears|potatoes|carrots|cabbage)(?: and| with) (?P<b>apples|pears|potatoes|carrots|"
    r"cabbage) be (?:stored|kept) together\b|"
        # "over winter" alone stays core/land_rules' (tests/test_seventy_second_sweep.py)
    r"\b(?:how (?:do|can|should) (?:i|we) )?(?:keep|store) (?P<crop>[a-z ]{3,25}?) (?:all winter|through "
    r"the winter|without (?:a )?(?:fridge|refrigerator|basement|power|electricity)|underground|in the ground)\b|"
    # after the harvest: cured first (a field sweep, 2026-12-11)
    r"\b(?:store|keep|cure|curing) (?:my |the |our )?potatoes (?:after (?:digging|harvest\w*|i dig) ?(?:them|it)?|once (?:dug|"
    r"harvested))\b|\bhow (?:do|can|should) (?:i|we) cure potatoes\b|"
    r"\b(?:my |the )?(?:stored |cellar )?potatoes (?:are |keep )?sprout\w*|"
    r"\b(?:my |the )?root ?cellar (?:is |gets |is getting )?(?:too )?(?:warm|hot|wet|damp|dry|cold|freezing)\b", re.I)


def keep_said(words: str) -> Optional[str]:
    """Pure logic. Keeping crops through the winter without power, from `KEEPS`, or None when his words don't ask
    it (`KEEP_ASK`): what goes in a root cellar and what never does; whether one crop can go in; whether two can share
    one (apples and pears apart, for their ethylene); keeping a crop all winter, without a fridge or a basement, or
    underground (its line, and a buried drum when it's a cellar crop); sprouting potatoes; a cellar too warm, wet,
    dry or freezing; potatoes after digging (cured first)."""
    said = str(words or "")
    m = KEEP_ASK.search(said)
    if not m:
        return None
    low = said.lower()
    if re.search(r"\bpotatoes\b.*\b(?:after|once|dug|harvest)|\bcur(?:e|ing) potatoes\b", low):
        return ("Potatoes after digging: let them dry on the ground an hour or two, never washed, and handle them like "
                "eggs (bruises rot). Cure them 10 to 14 days somewhere dark at 50 to 60°F and humid, so the skins "
                "toughen and nicks heal. Then sort out any cut, green or soft ones to eat first, and store the rest "
                "dark at 38 to 40°F and damp (85 to 95%), in crates, baskets or paper sacks with air around them, away "
                "from apples and onions. Light turns them green (bitter and mildly toxic); warmer than about 45°F "
                "they sprout.")
    if re.search(r"\bsprout", low):
        return ("Stored potatoes sprout when they're too warm (over about 45°F), in the light, or beside apples or "
                "pears, whose ethylene gas wakes them. Keep them dark at 38 to 40°F, away from fruit; rub the "
                "sprouts off, and eat the soft or green ones first (cut away any green: it's bitter and mildly toxic).")
    if re.search(r"\broot ?cellar (?:is |gets |is getting )?(?:too )?(?:warm|hot)\b", low):
        return ("A root cellar that's too warm: open its vents at night and close them by day so cold night air "
                "fills it, add soil and straw over it, shade it, and wait for the ground to cool in late fall; a "
                "cellar is meant to sit at 32 to 40°F, and above about 45°F potatoes sprout and roots soften.")
    if re.search(r"\broot ?cellar (?:is |gets |is getting )?(?:too )?(?:wet|damp)\b", low):
        return ("A root cellar too wet: open the vents more, put down gravel for drainage, and take out anything "
                "rotting; it should be damp (85 to 95%) but never dripping or with standing water.")
    if re.search(r"\broot ?cellar (?:is |gets |is getting )?(?:too )?dry\b", low):
        return ("A root cellar too dry: sprinkle water on a gravel or dirt floor, set pans of water about, and pack "
                "roots in damp sand or sawdust; they shrivel below about 85% damp.")
    if re.search(r"\broot ?cellar (?:is |gets |is getting )?(?:too )?(?:cold|freezing)\b", low):
        return ("A root cellar near freezing: close the vents, add straw or a bale over the lid or door, and put a "
                "bucket of water inside (it gives off heat as it freezes); most crops spoil once they freeze, under "
                "about 30°F.")
    crops = crops_in(low)
    if m.group("a") and m.group("b"):
        fruit = [k for k in crops if KEEPS[k][4] == "ethylene"]
        if fruit and any(KEEPS[k][4] == "cold" for k in crops):
            return ("Not together: apples and pears give off ethylene gas, which sprouts potatoes and makes carrots "
                    "and cabbage bitter. Keep the fruit in a separate container, or wrapped in paper at the far end "
                    "of the cellar.")
        return "Yes, those keep together: " + " ".join(_keeping(k) for k in crops)
    if crops and (m.group("one") or m.group("crop")):
        out = [_keeping(k) for k in crops]
        if m.group("crop") and any(KEEPS[k][4] == "cold" for k in crops):
            out.append("With no cellar, a 55-gallon drum or a trash can buried below the frost line does it: ask me "
                       "\"how do I make a root cellar from a 55 gallon drum\".")
        return " ".join(out)
    if re.search(r"\bwhat (?:can|should|do) (?:i|we|you) (?:store|keep|put) in", low) or (
            m.group("crop") and re.search(r"\b(?:vegetables|veggies|food|produce|crops|roots)\b", m.group("crop"))):
        cold = ", ".join(KEEPS[k][0] for k in KEEPS if KEEPS[k][4] == "cold")
        dry = ", ".join(KEEPS[k][0] for k in KEEPS if KEEPS[k][4] == "dry")
        return (f"A root cellar (32 to 40°F, damp) keeps {cold}, and apples and pears in a separate container. "
                f"Never {dry}: they want it dry and warmer, in a pantry or a cool room. Store only sound, unbruised "
                f"crops, unwashed.")
    return None


def _keeping(key: str) -> str:
    """Pure logic. One crop's keeping line from `KEEPS`: where it goes, its temperature, dampness and months."""
    name, temp, damp, months, kind = KEEPS[key]
    if kind == "dry":
        return (f"{name[0].upper() + name[1:]} never go in a root cellar: they want it dry and {temp}°F ({damp}% "
                f"damp), and keep {months} months that way, in a pantry or a cool room.")
    how = ("layered in damp sand or sawdust in a cellar, a buried bin or the ground itself under a foot of straw, "
           "unwashed, tops cut an inch above the root" if key in ("carrot", "beet", "turnip", "parsnip") else
           "in a separate container from the vegetables, each wrapped in paper" if kind == "ethylene" else
           "cured a week or two first, unwashed, in the dark so they don't turn green" if key == "potato" else
           "outer leaves on, stem down, or hung by the root")
    return f"{name[0].upper() + name[1:]}: {temp}°F at {damp}% damp, about {months} months; {how}."
