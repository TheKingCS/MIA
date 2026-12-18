"""
core.kitchen_measures
=======================

Kitchen measures said in his words, worked out in code (the hundred-and-eighty-fourth mixed sweep, 2026-12-18: "what's
half of 3/4 cup?", "double 2/3 cup", "I need to triple a recipe that calls for 1/3 cup oil", "how many sticks of
butter is a cup?", "how much does a gallon of water weigh?", "how many cups is a pound of sugar?", "how much is a
pinch?" went to the model, and "how many eggs in a dozen and a half?" got "No flock in MIA yet"):

- **A measure scaled** (`scaled`): half, a third, a quarter, double, triple or some times a cup, tablespoon or
  teaspoon measure ("3/4 cup", "1 1/2 cups"), said back as a cook measures it: cups to the eighth, else
  tablespoons and teaspoons.
- **Kitchen facts** (`FACTS`): butter's sticks, water's weight, sugar and flour by the pound, a pinch and a dash,
  a dozen and a half.

`answer` gives None for anything else. Read only.
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_TSP = {"cup": 48, "tablespoon": 3, "teaspoon": 1}
_UNIT = r"(?P<unit>cups?|c|tablespoons?|tbsp?s?|tbl|teaspoons?|tsps?)"
_QTY = r"(?P<qty>\d+(?:\s+\d+/\d+)?|\d+/\d+|\d*\.\d+|a half|half a|a|one)"
_FACTORS = {"half": Fraction(1, 2), "halve": Fraction(1, 2), "a third": Fraction(1, 3), "a quarter": Fraction(1, 4),
            "double": Fraction(2), "triple": Fraction(3), "quadruple": Fraction(4)}
_FACTOR = r"(?P<factor>half|halve|a third|a quarter|double|triple|quadruple)"
# "what's half of 3/4 cup", "double 2/3 cup", "triple 1/3 cup of oil"
_SCALE = re.compile(r"^\s*(?:hey mia,?\s*)?(?:what(?:'s| is)\s+|how much is\s+)?" + _FACTOR + r"\s+(?:of\s+)?" + _QTY + r"\s*"
                    + _UNIT + r"(?:\s+(?:of\s+)?[a-z ]{1,25}?)?\s*[?.!]*\s*$", re.I)
# "I need to triple a recipe that calls for 1/3 cup oil", "if I double a recipe with 3/4 cup sugar"
_SCALE_RECIPE = re.compile(r"^\s*(?:hey mia,?\s*)?(?:i (?:need|want) to |if i |how do i |how much is it (?:if|when) i )?"
                           + _FACTOR + r"\s+(?:a|the|my) recipe (?:that )?(?:calls for|needs|with|has|that has|using)\s+"
                           + _QTY + r"\s*" + _UNIT + r"(?:\s+(?:of\s+)?(?P<what>[a-z ]{1,25}?))?\s*[?.!]*\s*$", re.I)

FACTS = (
    (r"\bsticks? of butter\b[^?]*\b(?:is|in|make|equal\w*)\b[^?]*\bcup\b|\bcups?\b[^?]*\bsticks? of butter\b|"
     r"\bhow (?:much|many \w+) is (?:a|one) stick of butter\b",
     "Butter (US sticks): 1 stick is 1/2 cup, 8 tablespoons, 4 oz or 113 g, so a cup is 2 sticks and a pound is 4."),
    (r"\b(?:how much|what) does (?:a|one) gallon of water weigh\b|\bweight of (?:a|one) gallon of water\b",
     "A US gallon of water weighs about 8.34 lb (3.79 kg); a quart about 2.1 lb, a liter 1 kg (2.2 lb)."),
    (r"\bhow many cups\b[^?]*\b(?:a|one|in a) pound of (?:white |granulated |brown |powdered |confectioners'? )?sugar\b|"
     r"\b(?:a|one) pound of (?:white |granulated |brown |powdered |confectioners'? )?sugar\b[^?]*\bhow many cups\b",
     "A pound of sugar: granulated about 2 1/4 cups, brown (packed) about 2 1/4 cups, powdered about 3 3/4 cups "
     "unsifted."),
    (r"\bhow many cups\b[^?]*\b(?:a|one|in a) pound of (?:all[- ]purpose |bread |whole wheat )?flour\b",
     "A pound of all-purpose flour is about 3 1/2 to 4 cups, spooned and levelled (about 120 g a cup)."),
    (r"\bhow much is (?:a|one) (?:pinch|dash|smidgen)\b|\bwhat(?:'s| is) (?:a|one) (?:pinch|dash|smidgen)\b",
     "A pinch is about 1/16 teaspoon (what you hold between thumb and finger), a dash about 1/8 teaspoon, a "
     "smidgen about 1/32. To taste, start there."),
    (r"\bhow many (?:eggs )?(?:is|are|in) (?:a )?dozen and a half\b",
     "A dozen and a half is 18."),
)


def _qty(text: str) -> Optional[Fraction]:
    """Pure logic. A quantity as said ("3/4", "1 1/2", "0.5", "a", "a half") as a fraction; None if unreadable."""
    said = text.strip().lower()
    if said in ("a", "one"):
        return Fraction(1)
    if said in ("a half", "half a"):
        return Fraction(1, 2)
    try:
        if " " in said:
            whole, part = said.split(None, 1)
            return Fraction(int(whole)) + Fraction(part)
        return Fraction(said).limit_denominator(16)
    except (ValueError, ZeroDivisionError):
        return None


def _unit(text: str) -> str:
    """Pure logic. "cups", "tbsp", "tsp" as cup, tablespoon or teaspoon."""
    said = text.lower()
    if said.startswith("c"):
        return "cup"
    return "tablespoon" if said.startswith(("tablespoon", "tb")) else "teaspoon"


def _mixed(value: Fraction) -> str:
    """Pure logic. 1 1/2, 3/8, 2."""
    whole, part = divmod(value.numerator, value.denominator)
    rest = Fraction(part, value.denominator)
    if not rest:
        return str(whole)
    return f"{whole} {rest}" if whole else str(rest)


def measure(tsp: Fraction) -> str:
    """Pure logic. An amount in teaspoons as a cook measures it: cups when they come to an eighth, a fourth or a third
    (with the tablespoons under a cup), else tablespoons and teaspoons."""
    cups = tsp / 48
    if cups >= Fraction(1, 4) and (cups * 8).denominator == 1 or (cups * 3).denominator == 1 and cups:
        said = f"{_mixed(cups)} cup{'s' if cups > 1 else ''}"
        if cups < 1 and (tsp / 3).denominator == 1:
            said += f" ({tsp // 3} tablespoons)"
        return said
    tbsp, rest = divmod(tsp, 3)
    parts = []
    if tbsp:
        parts.append(f"{int(tbsp)} tablespoon{'s' if tbsp != 1 else ''}")
    if rest:
        parts.append(f"{_mixed(rest)} teaspoon{'s' if rest > 1 else ''}")
    return " and ".join(parts) or "nothing"


def scaled(words: str) -> Optional[str]:
    """Pure logic. "Half of 3/4 cup is 3/8 cup (6 tablespoons)."; None when his words aren't a measure scaled."""
    said = str(words or "").replace("’", "'")
    found = _SCALE.match(said) or _SCALE_RECIPE.match(said)
    if not found:
        return None
    qty = _qty(found.group("qty"))
    if qty is None or qty <= 0:
        return None
    factor = _FACTORS[found.group("factor").lower()]
    unit = _unit(found.group("unit"))
    start = f"{_mixed(qty)} {unit}{'s' if qty > 1 else ''}"
    what = (found.groupdict().get("what") or "").strip()
    if what:
        start += f" of {what}"  # "Triple 1/3 cup of oil"
    result = measure(qty * _TSP[unit] * factor)
    word = found.group("factor").lower()
    word = {"halve": "half", "a third": "a third", "a quarter": "a quarter"}.get(word, word)
    lead = f"{word.capitalize()} of {start}" if word in ("half", "a third", "a quarter") else f"{word.capitalize()} {start}"
    return f"{lead} is {result}."


def answer(words: str) -> Optional[str]:
    """For a kitchen measure scaled or a kitchen fact asked (see the module's opening): the answer, or None."""
    said = str(words or "").replace("’", "'")
    found = scaled(said)
    if found:
        return found
    return next((text for pattern, text in FACTS if re.search(pattern, said, re.I)), None)
