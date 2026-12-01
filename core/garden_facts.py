"""
core.garden_facts
===================

Three small facts asked often, answered in code (a stubbed sweep, 2026-12-01: each went to the model), from the
extension guides, said as rules of thumb:

- **How deep to plant** (`depth`): each crop in the Planner's list (core/garden_plans.CROPS, named by
  core/planting_now.crop_named) and its depth (`DEPTH`): seeds about two to three times as deep as they're wide;
  potatoes 4 inches, hilled as they grow; a transplant at its pot's depth, a tomato deeper, to its first leaves.
- **When honey is ready** (`honey_ready`): frames about 80 to 90% capped (the bees cap it once it's under about 18.6%
  water, so a refractometer can check an uncapped frame), and enough left for the bees' winter.
- **How long canned food lasts** (`canned_life`): home-canned best within a year for quality (the National Center for
  Home Food Preservation), safe while the seal holds and nothing shows spoiling; store-bought high-acid 12 to 18
  months and low-acid 2 to 5 years (USDA); and his own shelf's oldest batch (core/canning_shelf.shelf).

Read only.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

# crop id: how deep its seed (or seed piece) goes, said whole
DEPTH = {
    "potato": "4 inches deep, cut pieces with two eyes each, a foot apart; hill soil up around them as they grow so "
              "no tubers see light",
    "sweet_potato": "slips planted so all but the top leaves are buried, about 4 inches",
    "onion": "sets 1 inch deep, the tip just showing; seed 1/4 inch",
    "leek": "seed 1/4 inch; transplants into a 6-inch trench, filled in as they grow for a long white stem",
    "peas": "1 to 1.5 inches", "bean_bush": "1 to 1.5 inches", "bean_pole": "1 to 1.5 inches",
    "corn": "1 to 1.5 inches (2 in dry soil)", "pumpkin": "1 inch", "winter_squash": "1 inch", "zucchini": "1 inch",
    "cucumber": "1 inch", "melon": "1 inch", "watermelon": "1 inch", "okra": "1/2 to 1 inch",
    "beet": "1/2 inch", "chard": "1/2 inch", "spinach": "1/2 inch", "radish": "1/2 inch", "turnip": "1/2 inch",
    "carrot": "1/4 inch, kept moist until they're up", "lettuce": "1/8 inch (it needs light to sprout: barely cover it)",
    "kale": "1/4 to 1/2 inch", "cabbage": "1/4 to 1/2 inch", "broccoli": "1/4 to 1/2 inch",
    "cauliflower": "1/4 to 1/2 inch", "parsley": "1/4 inch", "cilantro": "1/4 to 1/2 inch", "dill": "1/4 inch",
    "basil": "1/4 inch",
    "tomato": "seed 1/4 inch; transplants deeper than they grew, up to the first true leaves (the buried stem roots)",
    "pepper": "seed 1/4 inch; transplants at the depth they grew in the pot",
    "eggplant": "seed 1/4 inch; transplants at the depth they grew in the pot",
}


def crops_named(words: str) -> list:
    """Pure logic. Every crop his words name, in the order said ("peas and carrots"), each once, by
    core/planting_now.crop_named's whole-word rule (the longest name first, so "sweet potatoes" is never potatoes)."""
    import re

    from core.garden_plans import CROPS
    from core.planting_now import _WORDS

    text = " " + " ".join(re.sub(r"[^a-z ]", " ", str(words or "").lower()).split()) + " "
    found, taken = [], []
    for name, cid in sorted(((w, cid) for cid, ws in _WORDS.items() for w in ws), key=lambda p: -len(p[0])):
        at = text.find(f" {name} ")
        if at < 0 or cid not in CROPS or any(a <= at < b for a, b in taken):
            continue
        taken.append((at, at + len(name) + 1))
        if all(c.id != cid for _a, c in found):
            found.append((at, CROPS[cid]))
    return [c for _a, c in sorted(found, key=lambda x: x[0])]


def depth(context, words: str = "") -> str:
    """For "how deep should I plant potatoes?" (or "peas and carrots"): each crop's depth, else the rule of thumb."""
    crops = [c for c in crops_named(words) if c.id in DEPTH]
    if not crops:
        return ("Seeds go about two to three times as deep as they're wide, so tiny ones barely covered. Name the crop "
                "(\"how deep do I plant beans?\") and I'll say its depth.")
    return " ".join(f"{c.name}: {DEPTH[c.id]}." for c in crops) + " Firm the soil over them and water them in."


def honey_ready(context, words: str = "") -> str:
    """For "how do I know when my honey is ready?": capped frames, the water in it, and the bees' winter store."""
    return ("Honey's ready when a frame is about 80 to 90% capped with wax: the bees cap a cell once the honey is under "
            "about 18.6% water, so uncapped honey can ferment. Shake an uncapped frame over the hive: if nectar drips "
            "out it isn't ready; a refractometer reads it exactly. Take honey from the supers above the brood, and "
            "leave the bees enough for winter: in cold country about 60 to 90 lb (a full deep box of honey). The main "
            "harvest is at the end of the summer flow; take nothing from a first-year hive.")


def canned_life(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how long do canned goods last?": the quality and safety rules, store-bought and home-canned, and his own
    shelf's oldest batch."""
    out = ("Home-canned: best within a year for quality (the National Center for Home Food Preservation); a jar from a "
           "tested recipe stays safe as long as the seal holds and nothing shows spoiling. A bulging or unsealed lid, a "
           "leak, spurting, cloudiness, mold or an off smell: throw it out without tasting it. Store-bought: high-acid "
           "foods (tomatoes, fruit) about 12 to 18 months, low-acid (vegetables, meat) 2 to 5 years, for quality "
           "(USDA); dented, rusted or swollen cans go. Keep them cool (50 to 70 F), dark and dry.")
    kitchen = getattr(context, "kitchen", None)
    if kitchen is not None:
        try:
            from core.canning_shelf import shelf

            batches = shelf(kitchen.all_pantry_items(), today or date.today())
        except Exception:  # noqa: BLE001 - the rules still stand
            batches = []
        if batches:
            oldest = batches[0]
            when = (f"past its best-by ({oldest['best_by']}): use it first" if oldest["state"] == "past" else
                    f"best by {oldest['best_by']}")
            out += f" Your oldest on the shelf: {oldest['name']}, {when}."
    return out


def register_garden_fact_actions(registry) -> None:
    """Registers planting_depth, honey_ready and canned_life (read only)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, domain, description, phrases in (
        ("planting_depth", depth, "project_plans", "How deep to plant a crop's seed (or seed potatoes, onion sets).",
         ("how deep to plant", "how deep should i plant", "how deep do i plant", "planting depth")),
        ("honey_ready", honey_ready, "today", "How to tell when honey is ready to harvest, and what to leave the bees.",
         ("honey ready", "harvest honey", "when to harvest honey")),
        ("canned_life", canned_life, "kitchen", "How long canned food lasts, home-canned and store-bought, and his "
                                                "shelf's oldest batch.",
         ("canned goods last", "canned food last", "how long do canned", "home canned last")),
    ):
        registry.register(AssistantAction(name=name, domain=domain, description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
