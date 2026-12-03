"""
core.canning_yield
====================

How many jars a bushel makes, and how many bushels his jars take (a sweep, 2026-12-01: "how many jars do I need for a
bushel of tomatoes?" and "how many quarts does a bushel of apples make?" went to the model). From the yield notes of
the USDA's Complete Guide to Home Canning (each food's page: "a bushel weighs 53 pounds and yields 15 to 21 quarts"),
said as the guide's range, a pint as half a quart. A food not in the table is never guessed.

`food_in(words)` finds the food; `say(context, words)` answers from what his words give: the jars a bushel (or the
bushels he names, or a weight of it: "20 pounds of tomatoes") makes, in quarts or pints as he asked, or the bushels a number of quarts or pints takes, with the
pounds; and points to "how long do I process ..." for the time (core/canning_times).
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
# a weight of the food said ("20 pounds of tomatoes": a sweep, 2026-12-03, it was taken as a bushel)
_POUNDS = re.compile(r"(\d+(?:\.\d+)?)\s*(?:lbs?|pounds?)\b", re.I)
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


def _as_said(after: str, food: str) -> str:
    """Pure logic. The food as his words named its weight: "cucumbers" (never "pickles"), "apples for applesauce"
    (never "applesauce" weighed), else the table's name."""
    hits = [(m.start(), -len(m.group(0)), name, m.group(0).lower()) for name, (pattern, *_rest) in YIELDS.items()
            for m in [re.search(rf"\b(?:{pattern})\b", after[:50], re.I)] if m]
    if not hits:
        return food
    _start, _length, name, said = min(hits)  # the first named, the longer where two start together
    return said if name == food else f"{said} for {food}"


def _weighed(after: str) -> bool:
    """Pure logic. Whether a weight's words name one of the table's foods ("of tomatoes", "box of peaches", "of roma
    tomatoes", "of honey crisp apples"): up to two describing words before it, never across "and", "or" or "with"
    ("of onions and tomatoes" is the onions' weight: the sixth review)."""
    lead = re.match(r"\s*(?:[a-z-]+\s+)?of\s+", after, re.I)
    if lead is None:
        return False
    rest = after[lead.end():]
    for skip in range(3):
        words = re.match(r"(?:[a-z-]+\s+){%d}" % skip, rest, re.I)
        if words is None or re.search(r"\b(?:and|or|with|for)\b", words.group(0), re.I):
            return False
        if any(re.match(rf"(?:{pattern})\b", rest[words.end():], re.I) for pattern, *_r in YIELDS.values()):
            return True
    return False


def say(context, words: str = "") -> str:
    """The answer (see the module's opening); a weight said of the food is that share of a bushel's yield, and a
    weight of sugar, salt or the like (for a jam) is said as not the food's, as is a weight of a food the table hasn't
    ("onions and tomatoes"); more than one food named is asked about, never one's yield; the food is said as he named
    it (`_as_said`); sugar snap or snow peas are said as frozen, never canned."""
    said = str(words or "")
    if re.search(r"\b(?:sugar snap|snap|snow|edible[- ]pod)\s+peas\b", said, re.I):  # never the table's shelled peas
        return ("Sugar snap and snow peas aren't canned: they go soft, and there's no tested time for them. The "
                "National Center for Home Food Preservation says freeze them: blanch 1.5 to 3 minutes, cool, bag.")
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
    weight = _POUNDS.search(said)
    other = re.match(r"\s*(?:\w+\s+)?of\s+(sugar|salt|pectin|vinegar|honey|lemon juice|spices?|water|brine)"
                     r"(?=\s*(?:$|[?.!,]|for\b|to\b|in\b|and\b|with\b|so\b))", said[weight.end():], re.I) if weight else None
    if other:  # a weight of something else ("20 lbs of sugar for peach jam"): never the food's (the reviews)
        return (f"That weight is the {other.group(1).lower()}, not the {food}, so I won't read jars from it. Tell me the "
                f"pounds of {food} (\"how many jars for 20 pounds of {food}?\"), or a jam's jars from its tested "
                "recipe: its yield is printed on it.")
    named = {("apples" if n == "applesauce" else n) for n, (p, *_r) in YIELDS.items()
             if re.search(rf"\b(?:{p})\b", said, re.I)}
    if weight and len(named) > 1:  # "20 pounds of tomatoes and peppers": a mixed batch, never one food's yield
        return ("That's more than one food: " + " and ".join(sorted(named)) + ". Tell me each one's pounds on its own "
                "(\"how many jars for 20 pounds of tomatoes?\"); they may not even can the same way (tomatoes in a "
                "water bath with added acid, most vegetables only in a pressure canner), so never in one batch unless "
                "a tested recipe says so.")
    if weight and not _weighed(said[weight.end():]):
        return (f"That weight isn't of the {food}, so I won't read jars from it. Tell me the pounds of {food} on their "
                f"own (\"how many jars for 20 pounds of {food}?\").")
    if weight and not _BUSHELS.search(said):  # "how many jars for 20 pounds of tomatoes?": that share of a bushel
        lb = float(weight.group(1))
        share = lb / pounds
        lo, hi = low * share, high * share
        what = "quarts"
        if re.search(r"\bpints?\b", said, re.I):
            lo, hi, what = lo * 2, hi * 2, "pints"
        jars = max(1, math.ceil(hi))
        span = f"{lo:.1f} to {hi:.1f}" if hi < 3 else f"{lo:.0f} to {math.ceil(hi)}"  # "2 lb": never "1 to 1"
        return (f"{lb:g} lb of {_as_said(said[weight.end():], food)} makes about {span} {what}{noted}, from the USDA guide's {low} to {high} quarts "
                f"from {unit} of {pounds} lb: have {jars} jar{'s' if jars != 1 else ''} ready." + tail)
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
