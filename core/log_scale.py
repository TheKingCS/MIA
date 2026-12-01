"""
core.log_scale
================

"How many board feet in a log?" worked out in code (a sweep, 2026-12-01: it went to the model; sawing his own lumber
is producing for himself and for sale). From the log's small-end diameter inside the bark and its length, his words
("a 16 inch log 10 feet long"), by the three log rules mills and foresters use, each said as what it is:

- **Doyle** `(D - 4)^2 * L / 16`: what many hardwood mills buy by; it short-counts small logs badly.
- **Scribner** (its usual formula form) `(0.79 D^2 - 2 D - 4) * L / 16`: common for softwoods in the West.
- **International 1/4 inch** (`international`): each 4-foot piece at `0.22 d^2 - 0.71 d`, the log growing half an inch
  every 4 feet from the small end, times 0.905 for a quarter-inch kerf: the closest to what a small mill really saws.

Then what that lumber is worth rough-sawn at typical prices a board foot (`ROUGH_BF`, hardwood and softwood, said as
typical), and what custom sawing pays a portable mill (`CUSTOM_BF`, `CUSTOM_HOUR`). Without a diameter and a length
it asks for them. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

ROUGH_BF = {"hardwood": (1.50, 3.50), "softwood": (0.60, 1.25)}  # green, rough-sawn, a board foot, late 2026
CUSTOM_BF = (0.35, 0.60)  # custom sawing on a portable mill, a board foot
CUSTOM_HOUR = (75.0, 125.0)  # or by the hour
SAWMILL = {"manual": (4000.0, 8000.0), "hydraulic": (25000.0, 60000.0)}  # a new portable band mill
_DIAMETER = re.compile(r"(\d{1,2}(?:\.\d+)?)\s*(?:-\s*)?(?:\"|in\b|inch(?:es)?|-inch)", re.I)
_LENGTH = re.compile(r"(\d{1,2}(?:\.\d+)?)\s*(?:-\s*)?(?:'|ft\b|feet|foot|-foot)", re.I)
_FEET_INCHES = re.compile(r"(\d{1,2})\s*'\s*(\d{1,2})\s*\"")  # 8'6"
_HARDWOOD = re.compile(r"\b(?:oak|maple|cherry|walnut|hickory|ash|birch|beech|poplar|locust|elm|sycamore|hardwood)s?\b",
                       re.I)
_SOFTWOOD = re.compile(r"\b(?:pine|spruce|fir|cedar|hemlock|larch|tamarack|cypress|redwood|softwood)s?\b", re.I)


def doyle(diameter: float, length: float) -> float:
    """Pure logic. Board feet by the Doyle rule (small-end diameter inside bark in inches, length in feet)."""
    return max(0.0, (diameter - 4) ** 2 * length / 16)


def scribner(diameter: float, length: float) -> float:
    """Pure logic. Board feet by the Scribner rule, in its usual formula form."""
    return max(0.0, (0.79 * diameter ** 2 - 2 * diameter - 4) * length / 16)


def international(diameter: float, length: float) -> float:
    """Pure logic. Board feet by the International 1/4-inch rule: each 4-foot piece at 0.22 d^2 - 0.71 d, the
    diameter growing half an inch a piece from the small end, a short last piece pro rata, times 0.905."""
    total, d, left = 0.0, diameter, length
    while left > 0:
        piece = min(4.0, left)
        total += (0.22 * d ** 2 - 0.71 * d) * piece / 4
        d += 0.5
        left -= piece
    return max(0.0, total * 0.905)


def sizes(words: str) -> tuple[Optional[float], Optional[float]]:
    """Pure logic. (small-end diameter in inches, length in feet) from his words, either None when not said; a length
    in feet and inches (8'6") read as one, never its inches as the diameter."""
    text = str(words or "")
    feet_inches = _FEET_INCHES.search(text)  # 8'6" is a length: never read its 6" as the diameter
    length = None
    if feet_inches:
        length = float(feet_inches.group(1)) + float(feet_inches.group(2)) / 12
        text = text[:feet_inches.start()] + " " + text[feet_inches.end():]
    d = _DIAMETER.search(text)
    l_ = _LENGTH.search(text)
    if length is None and l_:
        length = float(l_.group(1))
    return (float(d.group(1)) if d else None), length


def say(context, words: str = "") -> str:
    """The answer (see the module's opening): the three rules' board feet, the lumber's rough-sawn worth for the wood
    his words name (both kinds when none), and what custom sawing pays; asks for the sizes when they're missing."""
    from core.region import money

    diameter, length = sizes(words)
    if not diameter or not length or not 6 <= diameter <= 60 or not 4 <= length <= 40:
        return ("Give me the log's small-end diameter inside the bark and its length, like \"a 16 inch log 10 feet "
                "long\", and I'll scale it by the Doyle, Scribner and International rules.")
    i, s, d = international(diameter, length), scribner(diameter, length), doyle(diameter, length)
    out = (f"A {diameter:g} inch log {length:g} feet long: about {i:.0f} board feet by the International 1/4 inch rule "
           f"(the closest to what a small mill saws), {s:.0f} by Scribner, {d:.0f} by Doyle (what many hardwood mills "
           "buy by: it short-counts small logs).")
    kinds = ["hardwood"] if _HARDWOOD.search(words) else ["softwood"] if _SOFTWOOD.search(words) else ["hardwood",
                                                                                                           "softwood"]
    worth = "; ".join(f"as {k} about {money(i * ROUGH_BF[k][0], ',.0f')} to {money(i * ROUGH_BF[k][1], ',.0f')}"
                      for k in kinds)
    return (out + f" Sawn and sold green and rough: {worth} (typical late-2026 prices a board foot, before drying "
            f"and the boards lost to defects). Custom sawing someone else's logs pays about {money(CUSTOM_BF[0])} to "
            f"{money(CUSTOM_BF[1])} a board foot, or {money(CUSTOM_HOUR[0], ',.0f')} to {money(CUSTOM_HOUR[1], ',.0f')} "
            "an hour.")


def sawmill(context, words: str = "") -> str:
    """For "how much does a sawmill cost?" or "how much can I make with a sawmill?": a new portable band mill's price,
    what custom sawing and selling rough lumber pay, and how many board feet pay the mill back."""
    from core.region import money

    m = lambda v: money(v, ",.0f")  # noqa: E731
    per_bf_low = CUSTOM_BF[0]
    payback = SAWMILL["manual"][0] / per_bf_low
    return (f"A new portable band sawmill runs about {m(SAWMILL['manual'][0])} to {m(SAWMILL['manual'][1])} for a manual "
            f"one (you push the head and turn the logs) and {m(SAWMILL['hydraulic'][0])} to {m(SAWMILL['hydraulic'][1])} "
            "hydraulic; used ones sell for much less. It earns two ways: custom sawing other people's logs at about "
            f"{money(CUSTOM_BF[0])} to {money(CUSTOM_BF[1])} a board foot ({m(CUSTOM_HOUR[0])} to {m(CUSTOM_HOUR[1])} an "
            f"hour), and selling your own rough lumber at about {money(ROUGH_BF['hardwood'][0])} to "
            f"{money(ROUGH_BF['hardwood'][1])} a board foot for hardwood, {money(ROUGH_BF['softwood'][0])} to "
            f"{money(ROUGH_BF['softwood'][1])} for softwood. A manual mill saws about 100 to 200 board feet an hour of "
            f"run time; at the low custom rate, about {payback:,.0f} board feet pay back the cheapest new mill, before "
            f"blades (about {m(25)} to {m(35)} each), fuel and your time. Ask \"how many board feet in a 16 inch log 10 feet "
            "long?\" to scale one. Typical late-2026 figures.")


def register_log_scale_actions(registry) -> None:
    """Registers log_board_feet and sawmill_economics (read only)."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    registry.register(AssistantAction(
        name="log_board_feet", domain="toolbox", parameters=words, prompt_arg="question",
        description="Board feet in a log by the Doyle, Scribner and International rules, from its small-end "
                    "diameter and length, and what the lumber's worth.",
        handler=lambda c, a: say(c, str(a.get("question") or "")),
        trigger_phrases=("board feet in a log", "board feet in this log", "scale a log", "log scale")))
    registry.register(AssistantAction(
        name="sawmill_economics", domain="toolbox", parameters=words, prompt_arg="question",
        description="What a portable sawmill costs and what custom sawing and selling rough lumber pay.",
        handler=lambda c, a: sawmill(c, str(a.get("question") or "")),
        trigger_phrases=("sawmill cost", "make with a sawmill", "money with a sawmill", "portable sawmill")))
