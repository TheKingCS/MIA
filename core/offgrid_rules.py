"""
core.offgrid_rules
====================

Living off grid, the systems and their rules of thumb, in code (an off-grid sweep, 2026-12-02: each went to the
model). `offgrid_rule` answers by what his words ask (`RULES`, each needing its subject, safety and local rules said
where they matter): a composting toilet and humanure, greywater, rainwater for drinking, a wood stove's reach and its
clearances and installing one, lithium against lead-acid batteries, panels in series or parallel, net metering,
heating and keeping food cold without the grid, the cords a winter takes, water made safe by sunlight, an
outhouse's siting, keeping meat without a fridge, finding water on his land and how deep a well goes, storing gasoline, a spring house, building a root cellar, a solar oven, a rocket stove,
the cheapest way to build, and a shed's permit.

Usual practice, said as such; his county's codes, a stove's own label and an installer's eye come first. A
battery's runtime and a panel's size are core/power_sums'. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
RULES = (
    (r"\b(?:composting toilets?|compost toilets?|bucket toilets?|sawdust toilets?)\b",
     "A composting toilet: waste goes into a bucket or chamber and is covered each time with a carbon material "
     "(sawdust, peat, coco coir) that stops the smell and balances the nitrogen; urine is often kept apart (it's what "
     "smells). The simplest is a bucket under a seat, emptied every few days into a dedicated, covered compost bin. "
     "Many counties regulate them (some need an approved model or still require a septic system for the house), so "
     "check before building."),
    (r"\bhumanure\b",
     "Humanure: toilet compost in its own bins, away from wells and water (at least 50 to 100 ft), built big enough to "
     "heat up (130 F or more kills pathogens), added to for a year, then left to age a full year more. Use the finished "
     "compost on trees, shrubs and flowers; on food crops only well aged, and never on root or leafy crops eaten raw. "
     "Joseph Jenkins' Humanure Handbook is the standard guide; check your county's rules."),
    (r"\b(?:grey|gray) ?water\b",
     "Greywater (shower, bath, sink and laundry water, never toilet water): run it to fruit trees, shrubs and "
     "ornamentals, under mulch (subsurface, never sprayed or pooling), and keep it off root crops and leafy greens you "
     "eat raw. Use plant-friendly soap (no boron, bleach or high salt), skip kitchen-sink water with grease and "
     "anything from diapers, and don't store it more than a day (it goes septic). A laundry-to-landscape setup is the "
     "simplest; many states have their own rules, some needing no permit for a small one."),
    (r"^(?![^?]*\b(?:garden|plants?|chickens?|animals?|livestock|lawn|trees?)\b)[^?]*?\brain ?water\b[^?]*\b(?:drink\w*|"
     r"potable|safe to drink)\b|\b(?:drink\w*|potable)\b[^?]*\brain ?water\b|\bfilter\w*\b[^?]*\brain ?water\b",
     "Rainwater to drink: it's clean falling but picks up bird droppings, dust and the roof's own on the way. A first "
     "flush diverter, a screened, dark, sealed tank, then filtering (sediment, then 1 micron or finer, then carbon) "
     "and disinfecting it every time (UV, boiling 1 minute, or 8 drops of unscented 6% bleach a gallon). Metal or "
     "glazed roofs are best; skip treated wood shakes. Test it for bacteria a few times a year, and check your state's "
     "rules on collecting it."),
    (r"\b(?:how many|how much)\b[^?]*\bsquare f(?:ee|oo)t\b[^?]*\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?)\b|\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?)\b[^?]*\b(?:heat|"
     r"warm)\b[^?]*\bsquare f(?:ee|oo)t\b",
     "What a wood stove heats, roughly: a small one (about 1.5 to 2 cubic feet of firebox) about 500 to 1,200 square "
     "feet, a medium one (2 to 3 cubic feet) about 1,000 to 2,000, a large one (3 or more) about 2,000 to 3,000, in a "
     "fairly tight, insulated house; an open floor plan and a central spot carry it farther, a drafty old house less. "
     "Bigger than you need runs smoldering, which builds creosote."),
    (r"\b(?:clearances?|how far|distance)\b[^?]*\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?)\b|\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?)\b[^?]*\b(?:from the wall|"
     r"clearances?|how far)\b",
     "Wood stove clearances: a listed stove's own label gives them (often 12 to 18 in to the side and back, less with "
     "a heat shield) and they rule. An unlisted stove needs 36 in to anything that burns (NFPA 211), cut to 18 in with "
     "an approved shield spaced an inch off the wall. A non-combustible hearth pad under it extending about 16 to 18 "
     "in in front and 8 in to the sides, and single-wall pipe 18 in from combustibles. Your insurer and county usually "
     "want a permit and inspection."),
    (r"\binstall\w*\b[^?]*\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?|stove ?pipe|chimney)\b(?! cap)",
     "Installing a wood stove, in outline: a permit and your insurer first (many want a pro or an inspection). Place it "
     "to its label's clearances on a rated hearth pad; run the pipe up with as few elbows as possible to a listed "
     "class A chimney (or a liner in a masonry one) that goes through walls and ceilings with its own thimble and "
     "support kit; the chimney tops out 3 ft above where it leaves the roof and 2 ft above anything within 10 ft. Smoke "
     "and carbon monoxide alarms nearby, and a first fire small. An installer certified by the NFI or CSIA is worth it."),
    (r"\b(?:lithium|lifepo4)\b[^?]*\b(?:or|vs|versus|against|better|worse|than)\b[^?]*\blead\b|\blead[- ]?acid\b[^?]*\b(?:or|vs|"
     r"versus|better|worse|than)\b[^?]*\blithium\b",
     "Lithium (LiFePO4) against lead-acid: lithium costs about twice as much up front but gives 3,000 to 6,000 cycles "
     "against 500 to 1,500, about 90% usable against 50%, a third of the weight, no watering or venting, and holds its "
     "voltage, so over its life it's usually cheaper. Its one catch: it can't be charged below freezing unless it has "
     "a heater (many do), so keep it inside. Lead-acid wins only on a tight first budget or very cold, unheated "
     "storage, and flooded ones need venting (hydrogen) and checking."),
    (r"\b(?:series|parallel)\b[^?]*\b(?:solar|panels?|batter(?:y|ies))\b|\b(?:solar|panels?|batter(?:y|ies))\b[^?]*\b(?:series|"
     r"parallel)\b",
     "Series and parallel: in series (plus to minus) the volts add and the amps stay; in parallel (plus to plus) the "
     "amps add and the volts stay. Panels go in series up to the charge controller's voltage limit (figure the panels' "
     "open-circuit volts about 25% higher on a cold morning), then strings in parallel; three or more strings in "
     "parallel each need a fuse. Batteries in a bank should match, same age and kind; wire them from opposite corners "
     "so they share evenly. Shut off and cover the panels before working on them: they're live in daylight."),
    (r"\bnet[- ]?meter\w*\b",
     "Net metering: a grid-tied solar system runs the meter backward when you make more than you use, so the extra "
     "credits your bill (usually at or near the retail rate, sometimes less: net billing). The rules, any cap and "
     "what happens to a year's leftover credit are set by your state and your utility, and they change often. It needs "
     "an approved grid-tie inverter and the utility's sign-off. Off grid there's no meter: batteries hold the extra."),
    (r"^(?![^?]*\b(?:greenhouse|coop|barn|brooder|water|pool|tank)\b)[^?]*?(?:\b(?:heat|heating|warm)\b[^?]*\b(?:off[- ]?grid|"
     r"without the grid)\b)|^(?![^?]*\b(?:greenhouse|coop|barn|brooder|water|pool|tank)\b)[^?]*?\boff[- ]?grid\b[^?]*\b(?:heat|"
     r"heating)\b",
     "Heating off grid: insulation and air-sealing first (the cheapest heat is the heat you keep). Then a wood stove "
     "for most homesteads (free fuel from your own woodlot, about 3 to 6 cords a winter for a whole house), a propane "
     "or kerosene heater as a backup (vented, with a carbon monoxide alarm), passive solar (big south windows and "
     "thermal mass), and a masonry heater or rocket mass heater for the most heat from the least wood. Ask \"how much "
     "wood do I need for winter?\" for your cords."),
    (r"\b(?:keep|store|cool)\w*\b[^?]*\b(?:food|meat|milk|butter|vegetables)\b[^?]*\b(?:cold|cool)\b[^?]*\bwithout (?:a fridge|"
     r"electricity|power|refrigeration)\b|\bwithout (?:a fridge|electricity|refrigeration)\b[^?]*\b(?:food|cold|cool)\b",
     "Keeping food cold without power: a root cellar (32 to 40 F, humid) for roots and apples; a spring house or a "
     "cooler sunk in a creek; a zeer pot (a clay pot in a wet, sand-filled pot) that cools by evaporation in dry heat; "
     "ice harvested in winter and kept in sawdust in an ice house; a cold room or porch box in winter; and a propane "
     "fridge where you want the real thing. Meat and milk need under 40 F, so check with a thermometer."),
    # a survival sweep, 2026-12-10: each went to the model
    (r"\b(?:how many|how much)\b[^?]*\bcords?\b[^?]*\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?|winter|year|season)\b|"
     r"\b(?:wood[- ]?(?:burning )?stoves?|woodstoves?)\b[^?]*\b(?:how many|how much)\b[^?]*\bcords?\b",
     "Cords a winter, the usual range: heating a whole house with a wood stove in a cold winter takes about 4 to 8 "
     "cords; a mild winter, a small tight house or a stove beside a furnace, about 2 to 4. Dry wood (under 20% "
     "moisture, split and stacked a year) gives far more heat a cord than green, and oak or hickory more than pine. "
     "Tell me \"I burn about 4 cords a winter\" and I'll set it against the firewood you've logged."),
    (r"\b(?:sunlight|sun ?light|the sun|sodis|solar disinfection)\b[^?]*\b(?:purif\w*|disinfect\w*|clean|safe|treat)\b"
     r"[^?]*\bwater\b|\b(?:purif\w*|disinfect\w*|clean|treat)\b[^?]*\bwater\b[^?]*\b(?:sunlight|sun ?light|the sun|"
     r"sodis)\b",
     "Water made safe by sunlight (SODIS, the WHO's and the CDC's method): clear water only (let it settle or filter "
     "it through cloth first), in clear plastic PET bottles of 2 liters or less with the labels off, laid on their "
     "side in full sun for 6 hours, or 2 days in a row when it's more than half cloudy. It kills most germs but not "
     "chemicals, and it doesn't work in rain or with cloudy water: then boil it a full minute, or 8 drops of plain 6% "
     "bleach a gallon and 30 minutes."),
    (r"\b(?:outhouse|privy|pit toilet|pit latrine|latrine)s?\b",
     "An outhouse (a pit privy): ask your county health department first, since many counties don't allow one or "
     "need a permit. Site it at least 100 ft from any well, spring or creek and downhill of them, and never where the "
     "water table comes within a few feet of the pit's bottom; a pit about 3 to 5 ft deep, the hole's top ringed and "
     "sealed so rain runs away from it, a tight seat lid and a screened vent pipe to keep flies out. A scoop of "
     "sawdust, ash or lime after each use keeps the smell down; when it fills to about 2 ft from the top, fill it "
     "with soil and move the house. A composting toilet is the other way (\"how do I make a compost toilet\")."),
    (r"\b(?:store|storing|keep|keeping|stockpil\w*|long[- ]term)\b[^?]*\b(?:gasoline|gas|diesel|fuel)\b(?![^?]*\b(?:bill|"
     r"prices?|mileage|furnace|line|grill)\b)|\b(?:gasoline|diesel)\b[^?]*\b(?:last|keep|go bad|shelf life|store)\b",
     "Storing gasoline: in approved red fuel cans (yellow for diesel, blue for kerosene), filled about 95% to leave "
     "room to expand, with a fuel stabilizer added when it's fresh. Untreated gas starts to go stale in about 3 to 6 "
     "months; stabilized, about a year or two (the stabilizer's label says). Keep it in a detached shed or garage, "
     "never in the house or a basement, out of the sun and away from pilot lights, sparks and the water heater; most "
     "fire codes limit how much you keep at a home (often about 25 gallons). Use the oldest first and refill, so it "
     "rotates."),
    (r"\b(?:preserv|keep|stor|save)\w*\b[^?]*\b(?:meat|beef|pork|venison|deer|chicken|fish)\b[^?]*\bwithout (?:a fridge|"
     r"refrigeration|a freezer|power|electricity)\b",
     "Keeping meat without a fridge, the safe ways: pressure canning (a pressure canner only, never a water bath, by "
     "a tested USDA or Ball recipe: \"how long do I pressure can beef?\"); jerky, the meat heated to 160 F (165 F "
     "for poultry) before or after drying, as the USDA says, then dried hard; a salt cure or a cure and smoke only by "
     "a tested recipe with the curing salt it names, since a guessed cure can grow botulism; and outdoors in winter, "
     "frozen only while it stays below freezing day and night. Meat left warm more than 2 hours (1 above 90 F) goes "
     "to the dogs or the compost, not the table."),
    (r"\bfind\w*\b[^?]*\bwater\b[^?]*\b(?:land|property|place|acres?|ground|farm)\b|\bwhere\b[^?]*\b(?:dig|drill)\b[^?]*"
     r"\bwell\b",
     "Finding water on your land: the ground tells you first (a spring, wet spots that stay green in a dry spell, "
     "cattails, willows and low ground); your neighbours' wells and how deep they went; and your state's well-log "
     "records, where drillers file each well's depth and yield, by location. A licensed well driller or the county "
     "extension office can read those for your spot. Dowsing has never held up in a test, so spend the money on the "
     "records. A spring you find can be boxed: \"teach me how to build a spring box\"."),
    # never his own well's depth ("how deep is my well?"): that's his records'
    (r"\bhow deep\b(?![^?]*\b(?:is|was) (?:my|our|the) well\b)[^?]*\bwells?\b",
     "How deep a well goes is set by your water table, not a rule: your state's well-log records and your "
     "neighbours' wells show how deep the water is near you, and a drilled well goes through it into rock or gravel "
     "that yields year round (often 100 to 400 ft, sometimes far less). A hand-dug or driven well only works where "
     "water is shallow (under about 25 ft) and is the easiest to foul, so it needs a sealed cap and a yearly test. "
     "Never go down into a dug well or a hole deeper than your waist without shoring and someone watching up top: "
     "walls cave in and the air at the bottom can lack oxygen."),
    (r"\bspring ?house\b",
     "A spring house is a small stone or wood building over a spring or its outflow, where the cold water (about 50 "
     "F, year round) runs through a trough or a shallow pool; crocks of milk, butter and meat set in the water keep "
     "cool without power. It was the farm's refrigerator before electricity, and still works where you have a spring."),
    (r"\b(?:build|dig|make|construct)\w*\b[^?]*\broot cellar\b",
     "Building a root cellar: dig it into a north-facing slope or underground (or wall off a corner of a basement), so "
     "the earth holds it at 32 to 40 F; 6 to 10 ft square is plenty for a family. Two vents, one low to bring cold air "
     "in and one high to let warm air out, a dirt or gravel floor (for humidity, 85 to 95%), an insulated door, and "
     "shelves of untreated wood off the walls. A buried chest freezer or a culvert pipe is the small version. Put a "
     "thermometer and hygrometer inside."),
    (r"\b(?:make|build)\w*\b[^?]*\bsolar (?:oven|cooker)\b|\bsolar (?:oven|cooker)\b",
     "A solar oven: a box inside a bigger box with insulation (newspaper, foam) between them, painted black inside, a "
     "glass or clear plastic lid sealed on top, and foil-covered reflector panels angled to the sun. A dark pot with a "
     "lid inside it reaches 250 to 350 F on a clear day; aim it at the sun and turn it every half hour. Cooking takes "
     "about twice as long as an oven; good for stews, beans, rice and bread."),
    (r"\brocket (?:stove|mass heater)\b",
     "A rocket stove burns small sticks very hot and clean: a J- or L-shaped insulated burn chamber (a feed tube, a "
     "short horizontal burn tunnel and a tall insulated chimney, the heat riser) that draws air hard. Build it from "
     "firebrick or a metal box packed with perlite or wood ash around the tube (never galvanized metal: it gives off "
     "zinc fumes hot); 4 in tubes for a cooking stove. Use a "
     "rocket cookstove outdoors: indoors (as a rocket mass heater) it needs a proper design, a chimney, a carbon "
     "monoxide alarm and often a permit."),
    # building a dwelling only: a shed, a fence or a deck is the plan library's, credit and insurance nobody's (the review)
    (r"\b(?:cheapest|cheap|low[- ]cost|affordable)\b[^?]*\bbuild\w*\b[^?]*\b(?:a |an |my |our )?(?:house|home|cabin|tiny house)\b"
     r"|\bcheapest (?:house|home|cabin) to build\b",
     "The cheapest house to build: small, a simple rectangle under one roof (every corner and roof line costs), on a "
     "slab or piers, with standard lumber sizes so nothing's wasted, built yourself with help on the hard parts, and "
     "salvaged or local materials (your own sawmilled lumber, reclaimed windows). Common cheap routes: a shed-roof "
     "cabin, a pole barn home, a converted shipping container or a kit. Check your county's minimum size and codes "
     "first; ask \"plan a 16 by 24 cabin\" for its materials and cost."),
    (r"\b(?:permit|permits)\b[^?]*\b(?:shed|barn|coop|outbuilding|greenhouse)\b|\b(?:shed|outbuilding)\b[^?]*\bpermits?\b",
     "A shed's permit: many counties don't require one under a size (often 120 or 200 square feet, one story, no "
     "power or plumbing), but almost all still enforce setbacks from property lines and septic, and some need any "
     "building permitted. Farm buildings are often exempt on agricultural land. Call your county building department "
     "or check its website before you build: a missing permit can mean tearing it down."),
)


def offgrid_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The off-grid rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_offgrid_rule_actions(registry) -> None:
    """Registers offgrid_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="offgrid_rule", domain="project_plans",
        description="Off-grid systems: composting toilets and humanure, greywater, rainwater to drink, a wood stove's "
                    "reach, clearances and installing one, lithium or lead batteries, series or parallel wiring, net "
                    "metering, heating and cold food without power, spring houses, root cellars, solar ovens, rocket "
                    "stoves, building cheap, shed permits.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: offgrid_rule(c, str(a.get("question") or "")) or (
            "Which part? I know composting toilets, greywater, rainwater, wood stoves, batteries, wiring, net metering, "
            "off-grid heat and cold, root cellars, solar ovens, rocket stoves, cheap building and permits."),
        prompt_arg="question", trigger_phrases=("composting toilet", "greywater", "rocket stove")))
