"""
core.truck_facts
==================

Hauling and the machines that do it, in code (a truck and tractor sweep, 2026-12-02: each went to the model):

- **Tongue weight** (`tongue_weight`): 10 to 15% of the loaded trailer's weight on a bumper hitch (15 to 25% on a
  gooseneck or fifth wheel), for the weight his words give.
- **Rules of thumb** (`truck_rule`, `RULES`): a truck's towing and payload (from its door sticker; a half-ton's usual
  range), a hitch ball by the trailer's coupler and weight, gravel and firewood by the load (by weight, not by what
  fits), a trailer's tire pressure, greasing a tractor, jump-starting safely, a small engine's oil.

Usual figures; the truck's own sticker and manual come first. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

TONGUE_BUMPER = (0.10, 0.15)
TONGUE_GOOSENECK = (0.15, 0.25)


def tongue_weight(context, words: str = "") -> str:
    """For "what's the tongue weight for a 5000 lb trailer?": 10 to 15% of its loaded weight on a bumper hitch, 15 to
    25% on a gooseneck or fifth wheel; the rule when no weight is said."""
    said = re.sub(r"(?<=\d),(?=\d{3}\b)", "", str(words or ""))
    found = re.search(r"\b(\d+(?:\.\d+)?)\s*(k)?\s*(?:lbs?|pounds?|#)?\b", said, re.I)
    goose = re.search(r"\b(?:gooseneck|goose neck|fifth[- ]wheel|5th[- ]wheel)\b", said, re.I)
    low, high = TONGUE_GOOSENECK if goose else TONGUE_BUMPER
    kind = "a gooseneck or fifth-wheel hitch" if goose else "a bumper hitch"
    if not found or float(found.group(1)) <= 0:
        return (f"Tongue weight is about {low:.0%} to {high:.0%} of the loaded trailer's weight on {kind}; too little "
                "and it sways, too much and the truck's front end gets light. Load heavy things just ahead of the axle.")
    weight = float(found.group(1)) * (1000 if found.group(2) else 1)
    return (f"For a {weight:,.0f} lb loaded trailer on {kind}: about {weight * low:,.0f} to {weight * high:,.0f} lb on "
            "the hitch. A bathroom scale under a jack stand reads a small trailer's; past about 5,000 lb a weight-"
            "distributing hitch helps, and check the hitch and ball ratings cover it.")


# (what his words ask, the answer), checked in order
RULES = (
    (r"\b(?:tow|towing)\b",
     "What a truck can tow is on its own sticker or in the manual, by its exact engine, axle ratio and cab: a half-ton "
     "pickup usually 7,000 to 13,000 lb, a three-quarter-ton 12,000 to 20,000 with a gooseneck. Stay under it, and "
     "under the hitch's and the ball's ratings and the truck's payload (the trailer's tongue weight counts against "
     "it). Tell me the truck and I'll keep it in your records."),
    (r"\b(?:payload|carry|haul|in the bed|bed hold|weight can)\b[^?]*\b(?:truck|pickup|half[- ]ton|3/4[- ]ton|"
     r"three[- ]quarter|one[- ]ton|1[- ]ton)\b|\b(?:truck|pickup|half[- ]ton)\b[^?]*\b(?:payload|carry|haul)\b",
     "A truck's payload, people and cargo together, is on the sticker in the driver's door jamb: a half-ton pickup "
     "usually about 1,500 to 2,300 lb, a three-quarter-ton 2,500 to 4,000, a one-ton 3,500 to 7,000. By weight: a "
     "cubic yard of gravel is about 2,800 lb and a cord of seasoned firewood 3,500 to 4,000, so a half-ton carries "
     "about half a yard of gravel or a third to half a cord."),
    (r"\b(?:yards?|tons?)\b[^?]*\b(?:gravel|stone|dirt|topsoil|sand|mulch)\b[^?]*\b(?:truck|pickup|bed)\b|"
     r"\b(?:gravel|stone|dirt|topsoil|sand|mulch)\b[^?]*\b(?:truck|pickup|bed)\b",
     "Gravel by weight, not by what fits: a cubic yard of gravel or wet dirt is about 2,500 to 3,000 lb, so a half-ton "
     "pickup takes about half a yard, a three-quarter-ton about a yard, a one-ton about a yard and a half. Mulch and "
     "wood chips are light: a full bed, 2 to 3 yards."),
    (r"\b(?:cord|firewood|wood)\b[^?]*\b(?:truck|pickup|bed)\b",
     "A full cord of seasoned hardwood weighs about 3,500 to 4,000 lb (green, 5,000 or more), and an 8 ft bed holds "
     "about half a cord stacked to the rails; a half-ton's payload usually allows a third to half a cord seasoned. "
     "Check the door sticker before you heap it."),
    (r"\b(?:hitch )?ball\b|\bcoupler\b",
     "The hitch ball matches the trailer's coupler, which has its size stamped on it: 1 7/8 in for light trailers (up "
     "to about 2,000 lb), 2 in for most utility and boat trailers (up to about 3,500 to 8,000), 2 5/16 in for heavy "
     "ones (up to about 10,000 or more). The ball's own rating is stamped on top, and the lowest rating of ball, mount "
     "and receiver is the limit."),
    (r"\btrailer\b[^?]*\b(?:tire|tyre)s?\b[^?]*\b(?:pressure|psi)\b|\b(?:tire|tyre)s?\b[^?]*\b(?:pressure|psi)\b[^?]*"
     r"\btrailer\b",
     "Trailer tires (ST) run at the maximum cold pressure on their sidewall, unlike a truck's; checked cold, before "
     "each trip. They age out in about 5 to 6 years whatever the tread: the date code on the sidewall says when."),
    (r"\bgrease\b[^?]*\b(?:tractor|loader|mower|implement|bush ?hog|pto)\b|\b(?:tractor|loader)\b[^?]*\bgrease\b",
     "Grease a tractor's fittings every 8 to 10 hours of use (by its manual): the loader and three-point pins daily "
     "when it's working, the front axle and the PTO shaft's U-joints too. Wipe each fitting first, pump until fresh "
     "grease shows, and wipe off the extra."),
    (r"\bjump(?:[- ]?start(?:ing)?)?\b[^?]*\b(?:truck|car|battery|tractor|vehicle|it)\b|\bjumper cables?\b",
     "Jump-starting: both off, red clamp to the dead battery's +, red to the good one's +, black to the good one's -, "
     "and the last black to bare metal on the dead vehicle's engine, away from the battery (a spark there can ignite "
     "its gas). Start the good one, wait a few minutes, start the dead one, then take the clamps off in the reverse "
     "order. A swollen, cracked or frozen battery: don't jump it."),
    (r"\b(?:what|which|kind of|type of)\b[^?]*\boil\b[^?]*\b(?:small engine|mower|lawn ?mower|tiller|generator|"
     r"snow ?blower|splitter|pressure washer)\b",
     "Most four-stroke small engines take SAE 30 in warm weather and 10W-30 when it's cool or the temperature swings "
     "(synthetic 5W-30 in hard cold); the manual and the oil fill cap say yours. A push mower holds about 15 to 20 oz: "
     "fill to the dipstick's mark, never over. Two-strokes take mix oil in the gas instead."),
)


def truck_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_truck_fact_actions(registry) -> None:
    """Registers tongue_weight and truck_rule (the Garage's, in its maintenance domain): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("tongue_weight", tongue_weight, "A trailer's tongue weight from its loaded weight.", ("tongue weight",)),
        ("truck_rule", lambda c, w: truck_rule(w) or "Which one? I know towing and payload, gravel or firewood by the "
                                                     "load, hitch balls, trailer tires, greasing a tractor, jump-"
                                                     "starting and a small engine's oil.",
         "A truck or tractor rule of thumb: towing, payload, loads, hitch ball, trailer tires, grease, jump start, oil.",
         ("how much can my truck tow", "hitch ball", "jump start")),
    ):
        registry.register(AssistantAction(name=name, domain="maintenance", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
