"""
core.orchard
==============

The orchard (Zac, 2026-11-24: "will manage my orchard"; docs/future/SMART_AG_PLAN.md phase A1). Before this MIA had
nothing for fruit trees.

**His trees** are Maintenance assets (one owner for every physical thing he looks after, DEC-0153), in the
"Garden/Plant" category or any other, named as he'd say them: "Honeycrisp apple tree", "2 Elberta peaches by the
barn". `trees` finds them by the fruit kind in their name (`KINDS`: apple, pear, peach, nectarine, plum, sweet and
sour cherry, apricot, fig, persimmon, pawpaw, mulberry), with how many and the variety where the name gives them.

**What each kind needs** (`KINDS`): chill hours, years to first fruit, whether it needs a second variety to pollinate,
spacing, when it's pruned, and roughly how many days from bloom to ripe. These are the usual extension-service
figures, said as general guidance, never as his trees' facts; his own variety's tag or nursery comes first.

**The orchard's year** (`calendar`): each job dated from his last spring frost (`garden.last_frost`, the same date
the garden uses): dormant pruning (late winter; peaches and other stone fruit later, near bloom), dormant oil
before bud break, bloom and the frost watch, thinning a few weeks after bloom, summer pruning of water sprouts,
harvest by each kind's days from bloom, and fall cleanup and trunk guards before his first frost. Without a frost
date it says so and asks, never assumes one.

**What it says** (`say_month`, the tool `orchard_this_month`): the orchard's jobs in the next 30 days for the kinds
he has, with their dates and which trees, and a kind that needs a pollination partner he doesn't have (one variety
alone). `say_kind` (the tool `fruit_tree_facts`): one kind's needs. `say_bearing` (the tool `fruit_bearing`):
when his trees should start bearing, from each one's planting date (a sweep, 2026-12-01). `prune_when`: when to
prune each kind, dated from his last frost. Read-only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional


@dataclass(frozen=True)
class Kind:
    """One fruit: its name, the words that name it, chill hours (low, high), years to first fruit (dwarf, standard),
    whether one variety alone sets fruit, spacing in feet (dwarf, standard), whether it's stone fruit (pruned near
    bloom, not in deep winter), and days from bloom to ripe (early, late)."""
    name: str
    words: str
    chill: tuple
    bearing: tuple
    self_fruitful: bool
    spacing: tuple
    stone: bool
    ripe_days: tuple


KINDS: tuple[Kind, ...] = (
    Kind("apple", r"apples?|crab ?apples?", (500, 1000), (2, 7), False, (8, 25), False, (100, 180)),
    Kind("pear", r"pears?", (600, 1000), (3, 7), False, (10, 25), False, (100, 150)),
    Kind("peach", r"peach(?:es)?", (400, 1000), (2, 4), True, (12, 20), True, (90, 130)),
    Kind("nectarine", r"nectarines?", (400, 1000), (2, 4), True, (12, 20), True, (90, 130)),
    Kind("plum", r"plums?|prunes?", (500, 1000), (3, 6), False, (10, 20), True, (90, 120)),
    Kind("sweet cherry", r"sweet cherr(?:y|ies)|bing cherr(?:y|ies)|cherr(?:y|ies)", (700, 1100), (4, 7), False,
         (12, 30), True, (60, 75)),
    Kind("sour cherry", r"sour cherr(?:y|ies)|tart cherr(?:y|ies)|pie cherr(?:y|ies)|montmorency", (700, 1100),
         (3, 5), True, (10, 20), True, (55, 70)),
    Kind("apricot", r"apricots?", (300, 900), (3, 5), True, (12, 20), True, (90, 120)),
    Kind("fig", r"figs?", (100, 300), (1, 3), True, (10, 20), False, (110, 170)),  # the main crop, not the breba
    # American persimmons need a male tree nearby; Asian ones mostly don't: said as needing one, the safe side
    Kind("persimmon", r"persimmons?", (100, 400), (3, 6), False, (15, 25), False, (150, 180)),
    Kind("pawpaw", r"paw ?paws?", (400, 900), (4, 7), False, (8, 15), False, (130, 160)),
    Kind("mulberry", r"mulberr(?:y|ies)", (400, 800), (2, 4), True, (15, 30), False, (45, 60)),
)
_TREE_WORDS = re.compile(r"\b(trees?|orchard|dwarf|semi-dwarf|standard)\b", re.I)


# The fruit's own noun, so a variety named in the fruit's words ("Bing cherry") stays the variety
_FRUIT_NOUN = re.compile(r"(?<![a-z])(?:crab ?apples?|apples?|pears?|peach(?:es)?|nectarines?|plums?|prunes?|"
                         r"cherr(?:y|ies)|apricots?|figs?|persimmons?|paw ?paws?|mulberr(?:y|ies))(?![a-z])", re.I)


# A fruit's name in something that isn't a fruit tree
_NOT_A_TREE = re.compile(r"\b(tomato(?:es)?|tomatillos?|ivy|shaped|tv|macbook|iphone|ipad|imac|watch|pie|jam)\b", re.I)


def kind_in(name: str) -> Optional[Kind]:
    """Pure logic. The fruit a name holds ("Honeycrisp apple tree" is an apple; sour cherry before sweet), or None."""
    lowered = (name or "").lower()
    found = [k for k in KINDS if re.search(rf"(?<![a-z])(?:{k.words})(?![a-z])", lowered)]
    if not found:
        return None
    return next((k for k in found if k.name == "sour cherry"), found[0])


_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "eleven": 11, "twelve": 12}


def _count(name: str) -> int:
    """Pure logic. How many trees a name says ("2 Elberta peaches", "seven plums", "Apples (3)", "Gala apple x4");
    1 when it doesn't."""
    said = (name or "").lower()
    m = re.match(r"\s*(\d+|" + "|".join(_NUMBERS) + r")\b", said)
    if m:
        return _NUMBERS.get(m.group(1)) or int(m.group(1))
    m = re.search(r"\((\d+)\)\s*$|\bx\s*(\d+)\s*$", said)  # "Apples (3)", "Gala apple x4"
    return int(m.group(1) or m.group(2)) if m else 1


def _variety(name: str, kind: Kind) -> str:
    """Pure logic. The variety a name gives before its fruit ("Honeycrisp" in "Honeycrisp apple tree"), or "".
    A variety after the fruit, behind a dash or in quotes ("Apple tree - Liberty"), comes first."""
    after = re.search(r"\s[-–:]\s*([A-Za-z][\w' ]+)$|[\"']([^\"']+)[\"']", name)  # "Apple tree - Liberty", 'Apple "Gala"'
    if after:
        return (after.group(1) or after.group(2)).strip()
    before = _FRUIT_NOUN.split(name, maxsplit=1)[0]  # the fruit's own noun: "Bing" stays the variety of a cherry
    before = re.sub(r"^\s*(\d+|" + "|".join(_NUMBERS) + r")\b", "", before, flags=re.I)
    before = re.sub(r"\b(sweet|sour|tart|pie)\b", "", before, flags=re.I)
    before = _TREE_WORDS.sub("", before).strip(" ,-")
    return before


def trees(context) -> list[dict]:
    """His fruit trees from Maintenance: [{name, kind, variety, count, asset_id}], by the fruit in each asset's name,
    in the Garden/Plant category or with a tree word in the name, never tomatoes, ivy or a "pear-shaped" anything;
    [] without Maintenance or trees."""
    maintenance = getattr(context, "maintenance", None)
    out = []
    for asset in (maintenance.all_assets() if maintenance is not None else []):
        kind = kind_in(asset.name)
        if kind is None or _NOT_A_TREE.search(asset.name):
            continue
        if getattr(asset, "category", "Garden/Plant") != "Garden/Plant" and not _TREE_WORDS.search(asset.name):
            continue  # an "Apple TV" in Appliances isn't a tree
        out.append({"name": asset.name, "kind": kind, "variety": _variety(asset.name, kind),
                    "count": _count(asset.name), "asset_id": asset.asset_id})
    return out


def _last_frost(context, today: date) -> Optional[date]:
    """His last spring frost for the season ahead (core/planting_now._frost: the same date the garden uses)."""
    from core.planting_now import _frost

    return _frost(context, today)


def calendar(kinds: list[Kind], last_frost: date, first_frost: Optional[date] = None) -> list[tuple]:
    """Pure logic. The orchard's year for these kinds: [(day, job, kinds)] in date order, from the last spring frost
    (bloom is taken as two weeks before it, the frost watch the weeks around it) and, for the fall jobs, the first.
    Thinning only for the kinds that are thinned (never figs or persimmons); dates said without a leading zero."""
    if not kinds:
        return []
    bloom = last_frost - timedelta(days=14)
    pome = [k.name for k in kinds if not k.stone]
    stone = [k.name for k in kinds if k.stone]
    jobs = []
    if pome:
        jobs.append((last_frost - timedelta(days=70), "Dormant pruning, on a dry day above freezing", pome))
    if stone:
        jobs.append((bloom - timedelta(days=10), "Prune stone fruit near bloom (less disease than in deep winter)",
                     stone))
    every = [k.name for k in kinds]
    jobs.append((last_frost - timedelta(days=42), "Dormant oil spray before bud break, above 40°F with no rain due",
                 every))
    jobs.append((bloom, "Bloom: watch the frost forecast; cover small trees on a frosty night", every))
    thinned = [k.name for k in kinds if k.name in ("apple", "pear", "peach", "nectarine", "plum", "apricot")]
    if thinned:
        jobs.append((bloom + timedelta(days=35), "Thin fruit to one every 6 to 8 inches once it has set", thinned))
    jobs.append((date(last_frost.year, 7, 15), "Summer pruning: cut water sprouts and suckers", every))
    for k in kinds:
        end = bloom + timedelta(days=k.ripe_days[1])
        jobs.append((bloom + timedelta(days=k.ripe_days[0]), f"{k.name.capitalize()} harvest can begin (to about "
                     f"{end:%B} {end.day})", [k.name]))
    fall = (first_frost - timedelta(days=14)) if first_frost else date(last_frost.year, 10, 15)
    jobs.append((fall, "Fall cleanup: rake dropped fruit and leaves, trunk guards against mice and rabbits", every))
    return sorted(jobs, key=lambda j: j[0])


def pollination_gaps(found: list[dict]) -> list[str]:
    """Pure logic. The kinds he has only one named variety of that need a second to set fruit (a tree whose variety
    isn't in its name makes no claim)."""
    gaps = []
    for kind in {t["kind"] for t in found if not t["kind"].self_fruitful}:
        varieties = {t["variety"].lower() for t in found if t["kind"] == kind}
        if "" in varieties:
            continue  # a tree whose variety isn't in its name: no claim either way
        if len(varieties) < 2 and sum(t["count"] for t in found if t["kind"] == kind) >= 1:
            gaps.append(kind.name)
    return sorted(gaps)


def say_month(context, today: Optional[date] = None) -> str:
    """The orchard's jobs in the next 30 days for the kinds he has, each with its day and his trees, and a kind
    missing its pollination partner; or what's needed first (trees, his frost date).
    A harvest already under way (started, not yet ended) is said too."""
    from core.planting_now import _first_frost

    today = today or date.today()
    found = trees(context)
    if not found:
        return ("No fruit trees in your records yet. Add each one in Maintenance with its fruit in the name, like "
                "\"Honeycrisp apple tree\" or \"2 Elberta peaches\", and I'll keep the orchard's year.")
    frost = _last_frost(context, today)
    if frost is None:
        return ("I need your last spring frost to date the orchard's work: tell me (\"my last frost is April 20\"). "
                f"You have {len(found)} fruit tree entries.")
    kinds = sorted({t["kind"] for t in found}, key=lambda k: k.name)
    jobs = []
    for year_frost in (frost - timedelta(days=365), frost):  # the season now ending and the one ahead
        first = _first_frost(context, year_frost)
        jobs += [j for j in calendar(kinds, year_frost, first) if today <= j[0] <= today + timedelta(days=30)]
        bloom = year_frost - timedelta(days=14)
        for k in kinds:  # a harvest already under way is still the orchard's job
            start, end = bloom + timedelta(days=k.ripe_days[0]), bloom + timedelta(days=k.ripe_days[1])
            if start < today <= end:
                jobs.append((today, f"{k.name.capitalize()} harvest is under way (to about {end:%B} {end.day})",
                             [k.name]))
    parts = []
    for day, job, names in sorted(jobs, key=lambda j: j[0]):
        which = ", ".join(t["name"] for t in found if t["kind"].name in names)
        parts.append(f"{day:%B} {day.day}: {job} ({which})")
    out = ("The orchard in the next 30 days: " + "; ".join(parts) + "."
           if parts else "Nothing in the orchard's calendar falls in the next 30 days.")
    gaps = pollination_gaps(found)
    if gaps:
        out += (" " + ", ".join(gaps).capitalize() + (" needs" if len(gaps) == 1 else " need") + " a second variety "
                "nearby to set fruit, and your records show only one.")
    return out + " Dates are general guidance from your frost date: the buds on your own trees come first."


def say_kind(name: str) -> str:
    """One fruit's needs, as general guidance."""
    kind = kind_in(name)
    if kind is None:
        return "Which fruit? I know " + ", ".join(k.name for k in KINDS) + "."
    return (f"{kind.name.capitalize()} trees need about {kind.chill[0]} to {kind.chill[1]} chill hours (below 45°F "
            f"over winter); they bear in {kind.bearing[0]} to {kind.bearing[1]} years (dwarf sooner); "
            + ("one variety alone sets fruit" if kind.self_fruitful else "they need a second variety nearby to "
               "pollinate") + f"; space them {kind.spacing[0]} to {kind.spacing[1]} feet apart (dwarf to standard); "
            + ("prune near bloom, as stone fruit" if kind.stone else "prune while dormant in late winter")
            + f"; fruit ripens about {kind.ripe_days[0]} to {kind.ripe_days[1]} days after bloom. These are usual "
            "figures; your variety's tag or nursery comes first.")


_OTHER_TREE = re.compile(r"\b(oak|maple|pine|spruce|fir|cedar|birch|walnut|pecan|hickory|chestnut|hazelnut|almond|lemon|"
                         r"lime|orange|grapefruit|avocado|olive|banana|money|christmas|willow|elm|poplar|cottonwood|"
                         r"locust|sycamore)\s+trees?\b", re.I)


def say_bearing(context, words: str = "", today: Optional[date] = None) -> str:
    """For "how long until my apple trees produce?": the kind his words name (else each kind he has), its years to
    first fruit (dwarf to standard), and for each of his trees of it with a planting date in Maintenance (its
    purchase date), the year it should start; without a date, asked for."""
    today = today or date.today()
    kind = kind_in(words)
    other = _OTHER_TREE.search(str(words or ""))
    if kind is None and other:  # "my walnut trees": a tree she has no figures for, never his apples' answer
        return (f"I don't have bearing figures for {other.group(1).lower()} trees; I know " + ", ".join(
            k.name for k in KINDS) + ".")
    mine = [t for t in trees(context) if kind is None or t["kind"] == kind]
    kinds = [kind] if kind is not None else list(dict.fromkeys(t["kind"] for t in mine))
    if not kinds:
        return ("Which fruit? Like \"how long until apple trees bear?\". I know " + ", ".join(k.name for k in KINDS)
                + ".")
    lines = []
    for k in kinds:
        line = (f"{k.name.capitalize()} trees bear in about {k.bearing[0]} to {k.bearing[1]} years from planting "
                "(dwarf soonest, standard latest)")
        dated = []
        maintenance = getattr(context, "maintenance", None)
        for tree in (t for t in mine if t["kind"] == k):
            asset = maintenance.get_asset(tree["asset_id"]) if maintenance is not None else None
            planted = re.match(r"\s*(\d{4})", str(getattr(asset, "purchase_date", "") or ""))  # "2024-04-10", "2024"
            if not planted:
                dated.append(f"{tree['name']}: no planting date (add the year it went in as its purchase date in Maintenance)")
                continue
            year = int(planted.group(1))
            first, last = year + k.bearing[0], year + k.bearing[1]
            when = (f"should be bearing by now (planted {year})" if today.year >= last else
                    f"planted {year}, so about {first} to {last}" if today.year < first else
                    f"planted {year}, so any year now, by {last}")
            dated.append(f"{tree['name']} {when}")
        lines.append(line + (": " + "; ".join(dated) if dated else "") + ".")
    return (" ".join(lines) + " Pick off the first blossoms for a year or two so the roots and branches come first; "
            "full sun, a pollinator where it needs one and no heavy nitrogen bring it sooner. Usual figures; the "
            "variety's tag or nursery comes first.")


def without_prune(words: str) -> str:
    """Pure logic. His words without the verb prune ("prune", "pruning", "pruned", and "prunes" after "it", "he" or
    "she"; "prune trees" kept), which `kind_in` would read as prunes, the plums ("when do I prune raspberries?" had got
    the plums' answer:
    a sweep, 2026-12-02)."""
    said = re.sub(r"\bprun(?:e|ed|ing)\b(?!\s+(?:trees?|plums?))", " ", str(words or ""), flags=re.I)  # "prune trees"
    return re.sub(r"\b(?:it|he|she|one) prunes\b", " ", said, flags=re.I)


BRAMBLES = ("Red raspberries, summer-bearing: they fruit on last year's canes, so right after harvest cut every cane "
            "that fruited to the ground, and in late winter thin the new ones to the strongest 3 to 5 a foot of row, "
            "tipped back to about 5 ft. Fall-bearing (everbearing) red raspberries are simplest: cut every cane to the "
            "ground in late winter for one big fall crop. Black raspberries: tip new canes at about 2 to 2 1/2 ft in "
            "summer, and shorten their side shoots in late winter. Erect blackberries: top new canes at 3 to 4 ft in "
            "summer and cut the side shoots back to 12 to 18 in in late winter; old fruited canes out after harvest. "
            "Burn or bin the old canes: they carry disease.")


BLACKBERRIES = ("Pruning blackberries: a cane grows one year and fruits the next, so right after harvest cut every "
                "cane that fruited to the ground. Erect blackberries: tip the new canes at 3 to 4 ft in summer so they "
                "branch, then in late winter cut those side branches back to 12 to 18 in and keep the strongest 4 to 6 "
                "canes a plant. Trailing and semi-erect thornless kinds: let the new canes grow long, tie them along "
                "the trellis in late winter, and shorten their side shoots to about 12 in. Fall-fruiting (primocane) "
                "kinds like Prime-Ark: mow to the ground in late winter for a fall crop. Burn or bin the old canes: "
                "they carry disease.")


def prune_when(context, words: str = "", today: Optional[date] = None) -> str:
    """For "when should I prune my apple trees?": the kind his words name (else his trees' kinds), pome fruit while
    dormant in late winter (about 8 to 4 weeks before his last frost) and stone fruit near bloom (about 2 weeks either
    side of it), with dates from his frost when he's set one, and how: dead, damaged and crossing wood first, never
    more than a quarter a year; raspberries and blackberries (never a rose's or a grape's canes) their own, red, black
    and blackberry each said (`BRAMBLES`), and blackberries asked alone just theirs (`BLACKBERRIES`)."""
    today = today or date.today()
    if re.search(r"\bblackberr\w*\b", str(words or ""), re.I) and not re.search(r"\braspberr\w*", str(words or ""), re.I):
        return BLACKBERRIES  # blackberries asked alone get their own (a berry sweep, 2026-12-13)
    if re.search(r"\b(?:raspberr\w*|blackberr\w*|brambles?)\b", str(words or ""), re.I):
        return BRAMBLES  # cane fruit, never a tree's (a sweep, 2026-12-02)
    kind = kind_in(without_prune(words))  # the verb "prune" is never the plums' "prunes"
    kinds = [kind] if kind is not None else list(dict.fromkeys(t["kind"] for t in trees(context)))
    if not kinds:
        return "Which fruit? Like \"when should I prune my apple trees?\"."
    frost = _last_frost(context, today)
    lines = []
    for k in kinds:
        if k.stone:
            when, note = "near bloom in dry weather", " (late winter cuts invite disease in stone fruit)"
            span = (frost - timedelta(weeks=2), frost + timedelta(weeks=2)) if frost else None
        else:
            when, note = "while dormant in late winter, before the buds break", ""
            span = (frost - timedelta(weeks=8), frost - timedelta(weeks=4)) if frost else None
        dated = f", about {span[0]:%b} {span[0].day} to {span[1]:%b} {span[1].day} from your last frost" if span else ""
        lines.append(f"{k.name.capitalize()} trees: prune {when}{dated}{note}.")
    tail = "" if frost else " Tell me your last spring frost (\"my last frost is April 20\") and I'll put dates on it."
    return (" ".join(lines) + " Take out dead, damaged and crossing branches first, then open the center to light; "
            "never more than a quarter of the tree in a year. Summer is for pulling water sprouts." + tail)
