"""
core.crop_rotation
====================

Next year's beds, rotated (the gardening course's "plan next year's beds so no family grows where it grew this
year", core/gardening_path.py; Zac's goal of growing his own food): from his garden plans' beds and what grew in
each (core/project_plans' garden plans, laid out by core/garden_plans.layout), what each bed should grow next so no
plant family follows itself, and any bed that already repeats one.

**The families** (`FAMILY`) and the order they follow (`ORDER`, the usual four-step rotation of extension gardening
guides): legumes (beans, peas: they leave nitrogen) are followed by brassicas (cabbage, kale, broccoli: they want
it), then roots and onions (carrots, beets, onions, leeks), then the fruiting crops (tomatoes, peppers, eggplant,
potatoes, squash, cucumbers, melons, corn), then legumes again. Leafy greens and herbs fit wherever there's room
and don't set a bed's family. Soil-borne trouble (blight on tomatoes and potatoes, clubroot on brassicas) builds up
where a family grows year after year; that's what rotating breaks.

A bed's family is the one with the most room in it. `rotation(context)` is the plan (each bed: had, family, next);
`repeats(context)` the beds whose newest plan repeats the family they had in the plan before; `say` answers "how
should I rotate my beds next year?".
"""

from __future__ import annotations

from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

ORDER = ("legumes", "brassicas", "roots", "fruiting")
FAMILY = {
    "bean_bush": "legumes", "bean_pole": "legumes", "peas": "legumes",
    "cabbage": "brassicas", "kale": "brassicas", "broccoli": "brassicas", "cauliflower": "brassicas",
    "turnip": "brassicas", "radish": "brassicas",
    "carrot": "roots", "beet": "roots", "onion": "roots", "leek": "roots", "sweet_potato": "roots",
    "tomato": "fruiting", "pepper": "fruiting", "eggplant": "fruiting", "potato": "fruiting", "okra": "fruiting",
    "cucumber": "fruiting", "zucchini": "fruiting", "winter_squash": "fruiting", "pumpkin": "fruiting",
    "melon": "fruiting", "watermelon": "fruiting", "corn": "fruiting",
}
WHAT = {"legumes": "beans or peas", "brassicas": "cabbage, kale, broccoli or other brassicas",
        "roots": "carrots, beets, onions or leeks", "fruiting": "tomatoes, peppers, squash, cucumbers or corn"}
WHY = {"legumes": "they put nitrogen back", "brassicas": "they use the nitrogen the legumes left",
       "roots": "they want looser, less rich soil", "fruiting": "they're the heaviest feeders, after a rest"}


def next_family(family: str) -> str:
    """Pure logic. The family that follows this one in the rotation."""
    return ORDER[(ORDER.index(family) + 1) % len(ORDER)] if family in ORDER else ORDER[0]


def bed_families(beds: list, crops: list) -> dict:
    """Pure logic. Each bed's family {bed name: (family, [crop names])}: the family with the most square feet in it;
    a bed of only greens and herbs has none (family "")."""
    from core.garden_plans import layout

    out = {}
    for bed in beds:
        room: dict = {}
        names = []
        for p in layout(beds, crops):
            if p["bed"] != bed["name"]:
                continue
            names.append(p["name"])
            fam = FAMILY.get(p["crop"], "")
            if fam:
                room[fam] = room.get(fam, 0) + p["sqft"]
        out[bed["name"]] = (max(room, key=room.get) if room else "", names)
    return out


def _garden_plans(context) -> list:
    """His garden plans that aren't dropped, newest first."""
    book = getattr(context, "project_plans", None)
    if book is None:
        return []
    plans = [p for p in book.plans.values() if p.kind == "garden" and p.status != "dropped" and p.beds]
    return sorted(plans, key=lambda p: p.created_at or "", reverse=True)


def rotation(context) -> list[dict]:
    """Next year for each bed of his newest garden plan: [{bed, had (crop names), family, next, what, why}]."""
    plans = _garden_plans(context)
    if not plans:
        return []
    newest = plans[0]
    out = []
    for bed, (family, names) in bed_families(newest.beds, newest.crops).items():
        nxt = next_family(family)
        out.append({"bed": bed, "had": names, "family": family, "next": nxt, "what": WHAT[nxt], "why": WHY[nxt]})
    return out


def repeats(context) -> list[dict]:
    """Beds whose newest garden plan grows the family they had in the newest plan of an earlier year: [{bed,
    family}]; two plans in the same year (a second garden, a revision) are never compared."""
    plans = _garden_plans(context)
    if len(plans) < 2:
        return []
    year = (plans[0].created_at or "")[:4]
    earlier = next((p for p in plans[1:] if (p.created_at or "")[:4] and (p.created_at or "")[:4] < year), None)
    if earlier is None:
        return []  # two plans in one season (a second garden, a revision) are never "two years running"
    now = bed_families(plans[0].beds, plans[0].crops)
    before = bed_families(earlier.beds, earlier.crops)
    return [{"bed": bed, "family": fam} for bed, (fam, _n) in now.items()
            if fam and before.get(bed, ("", []))[0] == fam]


def say(context) -> str:
    """For "how should I rotate my beds next year?": each bed's next family with why, and any repeat to fix."""
    beds = rotation(context)
    if not beds:
        return ("No garden plan with beds yet: plan this year's garden on the Planner (\"plan my garden: two 4 by 8 "
                "beds, tomatoes and beans\") and I'll rotate it for next year.")
    parts = []
    for b in beds:
        had = ", ".join(n.lower() for n in b["had"][:3]) or "nothing yet"
        parts.append(f"{b['bed']} (had {had}): {b['what']}, since {b['why']}")
    said = "Next year: " + "; ".join(parts) + "."
    again = repeats(context)
    if again:
        said += " Already repeating: " + ", ".join(f"{r['bed']} grows {r['family']} two years running" for r in again) \
            + "; swap it with a bed of another family, or blight and clubroot build up there."
    return said
