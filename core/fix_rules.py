"""
core.fix_rules
================

When something on the place won't work or the power's out, the usual checks in order, in code (a sweep of hard
times, 2026-12-02: each went to the model). `fix_rule` answers by what his words ask (`RULES`, each needing its own
subject): a generator or a small engine (chainsaw, mower, tiller) that won't start, a wood stove that smokes into
the house, keeping the house warm without power (carbon monoxide first), a backup plan for the well and water in an outage, how long to boil water, how long stored
water keeps, and what goes in a first aid kit.

The usual order of checks, said as such; the machine's manual comes first, and anything with gas, a flue or the
house's wiring said with its danger. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_CO = ("Never run a generator, a grill, a camp stove or a charcoal anything inside, in a garage or near a window: "
       "carbon monoxide kills without a smell. A battery carbon monoxide alarm is worth having before the outage.")

# a battery power station, a standby generator or an electric tool is never a gas engine's checklist (the review)
# the machine's own kind, never a gas engine's electric start or its battery (the review, 2026-12-02)
_NOT_GAS = (r"^(?![^?]*\b(?:solar|standby|whole[- ]house|home backup|backup power|robot\w*|ego|greenworks|ryobi 40v|"
            r"(?:battery|electric|cordless)[- ](?:powered |operated )?(?:lawn ?mower|mower|chain ?saw|trimmer|weed ?eater|"
            r"leaf blower|blower|snow ?blower|generator|tiller|pressure washer))\b)")

# (what his words ask, the answer), checked in order; each needs its own subject
RULES = (
    # a backup for the well, and water when the power's out (a whole-turn sweep, 2026-12-03: each went to the model;
    # the well down now is core/home_trouble's)
    (r"\b(?:backup|back-up|plan|prepare|ready|in case)\b[^?]*\bwell\b|\b(?:get|have) water\b[^?]*\b(?:power|electricity)\b"
     r"[^?]*\b(?:out|down|off)\b",
     "A backup for the well, in order: stored water first (a gallon a person a day, 10 to 20 for a cow, 1 to 3 for a "
     "goat, about a gallon for 25 hens), rotated so it stays fresh; a generator about three times the pump's running "
     "watts, through a transfer switch or an interlock (never a cord into an outlet); and a hand pump fitted beside the "
     "submersible, which works with no power at all. Keep the well pro's number with the breaker panel. If it's down "
     "now: say \"the well pump quit\" and I'll walk you through it."),
    (_NOT_GAS + r"(?:[^?]*?)(?:\bgenerators?\b[^?]*\b(?:won'?t|will not|doesn'?t|does not|didn'?t|not) (?:start|run|turn over|fire|crank|stay "
     r"running|keep running)|\bgenerators?\b[^?]*\b(?:starts? (?:and|then) (?:dies|stops|quits)|dies|stalls|keeps "
     r"stalling)\b|\b(?:won'?t|doesn'?t|isn'?t) (?:my |the |our )?(?:[a-z]+ )?generators? (?:start|run|starting|running)\b)",
     "A generator that won't start, in order: the oil (most shut off on low oil, and a slight tilt can trip the sensor: "
     "check it level); the fuel valve and the engine switch both on, and the choke on when it's cold; fresh gas (gas "
     "over a month or two old without stabilizer gums the carburetor: drain it and refill); the spark plug (pull it, "
     "clean or replace it, and check for spark against the engine block); the air filter. Unplug every load before "
     "starting. If it starts and dies, the carburetor's small jet is usually gummed: a carburetor cleaner or a rebuild "
     "kit. " + _CO),
    (_NOT_GAS + r"(?:[^?]*?)(?:\b(?:chain ?saw|mower|lawn ?mower|weed ?eater|weed ?whacker|string trimmer|tiller|leaf blower|blower|small "
     r"engine|log splitter|pressure washer|four[- ]wheeler|atv|snow ?blower)\b[^?]*\b(?:won'?t|will not|doesn'?t|does "
     r"not|didn'?t) (?:start|run|turn over|fire|stay running|idle)|\b(?:chain ?saw|mower|lawn ?mower|tiller|small engine|"
     r"snow ?blower)\b[^?]*\b(?:starts? (?:and|then) (?:dies|stops)|dies|stalls|bogs down)\b|\b(?:won'?t|doesn'?t|isn'?t) "
     r"(?:my |the |our )?(?:[a-z]+ )?(?:chain ?saw|mower|lawn ?mower|weed ?eater|string trimmer|tiller|leaf blower|small "
     r"engine|log splitter|pressure washer|snow ?blower) (?:start|run|starting|running)\b)",
     "A small engine that won't start, in order: fresh fuel (old gas is the usual culprit; two-strokes need the right "
     "oil mix), the choke and primer as the manual says (a flooded engine: choke off, throttle open, pull until it "
     "fires), the spark plug (clean, gapped, or a new one: they're cheap, and check for spark), the air filter, then "
     "the carburetor (a gummed one starts and dies; carb cleaner or a rebuild kit). On a chainsaw, check the chain "
     "brake is off and the spark arrestor screen in the muffler isn't clogged. Pull the spark plug wire before working "
     "near a blade."),
    (r"\b(?:wood ?stove|stove|fireplace|chimney|flue)\b[^?]*\b(?:smok\w*|back ?draft\w*|puffs?|won'?t draw|not "
     r"drawing|doesn'?t draw)\b|\bsmoke\b[^?]*\b(?:into|in) the (?:house|room|cabin)\b[^?]*\b(?:stove|fireplace)\b",
     "A stove smoking into the house, in order: a cold flue (warm it first with a twist of burning newspaper up in the "
     "firebox before lighting); the damper or air control shut too far; wet wood (seasoned is under 20% moisture); "
     "the house pulling air (a range hood, a dryer or a tight house: crack a window near the stove); then the chimney "
     "itself, a cap clogged with creosote or a bird's nest, or a chimney too short for the roof. Creosote is what a "
     "chimney fire burns: if it hasn't been swept this season, have it swept before using it again. A carbon monoxide "
     "alarm near the stove. A roar like a train, flames or sparks from the chimney's top, or the pipe glowing is a "
     "chimney fire: shut the stove's air, get everyone out and call the fire department."),
    (r"\b(?:keep|stay|staying|keeping)\b[^?]*\bwarm\b[^?]*\b(?:without (?:power|electricity|heat)|no (?:power|"
     r"electricity|heat)|power (?:is )?out|power outage|in an outage|when the power goes out|blackout)\b|\b(?:heat|warm) "
     r"(?:the|my|a|our) (?:house|home|room|cabin)\b[^?]*\b(?:without (?:power|electricity)|no power|power (?:is )?out|"
     r"outage)\b",
     "Keeping warm without power: pick one room (the one with a wood stove, or the smallest on the sunny side), close "
     "it off and hang blankets over the doorways and windows at night; open the curtains to the sun by day. A wood "
     "stove is the best heat; an indoor-rated propane heater (like the small Buddy type) only with a window cracked "
     "and a carbon monoxide alarm. Dress in layers, wool hats, and sleep together under piled blankets. " + _CO +
     " Drip the faucets and open the cabinet doors under sinks so the pipes don't freeze."),
    (r"\bhow long\b[^?]*\bboil\w*\b[^?]*\bwater\b|\bboil\w*\b[^?]*\bwater\b[^?]*\bhow long\b",
     "Bring clear water to a rolling boil for 1 minute; above about 6,500 feet, 3 minutes (CDC). Cloudy water: let it "
     "settle and pour it through a clean cloth or coffee filter first. Let it cool covered, and pour it between two "
     "clean containers a few times to bring back the taste."),
    (r"\b(?:stored|storing|store|stockpiled?|emergency|bottled|tap) water\b[^?]*\b(?:last|keep|good|go bad|expire|shelf life)\b|"
     r"\bhow long\b[^?]*\b(?:can|does|will) (?:you |i )?(?:store|keep) water\b|\bdoes (?:stored |bottled )?water "
     r"(?:go bad|expire)\b",
     "Store-bought bottled water: keep it until its date, cool and out of the sun (Ready.gov), and rotate it into "
     "use before then. Water you fill yourself, in clean food-grade containers away from sun and fumes: replace it "
     "every 6 months (Ready.gov); 8 drops of unscented 6% bleach a gallon keeps it from growing anything meanwhile."),
    (r"\b(?:first ?aid|first-aid|med(?:ical)?) kit\b",
     "A first aid kit for a homestead: adhesive bandages in sizes, gauze pads and rolls, a pressure bandage and a "
     "tourniquet (and learn to use it), medical tape, elastic wraps, butterfly closures, saline or clean water for "
     "rinsing wounds, antiseptic wipes, antibiotic ointment, tweezers and sharp scissors, nitrile gloves, a CPR mask, "
     "a thermometer, an emergency blanket, burn gel, instant cold packs, pain relievers and antihistamine, your own "
     "prescriptions for a few days, and a first aid guide. Check it twice a year for what's used or expired; a class "
     "with the Red Cross is the best thing in it."),
)


def fix_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The checks or rule his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_fix_rule_actions(registry) -> None:
    """Registers fix_rule (the Garage's, in its maintenance domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="fix_rule", domain="maintenance",
        description="What to check when a generator or small engine won't start or a wood stove smokes, keeping warm "
                    "without power, boiling and storing water, a first aid kit.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: fix_rule(c, str(a.get("question") or "")) or (
            "Which one? I know a generator or small engine that won't start, a smoking wood stove, keeping warm "
            "without power, boiling or storing water, and a first aid kit."),
        prompt_arg="question", trigger_phrases=("won't start", "stove smoking", "first aid kit")))
