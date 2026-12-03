"""
core.canning_yield
====================

How many jars a bushel makes, and how many bushels his jars take (a sweep, 2026-12-01: "how many jars do I need for a
bushel of tomatoes?" and "how many quarts does a bushel of apples make?" went to the model). From the yield notes of
the USDA's Complete Guide to Home Canning (each food's page: "a bushel weighs 53 pounds and yields 15 to 21 quarts"),
said as the guide's range, a pint as half a quart. A food not in the table is never guessed.

`food_in(words)` finds the food; `say(context, words)` answers from what his words give: the jars a bushel (or the
bushels he names, or a weight of it: "20 pounds of tomatoes") makes, in quarts or pints as he asked, or the bushels a number of quarts or pints takes, with the
pounds; and points to "how long do I process ..." for the time (core/canning_times). `weighed(words)` reads a weight
and only the words it's of ("twenty pounds of roma tomatoes for salsa" is tomatoes; "onions and tomatoes", sugar or two
foods never one food's yield), and a recipe made from it is pointed to its own tested recipe first.
"""

from __future__ import annotations

import math
import re
from typing import Optional

# food: (the words that name it, what it's sold by, its pounds, quarts it yields (low, high), a note)
YIELDS = {
    "tomatoes": (r"tomato(?:es)?", "a bushel", 53, (15, 21), "whole or halved; crushed needs more"),
    "applesauce": (r"apple ?sauce", "a bushel", 48, (15, 18), ""),
    "apples": (r"apples?", "a bushel", 48, (16, 19), "sliced"),
    "peaches": (r"peach(?:es)?", "a bushel", 48, (16, 24), "halved or sliced"),
    "pears": (r"pears?", "a bushel", 50, (16, 25), "halved"),
    "apricots": (r"apricots?", "a bushel", 50, (20, 25), ""),
    "green beans": (r"(?:green|snap|string|bush|pole) beans?", "a bushel", 30, (12, 20), "pressure canned"),
    "beets": (r"beets?", "a bushel (without tops)", 52, (15, 20), "pressure canned"),
    "carrots": (r"carrots?", "a bushel (without tops)", 50, (17, 25), "pressure canned"),
    "corn": (r"(?:sweet )?corn", "a bushel (in husks)", 35, (6, 11), "whole kernel, pressure canned"),
    "peas": (r"(?:green |garden )?peas", "a bushel (in pods)", 30, (5, 10), "shelled, pressure canned"),
    "sweet potatoes": (r"sweet potato(?:es)?", "a bushel", 50, (17, 25), "pressure canned"),
    "pickles": (r"pickles?|cucumbers?", "a bushel", 48, (16, 24), "as pickles"),
    "peppers": (r"peppers?", "a bushel", 25, (10, 15), "pressure canned"),
}
_BUSHELS = re.compile(r"(\d+(?:\.\d+)?|a|one|two|three|four|five|half a)\s+bushels?\b", re.I)
_JARS = re.compile(r"(\d+)\s+(quarts?|pints?|jars?)\b", re.I)
_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "half a": 0.5}


def food_in(words: str) -> Optional[str]:
    """Pure logic. The food his words name (the longest words said win: "sweet potatoes" over potatoes, "applesauce"
    over apples), or None."""
    best, longest = None, 0
    for name, (pattern, *_rest) in YIELDS.items():
        found = re.search(rf"\b(?:{pattern})\b", str(words or ""), re.I)
        if found and len(found.group(0)) > longest:
            best, longest = name, len(found.group(0))
    return best


_NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
                 "nine": 9, "ten": 10, "twelve": 12, "fifteen": 15, "twenty": 20, "twenty five": 25, "thirty": 30,
                 "forty": 40, "fifty": 50, "sixty": 60, "a hundred": 100}
# a weight and the words it's of: "20 pounds of tomatoes", "20 lb. of corn", "twenty pounds of roma tomatoes", "a 25 lb
# box of peaches", "20 lbs tomatoes" (the sweeps and reviews, 2026-12-03)
_WEIGHT = re.compile(r"\b(?P<n>\d+(?:\.\d+)?|" + "|".join(sorted(_NUMBER_WORDS, key=len, reverse=True)) +
                     r")[\s-]*(?:lbs?|pounds?)\.?(?:\s+worth)?(?:\s+(?:box|bag|crate|basket|bucket|case|flat|sack)s?)?"
                     r"(?:\s+of)?\s+(?P<rest>.*)", re.I)
# where the weighed words end: "20 pounds of tomatoes for corn salsa", "... with apple cider vinegar", "..., I did
# peppers last week"
_PHRASE_END = re.compile(r"\b(?:for|with|to|from|into|so|but|because|that|which|i|we|last|this|next|how)\b|[,;?!]|"
                         r"\.(?:\s|$)", re.I)
_OTHER = r"sugar|salt|pectin|vinegar|honey|lemon juice|spices?|water|brine"
# a recipe made from the food, whose jars its own tested recipe gives (never "applesauce", a food in the table)
_RECIPE = re.compile(r"\b(?:salsa|jelly|jellies|jam|jams|preserves|pickled|relish|chutney|ketchup|catsup|juice|soup|stew|"
                     r"chili|(?<!apple )sauce)\b", re.I)


def weighed(words: str) -> Optional[tuple]:
    """Pure logic. The weight his words give and what it's of: (pounds, "food", the table's food, as he named it), (pounds,
    "other", "sugar" or the like), (pounds, "mixed", [foods]), (pounds, "none", "") for a weight of a food the table
    hasn't, or one sharing it ("onions and tomatoes"), or None with no weight. Only the words of the weight count, up to "for", "with",
    a comma and the like ("tomatoes for corn salsa" is tomatoes, "cucumbers with apple cider vinegar" cucumbers)."""
    found = _WEIGHT.search(str(words or ""))
    if found is None:
        return None
    n = found.group("n").lower()
    lb = float(_NUMBER_WORDS.get(n, n) if not re.fullmatch(r"\d+(?:\.\d+)?", n) else n)
    rest = found.group("rest")
    end = _PHRASE_END.search(rest)
    phrase = rest[:end.start()] if end else rest
    hits = sorted((m.start(), -len(m.group(0)), name, m.group(0).lower()) for name, (pattern, *_r) in YIELDS.items()
                  for m in re.finditer(rf"\b(?:{pattern})\b", phrase, re.I))
    names = []
    for _start, _length, name, _said in hits:
        name = "apples" if name == "applesauce" else name
        if name not in names:
            names.append(name)
    if len(names) > 1:
        return lb, "mixed", names
    if names and re.search(r"\b(?:and|or|plus)\b|&", phrase, re.I):  # "onions and tomatoes": a food the table hasn't
        return lb, "none", ""  # shares the weight, so it's never all the named one's (the sixth review)
    if not names:
        other = re.match(rf"\s*(?:[a-z-]+\s+)?({_OTHER})\b", phrase, re.I)
        return (lb, "other", other.group(1).lower()) if other else (lb, "none", "")
    food = names[0]
    if food == "apples" and re.search(r"\bapple ?sauce\b", str(words or ""), re.I):
        return lb, "food", "applesauce", f"{hits[0][3]} for applesauce" if hits[0][3] != "applesauce" else "applesauce"
    return lb, "food", food, hits[0][3]


def say(context, words: str = "") -> str:
    """The answer (see the module's opening); a weight said of the food (`weighed`) is that share of a bushel's yield,
    the food said as he named it, and a recipe from it (salsa, jelly, pickled beets) pointed to its own tested recipe
    first; a weight of sugar, salt or the like is said as not the food's, as is a weight of a food the table hasn't
    ("onions and tomatoes"), and more than one food weighed is asked about, never one's yield; sugar snap or snow peas
    are said as frozen, never canned."""
    said = str(words or "")
    if re.search(r"\b(?:sugar snap|snap|snow|edible[- ]pod)\s+peas\b", said, re.I):  # never the table's shelled peas
        return ("Sugar snap and snow peas aren't canned: they go soft, and there's no tested time for them. The "
                "National Center for Home Food Preservation says freeze them: blanch 1.5 to 3 minutes, cool, bag.")
    found = weighed(said) if not _BUSHELS.search(said) else None
    if found is not None and found[1] != "food":  # the weight's words name no one food of the table
        lb, kind, what = found[0], found[1], found[2]
        food = food_in(said)
        if kind == "mixed":  # "20 pounds of tomatoes and peppers": never one food's yield
            return ("That's more than one food: " + " and ".join(what) + ". Tell me each one's pounds on its own "
                    "(\"how many jars for 20 pounds of tomatoes?\"); they may not even can the same way (tomatoes in a "
                    "water bath with added acid, most vegetables only in a pressure canner), so never in one batch "
                    "unless a tested recipe says so.")
        if kind == "other":  # "20 lbs of sugar for peach jam"
            return (f"That weight is the {what}" + (f", not the {food}" if food else "") + ", so I won't read jars "
                    "from it. Tell me the pounds of the food itself, or a jam's jars from its tested recipe: its yield "
                    "is printed on it.")
        if food is None:
            return ("Which food? I have the USDA guide's yields for " + ", ".join(YIELDS) + ". A food not in it I "
                    "won't guess.")
        return (f"That weight isn't of the {food}, so I won't read jars from it. Tell me the pounds of {food} on their "
                f"own (\"how many jars for 20 pounds of {food}?\").")
    if found is not None:  # "how many jars for 20 pounds of tomatoes?": that share of a bushel
        lb, _kind, food, as_said = found
        _pattern, unit, pounds, (low, high), note = YIELDS[food]
        noted = f" ({note})" if note else ""
        share = lb / pounds
        lo, hi = low * share, high * share
        what = "quarts"
        if re.search(r"\bpints?\b", said, re.I):
            lo, hi, what = lo * 2, hi * 2, "pints"
        jars = max(1, math.ceil(hi))
        span = f"{lo:.1f} to {hi:.1f}" if hi < 3 else f"{lo:.0f} to {math.ceil(hi)}"  # "2 lb": never "1 to 1"
        recipe = _RECIPE.search(said)
        dish = {"pickled": "pickle", "jams": "jam", "jellies": "jelly", "catsup": "ketchup"}.get(
            recipe.group(0).lower(), recipe.group(0).lower()) if recipe else ""
        lead = (f"A {dish} recipe's jars come from its own tested recipe (the National Center for Home Food "
                "Preservation's or Ball's prints the yield and the process: never this table's). Canned plain, "
                if recipe else "")
        plain = f"{lb:g} lb of {as_said} makes about {span} {what}{noted}"
        return (lead + (plain[0].lower() + plain[1:] if lead else plain) + f", from the USDA guide's {low} to {high} "
                f"quarts from {unit} of {pounds} lb: have {jars} jar{'s' if jars != 1 else ''} ready. Ask \"how long do I "
                f"process quarts of {food}?\" for the time at your altitude.")
    food = food_in(said)
    if food is None:
        return ("Which food? I have the USDA guide's yields for " + ", ".join(YIELDS) + ". A food not in it I won't "
                "guess.")
    _pattern, unit, pounds, (low, high), note = YIELDS[food]
    pints = bool(re.search(r"\bpints?\b", said, re.I))
    jars = _JARS.search(said)
    noted = f" ({note})" if note else ""
    tail = f" Ask \"how long do I process quarts of {food}?\" for the time at your altitude."
    if jars and not _BUSHELS.search(said):  # "how many bushels of tomatoes for 40 quarts?"
        want = float(jars.group(1)) / (2 if jars.group(2).lower().startswith("pint") else 1)
        return (f"For {jars.group(1)} {jars.group(2).lower()} of {food}: about {want / high:.1f} to "
                f"{want / low:.1f} bushels ({math.ceil(want / high * pounds):,} to {math.ceil(want / low * pounds):,} "
                f"lb), at the USDA guide's {low} to {high} quarts from {unit} of {pounds} lb{noted}." + tail)
    many = _BUSHELS.search(said)
    count = (_WORDS.get(many.group(1).lower()) or float(many.group(1))) if many else 1
    lo, hi = low * count, high * count
    what = "pints" if pints else "quarts"
    if pints:
        lo, hi = lo * 2, hi * 2
    whose = unit if count == 1 else f"{count:g} bushels"
    verb = "makes" if count == 1 else "make"
    return (f"{whose[0].upper() + whose[1:]} of {food} ({pounds * count:g} lb) {verb} about {lo:g} to {hi:g} {what}"
            f"{noted}, the USDA guide's yield: have that many jars, lids and rings ready." + tail)


def register_canning_yield_actions(registry) -> None:
    """Registers canning_yield (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="canning_yield", domain="kitchen",
        description="How many quarts or pints a bushel of a food makes canned, or how many bushels his jars take "
                    "(the USDA guide's yields).",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("bushel of tomatoes", "quarts does a bushel", "jars for a bushel", "bushels for")))
