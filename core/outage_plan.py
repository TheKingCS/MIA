"""
core.outage_plan
==================

Ready for the power going out (the live sweep, 2026-11-25: "What do I do if the power goes out for a week?" got a
generic list that knew nothing of his own stores): the first things to do, in fixed words from Ready.gov and the
USDA's food safety guidance, then his own readiness from his records (core/preparedness.say: water against his
target, days of food from the staples, the generator's days on the fuel he has), then the outage clock for when it
happens (core/outage.py: "the power went out" starts it) and the drill that practises it. A power cut in
aquaponics or a fish tank is the fish's oxygen, not this checklist (`_NOT`, an aquaponics sweep, 2026-12-12).

How: `reply(context, words)` answers the question asked ahead ("what do I do if the power goes out for a week?",
"if we lose power for a few days...", "how do I prepare for a power outage?", "what do I need for a power outage?": a weather sweep,
2026-12-10), never the power going out now (the
outage clock's, core/outage.py) or his power bill, a solar panel or a power tool. "How long will food last in the
freezer without power?" is `food_without_power`: the freezer's and fridge's safe hours (core/outage's figures), or
the clock's own when the power is out now (a sweep, 2026-12-01). Read-only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

STEPS = ("Keep the fridge and freezer shut: a closed fridge keeps food cold about 4 hours, a full freezer about 48 "
         "(half full, 24). Run a generator only outside, 20 feet from doors and windows, never in the garage or the "
         "house, and plug things into it with a heavy outdoor cord, never into a wall outlet. Use flashlights rather "
         "than candles, unplug electronics so the surge when it comes back doesn't take them, and report it to the "
         "power company.")
# asked ahead, never happening now ("the power went out" is the outage clock's, core/outage.py)
# "the power is out, what do I do first?" (a hundred-and-seventy-sixth mixed sweep, 2026-12-18: it went to the model)
# gets the same first things; the clock is still started only by its own words
_ASKED = re.compile(r"\b(?:the )?(?:power|electricity)(?:'s| is| went) out\b\W{0,3}(?:so )?what (?:do|should) (?:i|we) do"
                    r"(?: first| now)?\b|"
                    r"\bwhat (?:do|should) (?:i|we) (?:need|have|keep) (?:for|in case of) (?:a |the )?(?:long )?(?:power "
                    r"outage|blackout|outage)\b|\b(?:what (?:do|should|would|can) (?:i|we) do|how (?:do|should|can) (?:i|we) (?:prepare|get ready|be "
                    r"ready)|what (?:do|should) (?:i|we) (?:need|have))\b.{0,30}\b(?:if|when)\b.{0,10}\b(?:the )?(?:power|"
                    r"electricity|grid) (?:goes|go|went|were to go) (?:out|down)\b|\bif (?:the )?(?:power|electricity|grid) (?:goes|go|were to go|went) (?:out|"
                    r"down)\b|\bif (?:we|i) (?:lose|lost) (?:the )?(?:power|electricity)\b|\b(?:prepare|get ready|be "
                    r"ready) for (?:a |the )?(?:long )?(?:power outage|blackout|outage)\b|\bpower outage (?:for|that lasts|"
                    r"of) (?:a |several |a few )?(?:days?|weeks?|week)\b|\b(?:if|when) (?:the )?(?:power|electricity|grid) (?:is|"
                    r"were|stays|goes) (?:out|down) for (?:a |several |a few |two |three )?(?:days?|weeks?)\b"
                    r"(?!.*\b(?:last (?:year|month|week|winter)|ago|remember)\b)", re.I)
_NOT = re.compile(r"\b(?:bill|bills|rate|rates|company'?s? number|solar panels?|power tools?|power steering|power "
                  r"washer|power supply|power bank|powerpoint|game|show|movie|drill|right now|comes back|came back|still "
                  r"out|legs?|arms?|scream|sump pump|truck|cabin|inverter|again tonight|"
                  # the fish's oxygen, not the house's checklist (an aquaponics sweep, 2026-12-12: it got the fridge)
                  r"aquaponics?|fish ?tanks?|aquariums?|"
                  # staying warm is core/fix_rules' (sweep 454: it got the fridge's steps)
                  r"(?:keep|stay|staying|keeping) (?:us |the house |the family |ourselves )?warm|heat (?:the|my|our) (?:house|home))\b", re.I)


# "how long will food last in the freezer without power?" (a sweep, 2026-12-01: it went to the model)
_FOOD_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:"
                       # "should I throw out food after a power outage?" (a cold storage sweep, 2026-12-12: it went
                       # to the model); the answer's AFTER says what goes
                       r"(?:should|do|must) (?:i|we) (?:throw out|throw away|toss|keep) (?:the |my |our )?(?:food|fridge food|groceries|meat)(?: in (?:the |my |our )?(?:fridge|freezer))? after (?:a |the )?(?:power outage|power cut|blackout|outage)"
                       r"|is (?:my |the |our )?(?:food|fridge food|meat) (?:still )?(?:safe|good|ok|okay)(?: to eat)? after (?:a |the )?(?:power outage|power cut|blackout|outage)|"
                       # "how do I keep the freezer cold in a power outage?" (sweep 454: it went to the model)
                       r"how (?:do|can|should) (?:i|we) keep (?:the |my |our )?(?:freezer|fridge|refrigerator|food) (?:cold|frozen|safe)"
                       r"(?: (?:in|during) (?:a |the )?(?:power outage|power cut|blackout|outage)| (?:without|with no) power| if the power goes out)|"
                       # "the power is out, how long will the food in my fridge stay good?" (a survival sweep,
                       # 2026-12-10: the outage said first went to the model)
                       r"(?:the |our |my )?(?:power|electricity)(?:'s| is| went| has gone) out,? (?:so |and )?how long "
                       r"(?:will|does|do|can|would|is|are)\b(?=[^?]*\b(?:freezer|fridge|refrigerator)\b)"
                       r"(?![^?]*\b(?:generator|run|runs|running|cool(?:ing)? (?:back )?down|cool off|recover)\b)|"
                       r"how long (?:will|does|do|can|would|is|are)\b"
                       r"(?=[^?]*\b(?:freezer|fridge|refrigerator)\b)"
                       # never a generator running it, or a freezer cooling back down (the review)
                       r"(?![^?]*\b(?:generator|run|runs|running|cool(?:ing)? (?:back )?down|cool off|recover)\b)"
                       r"(?=[^?]*\b(?:without|no|lose|losing|loses|outage)\b[^?]*\b(?:power|electricity|outage)\b|"
                       r"[^?]*\boutage\b|[^?]*\b(?:power|electricity)\b[^?]*\b(?:goes|is|went|'s) out\b))"
                       r"[^?]{0,80}?\s*[?.!]*\s*$", re.I)


def food_without_power(context) -> str:
    """For "how long will food last in the freezer without power?": FoodSafety.gov's times (core/outage's), what to do
    to stretch them and how to tell after; with the power out now, the clock's own (core/outage.status)."""
    from core import outage

    try:
        if outage.since(context) is not None:
            return outage.status(context)
    except Exception:  # noqa: BLE001 - the fixed times stand
        log.exception("The outage clock couldn't be read")
    return (f"Kept shut, a full freezer holds food safe about {outage.FREEZER_FULL_HOURS} hours and a half-full one "
            f"about {outage.FREEZER_HALF_HOURS}; a closed fridge about {outage.FRIDGE_HOURS}. Don't open them; jugs of "
            "water frozen ahead fill a freezer's gaps and stretch it, and a cooler with ice takes the fridge's milk and "
            "meat after 4 hours. " + outage.AFTER + " When it goes out, say \"the power went out\" and I'll keep the "
            "clock.")


def reply(context, words: str) -> Optional[str]:
    """The first things to do with the power out, then his own readiness (core/preparedness.say), then the drill;
    the freezer's and fridge's safe hours for "how long will food last without power?" (`food_without_power`); None
    for anything else (see the module's opening)."""
    said = str(words or "")
    if _FOOD_ASK.match(said):
        return food_without_power(context)
    if not _ASKED.search(said) or _NOT.search(said):
        return None
    from core import preparedness

    try:
        ready = preparedness.say(context)
    except Exception:  # noqa: BLE001 - his records that can't be read never take the steps with them
        log.exception("The outage answer couldn't read his readiness")
        ready = ""
    out = STEPS + (f" From your records: {ready}" if ready else "")
    return out + (" When it does go out, say \"the power went out\" and I'll keep the clock for the fridge and "
                  "freezer. To practise it, say \"give me a power outage drill\".")
