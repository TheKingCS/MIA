"""
core.truck_facts
==================

Hauling and the machines that do it, in code (a truck and tractor sweep, 2026-12-02: each went to the model):

- **Tongue weight** (`tongue_weight`): 10 to 15% of the loaded trailer's weight on a bumper hitch (15 to 25% on a
  gooseneck or fifth wheel), for the largest weight his words give with its unit (lb, kg, tons, "7k"); a fresh
  review (2026-12-02) found a trailer's length read as its weight and a ball joint taken for a hitch ball.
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


_WEIGHT = re.compile(r"(\d+(?:\.\d+)?)\s*(k|kg|kgs|kilos?|kilograms?|tons?|lbs?|pounds?|#)(?![a-z])", re.I)
_TO_LB = {"k": 1000.0, "kg": 2.2046, "kgs": 2.2046, "kilo": 2.2046, "kilos": 2.2046, "kilogram": 2.2046,
          "kilograms": 2.2046, "ton": 2000.0, "tons": 2000.0}


def _weights(said: str) -> list[float]:
    """Pure logic. Every weight his words give, in pounds: "5000 lb", "3,500lbs", "7k", "2000 kg", "1.5 tons"; never a
    bare number ("a 16 ft trailer", "2 axle", "1 7/8 ball")."""
    said = re.sub(r"(?<=\d),(?=\d{3})", "", str(said or ""))
    return [float(m.group(1)) * _TO_LB.get(m.group(2).lower(), 1.0) for m in _WEIGHT.finditer(said)
            if float(m.group(1)) > 0]


def tongue_weight(context, words: str = "") -> str:
    """For "what's the tongue weight for a 5000 lb trailer?": 10 to 15% of its loaded weight on a bumper hitch, 15 to
    25% on a gooseneck or fifth wheel, the trailer's weight being the largest weight said with its unit (`_weights`:
    kg and tons too; never a length or an axle count: the review, 2026-12-02); the rule when no weight is said."""
    said = str(words or "")
    goose = re.search(r"\b(?:gooseneck|goose neck|fifth[- ]wheel|5th[- ]wheel)\b", said, re.I)
    low, high = TONGUE_GOOSENECK if goose else TONGUE_BUMPER
    kind = "a gooseneck or fifth-wheel hitch" if goose else "a bumper hitch"
    weights = _weights(said)
    if not weights:
        return (f"Tongue weight is about {low:.0%} to {high:.0%} of the loaded trailer's weight on {kind}; too little "
                "and it sways, too much and the truck's front end gets light. Load heavy things just ahead of the axle. "
                "Tell me the loaded trailer's weight (\"a 5,000 lb trailer\") and I'll work it out.")
    weight = max(weights)
    return (f"For a {weight:,.0f} lb loaded trailer on {kind}: about {weight * low:,.0f} to {weight * high:,.0f} lb on "
            "the hitch. A bathroom scale under a jack stand reads a small trailer's; past about 5,000 lb a weight-"
            "distributing hitch helps, and check the hitch and ball ratings cover it.")


# (what his words ask, the answer), checked in order; each asks for its own subject, so a tow truck, a ball joint,
# "carry over" or jumping a fence never gets a hitch's answer (the review, 2026-12-02)
RULES = (
    (r"(?![^?]*\btow (?:truck|strap|rope|chain|bar)\b)(?![^?]*\btow (?:the|a|my) (?:car|truck|vehicle) with\b)"
     r"\b(?:how much|what|capacity|rating|can)\b[^?]*\b(?:tow|towing|pull)\b|\btowing capacity\b",
     "What a truck can tow is on its own sticker or in the manual, by its exact engine, axle ratio and cab: a half-ton "
     "pickup usually 7,000 to 13,000 lb, a three-quarter-ton 12,000 to 20,000 with a gooseneck. Stay under it, and "
     "under the hitch's and the ball's ratings and the truck's payload (the trailer's tongue weight counts against "
     "it). Tell me the truck and I'll keep it in your records."),
    (r"(?![^?]*\b(?:carry (?:over|on|forward)|gun|pistol|firearm|weapon|insurance|carry-?over)\b)"
     r"\b(?:payload|carry|haul|in the bed|bed hold|weight can)\b[^?]*\b(?:truck|pickup|half[- ]ton|3/4[- ]ton|"
     r"three[- ]quarter|one[- ]ton|1[- ]ton)\b|(?![^?]*\b(?:carry (?:over|on|forward)|gun|pistol|firearm|weapon|"
     r"insurance)\b)\b(?:truck|pickup|half[- ]ton)\b[^?]*\b(?:payload|carry|haul)\b",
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
    (r"(?![^?]*\bball (?:joint|valve|bearing|peen|cock)s?\b)(?:\bhitch ball\b|\bcoupler\b|\bball\b[^?]*\b(?:hitch|"
     r"trailer|tow|coupler|receiver)\b|\b(?:hitch|trailer|coupler|receiver)\b[^?]*\bball\b|^\s*(?:hey mia,? )?what "
     r"size ball\b)",
     "The hitch ball matches the trailer's coupler, which has its size stamped on it: 1 7/8 in for light trailers (up "
     "to about 2,000 lb), 2 in for most utility and boat trailers (up to about 3,500 to 8,000), 2 5/16 in for heavy "
     "ones (up to about 10,000 or more). The ball's own rating is stamped on top, and the lowest rating of ball, mount "
     "and receiver is the limit."),
    (r"\btrailer (?:tire|tyre)s?\b|\b(?:tire|tyre)s? (?:on|for) (?:the |my |a )?trailer\b|\bpressure (?:for|in|on) (?:the "
     r"|my |a )?trailer\b",
     "Trailer tires (ST) run at the maximum cold pressure on their sidewall, unlike a truck's; checked cold, before "
     "each trip. They age out in about 5 to 6 years whatever the tread: the date code on the sidewall says when."),
    (r"(?![^?]*\b(?:fire|cooking|pan|bacon)\b)\bgrease\b[^?]*\b(?:tractor|loader|mower|implement|bush ?hog|pto)\b|"
     r"(?![^?]*\b(?:fire|cooking|pan|bacon)\b)\b(?:tractor|loader)\b[^?]*\bgrease\b",
     "Grease a tractor's fittings every 8 to 10 hours of use (by its manual): the loader and three-point pins daily "
     "when it's working, the front axle and the PTO shaft's U-joints too. Wipe each fitting first, pump until fresh "
     "grease shows, and wipe off the extra."),
    (r"\bjump[- ]?start(?:ing|ed)?\b|\bjumper cables?\b|\bjump (?:my|the|a|our) (?:truck|car|battery|tractor|vehicle|"
     r"mower)\b|\bboost (?:my|the|a) (?:truck|car|battery|tractor)\b",
     "Jump-starting: both off, red clamp to the dead battery's +, red to the good one's +, black to the good one's -, "
     "and the last black to bare metal on the dead vehicle's engine, away from the battery (a spark there can ignite "
     "its gas). Start the good one, wait a few minutes, start the dead one, then take the clamps off in the reverse "
     "order. A swollen, cracked or frozen battery: don't jump it. An old tractor may be 6-volt or positive-ground: "
     "check its battery before jumping it from a 12-volt truck."),
    # a flat tire changed (a sweep, 2026-12-02: it went to the model); never a bike's
    (r"^(?![^?]*\b(?:bike|bicycle|wheelbarrow|mower|tractor|trailer)\b)[^?]*?(?:\b(?:fix|change|chang\w*|deal with|patch|"
     r"plug)\b[^?]*\bflat(?: tire| tyre)?\b|\bflat (?:tire|tyre)\b[^?]*\b(?:fix|change|what do|how)\b|\bwhat (?:do|should) "
     r"(?:i|we) do\b[^?]*\bflat\b)",
     "A flat on the road: pull well off on level ground, hazards on, parking brake set, everyone out on the side away "
     "from traffic. Loosen the lug nuts a half turn while the tire's still down, jack at the frame point the manual "
     "shows (never under you), take the nuts off, swap on the spare, snug the nuts in a star pattern, lower it, then "
     "tighten them hard in the star. A small spare: 50 mph and to a shop. A nail in the tread can be plugged or "
     "patched; a cut in the sidewall means a new tire. Check the lug nuts again after 50 miles."),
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
