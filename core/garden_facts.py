"""
core.garden_facts
===================

Three small facts asked often, answered in code (a stubbed sweep, 2026-12-01: each went to the model), from the
extension guides, said as rules of thumb:

- **How deep to plant** (`depth`): each crop in the Planner's list (core/garden_plans.CROPS, named by
  core/planting_now.crop_named) and its depth (`DEPTH`): seeds about two to three times as deep as they're wide;
  potatoes 4 inches, hilled as they grow; a transplant at its pot's depth, a tomato deeper, to its first leaves; and
  the seeds a cell or a hole in the garden (`SEEDS_A_CELL`: two or three, thinned to one).
- **When honey is ready** (`honey_ready`): frames about 80 to 90% capped (the bees cap it once it's under about 18.6%
  water, so a refractometer can check an uncapped frame), and enough left for the bees' winter.
- **When to harvest** (`harvest_when`): each crop's signs (`HARVEST`) and its days from planting; garlic
  (`names_garlic`, fall-planted, never garlic chives or mustard) its own.
- **How many plants** (`plants_for`): one crop's plants for his household for a year, from the food plan's figures.
- **How long canned food lasts** (`canned_life`): home-canned best within a year for quality (the National Center for
  Home Food Preservation), safe while the seal holds and nothing shows spoiling; store-bought high-acid 12 to 18
  months and low-acid 2 to 5 years (USDA); and his own shelf's oldest batch (core/canning_shelf.shelf).
- **How far apart** (`spacing`): each crop's spacing from the Planner's plants a square foot, and its rows.
- **The garden's numbers** (`garden_numbers`, a garden sweep 2026-12-01): a plant's yield (`plant_yield`, from the
  food plan's own figures), seed potatoes for a row (`SEED_POTATO_LB_A_FOOT`), how long seeds keep (`SEED_YEARS`), a
  raised bed's depth, and his frost date as he gave it (how many days until it, `_frost_in`), or how to find it.
- **How long a crop keeps** (`store_life`, `STORE`): potatoes, onions, squash and the rest, where and how
  (a sweep, 2026-12-01); fresh eggs in the shell, washed or not (`EGGS_KEEP`, `fresh_eggs`: never a dish of them,
  hatching or laying).
- **How long compost takes** (`compost_time`) and **making his own fertilizer** (`fertilizer_homemade`): a hot pile
  1 to 3 months, a cold one 6 to 12; compost, aged manure (the USDA organic rule's 90 and 120 days), comfrey tea, wood
  ash only where the soil's acid, and a soil test first (a sweep, 2026-12-01: both went to the model).

Read only.
"""

from __future__ import annotations

import re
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


SEEDS_A_CELL = ("Two or three seeds a cell for most crops, then snip all but the strongest at the soil line once "
                "they have true leaves (pulling tears the keeper's roots). One a cell for big, reliable seed (squash, "
                "cucumbers, melons) and for fresh seed; three or four for old seed or slow, patchy germinators like "
                "parsley and peppers. Onions, leeks and scallions are sown 4 to 6 a cell and grown as a clump, and a "
                "beet or chard \"seed\" is a cluster that sends up 2 to 4, so sow one and thin. Sown straight in the garden: "
                "corn 2 or 3 a hole, thinned to the strongest; beans and peas one every 2 to 4 inches, no thinning; "
                "squash, cucumbers and melons 3 or 4 a hill, thinned to 2.")


GARLIC_DEPTH = ("Garlic: separate the cloves just before planting and set each pointed end up, 2 inches deep (3 to 4 "
                "where winters are hard), 6 inches apart in rows a foot apart. Once the ground starts to freeze, mulch "
                "4 to 6 inches of straw over them, pulled back a little in spring.")


def depth(context, words: str = "") -> str:
    """For "how deep should I plant potatoes?" (or "peas and carrots"): each crop's depth, else garlic's
    (`GARLIC_DEPTH`), else the rule of thumb; "how many seeds per cell?" the seeds a cell or hole (`SEEDS_A_CELL`)."""
    if re.search(r"\bhow many seeds\b", str(words or ""), re.I):
        return SEEDS_A_CELL
    crops = [c for c in crops_named(words) if c.id in DEPTH]
    if not crops and names_garlic(words):
        return GARLIC_DEPTH  # garlic isn't one of the garden plan's crops (a sweep, 2026-12-02: it went to the model)
    if not crops:
        return ("Seeds go about two to three times as deep as they're wide, so tiny ones barely covered. Name the crop "
                "(\"how deep do I plant beans?\") and I'll say its depth.")
    return " ".join(f"{c.name}: {DEPTH[c.id]}." for c in crops) + " Firm the soil over them and water them in."


def spacing(context, words: str = "") -> str:
    """For "how far apart should I plant tomatoes?": each crop's spacing from the Planner's own plants a square foot
    (core/garden_plans.CROPS `per_sqft`, the square-foot method's figures): one a foot is 12 inches apart, four a
    foot 6, nine 4, sixteen 3, and one in four square feet 24; with how far apart rows go for row planting."""
    import math

    crops = crops_named(words)
    if not crops:
        return "Which crop? Like \"how far apart should I plant tomatoes?\"."
    out = []
    for c in crops:
        apart = 12 / math.sqrt(c.per_sqft)
        rows = "3 to 4 feet" if apart >= 18 else "2 to 3 feet" if apart >= 9 else "12 to 18 inches"
        out.append(f"{c.name.split(' (')[0]}: about {apart:.0f} inches apart in a bed ({c.per_sqft:g} a square foot"
                   if c.per_sqft >= 1 else
                   f"{c.name.split(' (')[0]}: about {apart:.0f} inches apart (one to {1 / c.per_sqft:.0f} square feet")
        out[-1] += f"); in rows, that apart with rows {rows} apart" + (f" ({c.note})." if c.note else ".")
    return " ".join(out) + " Closer means smaller plants and more disease; thin seedlings to the spacing once they're up."


# crop id: how to tell it's ready (the extension guides' signs); its days come from core/garden_plans.CROPS
HARVEST = {
    "potato": "new potatoes 2 to 3 weeks after they flower; storage potatoes 2 to 3 weeks after the vines die back, "
              "left in the ground that long so the skins set, then dug on a dry day",
    "sweet_potato": "before the first frost, when the leaves start to yellow; cure them warm (80 to 85 F) for 10 days",
    "tomato": "fully colored and slightly soft; picked at first blush, they ripen on the counter",
    "pepper": "full size and firm, green or left to turn red for sweeter",
    "onion": "when most tops have fallen over; cure them dry for 2 to 3 weeks before storing",
    "leek": "once the shanks are an inch thick; they hold in the ground into winter",
    "carrot": "when the shoulders are about an inch across; sweeter after a frost",
    "beet": "1.5 to 3 inches across", "radish": "an inch across, before they go pithy",
    "turnip": "2 to 3 inches across",
    "corn": "when the silks are brown and a kernel squeezed gives milky juice, about 3 weeks after silking",
    "winter_squash": "when the rind won't dent under a fingernail and the stem is dry, before a hard frost; cure "
                     "them warm for 10 days", "pumpkin": "deep color, hard rind, dry stem, before a hard frost",
    "zucchini": "6 to 8 inches long; pick every day or two", "cucumber": "before they yellow, 6 to 8 inches for "
                "slicers, 2 to 4 for pickles", "bean_bush": "pencil-thick, before the seeds bulge",
    "bean_pole": "pencil-thick, before the seeds bulge", "peas": "pods full and bright green; snap peas while "
                 "the pods snap", "lettuce": "leaves as you need them, before it bolts",
    "spinach": "leaves as you need them, before it bolts", "kale": "lower leaves first, all season",
    "chard": "outer leaves first, all season", "cabbage": "heads firm when squeezed",
    "broccoli": "tight green heads before the buds open; side shoots follow",
    "cauliflower": "heads firm and white, 6 to 8 inches", "melon": "when it slips from the vine with a light push "
                   "and smells sweet", "watermelon": "the curly tendril by the stem dry and brown, the ground spot "
                   "yellow", "eggplant": "glossy skin that springs back", "okra": "pods 2 to 4 inches, every day or "
                   "two", "basil": "leaves before it flowers; pinch the tops",
}


def names_garlic(words: str) -> bool:
    """Pure logic. Whether his words name garlic the bulb: never garlic chives, garlic mustard, wild garlic or
    elephant garlic (a leek), society garlic (a flower), nor a garlic press, powder, salt or bread (the review,
    2026-12-02)."""
    return bool(re.search(r"(?<!wild )(?<!elephant )(?<!society )\bgarlic\b(?!\s+(?:chives|mustard|press|powder|salt|"
                          r"bread|butter|knots?))", str(words or ""), re.I))


def harvest_when(context, words: str = "") -> str:
    """For "when do I harvest potatoes?": each crop's signs (`HARVEST`) and its days from planting (CROPS); garlic,
    fall-planted and so not among the Planner's crops, its own."""
    crops = [c for c in crops_named(words)]
    out = []
    if names_garlic(words):  # fall-planted, so not in the Planner's
        out.append("Garlic: planted in fall, it's ready the next early to mid summer, when the lower third to half of "
                   "the leaves have browned (each green leaf left is a wrapper on the bulb); dig, don't pull, on a dry "
                   "day, and cure it airy and shaded for 2 to 4 weeks. Cut hardneck scapes in late spring for bigger "
                   "bulbs.")
    if not crops and not out:
        return "Which crop? Like \"when do I harvest potatoes?\""
    for c in crops:
        signs = HARVEST.get(c.id, "when it's the size and color the seed packet says")
        verb = "dig" if c.id in _DUG else "pull" if c.id in _PULLED else "pick"
        out.append(f"{c.name.split(' (')[0]}: about {c.days} days from "
                   f"{'transplanting' if c.start == 'indoors' else 'planting'}; {verb} {signs}.")
    return " ".join(out)


_DUG = ("potato", "sweet_potato")
_PULLED = ("onion", "carrot", "beet", "turnip", "radish", "leek")


def plants_for(context, words: str = "") -> Optional[str]:
    """For "how many tomato plants for a family of 4?": the food plan's plants a person for a year (fresh and put by,
    core/food_plan.PER_PERSON) for his people, with the yield; a berry the plan doesn't count goes to `_berries_for`,
    and None for any other crop."""
    from core import food_plan

    crops = crops_named(words)
    staples = {s.crop: s for s in food_plan.PER_PERSON}
    crop = next((c for c in crops if c.id in staples), None)
    if crop is None:
        return _berries_for(context, words)
    s = staples[crop.id]
    said_people = food_plan.people_in(words)
    people = food_plan._people(context, said_people)
    fresh, put_by = s.fresh * people, s.put_by * people
    who = "you" if people == 1 else f"{people} people"
    if put_by:
        kept = f": {fresh} to eat fresh and {put_by} to put by, {s.how}"
    else:
        kept = f", {s.how}" if s.how else ""
    name = crop.name.lower().split(" (")[0].split(" and ")[0]
    plant = name[:-2] if name.endswith("oes") else name[:-1] if name.endswith("s") else name  # "tomato plants"
    ask = (" Say how many you're feeding (\"for 4 people\") to scale it." if said_people is None and people == 1
           and re.search(r"\b(?:family|us|we|household)\b", str(words or ""), re.I) else "")
    return (f"For {who} for a year: about {fresh + put_by} {plant} plants{kept}; "
            f"about {round((fresh + put_by) * s.yield_lb):,} lb at about {s.yield_lb:g} lb a plant. Plant a few more for "
            "a poor year. Ask \"how much should I plant to feed my family?\" for the whole garden." + ask)


_BERRY_PER = (  # plants a person, fresh and to put by too, as US extension guides give them (a berry sweep, 2026-12-13)
    (r"\bstrawberr\w*", "strawberry plants", 25, 50, "about a quart a plant a year from a June-bearing bed"),
    (r"\bblueberr\w*", "blueberry bushes", 2, 4, "about 8 to 15 lb a grown highbush bush, once it's 6 to 8 years old"),
    (r"\braspberr\w*", "ft of raspberry row", 10, 20, "about 1 to 2 lb a foot of row a year"),
    (r"\bblackberr\w*", "blackberry plants", 2, 4, "about 10 to 20 lb a grown erect plant a year"),
)


def _berries_for(context, words: str = "") -> Optional[str]:
    """For "how many strawberry plants for a family?": the berry's plants a person (`_BERRY_PER`), to eat fresh and
    to put up as well, times his people; None for anything else."""
    from core import food_plan

    said = str(words or "")
    row = next((r for r in _BERRY_PER if re.search(r[0], said, re.I)), None)
    if row is None:
        return None
    _, unit, fresh, kept, yields = row
    said_people = food_plan.people_in(said)
    people = food_plan._people(context, said_people)
    who = "you" if people == 1 else f"{people} people"
    ask = (" Say how many you're feeding (\"for 4 people\") to scale it." if said_people is None and people == 1
           and re.search(r"\b(?:family|us|we|household)\b", said, re.I) else "")
    return (f"For {who}: about {fresh * people} {unit} to eat fresh, or about {kept * people} to have plenty for jam "
            f"and freezing too; {yields}. Start a bit bigger: some never take." + ask)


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


# a crop's keeping: (the words that name it, how long, where and how); extension storage guides
STORE = {
    "potatoes": (r"potato(?:es)?", "4 to 6 months", "dark, 38 to 40 F and humid (about 90%): cure them 2 weeks at 50 to "
                                                     "60 F first; never with apples or onions, and never where light "
                                                     "greens them"),
    "sweet potatoes": (r"sweet potato(?:es)?", "4 to 6 months", "55 to 60 F, never in the fridge, after curing 10 days "
                                                               "warm (80 to 85 F)"),
    "onions": (r"onions?", "6 to 8 months", "cool (32 to 40 F) and dry, in mesh or braids, after curing 2 to 3 weeks"),
    "garlic": (r"garlic", "6 to 8 months", "cool and dry, airy, after curing; softnecks keep longer than hardnecks"),
    "carrots": (r"carrots?", "4 to 6 months", "32 to 35 F and humid, tops off, in damp sand or sawdust"),
    "beets": (r"beets?", "3 to 5 months", "32 to 35 F and humid, tops off, in damp sand"),
    "winter squash": (r"(?:winter )?squash|butternut|acorn squash|pumpkins?", "3 to 6 months",
                      "50 to 55 F and dry, after curing 10 days warm; butternut keeps longest"),
    "cabbage": (r"cabbages?", "3 to 4 months", "32 F and humid, outer leaves on, away from the house (it smells)"),
    "apples": (r"apples?", "2 to 6 months", "32 to 35 F and humid, away from vegetables (their gas sprouts potatoes); "
                                             "late keepers last longest"),
    "turnips": (r"turnips?|rutabagas?", "4 to 5 months", "32 F and humid, in damp sand"),
}


# a garden sweep (2026-12-01): a plant's yield, seed potatoes for a row, how long seeds keep, a raised bed's depth and
# his frost dates; each went to the model
SEED_YEARS = {"onion": 1, "leek": 1, "parsnip": 1, "corn": 2, "pepper": 2, "spinach": 2, "carrot": 3, "bean": 3,
              "pea": 3, "lettuce": 3, "beet": 4, "squash": 4, "pumpkin": 4, "tomato": 4, "cabbage": 4, "kale": 4,
              "broccoli": 3, "cucumber": 5, "melon": 5, "radish": 5}  # kept cool, dark and dry (extension tables)
SEED_POTATO_LB_A_FOOT = 0.1  # pieces about 2 oz with two eyes, 12 inches apart: about a pound every 10 feet


def plant_yield(words: str) -> Optional[str]:
    """Pure logic. A plant's usual yield for the crop his words name, from the food plan's own figures
    (core/food_plan.PER_PERSON), or None."""
    from core.food_plan import PER_PERSON

    crops = crops_named(words)
    by_id = {s.crop: s for s in PER_PERSON}
    for c in crops:
        staple = by_id.get(c.id) or next((s for k, s in by_id.items() if k.startswith(c.id) or c.id.startswith(k)),
                                         None)
        if staple:
            name = c.name.split(" (")[0].lower().split(" and ")[0]  # "zucchini and summer squash": a zucchini plant
            name = name[:-2] if name.endswith("oes") else name[:-1] if name.endswith("s") and not name.endswith("ss") \
                else name  # "a potato plant", never "a potatoes plant"
            extra = " (6 to 10 potatoes)" if c.id == "potato" else ""
            return (f"A {name} plant gives about {staple.yield_lb:g} lb{extra} in a home garden: more in a good year "
                    "and rich soil, half in a poor one.")
    return None


def _in_year(day: date, year: int) -> date:
    """Pure logic. The same day in another year (Feb 29 as the 28th)."""
    try:
        return day.replace(year=year)
    except ValueError:
        return day.replace(year=year, day=28)


def _frost_next(context, which: str, today: date) -> Optional[date]:
    """His next last spring or first fall frost from the date he gave (core/planting_now's reading: the coming
    spring's once this one is past, next fall's once this fall's has gone by), never a year further on than the
    coming one (a date saved years ahead: the review); None when it won't read."""
    from core import planting_now

    when = planting_now._frost(context, today) if which == "last" else planting_now._first_frost(context, today)
    if when is None:
        return None
    if which == "first" and when < today:
        when = _in_year(when, today.year + 1)
    while (when - today).days > 366:
        when = _in_year(when, when.year - 1)
    return when


def _frost_in(context, which: str, mine: str, today: Optional[date] = None) -> str:
    """How long until his next last spring frost or first fall frost (`_frost_next`); the date as he gave it when
    it won't read."""
    today = today or date.today()
    when = _frost_next(context, which, today)
    if when is None:
        return f"Your {which} frost is about {mine}, the date you gave me; I work the planting dates from it."
    days = (when - today).days
    if days < 0:  # the spring's frost a few weeks gone (core/planting_now keeps it in season): said as past
        return f"Your last frost, about {when:%B} {when.day}, was {-days} days ago; the garden's season is on."
    weeks = f", about {round(days / 7)} weeks" if days >= 14 else ""
    return (f"Your {which} frost is about {when:%B} {when.day}, {when.year}: {days} day{'s' if days != 1 else ''} from "
            f"today{weeks}. I work the planting dates from it.")


def garden_numbers(context, words: str = "") -> str:
    """For a plant's yield, seed potatoes for a row (rows counted: "2 rows of 25 feet" is 50), how long vegetable
    seeds keep (never chia, grass or flower seed), how deep a raised bed should be, or his frost date (and how long
    until it, `_frost_in`; a bare "frost" the sooner of his two still to come), whichever his
    words ask (see the module's opening). Seeds' years also for "how long can I store seeds?" and "are my old seeds still good?". A seed "still good" only with "still" or "old", never "are pumpkin seeds good?"."""
    said = str(words or "")
    if re.search(r"\bseed potato(?:es)?\b", said, re.I):
        feet = re.search(r"(\d[\d,]*)\s*(?:'|ft|foot|feet)\b", said, re.I)
        rows = re.search(r"\b(\d{1,3}|two|three|four|five|six)\s+rows?\b", said, re.I)  # "2 rows of 25 feet" is 50
        if feet:
            length = float(feet.group(1).replace(",", ""))
            if rows:
                n = rows.group(1).lower()
                length *= {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(n) or int(n)
            lb = length * SEED_POTATO_LB_A_FOOT
            return (f"For {length:,.0f} feet of row: about {lb:,.0f} lb of seed potatoes, cut to pieces about 2 oz with "
                    "two eyes each, set 12 inches apart, 4 inches deep, rows 30 to 36 inches apart; let the cut pieces "
                    f"dry a day or two first. Expect about {lb * 10:,.0f} lb back in a fair year.")
        return "How long a row? Like \"seed potatoes for 100 feet\": about a pound every 10 feet."
    if re.search(r"\b(?:chia|sesame|sunflower|grass|lawn|flower|wildflower|bird|clover|hemp|flax|poppy)\s+seeds?\b",
                 said, re.I):
        return "Which crop? I keep vegetable seed's years."  # never a vegetable seed's answer for grass or chia
    if re.search(r"\bseeds?\b", said, re.I) and re.search(r"\bhow long\b[^?]*\b(?:last|keep|good|viable|store|save)\b|"
                                                         r"\bstill (?:good|viable|ok|okay)\b|\b(?:old|leftover|last year'?s) "
                                                         r"(?:[a-z]+ )?seeds?\b", said, re.I):
        # "how long can I store seeds?", "are my old seeds still good?" too (a sweep, 2026-12-02)
        named = [k for k in SEED_YEARS if re.search(rf"\b{k}e?s?\b", said, re.I)]
        if named:
            return " ".join(f"{k.capitalize()} seed keeps about {SEED_YEARS[k]} year{'s' if SEED_YEARS[k] != 1 else ''}."
                            for k in named) + " Kept cool, dark and dry; a sealed jar in the fridge doubles it."
        short = ", ".join(k for k, y in SEED_YEARS.items() if y == 1)
        long = ", ".join(k for k, y in SEED_YEARS.items() if y >= 5)
        return (f"Most vegetable seed keeps 3 to 4 years kept cool, dark and dry (a sealed jar in the fridge is best). "
                f"Short-lived: {short} (buy fresh each year). Long-lived: {long} (5 years or more). Unsure? Roll 10 in "
                "a damp paper towel for a week: the number that sprout is the share that will.")
    if re.search(r"\bhow deep\b[^?]*\braised beds?\b|\braised beds?\b[^?]*\bhow deep\b", said, re.I):
        return ("Most vegetables do well in 10 to 12 inches of good soil in a raised bed over loosened ground below; "
                "carrots, parsnips and potatoes like 12 to 18; salad greens and herbs get by in 6 to 8. Over concrete, "
                "rock or bad soil, go 18 to 24. Ask \"how much soil for a 4 by 8 bed 12 inches deep?\" for the fill.")
    bare = re.search(r"\bhow (?:many|long)\b[^?]*\bfrost\b", said, re.I) and not re.search(
        r"\b(?:last|first|spring|fall)\b", said, re.I)
    if bare:  # "how many days until frost?": the sooner of his two frosts still to come (the review)
        config = getattr(context, "config", None)
        today = date.today()
        dated = [(when, which) for which in ("last", "first")
                 if (when := _frost_next(context, which, today)) is not None and when >= today]
        if dated:
            which = min(dated)[1]
            mine = str(config.get(f"garden.{which}_frost", "") if config is not None else "")
            return _frost_in(context, which, mine, today)
    if re.search(r"\b(?:last|first) (?:spring |fall )?frost\b", said, re.I) or bare:
        config = getattr(context, "config", None)
        last = str(config.get("garden.last_frost", "") if config is not None else "")
        first = str(config.get("garden.first_frost", "") if config is not None else "")
        which = "first" if re.search(r"\bfirst\b|\bfall\b", said, re.I) else "last"
        mine = first if which == "first" else last
        if mine and re.search(r"\bhow (?:many (?:days|weeks)|long)\b", said, re.I):
            return _frost_in(context, which, mine)  # "how many days until my last frost?" (a sweep, 2026-12-03)
        if mine:
            return f"Your {which} frost is about {mine}, the date you gave me; I work the planting dates from it."
        return (f"I don't have your {which} frost date yet. Your county extension office or a frost-date lookup by zip "
                f"code has it (a 10% chance of frost after it is the usual date). Tell me (\"my {which} frost is "
                f"{'October 15' if which == 'first' else 'April 20'}\") and I'll plan the garden from it.")
    yielded = plant_yield(said)
    if yielded:
        return yielded
    return "Which crop? Like \"how many potatoes from one plant?\""


EGGS_KEEP = ("Fresh eggs, unwashed, keep about 2 weeks on the counter (cool room) and 3 months or more in the fridge: "
             "the bloom on the shell keeps bacteria out. Once washed, or once refrigerated, they stay in the fridge at "
             "40 F or below (washed ones about 2 months), since a cold egg sweats on the counter. Wash just before "
             "using, in water warmer than the egg, never soaking; store them pointy end down, and gather daily. "
             "Crack an old one into a separate bowl first: a bad egg smells; floating means it's old, not that it's "
             "unsafe. Usual extension guidance (in the EU and UK, eggs are sold unwashed for this reason).")


_EGG_DISH = re.compile(r"\b(?:salad|boil\w*|deviled|cook\w*|scrambled|fried|poached|pickled|frozen|dish|casserole|"
                       r"quiche|batter|dough|leftovers?|hatch\w*|incubat\w*|lay|laying|laid|hens?|chicks?|freez\w*|"
                       r"powdered|dehydrated|water ?glass\w*|lime|yolks?|whites?|cracked|broken|raw|shelled|out of (?:the|"
                       r"their) shells?|noodles?|rolls?|wash|substitutes?|beaters|liquid|nog|soup|custard|mayo\w*)\b",
                       re.I)


def fresh_eggs(words: str) -> bool:
    """Pure logic. Whether his words ask about fresh eggs in the shell, never a dish of them (a boiled egg keeps a
    week, a salad 3 to 5 days), hatching, laying or preserved eggs."""
    said = str(words or "")
    return bool(re.search(r"\beggs?\b", said, re.I)) and not _EGG_DISH.search(said)


def store_life(context, words: str = "") -> str:
    """For "how long can I store potatoes?": how long a crop keeps fresh and where and how (`STORE`); the canned and
    the root cellar's own figures, never a guess for a crop not in it; fresh eggs, washed or not (`EGGS_KEEP`)."""
    said = str(words or "")
    if fresh_eggs(said):
        return EGGS_KEEP
    best, longest = None, 0
    for name, (pattern, _life, _how) in STORE.items():
        found = re.search(rf"\b(?:{pattern})\b", said, re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    if best is None:
        return "Which crop? I have " + ", ".join(STORE) + "."
    _pattern, life, how = STORE[best]
    verb = "keep" if best.endswith("s") else "keeps"
    return (f"{best.capitalize()} {verb} about {life} stored {how}. Check them every couple of weeks and use any going "
            "soft first: one rotten one spoils its neighbors.")


def compost_time(context, words: str = "") -> str:
    """For "how long does compost take?": a hot pile and a cold one, how to tell it's done, and what speeds it."""
    return ("A hot pile, built about 3 feet each way with roughly 3 parts browns (leaves, straw, cardboard) to 1 part "
            "greens (kitchen scraps, grass, manure), kept as damp as a wrung-out sponge and turned when it cools "
            "(about weekly), runs 130 to 160 F and is done in 1 to 3 months. A cold pile left alone takes 6 to 12 "
            "months or more. It's done when it's dark, crumbly and smells like earth, you can't tell what went in, and "
            "it no longer heats up after a turn; let it cure 2 to 4 weeks before it goes on seedlings. Faster: chop "
            "things small, more greens if it won't heat, more browns if it smells. Manure from meat-eaters, and "
            "diseased plants, stay out of it.")


def fertilizer_homemade(context, words: str = "") -> str:
    """For "how do I make my own fertilizer?": what the homestead already makes, what each gives, and the soil test
    first."""
    return ("Most of it the homestead already makes. Compost is the base: an inch or two on the beds each year. Aged "
            "manure: chicken manure is strong in nitrogen, so compost it or age it 6 months first (rabbit manure can "
            "go straight on); keep fresh manure 90 days off anything eaten that touches soil, 120 days for root crops "
            "(the USDA organic rule). Comfrey or nettle tea: a bucket of leaves under water for 3 to 5 weeks, then "
            "about 1 part to 10 of water, for potassium and nitrogen. Wood ash adds potassium and raises the soil's pH, "
            "so only a light dusting where a soil test says it's acid. Crushed eggshells add calcium slowly; grass "
            "clippings mulch and feed nitrogen. A soil test first (your county extension office does them cheaply) "
            "tells you what's short, so you add only that.")


def register_garden_fact_actions(registry) -> None:
    """Registers harvest_when, crop_plants_for, planting_depth, crop_spacing, honey_ready, canned_life, store_life,
    compost_time, fertilizer_homemade and garden_numbers (read only)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, domain, description, phrases in (
        ("harvest_when", harvest_when, "project_plans", "When and how to tell a crop is ready to harvest.",
         ("when do i harvest", "when to harvest", "ready to harvest", "when to pick")),
        ("crop_plants_for", lambda c, w: plants_for(c, w) or "Which crop, for how many people?", "project_plans",
         "How many plants of one crop to grow for his household for a year.",
         ("plants for a family", "plants do i need", "how many tomato plants")),
        ("planting_depth", depth, "project_plans", "How deep to plant a crop's seed (or seed potatoes, onion sets).",
         ("how deep to plant", "how deep should i plant", "how deep do i plant", "planting depth")),
        ("garden_numbers", garden_numbers, "project_plans", "A plant's yield, seed potatoes for a row, how long seeds "
                                                            "keep, a raised bed's depth, and his frost dates.",
         ("from one plant", "seed potatoes for", "how long do seeds last", "last frost")),
        ("honey_ready", honey_ready, "today", "How to tell when honey is ready to harvest, and what to leave the bees.",
         ("honey ready", "harvest honey", "when to harvest honey")),
        ("canned_life", canned_life, "kitchen", "How long canned food lasts, home-canned and store-bought, and his "
                                                "shelf's oldest batch.",
         ("canned goods last", "canned food last", "how long do canned", "home canned last")),
        ("crop_spacing", spacing, "project_plans", "How far apart to plant a crop, in a bed and in rows.",
         ("how far apart", "spacing for", "plant spacing", "how close can i plant")),
        ("store_life", store_life, "kitchen", "How long a crop keeps in storage, and where and how (potatoes, onions, "
                                              "squash, carrots...).",
         ("how long can i store", "how long do potatoes keep", "how long will potatoes keep", "root cellar")),
        ("compost_time", compost_time, "project_plans", "How long compost takes, hot pile or cold, and how to tell "
                                                        "it's done.",
         ("compost take", "compost to be ready", "compost is ready", "compost done")),
        ("fertilizer_homemade", fertilizer_homemade, "project_plans", "How to make his own fertilizer from what the "
                                                                      "homestead makes, and the soil test first.",
         ("make my own fertilizer", "homemade fertilizer", "natural fertilizer", "organic fertilizer")),
    ):
        registry.register(AssistantAction(name=name, domain=domain, description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
