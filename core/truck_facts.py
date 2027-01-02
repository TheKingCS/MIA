"""
core.truck_facts
==================

Hauling and the machines that do it, in code (a truck and tractor sweep, 2026-12-02: each went to the model):

- **Tongue weight** (`tongue_weight`): 10 to 15% of the loaded trailer's weight on a bumper hitch (15 to 25% on a
  gooseneck or fifth wheel), for the largest weight his words give with its unit (lb, kg, tons, "7k"); a fresh
  review (2026-12-02) found a trailer's length read as its weight and a ball joint taken for a hitch ball.
- **Rules of thumb** (`truck_rule`, `RULES`): a truck's towing and payload (from its door sticker; a half-ton's usual
  range), a hitch ball by the trailer's coupler and weight, gravel and firewood by the load (by weight, not by what
  fits), a trailer's tire pressure, greasing a tractor, jump-starting safely, a small engine's oil; and (a sweep,
  2026-12-02) tires' life, a truck's usual mpg, backing a trailer, a trailer's weight, a tractor's hours and
  sharpening a mower's blade (a brush hog's horsepower is core/equipment_rules'); and (a vehicle sweep, 2026-12-10,
  the first rows) a start that only clicks, tire pressure (never a trailer's or towing), a battery that keeps dying,
  overheating, squeaking brakes, cleaning a carburetor, an oil leak, a spare's limits and a failing alternator; and
  (a vehicle sweep, 2026-12-11, `TRUCK_HOW`, checked first) a car that won't start, brake fluid, brake pads, a
  headlight, wiper blades, coolant, an alternator's sounds, testing a battery and its life, pulling to one side,
  getting unstuck, tire chains, hooking up and towing a trailer, its lights and bearings, shaking (and when
  braking), an engine air filter, plugging a tire, a syrup smell, winterizing, and battery terminals.
- **A trip's fuel** (`trip_cost`): the gallons and cost for the miles said, at his own mpg and fuel price (core/
  price_book's settings) or a typical half-ton's, said as such.

Usual figures; the truck's own sticker and manual come first. Read only.
A car care sweep (2026-12-13) adds `CAR_CARE` after everything: washer fluid, a squeal, a dying
battery, washing and waxing, a frozen windshield, service, brake pads, a burning smell, locked keys. A driving
sweep (2026-12-13) puts `DRIVING` first: brakes failing, hydroplaning, a slide on ice, the battery and oil
lights, foggy headlights, after an accident, fog, water on the road, tow straps, winching, a car that won't start,
when brake pads are worn and saving fuel. A forty-third mixed sweep (2026-12-15) put at `TRUCK_HOW`'s head a
puddle under the car read by its color and a key fob, and let one headlight out reach the bulb row. Sweep 187 (2026-12-18)
adds how much antifreeze to `TRUCK_HOW` and lets "put chains on my tires" reach the chains row.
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
    # a vehicle sweep, 2026-12-10: each went to the model
    # a seventy-first mixed sweep, 2026-12-15: the truck and the car said as they are
    (r"\btailgate\b[^?]*\b(?:won'?t|doesn'?t|will not) open\b|\btailgate (?:is )?stuck (?:shut|closed)\b",
     "A tailgate that won't open: in cold weather the latches or rods are frozen: warm it, spray de-icer or "
     "penetrating oil into the latches at each side. Otherwise a rod or cable inside the gate has come off its "
     "clip at the handle or a latch: take off the inside panel (screws or clips) and reattach or replace it. A "
     "power or locking tailgate: check that it's unlocked and the fuse is good. Lubricate both latches once a "
     "year."),
    (r"\b(?:the |my |our )?(?:car |truck )?tires? (?:is |are |looks? )?(?:low|flat-?ish|soft|going flat)\b",
     "Low tires: fill them to the pressure on the sticker inside the driver's door (not the number on the tire,"
     " which is the most it can hold), checked cold, before driving far. A gas station air pump or a 12-volt "
     "compressor does it. One that's low again in a few days has a slow leak: a nail, a bad valve stem or a "
     "leaky bead; a tire shop plugs or patches most for little. A tire pressure light after a cold snap is "
     "usually just the cold: fill them and it goes off."),
    (r"\b(?:car|truck|van|suv|vehicle) doors?\b[^?]*\b(?:are |is )?frozen (?:shut|closed)\b|^\s*(?:hey mia,? )?(?:the |my |our )?doors are frozen (?:shut|closed)\b|\bfrozen (?:car|truck) doors?\b",
     "Doors frozen shut: push hard on the door first (breaks the ice seal), then pull. Try another door or the "
     "hatch. A de-icer spray or rubbing alcohol on the seal helps; never pour hot water (it refreezes and can "
     "crack glass). Don't yank the handle, it breaks. A frozen lock: warm the key with a lighter or use lock "
     "de-icer. Prevent it: wipe the door seals with silicone spray before winter."),
    (r"\b(?:car|truck|van|suv|vehicle|jeep|steering)\b[^?]*\bclick\w*\b[^?]*\bwhen (?:i |you )?turn\w*\b|\b(?:clicking|popping) (?:noise|sound)?\b[^?]*\b(?:turning|tight turns?|corners)\b",
     "A clicking when turning is almost always a worn CV joint on a front axle, usually from a torn rubber boot"
     " that let the grease out. Look behind the front wheels for grease slung around. It's safe to drive short-"
     "term but gets worse, and a CV joint that fails can leave you stranded: replace the axle shaft (a complete"
     " one is often cheaper than rebuilding the joint). A torn boot caught early can be replaced alone."),
    (r"\bspare (?:tire|tyre)\b[^?]*\b(?:is |was |went )?(?:flat|low|soft|dry rotted|cracked)\b",
     "A flat spare: check it every few months, since spares lose air slowly too. A compact spare (donut) needs "
     "about 60 psi, written on its sidewall; a full-size spare, the door sticker's number. Fill it, and if it "
     "won't hold, get it fixed or replaced before you need it. Spares over about 6 to 10 years old get dry-"
     "rotted even unused: look for cracks."),
    (r"\b(?:won'?t|doesn'?t|will not|does not) start\b[^?]*\bclick\w*\b|\bjust click\w*\b|\bclick\w*\b[^?]*\b(?:won'?t|"
     r"doesn'?t) start\b",
     "Clicking but not cranking is nearly always the battery or its connections: a fast click is a weak battery, a "
     "single click can be the starter. Look at the terminals: clean white or green corrosion off with a wire brush "
     "and baking soda in water, and tighten the clamps (negative off first, back on last). Then jump it or charge it; "
     "a battery under about 12.4 V at rest is low, and one over 4 or 5 years old is often done. If it cranks with a "
     "jump but won't restart later, test the alternator."),
    # never a trailer's tires or towing: trailer tires have their own row, and towing is the model's (older reviews)
    (r"^(?![^?]*\b(?:trailers?|tow\w*|pull\w*|haul\w*|full weight|loaded)\b)[^?]*(?:\b(?:how much|what) (?:air|pressure|"
     r"psi)\b[^?]*\btires?\b|\btire pressure\b)",
     "Tire pressure: the figure on the sticker inside the driver's door jamb (or the manual), never the number molded "
     "on the tire, which is its maximum. Check them cold, before driving, once a month and before a long trip or a "
     "heavy load; pressure drops about 1 psi for every 10 F colder. A loaded truck often wants the door's higher "
     "figure for a load."),
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:keeps? (?:dying|going dead|draining)|(?:is|keeps) dead|won'?t hold a charge)\b",
     "A battery that keeps dying, by the usual causes: something staying on (a glove box or trunk light, a dash cam, "
     "a charger left in), a battery that's worn out (over 4 or 5 years, or it won't hold 12.6 V after a full charge), "
     "loose or corroded terminals, or a weak alternator. A parked tractor or truck that sits for weeks drains on its "
     "own: a battery maintainer (trickle charger) or pulling the negative cable keeps it. A meter across the negative "
     "cable with everything off should read under about 50 mA; more is a draw to hunt down, fuse by fuse."),
    (r"\boverheat\w*\b|\b(?:temp(?:erature)? gauge)\b[^?]*\b(?:high|hot|red)\b|\bsteam\w*\b[^?]*\b(?:hood|engine|radiator)\b",
     "Overheating: pull over safely and turn the engine off; turning the heater on full hot first takes heat away "
     "while you get off the road. Never open the radiator cap hot: the coolant is under pressure and scalds. Once "
     "it's cool, check the coolant level, look for leaks, a broken belt, and whether the fan runs. Low coolant, a "
     "stuck thermostat, a failing water pump or a clogged radiator are the usual causes. Driving on while it's "
     "overheating can warp the head."),
    (r"\bbrak\w*\b[^?]*\b(?:squeak\w*|squeal\w*)\b|\b(?:squeak\w*|squeal\w*)\b[^?]*\bbrak\w*",
     "Squeaking brakes: a high squeal that stops when you press the pedal is often the pads' wear indicator, a small "
     "metal tab that squeals when the pads are getting thin: have them checked soon. A squeak on damp mornings that "
     "goes away is surface rust, harmless. Squeal all the time can be glazed pads or no anti-squeal grease on the "
     "pad backs. Grinding, metal on metal, is past that: get it in now."),
    (r"\bclean\w*\b[^?]*\bcarb(?:uretor|urettor|s)?\b",
     "Cleaning a small engine's carburetor: fuel shut off or drained, the spark plug wire pulled. Take the air "
     "filter off, then the carburetor (photo the linkage first). Pull the bowl, and clean the main jet and the "
     "emulsion tube's tiny holes with carb cleaner and a fine wire or a single bristle, never a drill. Blow every "
     "passage with carb cleaner until it sprays through, check the float and needle, and put it back with a new "
     "bowl gasket. Fresh, stabilized gas after, or it gums again."),
    (r"\b(?:leak\w*|drip\w*)\b[^?]*\boil\b|\boil\b[^?]*\b(?:leak\w*|drip\w*)\b",
     "An oil leak: put cardboard under it overnight to see where and how much. The usual spots: the drain plug and "
     "its washer, the oil filter (loose or a doubled gasket), the valve cover gasket (oil down the side of the engine), "
     "and the rear main seal (between engine and transmission). Clean the area with degreaser, drive, and look for "
     "where it's fresh. Keep the level up meanwhile: check the dipstick every few days. Oil dripping on the exhaust "
     "smokes and can catch fire: get that one fixed now."),
    (r"\b(?:spare|donut|doughnut)\b[^?]*\b(?:how (?:long|far|fast)|miles|drive)\b|\b(?:how (?:long|far|fast))\b[^?]*\b(?:spare|donut)\b",
     "A temporary spare (the small donut): no faster than about 50 mph and about 50 to 70 miles, enough to reach a "
     "tire shop; check its pressure, which is often 60 psi (on its sidewall). A full-size spare drives like any tire, "
     "if its pressure and age are good (tires past 6 to 10 years go hard even unused)."),
    (r"\balternator\b[^?]*\b(?:bad|going|failing|dying|test\w*|check\w*)\b",
     "A failing alternator: a battery light on the dash, lights that dim or flicker, a whining or grinding from the "
     "front, or a car that runs on a jump and dies. Test it with a meter at the battery: about 12.6 V engine off, and "
     "13.8 to 14.7 V running. Under 13 V running, it isn't charging; over about 15, it's overcharging. Check the belt "
     "and the connections first; most parts stores test alternators free."),
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"\b(?:grind\w*|scrap\w*|metal on metal)\b[^?]*\bbrak\w*|\bbrak\w*[^?]*\b(?:grind\w*|scrap\w*|metal on metal)\b",
     "Grinding when you brake is usually the pads worn through to their steel backing, metal on the rotor: get it in "
     "(or pull a wheel and look) right away, since every stop now cuts the rotor and a pad can let go. A light squeal "
     "is the pads' wear indicator, the warning before that; a grind for a few stops after it sat in the rain is just "
     "surface rust and goes away. New pads (and rotors, once they're scored) is the usual fix; a soft or sinking "
     "pedal, or the truck pulling to one side, is a stop-driving problem."),
    # a whole-turn sweep, 2026-12-03: these went to the model
    (r"\b(?:change|changing|put on)\b[^?]*\b(?:a |the |my )?(?:flat |spare )?tires?\b|\bflat tire\b[^?]*\bhow\b|"
     r"^\s*(?:my|our|the|a) (?:front |back |rear )?tire (?:is|went|got) flat\s*[?.!]*\s*$|^\s*i (?:have|got) a flat(?: tire)?\s*[?.!]*\s*$",
     "Changing a tire: on flat, firm ground, hazards on, park brake set, a block behind the opposite wheel. Loosen the "
     "lug nuts a half turn while the wheel's on the ground, jack at the frame point the manual shows, lift it clear, "
     "take the nuts off and swap the wheel. Snug the nuts in a star pattern, lower it, then tighten them in a star to "
     "the manual's torque (most trucks 120 to 165 ft-lb), and check them again after 50 miles. Never get under a truck "
     "held only by a jack."),
    (r"\bbleed\w*\b[^?]*\bbrakes?\b|\bbrakes?\b[^?]*\bbleed\w*\b",
     "Bleeding brakes, the two-person way: top up the master cylinder with the fluid on its cap (DOT 3 or 4, never mixed "
     "with DOT 5), and start at the wheel farthest from it (usually the right rear), then left rear, right front, left "
     "front. A hose from the bleeder into a bottle of fluid; one presses and holds the pedal, the other opens the "
     "bleeder a quarter turn and closes it before the pedal's let up; repeat until no bubbles. Keep the master full the "
     "whole time, and test a firm pedal before driving. Brake fluid lifts paint: wipe spills right away. If the pedal "
     "still sinks, it goes to a shop."),
    # the oil's kind only: how much his truck holds is his own record's (the suite), a tractor's the equipment's
    (r"\b(?:what|which)\b[^?]*\boil\b[^?]*\b(?:truck|car|vehicle|diesel)\b[^?]*\b(?:take|use|need)\b",
     "Your truck's oil is on the oil filler cap or in the owner's manual: most newer gas trucks take 0W-20 or 5W-30 "
     "synthetic, diesels 15W-40 or 5W-40 (a diesel-rated oil), and most hold about 5 to 8 quarts with the filter. Tell "
     "me yours (\"the truck takes 6 quarts of 5W-30\") and I'll keep it with its oil change."),
    # a sweep, 2026-12-02: each went to the model
    (r"^(?![^?]*\btrailer\b)[^?]*?(?:\bhow long\b[^?]*\b(?:tires?|tyres?)\b[^?]*\blast\b|\b(?:tires?|tyres?)\b[^?]*\bhow "
     r"(?:long|many miles)\b)",
     "Tires last about 40,000 to 60,000 miles for a truck's all-season tread (all-terrain and mud tires less), or about "
     "6 years whatever the tread: the date code on the sidewall (the last four digits, week and year) says how old. "
     "Replace them at 2/32 in of tread (a penny's Lincoln shows his whole head), sooner for winter or wet roads at 4/32. "
     "Keep them at the door sticker's pressure and rotate every 5,000 to 7,500 miles."),
    (r"\b(?:good|normal|average|typical|usual)\b[^?]*\b(?:mpg|miles per gallon|gas mileage|fuel economy)\b[^?]*\b(?:truck|"
     r"pickup|car|suv|van)\b|\b(?:mpg|gas mileage|fuel economy)\b[^?]*\b(?:truck|pickup)\b[^?]*\b(?:good|normal|average)\b",
     "Usual gas mileage: a half-ton pickup about 17 to 22 mpg combined (a V8 4x4 near the low end), a three-quarter or "
     "one-ton gas about 12 to 15 and diesel 15 to 20, a midsize pickup 19 to 23, a car 28 to 35. Towing cuts it by a "
     "third to a half. Tell me yours, like \"my truck gets 17 miles per gallon and gas is $3.10\", and I'll count your "
     "trips."),
    (r"\bback(?:ing)? (?:up )?(?:a |the |my )?trailer\b|\bback (?:a |the |my )?trailer (?:up|in)\b",
     "Backing a trailer: hold the steering wheel at the bottom and move your hand the way you want the trailer's back to "
     "go. Go slow, make small corrections, and pull forward to straighten out when it gets away from you; a helper "
     "where you can see them in the mirror helps, and getting out to look (GOAL) is never wasted. Practice in an empty "
     "lot with a couple of cones."),
    (r"\bhow much (?:does|do) (?:a |an |the |my )?(?:\d+ ?(?:x|by) ?\d+ |\d+ ?(?:ft|foot) )?(?:utility |flatbed |"
     r"dump |car |enclosed |cargo )?trailers? weigh\b|^(?![^?]*\b(?:tires?|tyres?|pressure|tongue|ball|hitch|gross|"
     r"loaded|carry|haul)\b)[^?]*\btrailer\b[^?]*\b(?:empty|dry|curb) weight\b",
     "Empty trailers, about: a 5 by 8 or 6 by 10 single-axle utility 400 to 900 lb, a 7 by 16 tandem-axle utility or "
     "car hauler 1,600 to 2,500, a 6 by 12 enclosed 1,200 to 1,800, a 7 by 14 dump 3,000 to 4,500. The trailer's "
     "VIN plate gives its own empty weight and its GVWR, the most it can weigh loaded."),
    (r"^(?![^?]*\b(?:grease\w*|oil|service\w*|between|filters?|change)\b)[^?]*?(?:\bhow many hours\b[^?]*\btractor\b|"
     r"\btractor\b[^?]*\b(?:hours|hour meter)\b[^?]*\b(?:a lot|too many|high|good|"
     r"much)\b)",
     "Tractor hours: a compact diesel commonly runs 3,000 to 5,000 hours with care, a utility or farm tractor 8,000 to "
     "12,000. Under 1,000 on a compact is low; over 3,000 deserves a closer look. How it was kept matters more: "
     "service records, no blow-by or white smoke, a clean dipstick, the hydraulics steady, and the loader pins tight."),
    (r"\b(?:how often|when)\b[^?]*\bsharpen\w*\b[^?]*\b(?:mower|lawn ?mower|mower) ?blades?\b|\bsharpen\w*\b[^?]*\bmower "
     r"blades?\b[^?]*\bhow often\b",
     "Sharpen a mower's blade about every 20 to 25 hours of mowing, so once or twice a season for most yards (more in "
     "sandy ground); torn, brown grass tips say it's time. Unplug the spark plug first, mark the blade's bottom, file "
     "or grind each edge at its own angle, and balance it on a nail before it goes back."),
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


# Upkeep and trouble on the road (a vehicle sweep, 2026-12-11: 25 of 40 went to the model), checked before `RULES` (whose
# tire change took "how do I put on tire chains?"), so each is as narrow as its route
# Car upkeep, a second round (a car care sweep, 2026-12-13: 16 of 40 went to the model): washer fluid, a
# squeal, knowing a battery is dying, washing and waxing, a frozen windshield, how often to service, brake pads, a
# burning smell and keys locked inside. Checked last, so the older tables' answers stay theirs (shaking brakes, a
# chip, foggy headlights and worn tires were already there, only narrower: those rows were widened instead).
CAR_CARE = (
    # sweep 438: a vehicle in winter (each went to the model, or the iced windshield's for frozen washer fluid)
    (r"\b(?:let|should)\b[^?]*\b(?:car|truck|van|suv|jeep|engine|it)\b[^?]*\bwarm (?:up|it up)\b|\bwarm (?:up )?(?:the |my |our )?(?:car|truck|engine)\b[^?]*\b(?:how long|should)\b",
     "Warming up a car or truck: modern engines need only about 30 seconds to a minute, then drive gently for the "
     "first few miles; that warms it faster than idling and wastes less gas. Idle longer only to clear the windows "
     "or below about 0 F (a diesel likes a few minutes and a plugged-in block heater). Never warm it up in a closed "
     "garage."),
    (r"\b(?:washer|wiper|windshield) fluid\b[^?]*\bfro(?:zen|ze|zing)\b|\bfrozen\b[^?]*\b(?:washer|wiper) fluid\b",
     "Frozen washer fluid: park it somewhere warm, or run the engine with the heat on to thaw the reservoir and lines, "
     "and don't run the pump while it's frozen (it can burn out). Then use a winter fluid rated to -20 F or lower, "
     "never plain water. Summer fluid (blue, often 32 F) freezes; drain some and top up with winter fluid to dilute "
     "it."),
    (r"\b(?:keep|should)\b[^?]*\b(?:gas|fuel) tank\b[^?]*\b(?:full|half)\b[^?]*\b(?:winter|cold)?|\b(?:full|half) (?:a )?tank\b[^?]*\bwinter\b",
     "A full tank in winter: keep it at least half full. Less air in the tank means less water condenses in it (water "
     "in fuel can freeze in the line), and if you're stuck or stranded the engine can run for heat. A diesel also "
     "wants winter-blend fuel or an anti-gel additive below about 15 F."),
    (r"\b(?:add|fill|refill|put)\w*\b[^?]*\b(?:windshield )?washer fluid\b",
     "Adding washer fluid: engine off, hood up, find the reservoir with the windshield-and-spray symbol (usually a "
     "blue or white cap). Fill to just below the neck with washer fluid (a winter mix where it freezes), never "
     "plain water in a freeze or coolant. Run the sprayer to check."),
    (r"\bsqueal\w*\b[^?]*\b(?:car|truck|engine)\b|\b(?:car|truck|engine)\b[^?]*\bsqueal\w*\b",
     "A squealing car: when you start it or turn the wheel, usually a worn or loose serpentine belt (it squeals more "
     "when cold or wet); when braking, the pads' wear indicators. A belt that's cracked, glazed or loose should be "
     "replaced soon: if it breaks, you lose the alternator, power steering and often the water pump."),
    (r"\b(?:battery)\b[^?]*\b(?:dying|going bad|weak|failing)\b|\b(?:dying|bad|weak) (?:car )?battery\b",
     "A dying car battery: a slow, labored crank, clicking, dim headlights at start, a battery warning light, or a "
     "swollen case or corrosion; and age over 3 to 5 years. A parts store will test it free. With a meter, a resting "
     "battery under about 12.4 V is low, and under 9.6 V while cranking means replace it."),
    (r"\bwash\w*\b[^?]*\b(?:my |the |a )?(?:car|truck)\b",
     "Washing a car: in the shade, on a cool surface. Rinse it, then a car-wash soap (never dish soap, which strips "
     "wax) with a mitt, from the top down, using two buckets (one soapy, one to rinse the mitt). Wheels last with "
     "their own brush. Rinse and dry with microfiber towels so it doesn't spot."),
    (r"\bwax\w*\b[^?]*\b(?:my |the |a )?(?:car|truck)\b",
     "Waxing a car: wash and dry it first, in the shade on a cool surface. A thin coat of wax with a foam pad, one "
     "panel at a time in small circles, let it haze (a few minutes, by the label), then buff off with a clean "
     "microfiber. Every 2 to 3 months; a spray sealant lasts longer."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\bwindshield\b[^?]*\b(?:freez\w*|frost\w*|ic\w*)\b",
     "Keeping a windshield from freezing: a windshield cover or a piece of cardboard or a towel under the wipers "
     "overnight; park facing east or in a garage; wipers lifted off the glass. A spray of 2 parts rubbing alcohol "
     "to 1 part water the night before also helps."),
    (r"\b(?:ice|frost)\b[^?]*\boff\b[^?]*\bwindshield\b|\bde-?ic\w*\b[^?]*\bwindshield\b",
     "Ice off a windshield: start the car with the defroster on high and the air on fresh, let it run a few minutes, "
     "then a plastic scraper. A spray of 2 parts rubbing alcohol to 1 part water melts it fast. Never hot water "
     "(it can crack the glass) or a metal scraper."),
    (r"\bhow often\b[^?]*\b(?:car|truck)\b[^?]*\bservic\w*\b|\b(?:car|truck)\b[^?]*\bservice\b[^?]*\bhow often\b",
     "How often to service a car: by its owner's manual (the maintenance schedule); for most, an oil change and tire "
     "rotation every 5,000 to 7,500 miles (or 6 months), a fuller check yearly, and bigger services around 30,000, "
     "60,000 and 90,000 miles. Severe use (towing, short trips, dust) means sooner."),
    (r"\bcheck\w*\b[^?]*\bbrake pads?\b|\bbrake pads?\b[^?]*\b(?:worn|need|replace)\w*\b",
     "Checking brake pads: look through the wheel spokes at the pad pressed against the rotor: under about 1/4 in "
     "(6 mm) of pad, plan new ones; under 1/8 in, now. Signs: a high squeal (the wear indicator), grinding (metal on "
     "metal: stop driving it), a longer stop, or a brake light."),
    (r"\bburning smell\b|\bsmell\w*\b[^?]*\bburn\w*\b[^?]*\b(?:car|truck)\b",
     "A burning smell from a car: pull over safely and turn it off if there's smoke, a warning light or the gauge is "
     "hot. Burning rubber: a slipping belt or a hose on something hot; oil: a leak onto the exhaust; sweet: coolant; "
     "a hot sharp smell: brakes or the clutch; burning plastic: electrical, which needs it stopped. Have it looked at "
     "before driving far."),
    (r"\blocked (?:my |the )?keys? in(?:side)?\b|\bkeys? (?:locked )?inside\b[^?]*\b(?:car|truck)\b",
     "Keys locked in the car: roadside assistance first (your insurance, a motor club or the car's app often cover "
     "it, and some apps unlock it remotely); a spare key from home; or a locksmith. If a child or pet is inside on a "
     "hot or cold day, call your emergency number now."),
)


# Driving and the road (a driving sweep, 2026-12-13: 16 of 40 went to the model): brakes failing, hydroplaning, a
# slide on ice, the battery and oil lights, foggy headlights, after an accident, fog, water on the road, tow straps
# and winching, a car that won't start, when brake pads are worn and saving fuel. Checked first.
DRIVING = (
    (r"\bbrakes?\b[^?]*\b(?:fail\w*|go out|gone out|went out|stop working|stopped working|don'?t work)\b",
     "Brakes failing: pump the pedal hard and fast (it can bring pressure back), downshift to lower gears to slow, "
     "and pull the parking brake on gradually (yanking it locks the rear wheels and spins you). Hazards on, horn, "
     "steer for an uphill road, a runaway ramp, or gravel or brush at the side, away from traffic. Once stopped, "
     "don't drive it: tow it."),
    (r"\bhydroplan\w*\b",
     "Hydroplaning: ease off the gas, don't brake hard or jerk the wheel; hold the wheel straight (or steer gently "
     "where you want to go) until the tires grip again, then brake gently. To avoid it: slow down in heavy rain, keep "
     "tires inflated with good tread, drive in the tracks of the car ahead, and no cruise control on wet roads."),
    (r"\b(?:slid\w*|slip\w*|skid\w*|spin\w*(?: out)?)\b[^?]*\bon (?:the )?(?:ice|snow|black ice)\b|\b(?:skid|slide)\b[^?]*\b(?:what do|how do)\b",
     "Sliding on ice: off the gas, don't slam the brakes; look and steer where you want to go (the back sliding "
     "right, steer right), gently, and straighten as it comes back. With anti-lock brakes, press firmly and hold; "
     "without, squeeze gently. Then slower, with three times the gap."),
    (r"\bbattery (?:warning )?light\b|\bcharging (?:system )?light\b",
     "The battery light on while driving means the charging system isn't charging: usually the alternator or its "
     "belt (a broken belt can also stop the water pump: watch the temperature). Turn off the radio, heat fan and other "
     "loads, and drive straight to a shop or home; you may have only 20 to 30 minutes of battery. Don't shut it off "
     "until you're there: it may not restart."),
    (r"\boil (?:pressure )?(?:warning )?light\b",
     "The oil light (the oil can) means low oil pressure: pull over safely and shut the engine off now: running "
     "without oil wrecks it in minutes. Wait a few minutes, check the dipstick, and add the right oil if it's low. If "
     "it's full or the light stays on, don't drive it: tow it. (A yellow oil light on some cars only means oil "
     "change due.)"),
    # sweep 466: dim headlights (it went to the model)
    (r"\bheadlights? (?:are|is|seem|look|getting|got) (?:so |really |too )?dim\w*\b|\bdim headlights?\b(?![^?]*\b(?:start|crank)\w*\b)"
     r"|\bwhy (?:are|is) (?:my |the )?headlights? (?:so )?dim\b",  # asked why: sweep 598
     "Dim headlights: look at the lenses first; yellowed or cloudy ones cut the light by half, and a restoration kit "
     "fixes them. Clear lenses: bulbs dim with age (halogens after 2 to 3 years), so replace them in pairs, and check "
     "the aim. Lights that dim at idle, flicker or brighten when you rev point to the charging: a running engine "
     "should read 13.7 to 14.7 volts at the battery; less is a weak alternator or a loose belt, and a corroded "
     "ground wire dims them too."),
    (r"\bclean (?:my |the |our )?headlights\b|\b(?:foggy|cloudy|yellow\w*|hazy|oxidi[sz]ed)\b[^?]*\bheadlights?\b|\bheadlights?\b[^?]*\b(?:foggy|cloudy|yellow\w*|hazy|restor\w*)\b",
     "Foggy headlights: a restoration kit is best. Tape around them, wet-sand with 800, then 1500 or 2000, then 3000 "
     "grit (keeping it wet), polish with compound until clear, then seal with the kit's UV clear coat, or they yellow "
     "again in months. Toothpaste or bug spray only clear them for a few weeks."),
    (r"\b(?:after|in|had|have) (?:a |an |the )?(?:car |truck )?(?:accident|crash|wreck|collision)\b|\bwhat (?:do|should) (?:i|we) do\b[^?]*\b(?:accident|crash|wreck|fender bender)\b",
     "After an accident: stop, hazards on, and check everyone; anyone hurt, call your emergency number. Move the "
     "cars out of traffic if they're drivable and it's minor, otherwise stay belted in or get well off the road. "
     "Swap names, numbers, insurance, plates and the vehicles; photograph the scene, damage and the other driver's "
     "documents; don't admit fault. Report it to the police where the law asks (often any injury or damage over a set "
     "amount), and call your insurer."),
    (r"\bdriv\w*\b[^?]*\b(?:in|through) (?:the |thick |heavy )?fog\b|\bfog(?:gy)?\b[^?]*\bdriv\w*\b",
     "Driving in fog: low beams and fog lights (high beams bounce back and blind you), slow down well, leave a big "
     "gap, follow the right edge line, and defroster and wipers on. No cruise control. Too thick to see: pull well "
     "off the road, lights off but hazards on, and wait."),
    (r"\bdriv\w*\b[^?]*\b(?:through|across|into) (?:high |deep |standing |flood\w* |moving )?water\b|\bflooded (?:road|street|crossing)\b",
     "Driving through water: don't, if it's moving or you can't see the road: 6 in of moving water can knock a person "
     "down, a foot can float a car, and 2 ft sweeps away most trucks. Turn around. Standing shallow water you can see "
     "the bottom of: slowly, in low gear, one car at a time, then dry the brakes by pressing them lightly."),
    (r"\b(?:tow|recovery|snatch|kinetic) (?:strap|rope)\b",
     "Using a tow or recovery strap: rated for at least twice the stuck vehicle's weight, fastened to a rated recovery "
     "point or frame-mounted hook or a hitch receiver with a shackle block, never a tow ball (it can snap off and fly) "
     "or a bumper. No metal hooks on the strap. A blanket or damper over its middle, everyone 1.5 times its length "
     "away, and a slow, steady pull (a kinetic rope takes a short run). Agree on signals first."),
    (r"\bwinch\w*\b",
     "Winching out: a winch rated about 1.5 times the vehicle's weight, the line pulled out straight, at least 5 "
     "wraps left on the drum, gloves on. Anchor to a big live tree with a tree saver strap (never the line around the "
     "tree), or another vehicle, shackled to rated points. A damper or a jacket over the line, everyone out of the "
     "line's path, and the stuck vehicle in neutral, helping with gentle gas. A snatch block doubles the pull."),
    (r"\bhow (?:do|can) (?:i|we|you) fix (?:a |my |the )?(?:car|truck|vehicle) that (?:won'?t|wont|doesn'?t) start\b",
     "A car that won't start: clicking or nothing at all is the battery (or its corroded or loose terminals): clean "
     "them, then jump it. Cranks slowly: a weak battery or a cold morning. Cranks fine but won't catch: fuel (the "
     "gauge, the fuel pump's hum when the key turns on) or spark; check for a security light flashing (the key isn't "
     "recognized). Starts and dies: fuel or the idle air. A check engine light gives a code to read."),
    (r"\bwhen\b[^?]*\b(?:replace|change)\b[^?]*\bbrake pads?\b|\bhow (?:do|can) (?:i|we|you) (?:know|tell)\b[^?]*\bbrake pads?\b|\bhow (?:do|can) (?:i|we|you) (?:know|tell) (?:if|when|whether) (?:my |the |our )?(?:car'?s? |truck'?s? )?brakes (?:are (?:bad|worn|going|shot)|need (?:replacing|to be replaced|work|changing))\b",  # brakes: sweep 582
     "Replacing brake pads: when there's about 3 to 4 mm (1/8 in) of pad left, a high squeal from the wear indicator, "
     "a grinding (metal on metal: now, before it ruins the rotors), a longer stop, or a pulsing pedal. Look through "
     "the wheel spokes at the pad's thickness against the rotor. Often every 30,000 to 70,000 miles."),
    (r"\b(?:save|saving|better|improve)\w*\b[^?]*\b(?:gas|fuel|mileage|mpg)\b|\b(?:truck|car|van|suv)\b[^?]*\b(?:using|burning|going through) (?:a lot of|too much|more) (?:gas|fuel)\b",
     "Saving fuel: tires at the door-jamb pressure, smooth starts and stops (looking well ahead), 55 to 65 mph rather "
     "than 75, no idling over a minute, the roof rack and junk out of the bed, cruise control on flat highways, and "
     "trips combined (a cold engine burns more). Keep the air filter and oil changes up."),
)


TRUCK_HOW = (
    # a third vehicle sweep (2026-12-13): eleven of forty went to the model
    # a forty-third mixed sweep, 2026-12-15: car and truck troubles said as they are
    (r"\b(?:puddle|spot|drip\w*|leak\w*)\b[^?]*\bunder (?:my |the |our )?(?:car|truck|van|suv|jeep|pickup)\b(?![^?]*\b(?:green|orange|pink|oil)\b)",
     "A puddle under a car or truck, by its color and feel (put white cardboard under it overnight): clear and like "
     "water under the front passenger side is the air conditioning draining, normal. Brown or black and slick is oil. "
     "Green, orange or pink and sweet-smelling is coolant: keep kids and animals away, it's poison. Red or pink and "
     "oily is transmission or power steering fluid. Blue and thin is washer fluid. Clear to amber, slick, near a wheel"
     " is brake fluid: don't drive it until it's checked. Gasoline smell: don't start it."),
    (r"\b(?:key ?fob|car remote|keyless remote|car key|truck key|fob)\b[^?]*\b(?:isn'?t|is not|not|stopped|won'?t|doesn'?t) (?:working|work|unlock\w*|lock\w*)\b|\bkey ?fob\b[^?]*\bdead\b",
     "A key fob that stopped working: most often its battery (usually a CR2032 or CR2025 coin cell, printed on the old"
     " one): pry the case open at its seam and swap it. Still dead: try the spare fob (if that works, the first one "
     "needs reprogramming or is broken), and check the car's own battery. Most fobs have a hidden metal key inside, "
     "and many cars start with a dead fob held against the start button or in a slot the manual shows."),
    (r"\bchange\b[^?]*\b(?:car|truck|van|vehicle|pickup)'?s? oil\b|\bchange the oil (?:in|on) (?:my |the |a )?(?:car|truck|van|vehicle|pickup)\b",
     "Changing a truck's oil: engine warm (not hot), parked level, park brake on, wheels blocked; ramps or jack stands, "
     "never only a jack. Drain pan under the plug, loosen it with the right wrench, let it drain, then a new crush "
     "washer and the plug snug (the torque in the manual). Off with the filter (a filter wrench), a film of new oil on "
     "the new one's gasket, on hand tight plus 3/4 turn. Fill with the oil and amount on the cap or in the manual, run "
     "it a minute, check for leaks, recheck the dipstick. Old oil goes to an auto parts store, never the ground."),
    (r"\bread\w*\b[^?]*\b(?:check engine|engine|obd|trouble) codes?\b|\b(?:obd2?|obd[- ]ii) (?:scanner|reader)\b",
     "Reading a check engine code: an OBD-II scanner (often cheap, and many auto parts stores read it free) plugs into "
     "the port under the dash near the steering column. Key on, read the code (P0420, P0300...), then look it up for "
     "your make: the code points to a system, not always the bad part. A flashing light is a misfire: drive gently "
     "and get it looked at soon. Clearing the code doesn't fix it."),
    (r"\b(?:change|flush|replace|drain)\w*\b[^?]*\b(?:coolant|antifreeze)\b",
     "Changing coolant: engine cold (never open a hot radiator: it scalds). Drain from the petcock or lower hose into "
     "a pan, close it, and refill with the coolant type the manual names (colors don't tell you; mixing types gels), "
     "premixed 50/50 or mixed with distilled water. Bleed the air out (run it with the heater on and the cap off or a "
     "bleed screw open) and top up. Old coolant is sweet and kills pets: keep it covered and take it to a recycler."),
    (r"\btest\w*\b[^?]*\balternator\b",
     "Testing an alternator with a multimeter: battery about 12.6 V engine off. Start it: 13.5 to 14.7 V at the battery "
     "means charging; still about 12.6 or less, the alternator, its belt or a fuse isn't charging; over about 15 V the "
     "regulator overcharges. Turn on headlights and fan: it should stay above about 13. Most auto parts stores test "
     "the alternator and battery free."),
    (r"^(?![^?]*\b(?:know|tell) if\b)[^?]*\bbattery\b[^?]*\b(?:dying|dead|draining|keeps dying|goes dead)\b",
     "A battery that keeps dying: something left on (a dome, glovebox or trunk light), an old battery (3 to 5 years is "
     "typical; get it load-tested), loose or corroded terminals (clean them bright), an alternator not charging (13.5 "
     "to 14.7 V running), or a draw while parked: a meter in series on the negative cable should read under about 50 "
     "milliamps after the truck sleeps; pull fuses one at a time to find the circuit."),
    (r"\bcabin (?:air )?filter\b",
     "Changing the cabin air filter: usually behind the glovebox: empty it, unclip its stops or the damper arm so it "
     "swings down, unclip the filter's cover, slide the old filter out, and put the new one in with its airflow arrow "
     "pointing the way the old one did (often down). Every 15,000 to 30,000 miles, or sooner on dusty roads."),
    (r"\b(?:use|engage|when)\b[^?]*\b(?:four[- ]wheel drive|4wd|4x4|4 ?hi|4 ?lo)\b|\b(?:4h|4l)\b[^?]*\b(?:when|use)\b",
     "Using four-wheel drive: 2H for ordinary roads. 4H on snow, ice, mud, gravel or sand at road speeds (most say "
     "under about 55 mph), never on dry pavement on a part-time system: the axles bind and it damages the drivetrain. 4L "
     "for slow, hard going: deep mud or snow, steep grades, pulling a stuck vehicle or a heavy load, under about 10 "
     "mph, shifted in at a stop in neutral. Your manual says how your system shifts."),
    (r"\bwir\w*\b[^?]*\btrailer lights?\b|\btrailer lights?\b[^?]*\b(?:wir\w*|not working|don'?t work|aren'?t working|stopped working|are out)\b",
     "Wiring trailer lights (a 4-pin flat plug): white is ground, brown the tail and running lights, yellow the left "
     "turn and brake, green the right. Most trouble is the ground: run the white wire to clean bare metal on the frame "
     "with a ring terminal. Use heat-shrink butt connectors, loom the wires along the frame, and test with a plug "
     "tester. A 7-way plug adds brakes (blue), reverse and 12 V power."),
    (r"\b(?:fix|repair|stop|treat)\w*\b[^?]*\brust\b[^?]*\b(?:truck|car|vehicle|body|fender|bed)\b|\brust\b[^?]*\bon my (?:truck|car)\b",
     "Fixing rust on a truck: surface rust: sand or wire-wheel to bright metal past the rust, a rust converter on what's "
     "left in pits, then primer, paint and clear. Bubbled paint means it's worse underneath: grind it all out. Rusted "
     "through: cut out the bad metal and weld or bond in a patch, or have a body shop do it. Frame rust that flakes or "
     "has holes is a safety problem: have it inspected before you tow or haul."),
    (r"\bwash\w*\b[^?]*\b(?:under|underside|undercarriage)\b",
     "Washing under a truck: after salted roads, rinse the underside, wheel wells and frame rails with a hose, a "
     "pressure washer held at a low angle, or an undercarriage sprayer you roll under. Get inside the frame rails and "
     "behind the bumpers where salt and mud sit. Do it on a mild day so it dries, and look for rust and leaks while "
     "you're under there."),
    (r"\bwhen\b[^?]*\breplace\b[^?]*\btires?\b",
     "When to replace tires: tread at 2/32 in is the legal minimum in many places (a penny's top of Lincoln's head "
     "shows), but at 4/32 in (a quarter's top of Washington's head) wet and snow grip falls off, so replace then. "
     "Also replace at 6 to 10 years old whatever the tread (the date is on the sidewall), or for sidewall cracks, "
     "bulges, cords showing or a puncture in the sidewall."),
    # a second vehicle sweep (2026-12-11): sixteen of forty went to the model
    (r"\bhow (?:do|can|should) (?:i|we|you) check (?:my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?(?:engine )?oil\b(?:\s*level)?\s*[?.!]*\s*$",
     "Checking the oil: on level ground, engine off for 5 minutes (or cold). Pull the dipstick (usually a yellow or "
     "orange loop), wipe it, push it all the way back in, pull it again and read it: the oil should sit between the "
     "two marks or in the cross-hatched band. Below the low mark, add a little of the oil grade on the cap or in the"
     " manual and check again; don't overfill. Honey-brown is fine, black means due for a change, milky or frothy me"
     "ans coolant in the oil (a head gasket): have it looked at before you drive it far."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:replace|change|swap|put in) (?:a |my |the )?(?:new )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?battery\b",
     "Replacing a car battery: buy one matching the group size, terminal sides and cold-cranking amps (on the old on"
     "e's label or in the manual). Engine off, keys out, glasses and gloves on. Negative (-, black) cable off first,"
     " then positive (+, red), then the hold-down; lift it straight out (it's heavy and has acid in it). Clean the c"
     "able ends, set the new one the same way round, hold-down tight so it can't move, then positive on first, negat"
     "ive last. Some cars lose radio presets or need the windows re-taught. The old battery goes back to the store f"
     "or its core charge."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:fix|repair|fill) (?:a |the |my )?(?:small )?(?:rock |stone )?chip (?:in|on) (?:my |the |a )?windshield\b|\bwindshield (?:chip|crack) repair\b",
     "A windshield chip: fix it soon, before cold or a bump spreads it, and keep it dry and clean (a piece of clear "
     "tape over it until then). A chip smaller than a quarter, not in the driver's line of sight, can be filled with"
     " a resin kit: clean out loose glass with a pin, fit the applicator, let the resin soak in, cover with the curi"
     "ng film and let the sun (or a UV light) cure it, then scrape it flush. A crack longer than a few inches or in "
     "front of the driver needs the glass replaced; many insurers pay for chip repairs."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:defrost|defog|clear) (?:my |the |a )?windshield\b|\b(?:my |the )?(?:car |truck )?(?:windows?|windshield) (?:keeps? |are |is )?fog(?:ging)? up\b|\bwhy do (?:my |the )?(?:car |truck )?windows fog up\b",
     "Clearing a fogged or frosted windshield: heat to the windshield setting, fan high, the air conditioning on (it"
     " dries the air, even with the heat), and fresh air rather than recirculate. Crack a window for a minute to let"
     " damp air out. Scrape frost; never pour hot water on cold glass, it can crack. To keep it from fogging: clean "
     "the inside of the glass, knock snow off your boots, don't leave wet things inside, and check the floor for a w"
     "et carpet from a leak."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:check|add|top off|top up) (?:my |the )?power steering fluid\b|\bpower steering\b[^?]*\b(?:is )?(?:whin\w*|groan\w*|squeal\w*|noisy)\b",
     "Power steering fluid: many newer cars have electric steering with no fluid at all; the manual says. Otherwise "
     "find the reservoir (often marked with a steering wheel), engine off, wipe the cap and read the level on the si"
     "de or the cap's dipstick against the hot or cold mark. Top up with the exact fluid the manual names (some take"
     " ATF, some their own). A whine when you turn, or a level that keeps dropping, means a leak worth finding."),
    (r"\bhow (?:do|can|should) (?:i|we|you) rotate (?:my |the |our )?tires\b|\bhow often (?:should|do) (?:i|we|you) rotate (?:my |the )?tires\b",
     "Rotating tires: about every 5,000 to 7,500 miles, or every other oil change. On level ground, parking brake on"
     ", loosen the lug nuts a little while the wheels are down, then lift with the jack at the jack points and set j"
     "ack stands; never get under a car held only by a jack. The usual pattern: front tires straight back, rear tire"
     "s cross to the opposite front (directional tires only go straight front to back). Snug the nuts in a star, low"
     "er it, torque them to the manual's figure, recheck after 50 miles, and reset the tire pressures."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:tell|know) (?:if|when) (?:my |the )?tires (?:need|are due|should be)\b|\bhow (?:do|can|should) (?:i|we|you) check (?:my |the )?(?:tire )?tread\b|"
     r"\bhow (?:do|can) (?:i|we|you) know if (?:i|we) need new tires\b",
     "When tires need replacing: put a penny in the shallowest groove with Lincoln's head down; if you can see the t"
     "op of his head, they're at 2/32\" and done (a quarter and Washington's head shows 4/32\", worth replacing before"
     " winter or wet roads). The tread-wear bars across the grooves are another sign. Also replace for cracks in the"
     " sidewall, a bulge or bubble, cords showing, or tires over 6 to 10 years old whatever the tread (the date is t"
     "he last four digits of the DOT code: week and year). Wear on one edge means alignment or pressure."),
    (r"\bhow (?:do|can|should) (?:i|we|you) fix (?:a |my |the )?(?:car|truck) door (?:that )?(?:won'?t|doesn'?t|will not) (?:close|shut|latch)\b|\b(?:my |the )?(?:car|truck) door (?:won'?t|doesn'?t|will not) (?:close|shut|latch)\b",
     "A car door that won't latch: usually the latch is stuck in the closed position. Pull the outside handle and, w"
     "ith a screwdriver, push the latch's jaw (on the door's edge) back open until it clicks; then try shutting it. "
     "Spray the latch with penetrating lube or white lithium and work it, and in winter it may simply be frozen (de-"
     "icer or a warm hair dryer). If it springs back open, the striker on the body may need a small adjustment. Unti"
     "l it's fixed, tie it shut before you drive; never drive with a door that can open."),
    (r"\bhow (?:do|can|should) (?:i|we|you) store (?:a |my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup)(?: for (?:the )?winter| long[- ]term| for (?:a few |several )?months)?\b",
     "Storing a car for months: fill the tank and add fuel stabilizer, then drive 10 minutes so it's through the lin"
     "es. Change the oil first, wash it, and park it somewhere dry. Put a battery maintainer on it (or take the nega"
     "tive cable off). Pump the tires to the top of the sticker's range, or set it on stands. Leave the parking brak"
     "e off (chock the wheels) so it can't stick. Mothball or peppermint sachets and steel wool in the tailpipe keep"
     " mice out: leave yourself a note on the steering wheel to take it out. Tell your insurer; some will lower the "
     "rate."),
    (r"\b(?:def|diesel exhaust fluid)\b",
     "DEF (diesel exhaust fluid) goes in its own tank, the one with the blue cap, never in the fuel tank; a mistake "
     "there needs a tow before you start it. Buy sealed jugs or the DEF pump at a truck stop and keep it out of hot "
     "sun, since it goes bad in heat. Don't let it run out: the truck will cut its power and then refuse to restart "
     "until it's filled. It can freeze below about 12°F (-11°C); the truck thaws its own tank, so don't add anything to i"
     "t."),
    (r"\bwhy (?:won'?t|doesn'?t|will not|does not) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:start|turn over|crank)\b(?![^?]*\bclick)|"
     r"^\s*(?:my|our|the) (?:car|truck|van|suv|jeep|pickup) (?:won'?t|will not|doesn'?t) (?:start|turn over|crank)\s*[?.!]*\s*$",
     "A car that won't start, by what it does: nothing at all, or just a click: the battery or its cables (clean and "
     "tighten the terminals, then jump it or test it). Cranks slowly: a weak battery, or cold. Cranks normally but "
     "won't catch: fuel or spark (an empty tank or a gauge that's wrong, a fuel pump you can't hear hum for 2 seconds "
     "when you turn the key on, a flooded engine: hold the pedal to the floor while cranking). Starts then dies: fuel, "
     "an idle or air sensor, or the anti-theft light flashing (try the other key). Dash lights dim or flicker when you "
     "turn the key: battery. Crank no more than 10 seconds at a time, with a minute between, so you don't burn out "
     "the starter."),
    (r"\b(?:check|top off|add|fill)\w*\b (?:my |the )?brake fluid\b",
     "Checking brake fluid: engine off, on level ground, find the small reservoir on the driver's side by the "
     "firewall (its cap says brake fluid, and the type: usually DOT 3 or DOT 4). The level should sit between MIN and "
     "MAX. It drops slowly as the pads wear; a sudden drop, or a soft or sinking pedal, is a leak: don't drive it. Top "
     "up only with the type on the cap, from a sealed bottle (it soaks up water once opened), and keep it off paint. "
     "Dark brown fluid is due for a flush, about every 2 to 3 years."),
    (r"\b(?:change|replace|put on|install)\w*\b (?:my |the |new )?(?:front |rear |back )?brake pads\b",
     "Changing disc brake pads: on level ground, the wheels blocked, loosen the lug nuts, jack at the frame point and "
     "set it on jack stands (never only the jack). Wheel off; remove the caliper's two slide bolts and hang the caliper "
     "with wire (never by its hose). Swap the pads (the clips and shims too), push the piston back with a C-clamp, the "
     "brake fluid cap off so it doesn't overflow, then caliper and wheel back on and torque the lug nuts. Pump the "
     "pedal until it's firm before you move the car, then bed the pads in with a few moderate stops. Do both sides of "
     "an axle. Grinding, or rotors scored or under their minimum thickness, means rotors too."),
    (r"\b(?:change|replace)\w*\b (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? )?(?:headlight|head light|tail ?light|brake light) bulbs?\b|"
     r"^\s*(?:my|our|the|a|one) (?:left |right |front |rear |back |driver'?s? |passenger'?s? )?(?:side )?(?:headlight|head light|tail ?light|"
     r"brake light) (?:is|went|burned|burnt) out\s*[?.!]*\s*$",
     "Replacing a headlight bulb: the bulb's size is in the manual or on a parts store's lookup (like H11 or 9006). "
     "Open the hood and reach behind the headlight: twist the connector or the bulb a quarter turn and pull it out "
     "(some need the air box or a wheel-well liner moved). Never touch a halogen bulb's glass with bare fingers: the "
     "oil makes it burn out early. Seat the new one, test it, and change both sides together, as the other is close "
     "behind. A tail or brake light is usually from inside the trunk or a couple of screws on the lens."),
    (r"\b(?:change|replace|put on|install)\w*\b (?:my |the |new )?(?:windshield )?wiper(?: blade)?s?\b"
     r"|\bhow often\b[^?]*\bwiper(?: blade)?s?\b",  # how often: sweep 598
     "Replacing wiper blades: get the length for each side (the manual or a store's lookup; driver and passenger often "
     "differ). Lift the arm off the glass, press the little tab where the blade meets the hook, and slide the old one "
     "down and off. Hook the new one on until it clicks, and lower the arm gently: if it snaps back, it can crack the "
     "windshield, so lay a towel on the glass while you work. Change them every 6 to 12 months, or when they streak "
     "or chatter."),
    (r"\b(?:check|add|top off|top up|fill|put in)\w*\b (?:my |the |some |more )?(?:coolant|antifreeze|radiator fluid)\b|\b(?:coolant|antifreeze) (?:is |level is |is getting )?low\b",
     "Coolant: only with the engine cold. Never open a hot radiator or cap, as boiling coolant sprays out. Check the "
     "plastic overflow tank: the level should be between its MIN and MAX (or COLD and HOT) marks. Top up there with "
     "the type the manual or the cap says (the color alone isn't enough), 50/50 premixed, or concentrate mixed half "
     "with distilled water. If you keep adding it, look for a leak, a sweet smell or steam. Antifreeze is sweet and "
     "deadly to children, dogs and cats: wipe up spills and keep it capped and up high."),
    (r"\b(?:bad|failing|dying|going out)\b[^?]*\balternator\b[^?]*\b(?:sound|noise|whine|whin\w*|grind\w*)\b|"
     r"\balternator\b[^?]*\b(?:sound|noise)\b",
     "A failing alternator's sounds: a whine that rises and falls with the engine's speed (its bearings or diodes), a "
     "grinding or growl from its bearings, or a squeal from a slipping belt, worse with the lights or heater on. With "
     "them: dim or flickering lights, the battery light on, a battery that keeps going flat. To check, with the engine "
     "running the battery should read 13.7 to 14.7 volts; below 13 means it's not charging. A burning-rubber or hot "
     "electrical smell with it: pull over and shut it off."),
    (r"\b(?:test|check)\w*\b (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?batter(?:y|ies)\b(?! bank)",
     "Testing a car battery with a multimeter on DC volts: engine off for a few hours, red to +, black to -. 12.6 V or "
     "a little more is full, 12.4 is about 75%, 12.2 half, 12.0 or below is flat: charge it and test again. Then "
     "start the engine: it should read 13.7 to 14.7 V (the alternator charging). A battery that reads full but dies "
     "when cranking needs a load test, free at most parts stores. Batteries give off hydrogen: no sparks or flames "
     "near one, and wear glasses."),
    (r"\bhow long (?:does|do|will|should) (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?batter(?:y|ies) (?:last|be good)\b",
     "A car battery lasts about 3 to 5 years: less in hot country (heat wears them out more than cold), more in mild. "
     "Short trips, a car that sits, and things left on shorten it. Its date is on a sticker or stamped on the case "
     "(like 11/23). Past 3 years, have it load-tested each fall before the cold; slow cranking, dimming lights, or "
     "a swollen or leaking case mean it's due."),
    (r"\bwhy (?:is|does) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:keep )?pull\w* (?:to (?:one side|the (?:left|right))|left|right)\b|"
     r"\b(?:car|truck|van|suv|jeep|vehicle|pickup) (?:is )?pulling to (?:one side|the (?:left|right))\b",
     "A car pulling to one side: first check the tire pressures (a low tire pulls toward itself) and look for uneven "
     "wear. Then: an alignment out (often after a pothole or curb), a sticking brake caliper (that wheel's hot after a "
     "drive, or it pulls harder when braking), a worn tie rod or ball joint, or a tire with a shifted belt (swap the "
     "front tires side to side: if the pull switches, it's the tire). A sudden hard pull or clunking: have it looked "
     "at before driving far."),
    (r"\b(?:get|getting) (?:my |the |a |our )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?(?:un-?stuck|out)\b[^?]*\b(?:mud|snow|sand|ice|ditch)\b|"
     r"\bstuck in (?:the )?(?:mud|snow|sand|ice)\b",
     "Getting unstuck: stop spinning the wheels, it only digs in. Straighten the front wheels, clear the mud or snow "
     "from in front of all four tires and under the frame, and put traction under the drive wheels (floor mats, "
     "boards, sand, kitty litter, branches). Low gear (2 in an automatic), 4-wheel drive and traction control off if it "
     "spins, and ease on gently; rock it forward and back if it won't go. Let a little air out of the tires in sand. "
     "Being pulled: only a rated strap to frame tow points or a receiver, never a bumper or a chain to a ball (they "
     "snap and fly), and everyone well back. In snow, keep the tailpipe clear if the engine's running."),
    (r"\b(?:put|putting) on (?:my |the )?(?:tire |snow )?chains\b|\b(?:tire|snow) chains\b[^?]*\b(?:put on|install|use)\b|"
     r"\b(?:put|putting|install|installing) (?:the |my )?(?:tire |snow )?chains on\b",  # "put chains on my tires" (sweep 187)

     "Putting on tire chains: practice once at home. Pull well off the road on a flat spot, hazards on. Lay each chain "
     "flat, untangled, hooks facing out; drape it over the drive tire, tuck it behind, and connect the inner fastener "
     "first, then the outer, then roll the car a few feet and tighten them (with the adjuster or rubber tensioners). "
     "Drive 25 to 30 mph at most, re-tighten after a quarter mile, and take them off on bare pavement. Check the manual: "
     "some cars allow only cables or socks, and some need them on the front."),
    # how much antifreeze (sweep 187: went to the model)
    (r"\bhow (?:much|many (?:gallons|jugs|quarts)(?: of)?) (?:antifreeze|coolant)\b",
     "Antifreeze: the cooling system's capacity is in the owner's manual (about 3 to 4 gallons for a pickup, 1.5 to 2 for "
     "a small car), but a top-up is usually under a gallon. Use the type the manual or the cap names, mixed 50/50 with "
     "distilled water (or buy it premixed), and fill only to the overflow tank's COLD line, with the engine cold: never "
     "open the radiator cap hot. Needing more than a quart now and then means a leak to find."),
    (r"\b(?:hook|hooking|hitch|hitching)\b (?:up )?(?:a |my |the )?(?:camper |utility |stock |horse |cattle |boat )?trailer\b|"
     r"\bhow (?:do|should|can) (?:i|we|you) (?:safely )?tow (?:a |my |the )?trailer\b",
     "Hooking up and towing a trailer: the ball the size stamped on the coupler, rated for the trailer. Back up, lower "
     "the coupler fully onto the ball, latch it and put the pin or lock through. Cross the safety chains under the "
     "tongue to the truck (an X, so they'd catch the tongue), slack enough to turn but not drag. Plug in the lights and "
     "the breakaway cable (to the truck, not the chains), raise the jack all the way, then test brake lights and "
     "signals, and the brake controller. Load 60% of the weight ahead of the axle. Drive slower, leave double the "
     "stopping room, swing wide on turns, and check the hitch and tires at the first stop."),
    (r"\b(?:check|test|troubleshoot|fix)\w*\b (?:my |the )?trailer(?:'s)? (?:lights|wiring|plug)\b|"
     r"\btrailer (?:lights|light) (?:not working|won'?t work|don'?t work)\b",
     "Checking trailer lights: with someone watching, or the trailer backed toward a window, try the running lights, "
     "each signal and the brakes. Nothing works: the truck's trailer fuse or a dirty plug (clean both with contact "
     "cleaner and a small brush). Some lights only: the white ground wire is the usual culprit, so clean it where it "
     "bolts to the frame to bare metal. One light out: its bulb, or corrosion in its socket. A plug tester, a few "
     "dollars, tells you whether the truck side is good."),
    (r"\b(?:grease|greasing|repack|repacking|pack|packing)\b (?:a |my |the )?(?:trailer(?:'s)? )?(?:wheel )?bearings?\b",
     "Greasing trailer bearings: hubs with zerks (Bearing Buddy or EZ-Lube) take a few pumps of marine wheel-bearing "
     "grease each season, not so much it blows the seal. Repack them every year or 12,000 miles: jack and support the "
     "trailer on stands, take off the dust cap, cotter pin, nut and hub, clean the old grease off the bearings and "
     "races, look for pitting or blue heat marks (replace both), push fresh grease into the bearings until it comes "
     "out the top, a new seal, then reassemble: snug the nut while spinning the hub, back it off to finger tight, and "
     "a new cotter pin. A hub too hot to touch after driving means trouble."),
    (r"\bwhy (?:is|does) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup|steering wheel) (?:keep )?(?:shak\w*|vibrat\w*|wobbl\w*)\b(?! when (?:i |you )?(?:brake|stop|braking|slow down))|"
     r"^\s*(?:my|our|the) (?:car|truck|van|suv|jeep|pickup) (?:shakes|is shaking|vibrates) at idle\b|"
     r"^\s*(?:my|our|the) steering wheel (?:shakes|is shaking|vibrates|wobbles)\s*[?.!]*\s*$|"
     r"^\s*(?:hey mia,? )?what does it mean when (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup|steering wheel) (?:shakes|vibrates|wobbles)\s*[?.!]*\s*$",  # sweep 611
     "A shaking truck or car, by when: at highway speed, a tire out of balance or a bent wheel (balance them). When "
     "braking, warped rotors (ask \"why does my car shake when I brake?\"). At idle or stopped, a misfire or a worn "
     "motor mount (a check engine light points to the misfire). When accelerating, a CV axle or U-joint, or a "
     "driveshaft. A tire with a bulge, or shaking that comes suddenly with a clunk: stop and check, as it could be a "
     "loose wheel or a failing tire. A death wobble in a solid-axle truck is the steering and suspension parts."),
    (r"\b(?:change|replace)\w*\b (?:a |my |the )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup)'?s? |engine )air filter\b",
     "Changing an engine air filter: open the hood, find the black box on the intake (big tube to the engine), undo "
     "its clips or screws, lift out the old filter noting which way it sat, wipe out the box, set in the new one the "
     "same way so it seals all round, and close it up. About every 15,000 to 30,000 miles, sooner on dirt roads; hold "
     "it up to light, and if you can't see through it, it's due. The cabin filter is a different one, usually behind "
     "the glove box."),
    (r"\b(?:plug|plugging|patch|patching)\b (?:a |my |the )?(?:flat )?tire\b|\btire plug\b",
     "Plugging a tire (a nail or screw in the tread only, never the sidewall or the shoulder, never a hole over 1/4 "
     "inch): pull the object out with pliers, ream the hole with the kit's T-tool, thread a plug halfway through the "
     "needle and coat it with cement, push it in until about half an inch shows, pull the tool straight out, trim it, "
     "inflate to the door-sticker pressure and check with soapy water for bubbles. A plug is a fix to get you going; a "
     "shop's patch-plug from inside is the lasting one."),
    (r"\b(?:smells?|smelling) (?:like |of )?(?:syrup|maple syrup|pancake syrup|something sweet|sweet)\b",
     "A sweet, syrup smell from a car is coolant leaking (ethylene glycol). Inside, with fog on the windshield or a "
     "damp floor, it's often the heater core; outside, check the radiator, hoses and the ground under the engine for "
     "green, orange or pink drips. Watch the temperature gauge: if it climbs, pull over and shut off (never open a "
     "hot radiator). Coolant is poison: clean up puddles, as dogs, cats and children drink it for the taste."),
    (r"\bwinteriz\w*\b (?:my |the |a |our )?(?:car|truck|van|suv|jeep|vehicle|pickup)\b|\b(?:get|ready) (?:my |the )?(?:car|truck|van|suv|jeep|vehicle|pickup) ready for winter\b",
     "Getting a truck or car ready for winter: battery tested (cold finds weak ones), coolant checked to protect to "
     "about -34 F (a cheap tester shows it), oil of the winter weight the manual gives, tires with good tread (at "
     "least 4/32 inch) or winter tires, pressures checked (they drop about 1 psi per 10 F), wiper blades and winter "
     "washer fluid, lights and heater and defrost working, and a block heater for hard cold, plugged in a few hours "
     "before starting. Keep the tank at least half full and a winter kit inside (ask \"what should I have in my car "
     "for winter?\")."),
    (r"\bclean\w*\b (?:my |the |a )?(?:(?:car|truck|van|suv|jeep|vehicle|pickup) )?battery (?:terminals?|posts?|cables?|corrosion)\b|"
     r"\bbattery (?:terminals?|posts?|cables?)\b[^?]*\b(?:are |is )?(?:corroded|crusty|green|white)\b",
     "Cleaning battery terminals: engine off, glasses on. Take the negative (-) cable off first, then the positive "
     "(+). Scrub the white or green crust off the posts and clamps with a baking soda paste (a tablespoon to a cup of "
     "water) and an old toothbrush or a terminal brush; it fizzes as it neutralizes the acid. Rinse with a little "
     "water, dry, then put positive back on first and negative last, tight. A thin coat of dielectric grease or "
     "petroleum jelly keeps it off. Keep the crust off your skin and the car's paint."),
    (r"\bwhy (?:does|is) (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:keep )?(?:shak\w*|vibrat\w*|pulsat\w*|wobbl\w*) when (?:i |you )?"
     r"(?:brake|stop|braking|slow down)\b|\b(?:steering wheel|brake pedal) (?:shakes|pulsates|vibrates) when (?:i )?brake\b|"
     r"^\s*(?:my|our|the) (?:car|truck|van|suv|jeep|pickup) (?:is )?(?:shak\w*|vibrat\w*|pulsat\w*) when (?:i )?(?:brake|stop)\s*[?.!]*\s*$|"
     r"\bwhat does it mean if (?:my |the |our )?(?:car|truck|van|suv|jeep|vehicle|pickup) (?:shakes|vibrates|pulsates) when (?:i )?brak\w*\b",
     "Shaking when you brake is usually warped (unevenly worn) front rotors: you feel it in the steering wheel, or a "
     "pulsing pedal for the rear ones. New or resurfaced rotors with new pads fixes it; lug nuts tightened unevenly "
     "with an impact gun often cause it, so torque them in a star by hand. A sticking caliper (one wheel hot after a "
     "drive), worn suspension or a wheel out of balance can do it too. Grinding with it, or a pedal that sinks: have "
     "the brakes looked at before you drive it far."),
)


SUMMER_CAR = (  # a summer sweep (2026-12-13): keeping it from overheating, asked ahead (one overheating now: `RULES`);
    # one that won't start in the cold (a sixth mixed sweep, 2026-12-14); a tire losing air (an eighth); trouble on the
    # road now and its warning signs (urgent car problems, 2026-12-14), the ones while driving first
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a twenty-second mixed sweep (2026-12-14): everyday car troubles said as they are, each went to the model
    (r"\b(?:heater|heat)\b[^?]*\b(?:blow\w*|blowing|is) (?:cold|cool)\b[^?]*|\bno heat\b[^?]*\b(?:car|truck|van|suv|jeep|pickup|vehicle)\b|"
     r"\bheater (?:isn'?t|is not|doesn'?t|does not|stopped) work\w*\b[^?]*\b(?:car|truck|van|suv|jeep|pickup|vehicle)\b|"
     r"\b(?:car|truck|van|suv|jeep|pickup)'?s? heater (?:isn'?t|is not|doesn'?t|stopped) work\w*\b|"
     r"^(?=[^?]*\b(?:car|truck|van|suv|jeep|pickup|vehicle)\b)[^?]*\bheater\b[^?]*\b(?:isn'?t|is not|not|won'?t|doesn'?t|"
     r"does not) (?:blow\w*|get\w*|put\w* out|throw\w*) (?:hot|warm|heat|any heat)\b",  # sweep 369: a vehicle named
     "A car heater blowing cold: check the coolant first, with the engine cold (low coolant is the usual cause, and "
     "then find the leak). Then the thermostat stuck open (the temperature gauge stays low and it takes forever to "
     "warm up), air in the system after a coolant change (bleed it), a heater core clogged (hoses to it both warm "
     "means it flows), or a blend door actuator clicking behind the dash."),
    (r"\b(?:ac|a/c|air conditioning|air conditioner)\b[^?]*\b(?:blow\w*|is) (?:warm|hot|not cold)\b",
     "A car AC blowing warm: with the engine running and the AC on max, look at the compressor's front: the center "
     "should spin. Not spinning: a blown fuse or relay, or it's low on refrigerant (most common, a slow leak: the "
     "low-pressure switch stops it). A recharge kit with a gauge can top it up if it's only low, but a leak returns: "
     "a shop with dye finds it. Also the cabin filter clogged and the condenser in front of the radiator packed with "
     "bugs."),
    (r"\btires?\b[^?]*\bwear\w*\b[^?]*\b(?:edges?|outside|inside|shoulders?|unevenly|center|middle)\b",
     "Tires wearing by where: both edges is too little air; the center is too much; one edge (inside or outside) is "
     "the alignment (camber or toe), often after a pothole, or worn parts (tie rod ends, ball joints, bushings): "
     "an alignment check, and the shop looks at the front end. Cupped patches are worn shocks. Rotate them every "
     "5,000 to 7,500 miles."),
    (r"\bwindshield\b[^?]*\b(?:cracked|crack|chipped|chip)\b",
     "A cracked windshield: a chip or a crack under about 6 in can usually be repaired with resin (a kit, or a glass "
     "shop, often covered free by insurance) before it spreads; tape over it to keep dirt out, and avoid blasting the "
     "defroster on a cold glass. A long crack, one in the driver's view, or at the edge means replacing it: it's part "
     "of the roof's strength and the airbags' backstop."),
    (r"\bwipers?\b[^?]*\b(?:streak\w*|smear\w*|chatter\w*|skipping)\b",
     "Wipers streaking: clean the rubber edges with a cloth and washer fluid or rubbing alcohol, and the glass with "
     "glass cleaner (wax, sap and road film cause most of it). Still streaking: the blades are worn or hardened, "
     "replace them (every 6 to 12 months). Chattering is often a bent arm or a coated windshield."),
    (r"\b(?:car|truck|van|suv|jeep|pickup|engine|it)(?: is|'s)? (?:burning|burns|using|uses|eating) (?:a lot of |too much )?oil\b",
     "An engine burning oil: check the level weekly and keep it topped up, since running low does the real damage. "
     "Blue smoke at startup is usually valve stem seals; blue smoke when you accelerate, worn piston rings; a clogged "
     "PCV valve (cheap, a few minutes to change) makes it worse. A quart every 1,000 to 2,000 miles is worth "
     "watching; more than that, or oil on the plugs, is worn rings or a head gasket: a compression test tells. A "
     "thicker oil or a high-mileage oil slows it."),
    (r"\bexhaust\b[^?]*\b(?:loud|louder|roaring|rumbling|rattling|noisy)\b",
     "A loud exhaust is a leak: a rusted-through muffler or pipe, a broken hanger, or a failed gasket or flex pipe "
     "near the engine. Fix it soon: an exhaust leak under the car can let carbon monoxide into the cabin. Drive with a "
     "window cracked and the heater on fresh air until then, and never idle it closed up."),
    (r"\bsteering wheel\b[^?]*\b(?:off center|off-center|crooked|not straight|tilted)\b",
     "A steering wheel off center while driving straight: the alignment is off, usually after a pothole, a curb, or "
     "new tie rods; have it aligned. If it also pulls, check the tire pressures first. After an alignment it should "
     "be straight, ask them to recenter it."),
    (r"\btransmission\b[^?]*\b(?:slipping|slips|slip)\b|\b(?:revs|rpm)\b[^?]*\b(?:but|and) (?:doesn'?t|won'?t|isn'?t)\b[^?]*\b(?:go|accelerate|move)\b",
     "A slipping transmission (the engine revs but the truck doesn't speed up, or late, hard shifts): check the "
     "fluid first, with the engine warm and running in park (most, see the manual): low or burnt-smelling fluid is "
     "the sign. Top it up with the right type. Don't tow or work it hard until it's checked; a shop can read its codes. "
     "Slipping that gets worse means it's on its way out."),
    (r"\bkey\b[^?]*\b(?:stuck|won'?t come out|won'?t turn)\b",
     "A key stuck in the ignition: make sure it's fully in park (an automatic won't release it otherwise: wiggle the "
     "shifter), turn the steering wheel a little each way while you turn the key back (the steering lock binds it), "
     "and check the battery, since some need power to release. A worn key or a dirty cylinder: a shot of graphite "
     "lock lubricant, never oil."),
    (r"\bradiator\b[^?]*\b(?:leak\w*|dripping)\b|\bcoolant\b[^?]*\b(?:leak\w*|dripping|puddle)\b",
     "A radiator leaking: never open the cap on a hot engine. With it cold, find where (green, orange or pink drips, "
     "and a sweet smell): a hose or clamp is cheap (tighten or replace), the radiator itself or its plastic tanks means "
     "replacing it. Keep coolant topped up and watch the temperature gauge; a stop-leak only buys time. Coolant is "
     "poisonous and sweet: wipe up puddles before animals drink it."),
    (r"\b(?:belt|serpentine belt|fan belt)\b[^?]*\b(?:squeal\w*|squeak\w*|chirp\w*|screech\w*)\b"
     r"|\bwhat does (?:a |my |the )?(?:squealing|squeaking|chirping|screeching) (?:serpentine |fan )?belt mean\b",  # sweep 569
     "A squealing belt: worn, glazed or loose, or a pulley going bad. With the engine off, look at the belt for "
     "cracks and shine, and push it: more than about 1/2 in of play is loose (most have an automatic tensioner, which "
     "wears out too). A belt dressing only hides it. A squeal only on cold mornings or wet days is often an old belt: "
     "replace it, and spin each pulley by hand for roughness."),
    (r"\b(?:car|truck|van|suv|jeep|pickup|vehicle)\b[^?]*\b(?:hesitat\w*|stumbl\w*|bogs? down|sputter\w*)\b[^?]*\b(?:accelerat\w*|gas|pedal)\b",
     "Hesitating when you accelerate, the usual causes: a dirty air filter, old spark plugs or wires, a clogged fuel "
     "filter or a weak fuel pump, a dirty throttle body or mass airflow sensor (clean it with its own spray), or a "
     "vacuum leak. A check engine light's codes tell most of it: an auto parts store reads them free."),
    (r"\b(?:fuel|gas) gauge\b[^?]*\b(?:doesn'?t|won'?t|isn'?t|not|stopped) (?:work|working|move|moving|read)\w*\b|\b(?:fuel|gas) gauge\b[^?]*\bstuck\b",
     "A fuel gauge that doesn't work: usually the sending unit in the tank (its float arm or worn track), sometimes a "
     "fuse, a bad ground, or the gauge itself. Until it's fixed, reset the trip meter at each fill-up and fill by "
     "miles, well before you'd run out."),
    (r"\bhorn\b[^?]*\b(?:doesn'?t|won'?t|isn'?t|not|stopped) (?:work|working|honk|sound)\w*\b",
     "A horn that doesn't work: check its fuse and relay first (in the fuse box under the hood; swap the relay with "
     "an identical one to test). Then the horn itself (power straight to it from the battery) and the clock spring "
     "in the steering wheel, which carries the horn and airbag circuits: that one's a shop job, the airbag is in it."),
    (r"\b(?:car |truck |power )?window\b[^?]*\b(?:won'?t|doesn'?t|isn'?t) (?:roll|go|come) (?:up|down)\b",
     "A window that won't roll up: listen as you press the switch. A hum or click means the motor or the regulator "
     "under it has failed or the cable broke; silence is often the switch, a fuse, or a broken wire in the door hinge. "
     "Pressing the switch while slamming the door, or pulling the glass up by hand while someone presses it, can get "
     "it shut; tape or plastic over it for rain until it's fixed."),
    (r"\b(?:car |truck )?doors?\b[^?]*\b(?:won'?t|doesn'?t|isn'?t) (?:lock|unlock|locking)\b",
     "A car door that won't lock: one door only with power locks is usually that door's lock actuator (a buzz with no "
     "movement), or a broken wire where the door hinges. None of them: the fuse or the key fob's battery. Use the key "
     "in the door, and spray the lock with graphite or a dry lube if it's stiff."),
    (r"\bdiesel in (?:my|the|a|our) (?:gas|gasoline)\b",
     "Diesel in a gas engine: don't start it, and if it's running, turn it off once it's safe. A splash topped up with "
     "gas mostly smokes and runs rough, but more than a little won't burn and fouls the plugs and the catalytic "
     "converter. Tow it, have the tank drained, the lines flushed and fresh gas put in. If you drove on it, tell the "
     "shop how far."),
    (r"\b(?:gas|gasoline|unleaded) in (?:my|the|a|our) diesel\b",
     "Gas in a diesel: don't start it, not even to move it. Gas washes out the lubrication the high-pressure pump and "
     "injectors depend on, and a few miles can ruin them. Push or tow it, have the tank drained, the fuel system "
     "flushed and new fuel filters put in. If it was started, turn it off now and tell the shop how long it ran."),
    (r"\b(?:new tires|tires? (?:put on|rotated|changed|mounted))\b[^?]*\b(?:shak\w*|vibrat\w*|wobbl\w*)\b",
     "A shake after new tires is usually a wheel out of balance (a weight missed or thrown) or a tire not seated on "
     "the rim: take it back, it's the shop's to fix. First check every lug nut is tight, since a loose wheel shakes "
     "too and can come off: if any is loose, don't drive it until they're torqued. A shake that grows fast or a clunk: "
     "stop and look."),
    (r"\bwheel bearings?\b[^?]*\b(?:hot|smoking|burning)\b|\btrailer (?:hubs?|bearings?)\b[^?]*\b(?:hot|smoking|burning)\b",
     "A wheel bearing running hot: warm after driving is normal, too hot to hold your hand on (or smoking) isn't. "
     "After a repack it's usually adjusted too tight, overfilled with grease, or a dragging seal. Let it cool, jack it "
     "up and spin it: it should turn freely with no play when rocked. Set the nut to the spec, pin it, and feel it "
     "again after a short drive. Don't drive far on a hot one: a seized bearing can take the wheel off."),
    (r"\b(?:brake pedal|brakes?)\b[^?]*\b(?:went to the floor|goes to the floor|to the floor|failed|gone|went out|"
     r"not working|aren'?t working|stopped working|don'?t work)\b",
     "Brakes gone while driving: pump the pedal hard and fast (it can build pressure back), shift down a gear or to a "
     "lower range to slow on the engine, then pull the parking brake on gradually (not all at once, which locks the "
     "wheels and skids). Hazards and horn on, steer for a shoulder, an uphill or a soft verge. Once stopped, don't "
     "drive it: tow it. A pedal that sinks slowly is a leaking brake line or master cylinder, also tow only."),
    (r"\b(?:gas pedal|accelerator|throttle)\b[^?]*\b(?:stuck|jammed|won'?t come up|stuck down)\b",
     "A stuck gas pedal: shift into neutral now (the engine will roar, that's fine) and brake firmly and steadily; "
     "don't pump. Steer to the shoulder and stop, then turn the engine off. Don't turn the key to lock while moving "
     "(the steering locks); a push-button: hold it about 3 seconds. Then check for a floor mat caught under the pedal."),
    (r"\b(?:tires?|tyres?)\b[^?]*\b(?:blew out|blow ?out|exploded|burst)\b|\bblow ?out\b",
     "A blowout: hold the wheel firmly and keep it straight; don't brake hard and don't jerk the wheel. Ease off the "
     "gas (a light touch of gas for a second can steady it), let it slow on its own, then brake gently and steer to "
     "the shoulder once it's under control. Hazards on, everyone out on the side away from traffic."),
    (r"\bflat tire\b[^?]*\b(?:highway|interstate|freeway|road|on the way)\b|\b(?:highway|interstate|freeway)\b[^?]*"
     r"\bflat tire\b",
     "A flat on the highway: hazards on and get well off the road, onto the shoulder or the next exit, even if it "
     "ruins the rim. On a busy road with no room, stay in the car with your belt on and call for roadside help or the "
     "police; don't change a tire on the traffic side. If you change it: parking brake on, wedge a wheel, loosen the "
     "nuts before jacking, and tighten them in a star pattern."),
    (r"\btrailer\b[^?]*\b(?:sway\w*|fishtail\w*|wagging|whipping)\b",
     "Trailer sway: ease off the gas gently and hold the wheel straight; don't brake the truck hard and don't steer "
     "to correct it. If you have a brake controller, squeeze the trailer brakes alone with its manual lever, which "
     "pulls the trailer straight. Slow down, pull over, and check the load: too little weight on the tongue (about 10 "
     "to 15 percent of the trailer's weight) is the usual cause."),
    (r"\bhood\b[^?]*\b(?:flew up|popped up|came up|blew up|flipped up)\b",
     "The hood flew up: don't slam the brakes. Look through the gap under it or out your side window, hazards on, "
     "slow down steadily, and steer to the shoulder. Then latch it, and tie it down if the latch is bent before you "
     "drive on."),
    (r"\b(?:car|truck|van|suv|engine|it)\b[^?]*\b(?:died|stalled|quit|cut out|shut off)\b[^?]*\b(?:highway|interstate|"
     r"freeway|road|while driving|in traffic|on the way)\b",
     "A car that dies while driving: hazards on, and coast to the shoulder using the momentum you have (steering and "
     "brakes get heavy without the engine, so push harder). Once stopped, try restarting once in park. Stuck in a "
     "lane: belt on, stay in the car, and call the police or roadside help; get out only if you can reach safety "
     "away from traffic."),
    # one headlight out, said as it is, is a bulb (a forty-third mixed sweep, 2026-12-15): TRUCK_HOW's bulb row
    (r"^(?!\s*(?:my|our|the|a|one) (?:left |right |front |driver'?s? |passenger'?s? )?(?:side )?head ?light (?:is|went|burned|burnt) out\s*[?.!]*\s*$)"
     r"[^?]*\bheadlights?\b[^?]*\b(?:went out|go out|went off|died|stopped working|not working|out)\b",
     "Headlights out while driving: try the high beams and the fog lights, hazards on, slow down, and get off the "
     "road. Both going at once is usually the headlight fuse or relay, or the switch; a dim flicker before is the "
     "alternator. Don't drive on at night without them."),
    (r"\bwipers?\b[^?]*\b(?:stopped|quit|died|not working|won'?t (?:work|move|turn on))\b",
     "Wipers out in the rain: slow down, hazards on, and pull over somewhere safe until the rain eases. Then the fuse, "
     "the nut at the base of each arm (loose, so the motor turns but the arm doesn't), or the motor itself. Rain-X "
     "on the glass helps you limp home."),
    (r"\bpower steering\b[^?]*\b(?:went out|gone|failed|out|quit|stopped)\b|\bsteering\b[^?]*\b(?:got|went|is) "
     r"(?:really |very )?(?:heavy|hard|stiff)\b",
     "Power steering gone: the wheel still works, only heavy, so grip it with both hands, slow down and get off the "
     "road. Then look at the belt (a broken serpentine belt also stops the alternator and often the water pump: don't "
     "drive far) and the power steering fluid; a whine before it went is a low reservoir or the pump."),
    (r"\bbrakes?\b[^?]*\b(?:spongy|soft|mushy|squishy)\b|\b(?:spongy|soft|mushy) (?:brakes?|brake pedal)\b",
     "Spongy brakes are air or water in the brake fluid, or a leak, so get them fixed before driving much. Check the "
     "fluid level in the reservoir and look for wet spots inside each wheel. Low fluid with a leak: tow it. No leak: "
     "bleed the brakes with fresh fluid of the type on the cap (old fluid absorbs water). A pedal that sinks to the "
     "floor while held is a failing master cylinder."),
    (r"\b(?:steering wheel|steering|wheel|car|truck)\b[^?]*\b(?:shak\w*|vibrat\w*|wobbl\w*|shimm\w*)\b[^?]*"
     r"\b(?:highway|speed|50|55|60|65|70|fast)\b",
     "A steering wheel shaking at highway speed is most often a tire out of balance (a lost weight): a tire shop "
     "rebalances it for little. Shaking only when braking is warped rotors. A wobble getting worse, or with a clunk, "
     "is a loose wheel, a bad tie rod or ball joint, or a bubble in a tire: check the lug nuts and the tires now, and "
     "don't drive fast until it's looked at."),
    (r"\b(?:car|truck|it)\b[^?]*\bpull\w*\b[^?]*\b(?:to one side|to the (?:left|right)|one way)\b",
     "A car pulling to one side: check the tire pressures first (a low one pulls toward itself). Pulling only when "
     "braking is a sticking caliper or a worn brake on one side. Pulling all the time with even tires is the "
     "alignment. A sudden hard pull is a tire going flat or something broken: stop and look."),
    (r"\b(?:won'?t|doesn'?t|will not) (?:go|shift) into (?:gear|drive|reverse|park)\b",
     "A truck that won't go into gear: an automatic, foot hard on the brake (the shift lock needs it), check the "
     "transmission fluid with it running warm, and look for a red puddle; the brake light switch or a shift cable "
     "is often it. A manual: the clutch isn't releasing (low clutch fluid, air in it, or a linkage). Don't force it."),
    (r"\bclutch\b[^?]*\b(?:stuck|stays) (?:to|on|at) the floor\b|\bclutch\b[^?]*\b(?:won'?t come up|went to the floor)\b",
     "A clutch pedal stuck to the floor: on a hydraulic clutch, check the clutch fluid reservoir (often shared with "
     "the brakes): low means a leak at the master or slave cylinder. A cable clutch: the cable snapped. You can "
     "limp home by starting in first gear with the clutch out and shifting by matching revs, but towing is kinder."),
    (r"\b(?:leak\w*|puddle|dripping)\b[^?]*\b(?:green|orange|pink) (?:fluid|liquid|stuff)\b|\b(?:green|orange|pink) "
     r"(?:fluid|liquid|puddle)\b[^?]*\b(?:under|leak\w*)\b",
     "Green, orange or pink fluid under a car is coolant (antifreeze). Check the coolant level with the engine cold, "
     "and look at the hoses, the radiator, the water pump's weep hole and the heater hoses. Keep it topped up and "
     "watch the temperature gauge until it's fixed. It tastes sweet and kills pets: wash a puddle away."),
    (r"\b(?:4|four)[ -]?(?:wheel[ -]drive|wd|x4)\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t) (?:engage|work|kick in|"
     r"go in)\b|\b(?:won'?t|doesn'?t|will not) (?:go|shift) (?:into|in) (?:4|four)[ -]?(?:wheel[ -]drive|wd|x4|low|high)\b",
     "Four-wheel drive that won't engage: stop and shift it with the truck moving slowly in a straight line or "
     "stopped in neutral, as the manual says. Manual locking hubs: both turned to LOCK. Auto hubs or an electric "
     "switch: the 4WD fuse, the actuator on the front axle (a vacuum line cracked, or the motor), and the transfer "
     "case motor. A light flashing on the dash means it's trying; drive a few feet in reverse to let it settle."),
    (r"\btailgate\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:close|latch|shut|stay (?:shut|closed))\b",
     "A tailgate that won't latch: open it and look at both latches at the sides: dirt or ice in them, or a bent "
     "striker post. Spray them with penetrating oil, work the handle, and adjust the striker bolts if it closes "
     "short. A handle that feels loose is a broken rod clip inside the gate."),
    (r"^\s*(?:hey mia,? )?(?:i|we) (?:just )?hit (?:a|an|the) (?:deer|elk|moose|bear|cow|horse|turkey|coyote|raccoon|"
     r"animal|dog|cat)\b",
     "Hit an animal: pull over where it's safe, hazards on. Don't go near a hurt deer or large animal: it can kick "
     "and gore. Call the police (or the non-emergency line), who report it and handle the animal; a dog or cat, "
     "try to find the owner or call animal control. Check your lights, the hood latch, and look for coolant "
     "leaking before you drive on, and take photos for your insurance."),
    (r"\b(?:tires?|tyres?)\b[^?]*\b(?:keeps? losing air|losing air|slow leak|keeps? going flat|goes flat|leaks? air|keeps? leaking)\b",
     "A tire that keeps losing air: fill it, then spray or brush soapy water over the tread, the sidewalls, the "
     "valve stem and around the rim's edge, and watch for bubbles. A nail or screw in the tread: a tire shop plugs "
     "and patches it from inside for little (never in the sidewall or the shoulder, which means a new tire). Bubbles "
     "at the valve: a new valve core (a few dollars). At the rim: corrosion on the bead, which the shop cleans and "
     "reseals. Until then, check the pressure cold each morning; driving on a low tire overheats and ruins it."),
    # sweep 350: an iced windshield, frozen wipers, warming it up and a frozen door lock (the model's)
    (r"^(?![^?]*\b(?:washer|wiper|windshield) fluid\b)(?:[^?]*\b(?:windshield|windscreen|windows?)\b[^?]*\b(?:iced|icy|frozen|frosted|"
     r"covered in ice)\b|[^?]*\bwipers?\b[^?]*\bfrozen\b)",  # frozen washer fluid has its own row: sweep 438
     "An iced windshield: start the engine (outside, never in a closed garage), set the defrost to the windshield on "
     "high heat with the AC on to dry the air, and let it soften while you scrape with a plastic scraper. Never pour "
     "hot water on it: the glass can crack. A de-icer spray, or 2 parts rubbing alcohol to 1 part water in a spray "
     "bottle, melts it fast. Frozen wipers: free them once the glass warms, never by pulling, and don't run them "
     "while stuck (it burns out the motor). Lift them off the glass before a freeze next time."),
    # sweep 529: drowsy on a long drive, and how often to stop (the model's)
    (r"\b(?:stay|keep) (?:awake|alert)\b[^?]*\b(?:driving|drive|behind the wheel|on the road)\b|\b(?:sleepy|drowsy|tired|falling asleep|nodding off)\b[^?]*\b(?:driving|at the wheel|behind the wheel)\b|"
     r"\bhow often\b[^?]*\b(?:stop|take a break|rest)\b[^?]*\b(?:long drive|road trip|driving|drive)\b",
     "On a long drive: stop every 2 hours or so (about 100 miles) to walk around for 10 or 15 minutes, and plan no "
     "more than 8 to 10 hours of driving a day. Drowsy (yawning, drifting, missing an exit, heavy eyes): pull off "
     "somewhere safe and sleep 20 minutes; a coffee just before the nap kicks in as you wake. Open windows, music "
     "and cold air don't fix it, and nothing replaces sleep: if you keep nodding off, stop for the night."),
    # sweep 519: a defroster that isn't working (the model's)
    (r"^(?![^?]*\b(?:freezer|fridge|refrigerator|microwave)\b)[^?]*?\b(?:rear |front |back window |windshield )?defrost(?:er)?\b[^?]*\b(?:isn'?t|is not|not|doesn'?t|does not|won'?t|stopped|quit)\b[^?]*\b(?:work\w*|clear\w*|do\w* anything)\b|"
     r"^(?![^?]*\b(?:freezer|fridge|refrigerator|microwave)\b)[^?]*?\bdefrost(?:er)?\b[^?]*\b(?:broken|stopped working|not working|quit working)\b",
     "A defroster not working: the front one is the heater and fan aimed at the glass: if no air comes out, a blown "
     "fuse or a dead blower resistor (the fan works only on high) is the usual cause; if the air comes out cold, it's "
     "the heater (low coolant or a stuck thermostat); the A/C runs with it to dry the air, so a fogged glass that "
     "won't clear can be a weak A/C. The rear one is the grid of lines on the glass: check its fuse, then the tabs at "
     "each side where the wires clip on (they break off; a repair kit glues them back), and a broken line shows as a "
     "stripe that stays frosted (a grid repair paint bridges it)."),
    (r"\bhow long\b[^?]*\b(?:warm (?:it |the \w+ |my \w+ )?up|warm up|idle|let (?:it|the \w+) run)\b|"
     r"\bshould (?:i|we|you) (?:warm up|let (?:it|the \w+) warm up|idle) (?:the |my )?(?:car|truck|van|suv|engine)\b|"
     r"\bshould (?:i|we|you) warm (?:the |my )?(?:car|truck|van|suv|engine) up\b",  # should I: sweep 519
     "Modern engines need about 30 seconds to a minute before you drive off, even in the cold; then drive gently for "
     "the first few miles, which warms it faster than idling. A diesel in deep cold likes a few minutes, and a block "
     "heater plugged in for 2 to 4 hours before starting is the best help below about 0 F. Never let it run in a "
     "closed garage, and clear snow from the tailpipe first."),
    (r"\b(?:door )?locks?\b[^?]*\bfrozen\b|\bfrozen\b[^?]*\b(?:door )?locks?\b|\b(?:car|truck) doors?\b[^?]*\b(?:frozen|won'?t open)\b",
     "A frozen car lock or door: warm the key with a lighter for a few seconds (not red hot) and ease it in, or use a "
     "lock de-icer or hand sanitizer squirted into the lock. A door frozen shut: push firmly on it first to crack the "
     "ice at the seal, then pull; try another door; never pour hot water on it, which refreezes worse. A thin coat "
     "of silicone spray on the rubber seals keeps them from freezing shut."),
    # sweep 386: the truck on a cold morning (each went to the model)
    (r"\b(?:gas|fuel) lines?\b[^?]*\b(?:froze|frozen|freez\w*|gelled)\b|\b(?:froze|frozen|gelled)\b[^?]*\b(?:gas|fuel) lines?\b|\bdiesel\b[^?]*\bgel\w*\b",
     "A frozen gas line: water in the tank froze in the line. Get the vehicle somewhere warmer (a heated garage, or "
     "parked in the sun out of the wind) to thaw, add a bottle of gas-line antifreeze (isopropyl, like HEET) to the "
     "tank, and keep it half full or more all winter so less water condenses. Diesel gels in the cold instead: an "
     "anti-gel additive before the cold, winter-blend fuel, and a new fuel filter if it's gelled."),
    (r"\bblock heaters?\b|\bengine heaters?\b|\bplug (?:in )?(?:the |my )?(?:truck|car|tractor)\b",
     "A block heater: worth it where it drops below about 0 F, and close to a must for a diesel below 20 F. It warms "
     "the coolant so the engine turns over easily and the cab heats sooner. Plug it in about 2 to 4 hours before you "
     "leave (a cheap outdoor timer does it), not all night: that wastes power for no more warmth. Use a heavy, "
     "outdoor-rated extension cord."),
    (r"\b(?:car|truck|engine|it|van|suv|jeep)\b[^?]*\b(?:won'?t|doesn'?t|will not|hard to) start\b[^?]*\b(?:in the |when it'?s )?"
     r"(?:cold|winter|freezing|below zero)\b",
     "A car or truck that won't start in the cold: it's nearly always the battery, which loses a third of its power "
     "at freezing and more below. Slow cranking or clicking: jump it or charge it, then have it tested (most parts "
     "stores do it free); one over 4 or 5 years old is usually done. Cranks fine but won't catch: fuel or (in a "
     "diesel) the glow plugs: let them cycle twice before cranking, and use winter diesel or an anti-gel additive. "
     "Crank 10 seconds at most, with a minute's rest between. To keep it from happening: a block heater or battery "
     "warmer plugged in overnight, thinner oil (the winter weight in the manual), and the tank kept over half full."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\b(?:car|truck|engine|vehicle)\b[^?]*\bfrom overheating\b[^?]*\b(?:summer|heat|hot)\b"
     r"|\bprevent\w*\b[^?]*\b(?:car|truck|engine)\b[^?]*\boverheating\b",
     "Keeping a car from overheating in summer: check the coolant level in the overflow tank with the engine cold "
     "(never open a hot radiator cap), and flush and refill it at the interval in the owner's manual with the right "
     "type. Look over the hoses for cracks or soft spots and the belt for wear, keep the radiator's front clear of "
     "bugs and leaves, and listen for the cooling fan coming on after a hot idle. Watch the temperature gauge on long "
     "climbs and when towing. If it climbs, turn the air conditioning off and the heater on full to pull heat from "
     "the engine, and pull over if it keeps rising."),
)


TRUCK_FOUR = (  # a hundred-and-fourteenth mixed day (2026-12-16): the truck said as it is; a dead battery first, the rest
    # last, where only these answer
    (r"\b(?:tires?|tyres?)\b[^?]*\b(?:has|have|got|picked up) (?:a |an )?(?:nail|screw|staple|bolt)\b|\b(?:nail|screw) in (?:the |my |a )?(?:tire|tyre)\b",
     "A nail in a tire: leave it in (it's plugging the hole) and drive gently to a tire shop. In the tread it can "
     "usually be patched from the inside, which is cheap and the proper fix; in the sidewall or the shoulder it "
     "can't be repaired safely, and the tire has to be replaced. Losing air fast: put the spare on. A plug kit from "
     "the outside will get you home."),
    (r"\b(?:truck|car|engine|motor|van|suv|jeep|pickup)\b[^?]*\b(?:is |keeps )?(?:making a )?(?:knocking|knock|pinging|rattling)(?: (?:noise|sound))?\b",
     "A knocking engine: check the oil level first, now; low oil makes the bearings knock and can ruin the engine, "
     "so don't drive it far low. A light pinging when you accelerate uphill is pre-ignition: use the octane the "
     "manual says. A deep knock that gets faster with the revs is a rod bearing: stop driving it and have a mechanic "
     "look. A light ticking from the top is often a lifter, or low oil too."),
)
TRUCK_FIVE = (  # a hundred-and-thirty-second mixed day (2026-12-17): a truck or car's troubles said as they are that
    # no row had (the AC, an oil change due, mileage dropping, bald tires, a rattle over bumps), checked last
    (r"\b(?:truck|car|van|jeep|suv|pickup|vehicle|cab)(?:'s)?\b[^?]*\b(?:ac|a/c|air conditioning|air conditioner)\b[^?]*"
     r"\b(?:isn'?t|not|no longer|won'?t|stopped) (?:cold|cool\w*|blowing cold|working)\b|\b(?:ac|a/c|air conditioning)\b"
     r"[^?]*\b(?:in|on) (?:the |my )?(?:truck|car|van|jeep|suv)\b[^?]*\b(?:isn'?t|not|won'?t|blows? (?:warm|hot))",
     "A car AC that's not cold: with it on max, look under the hood whether the compressor's center clutch is "
     "spinning. Not spinning: often low refrigerant (a slow leak), a blown fuse or relay, or the clutch itself. "
     "Spinning but warm: low refrigerant, or a clogged condenser in front of the radiator (hose the bugs and leaves "
     "out of it). A recharge can from the parts store with a gauge works for a little low; a lot low means a leak to "
     "find first, and refrigerant must never be vented on purpose."),
    (r"\b(?:truck|car|van|jeep|it|she)\b[^?]*\b(?:due|overdue|needs?|time) (?:for )?(?:an |its |the )?oil change\b|"
     r"\boil change (?:is |light )?(?:due|overdue|coming up|light (?:is )?on)\b",
     "An oil change: the manual's interval is the one to follow (often 5,000 to 7,500 miles with synthetic, sooner "
     "for towing, dust, short trips or hard farm use). Doing it yourself: warm the engine a little, drain from the "
     "plug into a pan, new crush washer, plug snug not cranked, new filter with its gasket oiled and turned on by "
     "hand, then the oil the manual names, the amount it says. Check the dipstick, run it, check for leaks. Old oil "
     "and the filter go to a parts store for recycling."),
    (r"\b(?:gas|fuel) (?:mileage|economy)\b[^?]*\b(?:dropped|drop|down|worse|went down|terrible|bad)\b|\bgetting "
     r"(?:bad|worse|terrible) (?:gas )?mileage\b",
     "Gas mileage dropping: check the easy ones first: tire pressure (low tires cost a lot), a dirty air filter, "
     "something heavy riding along, roof racks, and winter fuel and idling, which lower it every cold season. "
     "Then: a check engine light, a sticking brake (one wheel hotter than the others after a drive), old spark plugs, "
     "or an oxygen sensor going bad. A sudden big drop with a gas smell: look for a leak."),
    (r"\b(?:tires?|tyres?)\b[^?]*\b(?:bald|worn (?:out|down|smooth)|no tread|tread is (?:low|gone|worn))\b",
     "Bald tires: put a penny in the tread with Lincoln's head down: if you can see all of his head, the tread is "
     "under 2/32 of an inch and the tire needs replacing; under 4/32 is poor in rain and snow. Worn on one edge "
     "means the alignment is off; worn in the middle, overinflated; on both edges, underinflated: fix that with "
     "the new tires, and rotate them every oil change or two."),
    (r"\b(?:truck|car|it|front end|suspension)\b[^?]*\b(?:rattl\w*|clunk\w*|bang\w*|squeak\w*) (?:over|on|going over|when "
     r"(?:i )?(?:hit|go over)) (?:the )?(?:bumps?|potholes?|rough roads?)\b",
     "A rattle or clunk over bumps: start with the easy ones: something loose in the bed, cab or trunk, the spare "
     "tire or jack, or a heat shield on the exhaust (a hose clamp fixes it). From the front end: worn sway-bar links "
     "(the most common clunk), worn shocks or struts (bounce each corner: more than one bounce means worn), ball "
     "joints or tie rods. Those last two steer the truck: have them checked soon."),
    # a hundred-and-seventy-second mixed sweep (2026-12-18): what a serpentine belt does and a dent, asked
    (r"\bwhat\b[^?]*\b(?:serpentine|drive|fan) belt\b[^?]*\bdo(?:es)?\b|\bwhat(?:'s| is) (?:a |the )?serpentine belt\b",
     "A serpentine belt is the one long belt on the front of the engine that turns the alternator (charging), the "
     "power steering pump, the AC compressor and often the water pump, off the crankshaft. When it breaks the "
     "battery light comes on, steering gets heavy and, with a belt-driven water pump, the engine overheats: pull over "
     "soon. Look at it every oil change: cracks across the ribs, fraying or glazing mean replace it (about every "
     "60,000 to 100,000 miles), and a squeal at startup means worn or loose. The routing diagram is usually on a "
     "sticker under the hood; take a photo before you take the old one off."),
    (r"\b(?:get|pull|pop|fix|remove|take)\w*\b[^?]*\bdents?\b[^?]*\b(?:door|fender|hood|quarter panel|tailgate|"
     r"bumper|car|truck|van|panel|roof)\b|\b(?:door|fender|hood|tailgate|bumper|car|truck)\b[^?]*\bdent(?:ed)?\b",
     "A dent in a car or truck: a shallow round one with no crease and the paint not cracked is the kind you can "
     "do at home. Clean it and try a suction cup dent puller, or a glue-tab pulling kit (hot glue, pull, then peel "
     "the tab off with rubbing alcohol). A plastic bumper often pops back with very hot water or a heat gun on low, "
     "pushed from behind. Sharp creases, dents on a body line or edge, or cracked paint (which rusts) are a body "
     "shop's or a paintless dent repair tech's, who is often cheaper than you'd think. Never hammer a door from "
     "outside: it stretches the metal."),
    # a pickup in snow (a hundred-and-seventy-sixth mixed sweep, 2026-12-18: it went to the model)
    (r"\b(?:truck|pickup|car|van|suv)\b[^?]*\b(?:better|grip|traction|handle\w*|drive|driving|stuck)\b[^?]*\b(?:in|on) "
     r"(?:the )?(?:snow|ice)\b|\b(?:traction|grip)\b[^?]*\b(?:truck|pickup)\b[^?]*\b(?:snow|ice|winter)\b",
     "A pickup in snow: the empty bed leaves the rear wheels light. Weight over the rear axle, ahead of it (sandbags, "
     "tube sand or a few concrete blocks, about 300 to 500 lb, strapped so they can't slide forward in a stop), helps "
     "most. Good tires matter more than four-wheel drive: winter tires, or all-terrains with the snowflake on the "
     "mountain symbol, and chains for deep snow or a steep drive. Use 4H on snow and ice, never on dry pavement. "
     "Four-wheel drive helps you go, not stop: leave far more room and brake gently. Keep a shovel, sand or kitty "
     "litter and a tow strap in the cab."),
)
_DEAD_NOW = (
    (r"^\s*(?:hey mia,? )?(?:the |my |our )?(?:(?:truck|car|van|tractor)(?:'s)? )?battery (?:(?:is|went|'s) dead|died)"
     r"(?: (?:this morning|today|last night|overnight|again))?\s*[.!?]*\s*$",
     "A dead battery: jump it (both off; red to the dead battery's +, red to the good one's +, black to the good one's "
     "-, black to bare metal on the dead truck's engine, away from the battery; start the good one, wait a few "
     "minutes, then try). Once it runs, drive it 30 minutes or more. Dies again in a day or two: have the battery "
     "and the alternator tested (parts stores do it free); a battery over about 4 or 5 years old is usually done."),
)


def truck_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`SUMMER_CAR`, keeping a car from overheating in summer and
    trouble on the road now, brakes gone or a blowout, first; `DRIVING`, driving and the road, next, then `TRUCK_HOW`, led by a third vehicle sweep's rows
    from 2026-12-13, then `RULES`, then `CAR_CARE`, a car care sweep's gaps, then `TRUCK_FOUR`, a nail in a tire and a knocking engine, then `TRUCK_FIVE`, the AC, an oil change due, mileage
    dropping, bald tires and a rattle over bumps (sweep 132), last; a battery
    that's dead now, `_DEAD_NOW`, before all of them), or None."""
    said = str(words or "")
    for pattern, answer in _DEAD_NOW + SUMMER_CAR + DRIVING + TRUCK_HOW + RULES + CAR_CARE + TRUCK_FOUR + TRUCK_FIVE:  # driving first (2026-12-13), then a vehicle sweep's narrow rows
        if re.search(pattern, said, re.I):
            return answer
    return None


TRUCK_MPG = 18.0  # a typical half-ton pickup's combined mpg, when he hasn't said his own


def trip_cost(context, words: str = "") -> str:
    """For "how much does it cost to drive 100 miles?" or "how much gas will a 300 mile trip take?": the gallons and
    the fuel for the miles said (a round trip said is the whole trip; "each way" twice), at the mpg and the gallon's
    price his words give, else his own
    (`procurement.mpg`, `procurement.fuel_price` or `procurement.cost_per_mile`: core/price_book), else a typical
    half-ton's `TRUCK_MPG` at a typical gallon (core/offgrid_cost.GAS_PRICE), said as such."""
    from core import person_settings
    from core.buying_prices import _m, _where
    from core.offgrid_cost import GAS_PRICE
    from core.region import money

    said = str(words or "")
    found = re.search(r"\b(\d[\d,]*(?:\.\d+)?)\s*-?\s*(?:miles?|mi)\b(?!\s*(?:per|a|an|/|to the|to a)\s*(?:gallon|gal))",
                      said, re.I)
    if not found:
        return "How many miles? Like \"how much does it cost to drive 100 miles?\""
    miles = float(found.group(1).replace(",", ""))
    if re.search(r"\beach way\b|\bone way\b[^?]*\b(?:and back|round[- ]trip|there and back)\b", said, re.I):
        miles *= 2  # "50 miles each way"; a round trip said is the whole trip (the review)
    said_mpg = re.search(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:mpg|miles (?:per|a|to the) gallon)\b", said, re.I)

    def setting(key):
        """One of his procurement numbers, 0 when unset."""
        try:
            return float(person_settings.get(context, key, 0) or 0)
        except (AttributeError, TypeError, ValueError):
            return 0.0

    mpg = float(said_mpg.group(1)) if said_mpg else setting("procurement.mpg")
    price = re.search(r"(?:\$|US\$)?\s*(\d{1,2}\.\d{1,2})\s*(?:a|per|/)\s*gal(?:lon)?\b|\b(?:gas|fuel|diesel) "
                      r"(?:is|costs?|at|runs?)\s*(?:\$|US\$)?\s*(\d{1,2}(?:\.\d{1,2})?)\b", said, re.I)
    fuel = float(price.group(1) or price.group(2)) if price else setting("procurement.fuel_price")  # said, else his
    per_mile = setting("procurement.cost_per_mile")
    if per_mile and not said_mpg and not price:
        return f"{miles:,.0f} miles at your {money(per_mile, ',.2f')} a mile: about {money(miles * per_mile, ',.2f')}."
    mine = bool(mpg) and not said_mpg
    mpg = mpg or TRUCK_MPG
    gallons = miles / mpg
    if fuel:
        cost = money(gallons * fuel, ",.2f")
        priced = f"at {money(fuel, ',.2f')} a gallon" if price else f"at your {money(fuel, ',.2f')} a gallon"
    else:
        cost, priced = _m(context, round(gallons * GAS_PRICE, 2)), (f"at about {_m(context, GAS_PRICE)} a gallon "
                                                                    f"({_where(context)})")
    how = (f"at your {mpg:g} mpg" if mine else f"at {mpg:g} mpg" if said_mpg else
           f"at about {mpg:g} mpg (a typical half-ton pickup's; tell me yours, like \"my truck gets 17 miles per gallon "
           "and gas is $3.10\")")
    return f"{miles:,.0f} miles {how}: about {gallons:.1f} gallons, {cost} {priced}. Towing takes a third to half more."


def register_truck_fact_actions(registry) -> None:
    """Registers tongue_weight, truck_rule and trip_cost (the Garage's, in its maintenance domain): read only."""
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
        ("trip_cost", trip_cost, "The gallons and fuel cost to drive so many miles, at his mpg and fuel price.",
         ("cost to drive", "gas for a trip", "how much gas will")),
    ):
        registry.register(AssistantAction(name=name, domain="maintenance", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
