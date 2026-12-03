"""
core.maple_syrup
==================

Making maple syrup, in code (the nineteenth live sweep, 2026-12-01: "I want to make maple syrup" got an empty answer
from the model after a minute). The long-standing sugaring rules of thumb (state extension and maple producers'
guides): sap is about 2% sugar, so about 40 gallons boil down to one of syrup; a tap gives about 10 gallons of sap
a season (5 to 15), so about a quart of syrup a tap; a tree takes one tap at 10 to 12 inches across at chest height,
two at about 18 to 20 inches; the sap runs in late winter when days thaw above freezing after nights below it, for
4 to 6 weeks; it's boiled outdoors (the steam would peel a kitchen's wallpaper) and finished at 7 degrees F above
water's boiling point (about 219 F at sea level).

- `say(context, words)`: for "I want to make maple syrup", "how many trees do I need for a gallon?": the taps and
  trees for the gallons his words want (one when none is said), when to tap, what it takes, and how to finish it.
- `taps_for(words)`: for "how many taps per tree?" or "on a 20 inch tree": a maple's taps by its diameter at chest
  height (`TAPS_BY_DIAMETER`: under 10 inches none, 10 to 17 one, 18 to 24 two, 25 and up three).

Read only. Nothing here is his record; it's the rule of thumb, said as that.
"""

from __future__ import annotations

import math
import re
from typing import Optional

SAP_TO_SYRUP = 40  # gallons of sap to a gallon of syrup, at about 2% sugar
# the boil's hours: a flat pan over a wood fire boils off roughly a gallon an hour for each square foot of pan (the
# producers' rule of thumb), so the pan's size sets the day
BOIL = ("Boiling sap down is slow: a flat pan over a hot wood fire boils off roughly a gallon of water an hour for each "
        "square foot of pan, so a 2 by 3 ft pan takes 40 gallons of sap (a gallon of syrup) in about 6 to 8 hours, and "
        "a turkey-fryer pot 10 hours or more. Keep the sap 1 to 2 inches deep and add more as it boils down, never let "
        "the pan run dry, and finish the last few gallons indoors on the stove to 7 F above water's boiling point "
        "(about 219 F at sea level). Do it outdoors: the steam would peel the kitchen's wallpaper.")
SAP_A_TAP = 10  # gallons a tap a season (5 to 15)
_GALLONS = re.compile(r"(?<![\w/])(\d+/\d+|\d+(?:\.\d+)?|a|one|two|three|four|five|half a)\s*(gallons?|quarts?|pints?)"
                      r"\b(?P<sap> of sap)?", re.I)
_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "half a": 0.5}


def gallons_wanted(words: str) -> Optional[float]:
    """Pure logic. The syrup his words want, in gallons ("a gallon", "1/2 gallon", "3 quarts"; "40 gallons of sap"
    is a gallon of syrup), or None."""
    found = _GALLONS.search(str(words or ""))
    if not found:
        return None
    raw = found.group(1).lower()
    if "/" in raw:
        top, bottom = raw.split("/")
        many = float(top) / float(bottom) if float(bottom) else 0.0
    else:
        many = float(raw) if raw[0].isdigit() else _WORDS[raw]
    unit = found.group(2).lower()
    many = many / 4 if unit.startswith("quart") else many / 8 if unit.startswith("pint") else many
    return many / SAP_TO_SYRUP if found.group("sap") else many  # "40 gallons of sap" is a gallon of syrup


# a tree's taps by its trunk's diameter at chest height: (up to inches, taps), the usual conservative guidance
TAPS_BY_DIAMETER = ((9, 0), (17, 1), (24, 2), (999, 3))


def taps_for(words: str) -> str:
    """Pure logic. For "how many taps per tree?": a maple's taps by its diameter at chest height (`TAPS_BY_DIAMETER`),
    for the inches his words give, else the whole rule."""
    found = re.search(r"\b(\d{1,2})\s*(?:-\s*)?(?:inch(?:es)?|in\b|\")", str(words or ""), re.I)
    rule = ("under 10 inches across at chest height, none yet; 10 to 17 inches, one tap; 18 to 24, two; 25 and up, "
            "three, never more")
    if found:
        inches = int(found.group(1))
        taps = next(t for top, t in TAPS_BY_DIAMETER if inches <= top)
        said = "no taps yet (let it grow)" if taps == 0 else f"{taps} tap{'s' if taps != 1 else ''}"
        return (f"A {inches} inch maple: {said}. The rule: {rule}. Each tap gives about 10 gallons of sap a season, "
                "about a quart of syrup; move the hole a few inches each year.")
    return (f"Taps by the tree's diameter at chest height: {rule}. Each tap gives about 10 gallons of sap a season, "
            "about a quart of syrup; move the hole a few inches each year.")


def say(context, words: str = "") -> str:
    """The taps and trees for the syrup his words want (a gallon when none is said), when to tap, what it takes and
    how to finish it; how long boiling sap down takes (`BOIL`; never how long syrup keeps or sap sits); "when do I tap?" leads with when; "how many taps per tree?" a tree's taps by its size
    (`taps_for`)."""
    if re.search(r"\bhow long\b[^?]*\b(?:boil\w*|evaporat\w*)\b", str(words or ""), re.I) and re.search(
            r"\bsap\b|\bboil\w* (?:it )?down\b", str(words or ""), re.I) and not re.search(
            r"\b(?:keep|keeps|last|store|sit|sterili\w*|jars?|before)\b", str(words or ""), re.I):
        return BOIL  # the boil's hours (a whole-turn sweep, 2026-12-03)
    if re.search(r"\bhow many taps\b[^?]*\btrees?\b|\btaps (?:per|on|in|for) (?:a |each )?(?:\d+ ?(?:inch|in)\w* )?"
                 r"(?:maple )?tree\b", str(words or ""), re.I):
        return taps_for(words)
    when = ("Tap in late winter, when days thaw above freezing after nights below it; the run lasts 4 to 6 weeks, and "
            "it's over when the buds swell (the syrup turns bitter). ")
    if re.search(r"\bwhen\b", str(words or ""), re.I):
        return when + _amounts(gallons_wanted(words) or 1.0)
    return _amounts(gallons_wanted(words) or 1.0, when)


def _amounts(gallons: float, when: str = "") -> str:
    """Pure logic. The sap, taps and trees for `gallons` of syrup (a tree 10 to 17 inches one tap, 18 to 24 two:
    `TAPS_BY_DIAMETER`), `when` to tap, what it takes and the finish."""
    sap = gallons * SAP_TO_SYRUP
    taps = max(1, math.ceil(sap / SAP_A_TAP))
    amount = f"{gallons:g} gallon{'s' if gallons != 1 else ''}"
    return (f"For {amount} of syrup: about {sap:g} gallons of sap (it's about 2% sugar, so 40 to 1), and at about "
            f"10 gallons a tap a season, about {taps} tap{'s' if taps != 1 else ''}; a sugar maple 10 to 17 inches "
            "across at chest height takes one tap, 18 to 24 inches two, so that's about "
            f"{taps} tree{'s' if taps != 1 else ''} of the smaller size (red and black maples work too, a little less "
            f"sweet). {when}You need spiles (taps), buckets or tubing, and a way to boil a lot of water outdoors: the steam is "
            "too much for a kitchen. Keep the sap cold and boil it within a day or two; it's syrup at 7 degrees F "
            "above where water boils for you (about 219 F at sea level). Filter it hot and jar it hot.")


def register_maple_syrup_actions(registry) -> None:
    """Registers maple_syrup (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="maple_syrup", domain="today",
        description="Making maple syrup: the taps and trees for the syrup he wants, when to tap, what it takes, and "
                    "how to finish it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: say(c, str(a.get("question") or "")), prompt_arg="question",
        trigger_phrases=("maple syrup", "tap maple", "tapping maple", "sugar maples", "maple sap"),
    ))
