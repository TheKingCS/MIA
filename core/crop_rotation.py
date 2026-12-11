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
should I rotate my beds next year?" (beds going the same way said together, `_beds_said`), and for a crop he names,
its family's rule first (`crop_rule`: "can I plant tomatoes where they were last year?", "garlic where the
tomatoes were?": the crop before "where" is the one moved, read by `crop_in`); `why` gives the rule
behind it when he asks "why?".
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


TROUBLE = {"fruiting": "the soil-borne diseases and pests that family shares", "brassicas": "clubroot and cabbage pests",
           "legumes": "root rots", "roots": "root maggots and nematodes"}
# what builds up for a fruiting crop in particular (they aren't all one family botanically)
CROP_TROUBLE = {"tomato": "early blight and verticillium wilt (tomatoes, peppers, eggplant and potatoes share them)",
                "pepper": "early blight and verticillium wilt (tomatoes, peppers, eggplant and potatoes share them)",
                "eggplant": "early blight and verticillium wilt (tomatoes, peppers, eggplant and potatoes share them)",
                "potato": "early blight and scab (potatoes, tomatoes, peppers and eggplant share them)",
                "cucumber": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "zucchini": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "winter_squash": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "pumpkin": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "melon": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "watermelon": "squash bugs, cucumber beetles and wilt that overwinter in the soil",
                "corn": "corn rootworm"}
# the words he'd use for each crop: (crop id, what it's called in a reply, pattern)
_CROP_WORDS = (
    ("bean_pole", "pole beans", r"pole beans?"), ("bean_bush", "beans", r"(?:bush |green |dry )?beans?"),
    ("peas", "peas", r"peas?"), ("sweet_potato", "sweet potatoes", r"sweet potato(?:es)?"),
    ("potato", "potatoes", r"potato(?:es)?"), ("tomato", "tomatoes", r"tomato(?:es)?"),
    ("pepper", "peppers", r"peppers?"), ("eggplant", "eggplant", r"eggplants?"), ("okra", "okra", r"okra"),
    ("watermelon", "watermelons", r"watermelons?"), ("melon", "melons", r"(?:musk)?melons?|cantaloupes?"),
    ("cucumber", "cucumbers", r"cucumbers?|cukes?"), ("zucchini", "zucchini", r"zucchinis?|summer squash"),
    ("pumpkin", "pumpkins", r"pumpkins?"), ("winter_squash", "squash", r"(?:winter )?squash"),
    ("corn", "corn", r"(?:sweet )?corn"), ("cauliflower", "cauliflower", r"cauliflowers?"),
    ("cabbage", "cabbage", r"cabbages?"), ("kale", "kale", r"kale"), ("broccoli", "broccoli", r"broccoli"),
    ("turnip", "turnips", r"turnips?"), ("radish", "radishes", r"radish(?:es)?"),
    ("carrot", "carrots", r"carrots?"), ("beet", "beets", r"beets?"), ("onion", "onions", r"onions?"),
    ("leek", "leeks", r"leeks?"), ("garlic", "garlic", r"garlic"),
)
FAMILY_OF_GARLIC = "roots"  # an allium, rotated with the onions


def _family_of(crop_id: str) -> str:
    """Pure logic. A crop's rotation family (garlic goes with the onions)."""
    return FAMILY.get(crop_id) or (FAMILY_OF_GARLIC if crop_id == "garlic" else "")


def crop_in(text: str) -> Optional[tuple]:
    """Pure logic. The first crop his words name, by where it comes in them: (id, name), or None."""
    import re

    best = None
    for cid, name, pattern in _CROP_WORDS:
        m = re.search(r"\b(?:" + pattern + r")\b", text, re.I)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), cid, name)
    return (best[1], best[2]) if best else None


def crop_rule(question: str) -> str:
    """Pure logic. For "can I plant tomatoes where they were last year?" or "garlic where the tomatoes were?": the
    crop being moved is the one named before "where", the one that grew there the one after (or the same crop for
    "they"/"it"); the same family is "better not" with what builds up, a different one is fine, said with the usual
    order. "" when no crop is named."""
    import re

    text = str(question or "").lower()
    head, _sep, tail = text.partition(" where ")
    moved = crop_in(head)
    if moved is None:
        return ""
    cid, name = moved
    fam = _family_of(cid)
    if not fam:
        return ""
    before = crop_in(tail) if _sep and not re.search(r"\b(?:they|it)\b", tail) else None
    verb = "is" if name in ("corn", "kale", "broccoli", "cabbage", "cauliflower", "okra", "eggplant", "garlic",
                            "zucchini", "squash") else "are"
    if before is not None and before[0] != cid:
        bfam = _family_of(before[0])
        if bfam and bfam != fam:
            order = (" That's the usual order, too." if next_family(bfam) == fam else "")
            return (f"Yes: {name} {verb} in the {fam} family and {before[1]} the {bfam}, so a different family "
                    f"follows and nothing that built up there carries over.{order}")
        name_too = (f"{name} and {before[1]} are both in the {fam} family" if bfam == fam
                    else f"{name} {verb} in the {fam} family")
    else:
        name_too = f"{name} {verb} in the {fam} family"
    nxt = next_family(fam)
    return (f"Better not: {name_too}, and the same family in the same bed builds up "
            f"{CROP_TROUBLE.get(cid, TROUBLE[fam])}. Give that bed {WHAT[nxt]} next ({WHY[nxt]}), and put the "
            f"{name} where a different family grew.")


def _beds_said(names: list) -> str:
    """Pure logic. Bed names said compactly: "Beds 1-6, 9" when they're numbered "Bed N", else listed."""
    import re

    nums = [int(m.group(1)) for n in names if (m := re.fullmatch(r"Bed (\d+)", n))]
    if len(nums) != len(names) or len(names) == 1:
        return ", ".join(names)
    runs, start = [], nums[0]
    for prev, cur in zip(nums, nums[1:] + [None]):
        if cur != prev + 1:
            runs.append(f"{start}-{prev}" if prev > start else f"{start}")
            start = cur
    return "Beds " + ", ".join(runs)


# the rule itself when there's no plan to rotate (a second garden sweep, 2026-12-11: "how do I rotate crops?" got only
# "No garden plan with beds yet")
ROTATION_RULE = ("Crop rotation: move each family to a different bed each year and bring it back to the same bed only every "
                 "3 to 4 years, so the pests and diseases that wait in the soil for it die out. The families: the tomato "
                 "family (tomatoes, peppers, potatoes, eggplant), the cabbage family, legumes (beans and peas, which leave "
                 "nitrogen, so hungry crops follow them), the squash family, onions and garlic, and roots (carrots, beets). "
                 "A simple four-bed order: legumes, then leafy and cabbage crops, then fruiting crops, then roots.")


def say(context, question: str = "") -> str:
    """For "how should I rotate my beds next year?": each bed's next family with why (beds with the same crops and
    the same next family said together, "Beds 1-9, 13"), and any repeat to fix; for a crop named ("can I plant
    tomatoes where they were last year?"), its family rule first (`crop_rule`); with no plan and no crop, the rule itself
    (`ROTATION_RULE`)."""
    rule = crop_rule(question)
    beds = rotation(context)
    if not beds:
        plan_it = ("Plan this year's garden on the Planner (\"plan my garden: two 4 by 8 beds, tomatoes and beans\") and "
                   "I'll rotate it for next year.")
        return f"{rule} {plan_it}" if rule else ROTATION_RULE + " " + plan_it
    groups: dict = {}  # beds with the same next family said together ("Beds 1-10, 13")
    for b in beds:
        g = groups.setdefault((b["what"], b["why"]), {"beds": [], "had": []})
        g["beds"].append(b["bed"])
        g["had"] += [n.lower() for n in b["had"] if n.lower() not in g["had"]]
    parts = []
    for (what, why), g in groups.items():
        had = ", ".join(g["had"][:4]) or "nothing yet"
        parts.append(f"{_beds_said(g['beds'])} (now {had}): {what}, since {why}")
    said = (rule + " " if rule else "") + "Next year: " + "; ".join(parts) + "."
    again = repeats(context)
    if again:
        said += " Already repeating: " + ", ".join(f"{r['bed']} grows {r['family']} two years running" for r in again) \
            + "; swap it with a bed of another family, or blight and clubroot build up there."
    return said


def why(context, question: str = "") -> str:
    """For "why?" after the rotation: the rule behind it (families, their order, what each leaves and wants, how a
    bed's family is read), never a new claim."""
    return ("Crops in the same family share the same soil-borne pests and diseases, and they build up where the "
            "family grows year after year; moving each family on breaks that. The order is the usual four-step "
            "rotation of extension gardening guides: legumes (beans, peas) leave nitrogen behind, so brassicas "
            "(cabbage, kale, broccoli), which want it, follow them; then roots and onions, which prefer looser, less "
            "rich soil; then the fruiting crops (tomatoes, peppers, potatoes, squash, corn), the heaviest feeders, "
            "after the rest; then legumes again. A bed's family is the one with the most room in it in your newest "
            "garden plan; greens and herbs fit anywhere and don't count.")
