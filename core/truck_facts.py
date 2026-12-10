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
  overheating, squeaking brakes, cleaning a carburetor, an oil leak, a spare's limits and a failing alternator.
- **A trip's fuel** (`trip_cost`): the gallons and cost for the miles said, at his own mpg and fuel price (core/
  price_book's settings) or a typical half-ton's, said as such.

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
    # a vehicle sweep, 2026-12-10: each went to the model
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
    (r"\boverheat\w*\b|\b(?:temp(?:erature)? gauge)\b[^?]*\b(?:high|hot|red)\b",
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
    (r"\b(?:change|changing|put on)\b[^?]*\b(?:a |the |my )?(?:flat |spare )?tires?\b|\bflat tire\b[^?]*\bhow\b",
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
    (r"\b(?:what|which)\b[^?]*\boil\b[^?]*\b(?:truck|car|vehicle)\b[^?]*\b(?:take|use|need)\b",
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


def truck_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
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
