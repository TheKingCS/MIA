"""
core.solar_dryer
==================

A solar food dryer from salvage (DEC-0310, docs/SALVAGE_BUILDS_PLAN.md S5): an old window or a glass door over a
black absorber heats air that rises through screened trays in a box, drying fruit, vegetables and herbs without
power. Its sizes and its days are worked out here, never by the model:

- **Water to take out** (`water_out`): fresh food is mostly water (`WATER`: apples about 84%, tomatoes 94%); fruit
  is dried to about 20% water, vegetables and herbs to about 8%. What's left is the dry weight.
- **Trays** (`tray_sqft`): about 1.5 lb of fresh slices a square foot, one layer, a quarter inch thick.
- **Days** (`sunny_days`): each pound of water takes about 1,000 BTU to dry off; a clear day gives about 1,400 BTU
  a square foot of glass, and a homemade dryer gets about a quarter of it into the drying.

`rig_dryer(words)` is the whole answer: the safety stops first (`STOPS`: food touches only food-safe trays, meat
never dried raw, screened vents, damp nights and mold, insects' eggs, and glass, pallets or old paint when he
names them), what each part he named is for in it, the trays and sunny days for the food he said (or a family-sized
build's), and how to tell it's done. When to dry what in the kitchen stays the kitchen's routes. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core import salvage_parts as sp

BTU_A_LB_WATER = 1000.0
SUN_BTU_A_SQFT_DAY = 1400.0
DRYER_SHARE = 0.25
LB_A_SQFT = 1.5

# fresh food's share of water (USDA figures, rounded), and whether it's dried as fruit (to about 20%) or not (8%)
WATER = {"apple": ("apples", 0.84, True), "pear": ("pears", 0.84, True), "peach": ("peaches", 0.89, True),
         "apricot": ("apricots", 0.86, True), "plum": ("plums", 0.87, True), "banana": ("bananas", 0.75, True),
         "grape": ("grapes", 0.81, True), "strawberr": ("strawberries", 0.91, True),
         "blueberr": ("blueberries", 0.84, True), "cherr": ("cherries", 0.82, True),
         "tomato": ("tomatoes", 0.94, False), "pepper": ("peppers", 0.92, False), "onion": ("onions", 0.89, False),
         "zucchini": ("zucchini", 0.95, False), "squash": ("squash", 0.92, False),
         "mushroom": ("mushrooms", 0.92, False), "carrot": ("carrots", 0.88, False), "corn": ("corn", 0.76, False),
         "bean": ("green beans", 0.90, False), "potato": ("potatoes", 0.79, False), "herb": ("herbs", 0.80, False),
         "basil": ("basil", 0.92, False), "mint": ("mint", 0.85, False)}
FRUIT_LEFT, VEG_LEFT = 0.20, 0.08

DRYER = re.compile(r"\b(?:solar|sun) (?:food )?(?:dryer|drier|dehydrator|drying box|food dryer)s?\b|"
                   r"\b(?:food |fruit )?(?:dryer|dehydrator)s? (?:that runs on|powered by|using|with) (?:the )?sun\b|"
                   # a sweep of drying questions (2026-12-10): "dry my garden tomatoes with the sun", "dry food
                   # without electricity", a homemade dehydrator, building a food dryer
                   r"\bdry (?:my |the |our |some )?(?:\w+ ){0,2}(?:food|fruit|apples?|tomato(?:es)?|vegetables|veggies|"
                   r"herbs|peaches|pears)\b.{0,30}\b(?:in|with|using) the sun\b|\bdry(?:ing)? (?:food|fruit|"
                   r"vegetables|veggies) without (?:electricity|power)\b|\b(?:home ?made|diy|scrap) (?:food )?"
                   r"(?:dryer|drier|dehydrator)s?\b|\b(?:build|make|building|making) (?:a |my own |our own )?food "
                   r"(?:dryer|drier|dehydrator)s?\b", re.I)
MAKING = re.compile(r"\b(?:build|building|make|making|made|rig|use|using|could|can (?:i|we)|would|out of|from|"
                    r"with|how (?:do|would|should) (?:i|we)|how (?:many|long|big|hot)|what (?:temperature|temp|size)|"
                    r"should (?:it|my|the|a)|take|need)\b", re.I)
NOT_THESE = re.compile(r"\b(?:buy|cost|price|what is|what's a|electric|plug[- ]?in|excalibur|nesco)\b", re.I)
MEAT = re.compile(r"\b(?:jerky|meat|beef|venison|deer|elk|chicken|turkey|fish|salmon|pork)\b", re.I)

STOPS = (
    ("trays", "Food lies only on food-safe trays: stainless or plastic food-grade mesh, nylon netting, or "
              "untreated wood slats with cheesecloth. Never window screen, galvanized hardware cloth, aluminum "
              "mesh, old fridge racks, or painted or pressure-treated wood where food touches."),
    ("meat", "Meat and fish are never dried raw in a solar dryer: it can't hold the heat that kills germs. Heat the "
             "strips to 160°F (poultry 165°F) first, in the oven or a simmering marinade, then dry them, and only "
             "on a hot day; or use the oven."),
    ("vents", "Screen the vents in and out, and cover the trays with cheesecloth: flies lay eggs on drying food."),
    ("nights", "Bring the trays in or close the vents at night and before rain: food that stays damp more than a day "
               "molds, and moldy food is thrown out, never cut around."),
    ("eggs", "When it's done, kill any insect eggs: 48 hours in a freezer at 0°F, or 30 minutes in a 160°F oven."),
    ("glass", "Tempered glass only facing the weather (the mark is in a corner); plain window glass breaks into "
              "knife-edged shards. Carry a door panel upright, two people."),
    ("pallet", "Pallet wood stays out of the food's way: an HT stamp only, never MB, and pull the nails."),
    ("paint", "An old wooden window from before 1978 may have lead paint: wet-scrape it, never sand or burn it, and "
              "keep it where food never touches."),
    ("black", "Paint only the absorber black, with high-heat paint, and let it cure and air out for a few days "
              "before any food goes in."),
)


def food_in(words: str) -> Optional[tuple[str, float, bool]]:
    """Pure logic. The food his words name (`WATER`: its name said in the plural), its water share and whether it's
    dried as fruit, or None."""
    low = str(words or "").lower()
    for key, (name, water, fruit) in WATER.items():
        if re.search(r"\b" + key, low):
            return name, water, fruit
    return None


def water_out(pounds: float, water: float, fruit: bool) -> tuple[float, float]:
    """Pure logic. (pounds of water to take out, pounds left dried) for `pounds` of fresh food that's `water` water,
    dried to about 20% water as fruit or 8% otherwise."""
    left = FRUIT_LEFT if fruit else VEG_LEFT
    dried = pounds * (1 - water) / (1 - left)
    return pounds - dried, dried


def tray_sqft(pounds: float) -> float:
    """Pure logic. Square feet of trays for `pounds` of fresh slices in one layer (`LB_A_SQFT`)."""
    return pounds / LB_A_SQFT


def sunny_days(water_lb: float, glass_sqft: float) -> float:
    """Pure logic. Clear days to dry off `water_lb` of water under `glass_sqft` of glass: a pound takes about 1,000
    BTU, a clear day gives about 1,400 BTU a square foot, and about a quarter of it goes into the drying."""
    return water_lb * BTU_A_LB_WATER / (max(glass_sqft, 1.0) * SUN_BTU_A_SQFT_DAY * DRYER_SHARE)


def _number(pattern: str, words: str) -> Optional[float]:
    """Pure logic. The first number before `pattern` in his words, or None."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*" + pattern, str(words or "").lower())
    return float(m.group(1)) if m else None


def _stops(parts: list[sp.Part], words: str) -> list[str]:
    """Pure logic. The safety stops (`STOPS`) his words and parts call for: the trays, the vents, damp nights and
    insects' eggs always; meat only when he names meat or fish; the glass when he names glass; a pallet's when he
    names one; lead paint for an old window; the black paint when he names an absorber."""
    keys = {p.key for p in parts}
    low = str(words or "").lower()
    applies = {"trays": True, "meat": bool(MEAT.search(low)), "vents": True, "nights": True, "eggs": True,
               "glass": "glass_door" in keys, "pallet": "pallet" in keys,
               "paint": bool(re.search(r"\bold (?:wood(?:en)? )?windows?\b", low)), "black": "roof_tin" in keys}
    return [text for key, text in STOPS if applies[key]]


def rig_dryer(words: str) -> Optional[str]:
    """Pure logic. A solar food dryer from what he named, or None when his words aren't about making or using one
    (`DRYER` and `MAKING`) or are about buying one, an electric one or what one is (`NOT_THESE`). Otherwise the safety
    stops first, each part's place in the dryer, the trays and clear days for the food and pounds he said (a
    family-sized build's 8 sq ft when he gave none), and how to tell it's done. Sizing and temperature questions
    count as making one ("how big should my solar dryer be for 15 pounds of peaches")."""
    said = str(words or "")
    if not DRYER.search(said) or not MAKING.search(said) or NOT_THESE.search(said):
        return None
    parts = [p for p in sp.find(said) if p.extras.get("dryer")]
    out = ["Safety first: " + " ".join(_stops(parts, said))]
    for part in parts:
        role = part.extras["dryer"]
        name = part.name[0].upper() + part.name[1:]
        if part.key == "glass_door" and re.search(r"\bwindows?\b", said, re.I):
            name = "The old window"
        if role == "glazing":
            out.append(f"{name}: the collector's cover, sloped to face the midday sun, over a black absorber; the "
                       f"warm air rises from under it into the bottom of the drying box.")
        elif role == "vent":
            out.append(f"{name}: over the air inlet at the collector's low end and the outlet at the box's top, to "
                       f"keep insects out; never under the food.")
        elif role == "frame":
            out.append(f"{name}: the box's frame and legs, with food-safe trays inside on cleats.")
        elif role == "absorber":
            out.append(f"{name}: the absorber under the glass, painted flat black, with an inch or two of air gap "
                       f"above it.")
        elif role == "never_food":
            out.append(f"{name}: a stand or a cover only, never a tray: {sp._list(part.never_for)}.")
    pounds = _number(r"(?:lbs?|pounds?)\b", said)
    glass = _number(r"(?:sq(?:uare)? ?(?:ft|feet|foot)|square feet)\b", said)
    food = food_in(said)
    if food and pounds:
        key, water, fruit = food
        gone, dried = water_out(pounds, water, fruit)
        trays = tray_sqft(pounds)
        days = sunny_days(gone, glass or trays)
        out.append(f"{pounds:g} lb of {key} is about {water * 100:.0f}% water: about {gone:.0f} lb of it comes out, "
                   f"leaving about {dried:.1f} lb dried. That's about {trays:.0f} sq ft of trays (one layer of "
                   f"quarter-inch slices) and about {days:.1f} clear days under "
                   f"{(glass or trays):.0f} sq ft of glass; more on cloudy ones.")
    else:
        apples = sunny_days(water_out(12, 0.84, True)[0], 8)
        out.append(f"A family-sized dryer: a collector about 2 by 4 ft (8 sq ft of glass) feeding a box with four "
                   f"2 by 1 ft trays holds about 12 lb of fresh slices; 12 lb of apples takes about {apples:.0f} clear "
                   f"days. Say the food and how many pounds and I'll work yours out.")
    if re.search(r"\b(?:herbs?|basil|mint|oregano|thyme|sage|parsley|dill)\b", said, re.I):
        out.append("Herbs keep their color and flavor best out of direct sun: dry them in the box's shade, or hung "
                   "in small bunches in a warm, airy spot out of the sun, until they crumble.")
    out.append("Aim for 95 to 145°F in the box (a thermometer on the top tray); prop the door if it runs hotter, or "
               "the outside hardens and the inside stays wet. Fruit is done leathery with no beads of moisture when "
               "torn; vegetables brittle. Pack fruit loosely in a jar for a week, shaking it daily: if moisture "
               "beads inside, dry it more.")
    return " ".join(out)
