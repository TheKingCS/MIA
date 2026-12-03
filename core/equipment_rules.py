"""
core.equipment_rules
======================

The homestead's machines, in code (an equipment sweep, 2026-12-02: each went to the model). `equipment_rule` answers by
what his words ask (`RULES`, each needing its subject, safety first where a machine can hurt): a tractor's size for the
acres and its attachments, a brush hog's horsepower, PTO horsepower, a 3-point hitch's lift, greasing, a diesel's
white smoke and cold starts, gas against diesel, bleeding a diesel's fuel, storing a mower for winter, sharpening a
mower blade, bar oil, checking transmission fluid, a check engine light, changing oil, changing a serpentine belt, a
tractor tire, and a hydraulic leak.

The usual practice, said as such; the machine's own manual and a dealer come first. Intervals are
core/maintenance_said's. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order, the dangerous first; each needs its subject
RULES = (
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"\bchain ?saw'?s?\b[^?]*\bchain\b[^?]*\b(?:coming off|comes off|came off|jump\w*|throw\w*|thrown|fall\w* off|"
     r"derail\w*)\b|\b(?:throw\w*|thrown|jump\w*)\b[^?]*\bchain\b[^?]*\bchain ?saw\b",
     "A chainsaw chain that comes off: first the tension: with the bar nuts just loose, hold the nose up and turn the "
     "tensioner until the chain sits snug on the bar's underside but still pulls round by hand (gloves on), then "
     "tighten the nuts with the nose still up; check it again after the first few cuts, since a new chain stretches. "
     "Still coming off: a worn bar (rails splayed or uneven: file them flat, or replace it), a worn drive sprocket "
     "(grooves in its teeth: replace it with every second or third chain), a chain on backwards or the wrong pitch, "
     "or cutting with the bar pinched or twisted. Never run it loose: a thrown chain is how hands get cut."),
    (r"\bhydraulic\b[^?]*\b(?:leak\w*|drip\w*|spray\w*|pinhole)\b|\b(?:leak\w*|drip\w*)\b[^?]*\bhydraulic\b",
     "A hydraulic leak: never feel for it with a hand. A pinhole jet can inject fluid under the skin, which looks "
     "like a small prick and is a surgical emergency (go to the ER at once if it happens). Lower everything to the "
     "ground, shut off the engine and work the levers to release pressure, then find it with a piece of cardboard "
     "held near the lines. Most leaks are a loose fitting (snug it) or a worn hose (replace it with one made to the "
     "same pressure rating, a hydraulic shop crimps them while you wait)."),
    (r"\b(?:sharpen\w*|replac\w*|chang\w*|remov\w*)\b[^?]*\bmower blades?\b|\bmower blades?\b[^?]*\bsharpen\w*\b",
     "Sharpening a mower blade: pull the spark plug wire first (a blade turned by hand can start the engine). Tip a "
     "walk-behind mower with the air filter and carburetor up; block the blade with wood and loosen the bolt "
     "(usually lefty-loosey). File or grind the cutting edges at their original angle (about 30 degrees), the same "
     "amount on each end, then balance it on a nail or a cone: grind the heavy side until it hangs level (an unbalanced "
     "blade shakes the engine apart). Put it back cutting edge toward the grass, bolt tight. Gloves."),
    # the tractor itself sized, never its shed or the truck that pulls it (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:shed|barn|garage|trailer|cover|truck|pull|tow|haul)\b)[^?]*?(?:\b(?:what size|how big(?: of)?(?: a)?|how "
     r"much horsepower|how many horsepower|what hp) (?:of )?(?:a )?tractor\b|\btractor\b[^?]*\b(?:for|on) (?:\d+|a few|five|"
     r"ten|twenty) acres?\b)",
     "A tractor by the land and the jobs: up to about 5 acres of mowing and a garden, a subcompact (about 20 to 25 hp) "
     "with a loader; 5 to 20 acres with fencing, hauling and brush, a compact (about 25 to 45 hp, four-wheel drive, a "
     "loader); bigger fields or hay, a utility tractor (45 to 75 hp or more). The heaviest implement you'll run decides "
     "it more than the acres. Every tractor needs its rollover bar (ROPS) up and the seatbelt on, and slow on slopes: "
     "rollovers are the leading cause of farm deaths."),
    (r"\b(?:horsepower|hp)\b[^?]*\b(?:brush ?hog|bush ?hog|rotary cutter|finish mower|tiller|post hole digger|backhoe|"
     r"baler)\b|"
     r"\b(?:brush ?hog|bush ?hog|rotary cutter)\b[^?]*\b(?:horsepower|hp)\b",
     "PTO horsepower for an implement, roughly: a rotary cutter (brush hog) about 5 to 6 PTO hp per foot of width (a 5 "
     "ft one wants about 25 to 30 PTO hp), a tiller about 5 to 7 per foot, a post hole digger about 20 or more, a small "
     "square baler about 35 to 45. The implement's own spec sheet gives the range; and the tractor's weight has to "
     "carry it on a slope."),
    (r"\bpto (?:horsepower|hp)\b|\bwhat(?:'s| is) (?:a |the )?pto\b",
     "PTO horsepower is the power at the tractor's rear power take-off shaft, which spins implements: about 75 to 85% of "
     "the engine's horsepower once the gears and hydraulics take their share. Implements are rated by it. Never step "
     "over a turning PTO shaft or work near it in loose clothes: it wraps you up in a second. Keep its shield on."),
    (r"\b(?:3|three)[- ]point (?:hitch )?\b[^?]*\b(?:lift|capacity|weight|hold)\b|\blift capacity\b",
     "A 3-point hitch's lift is on the tractor's spec sheet, usually two figures: at the lift arm ends, and the lower, "
     "real one 24 in behind them (where an implement's weight sits). A compact tractor's often lifts about 1,000 to "
     "2,500 lb at the ends. Count the implement's weight and how far back it hangs; and a heavy rear load lightens the "
     "front, so add front weights or a loaded loader to keep steering."),
    (r"\b(?:attachments?|implements?)\b[^?]*\btractor\b|\btractor\b[^?]*\b(?:attachments?|implements?)\b",
     "The tractor attachments most homesteads use most: a front loader (moves everything), a box blade or rear blade "
     "(driveways and leveling), a rotary cutter (brush and pasture), a post hole digger (fencing), pallet forks on the "
     "loader, and a grapple for brush and logs. A tiller and a snowblower by your land and winters. Buy for the jobs "
     "you'll do every month, rent the rest, and check each one's PTO horsepower and the hitch's category against the "
     "tractor."),
    (r"\bgreas\w*\b[^?]*\b(?:tractor|loader|equipment|implement)\b",
     "Greasing a tractor: clean each zerk (grease fitting) first, push the grease gun on straight and pump until fresh "
     "grease pushes the old out of the joint, then wipe the extra (it collects grit). The loader pins, the front axle "
     "pivot, steering ends, the 3-point arms and the PTO shaft's U-joints: most every 8 to 10 hours of work, by the "
     "manual's chart. Engine off and the loader down on the ground first."),
    (r"\bwhite smoke\b|\bsmok\w* white\b",
     "White smoke (from a gas engine that keeps it up, it's most often coolant burning: a head gasket, stop and have "
     "it checked). From a diesel: at a cold start that clears in a minute or two, it's normal (unburned fuel); if it "
     "lasts, it's a weak glow plug or grid heater, water in the fuel (drain the water separator), or low compression. "
     "White smoke that smells sweet and coolant going down is a head gasket or cracked head: stop and have it checked. "
     "Blue smoke is oil burning; black smoke is too much fuel or a clogged air filter."),
    (r"\bdiesel\b[^?]*\b(?:hard to start|won'?t start|cold start\w*|in the cold|in winter)\b",
     "A diesel hard to start in the cold: use the glow plugs or grid heater fully (wait for the light, sometimes twice), "
     "plug in a block heater 2 to 3 hours before (a timer helps), keep the battery strong (cold cuts it nearly in half), "
     "and use winter-blend diesel or an anti-gel additive before it gets cold (diesel gels around 10 to 15 F). Never "
     "starting fluid on an engine with glow plugs or a grid heater: it can blow the engine apart."),
    (r"\bdifference\b[^?]*\b(?:gas|gasoline)\b[^?]*\bdiesel\b|\b(?:gas|gasoline) (?:vs|versus|or)\b[^?]*\bdiesel\b|\bdiesel (?:vs|"
     r"versus|or)\b[^?]*\b(?:gas|gasoline)\b",
     "Gas against diesel for a homestead machine: diesel has more low-end pulling torque, uses about a third less fuel "
     "for the work, lasts far longer, and its fuel stores a year (gas 3 to 6 months), but costs more up front, starts "
     "harder in the cold and newer ones need DEF. Gas engines are cheaper and simpler to fix for light work. Tractors "
     "and trucks that pull hard are diesel; mowers and light machines are gas."),
    (r"\bbleed\w*\b[^?]*\b(?:diesel|fuel (?:system|lines?|filter)|injectors?)\b",
     "Bleeding air from a diesel's fuel system (after running dry or changing a filter): fill the new filter with clean "
     "fuel, then open the bleed screw on the filter head and work the hand primer until fuel without bubbles comes out, "
     "close it, then the injection pump's bleed screw the same way. If it still won't start, crack an injector line nut "
     "a turn and crank briefly until fuel spurts, then snug it (older mechanical-pump diesels only). On a common-rail "
     "diesel (most trucks since the mid-2000s, many newer tractors) never crack an injector line, it runs at 20,000 psi "
     "or more: prime it by the manual, often by cycling the key for the lift pump. Rags under every screw, eye "
     "protection, engine off between steps, and hands away from any pressurized line."),
    # a two-stroke's own first: no oil to change, its bar and chain (the review, 2026-12-02)
    (r"\b(?:stor\w*|winteriz\w*|put away)\b[^?]*\b(?:chain ?saws?|leaf blowers?|string trimmers?|weed ?eaters?)\b",
     "Storing a chainsaw or other two-stroke for winter: run it dry (or fill it with ethanol-free or stabilized "
     "premix and run it a few minutes), empty and wipe the bar oil tank, clean the bar groove and oil holes, the air "
     "filter and the cooling fins, file the chain sharp, and put the scabbard on. There's no crankcase oil to change. "
     "Keep it dry, hanging or on its side as the manual shows, away from a flame."),
    (r"\b(?:stor\w*|winteriz\w*|put away)\b[^?]*\b(?:lawn ?mowers?|mowers?|tillers?|small engines?|generators?)\b"
     r"(?![^?]*\bbattery\b)",
     "Storing a mower or small engine for winter: either run it dry (or add fuel stabilizer to a full tank and run it "
     "5 minutes so it reaches the carburetor), change the oil while it's warm, clean the deck and the cooling fins, "
     "pull the spark plug and put a teaspoon of oil in the cylinder, and sharpen the blade so it's ready. Charge and "
     "store the battery inside on a riding mower. Keep it dry, away from a furnace or water heater's flame."),
    (r"\bbar (?:and chain )?oil\b|\bchain ?saw\b[^?]*\boil\b[^?]*\b(?:bar|chain)\b",
     "Bar and chain oil is its own tacky oil that clings to the chain at speed: winter weight (thinner) below about "
     "40 F, summer weight above. Never motor oil or used oil in its place (motor oil flings off, used oil wears the "
     "bar and pump). The two-stroke mix for the engine is separate: ask \"what's the mix for a chainsaw?\"."),
    (r"\b(?:check\w*|read\w*)\b[^?]*\btransmission fluid\b|\btransmission fluid\b[^?]*\b(?:check\w*|level)\b",
     "Checking transmission fluid: on vehicles with a dipstick, by the manual's way (most warm and running in park on "
     "level ground, some in neutral, some engine off; a manual gearbox at its fill plug), pull it, wipe, push it in, "
     "and read it between the marks; red and sweet-smelling is good, brown or burnt-smelling "
     "is due for service. Many newer cars have no dipstick (a shop checks them). A tractor's is often the hydraulic "
     "fluid too, checked engine off with the loader down, by the manual."),
    (r"\bcheck engine light\b|\bengine light\b",
     "A check engine light: a flashing one is a misfire that can overheat and ruin the catalytic converter, so stop "
     "driving it when you safely can and have it checked right away; a steady one is less urgent. First check the gas cap is tight. Then read the code: most parts "
     "stores read it free, or a cheap OBD2 reader plugs in under the dash. The code (like P0420) points to the "
     "system; tell me the code and what it's doing."),
    (r"\b(?:change|chang\w*|replac\w*)\b[^?]*\bserpentine belt\b",
     "Changing a serpentine belt: engine off and cool. Photo or find the routing diagram (often on a sticker under the "
     "hood) first. Put a breaker bar or belt tool on the tensioner, swing it to slack the belt, slip it off, then route "
     "the new one around every pulley except the easiest, swing the tensioner, slip the last on, release it slowly, "
     "and check it sits in every groove. Start it and watch a minute."),
    (r"\b(?:how (?:do|can|should) (?:i|we|you) )(?:change|do) (?:my |the |our )?(?:own )?oil\b|\boil change\b[^?]*\bhow\b",
     "Changing oil: the engine warm (not hot), on level ground, parked with the brake on and blocked (never under a "
     "vehicle held only by a jack: use ramps or stands). Drain plug out over a pan, let it drain, plug back in with a "
     "new washer, snug; the filter off (a filter wrench), the new one's gasket wiped with oil, hand-tight plus about "
     "three quarters of a turn (the filter's own label says); fill with the manual's oil and amount, run it a minute, check for leaks and the dipstick. Take the "
     "old oil to a parts store to recycle."),
    (r"\b(?:change|chang\w*|replac\w*|fix\w*)\b[^?]*\btractor tires?\b|\btires?\b[^?]*\bon (?:a |my |the )?tractor\b|\btractor tires?\b[^?]*\b(?:change|replac\w*|fix\w*)\b",
     "A tractor tire: rear tires are very heavy and often filled with liquid ballast (calcium chloride or beet juice), "
     "so a big one is a tire shop's or a mobile service's job. A front or small one: block the wheels, loosen the lug "
     "nuts, jack it at the axle or frame and put a stand under it (never just the jack), swap it, and torque the nuts "
     "in a star. Never inflate a split-rim tire without a cage."),
)


def equipment_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The machine's rule of thumb or first steps his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_equipment_rule_actions(registry) -> None:
    """Registers equipment_rule (the Garage's, in its maintenance domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="equipment_rule", domain="maintenance",
        description="The homestead's machines: a tractor's size and attachments, implement and PTO horsepower, a "
                    "3-point hitch's lift, greasing, a diesel's white smoke, cold starts and bleeding, gas or diesel, "
                    "storing a mower, a mower blade, bar oil, transmission fluid, a check engine light, an oil change, "
                    "a serpentine belt, a tractor tire, a hydraulic leak.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: equipment_rule(c, str(a.get("question") or "")) or (
            "Which machine and job? I know tractors and implements, diesels, mowers, chainsaw oil, fluids, the check "
            "engine light, oil changes, belts, tires and hydraulic leaks."),
        prompt_arg="question", trigger_phrases=("check engine light", "sharpen a mower blade", "hydraulic leak")))
