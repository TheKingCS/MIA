"""
core.offgrid_rules
====================

Living off grid, the systems and their rules of thumb, in code (an off-grid sweep, 2026-12-02: each went to the
model). `offgrid_rule` answers by what his words ask (`RULES`, each needing its subject, safety and local rules said
where they matter): a composting toilet and humanure, greywater, rainwater for drinking, a wood stove's reach and its
clearances and installing one, lithium against lead-acid batteries, panels in series or parallel, net metering,
heating and keeping food cold without the grid, the cords a winter takes, water made safe by sunlight, an
outhouse's siting, keeping meat without a fridge, finding water on his land and how deep a well goes, storing gasoline, a spring house, building a root cellar, a solar oven, a rocket stove,
the cheapest way to build, and a shed's permit; and (a water sweep, 2026-12-10) a rain barrel's or a roof's water to
drink, cleaning a barrel or tank, mosquitoes and algae in one, keeping one from freezing, creek water, and
shock-chlorinating a well, never a fish tank (bleach kills them). A first-flush diverter's size and the barrels a roof
fills are worked out from the roof he names (`_roof_sums`).
And (a weather sweep, 2026-12-10) the seasons: frost cover, the garden and the homestead ready for winter, animals
in a heat wave, a warm barn (never a heat lamp), winterizing the house and snow on a greenhouse. And (a sweep of firewood and wood heat, 2026-12-10) firewood
dry enough, a cord, burning pine, splitting and stacking, creosote, lighting a wood stove, a stove kept going all night,
black stove glass,
and the extension cord a power tool needs. And (a power sweep, 2026-12-10) a generator's burn and surging, a space heater on a power station, PWM against MPPT,
wiring a 12 V light, charging a car battery from solar and wire from the panels; the amps an inverter draws and the
batteries a 12 V bank needs for it are worked out from its watts (`_inverter_bank`).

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
     r"potable|safe to drink)\b|\b(?:drink\w*|potable)\b[^?]*\brain ?water\b|\bfilter\w*\b[^?]*\brain ?water\b|"
     # a rain barrel's water, or water off a roof (a water sweep, 2026-12-10)
     r"\brain ?barrels?\b[^?]*\b(?:drink\w*|potable|safe to drink)\b|\b(?:drink\w*|potable)\b[^?]*\b(?:rain ?barrels?|roofs?)\b",
     "Rainwater to drink: it's clean falling but picks up bird droppings, dust and the roof's own on the way. A first "
     "flush diverter, a screened, dark, sealed tank, then filtering (sediment, then 1 micron or finer, then carbon) "
     "and disinfecting it every time (UV, boiling 1 minute, or 8 drops of unscented 6% bleach a gallon). Metal or "
     "glazed roofs are best; asphalt shingles shed grit and are a poorer choice to drink from; never treated or tarred wood "
     "shakes, asbestos or lead flashing. Test it for bacteria a few times a year, and check your state's "
     "rules on collecting it."),
    # the seasons (a weather sweep, 2026-12-10: each went to the model)
    (r"\b(?:protect|cover)\w*\b[^?]*\b(?:plants?|garden|crops?|beds?|tomatoes|seedlings?)\b[^?]*\bfrost\b|\bfrost\b[^?]*"
     r"\b(?:protect|cover)\w*\b|\bwhen should (?:i|we) cover (?:my|the|our) (?:garden|plants|beds|crops)\b",
     "Protecting plants from frost: cover them in the evening before a night forecast near 32 F (frost can come at 34 "
     "to 36 F on a clear, still night), with frost cloth, old sheets or blankets reaching the ground to hold the soil's "
     "heat, held off the leaves with stakes or hoops; never plastic touching leaves. Water the soil that afternoon "
     "(moist soil holds heat). Take covers off in the morning once it's above freezing. Tender crops (tomatoes, "
     "peppers, squash, beans, basil) need it; kale, cabbage, carrots and spinach shrug off a light frost. Ask MIA "
     "\"will it freeze tonight?\" for your town's forecast."),
    (r"\b(?:prepare|prep|ready|put)\w*\b[^?]*\bgarden\b[^?]*\b(?:winter|to bed|for the fall)\b|\bgarden\b[^?]*\bwinteriz\w*",
     "Putting the garden to bed for winter: pull spent and diseased plants (diseased ones in the trash, not the "
     "compost), spread compost or manure, then mulch the beds with leaves or straw, or sow a cover crop (winter rye, "
     "oats, crimson clover) by about a month before hard frost. Plant garlic now. Drain and coil hoses, shut off and "
     "drain outdoor taps, clean and oil tools, and note what grew where for next year's rotation."),
    (r"\b(?:get|getting|be) ready for winter\b|\b(?:prepare|prep)\w* (?:\w+ )?for winter\b(?![^?]*\b(?:garden|bees?|house|"
     r"home|pipes?|car|truck|chickens?|goats?)\b)",
     "Getting the homestead ready for winter: firewood or fuel in (ask MIA \"how much firewood do I need?\"), the "
     "chimney swept, the furnace filter changed, hoses drained and outdoor taps shut off, pipes in cold spots wrapped, "
     "and the generator run and its fuel fresh. Heated waterers and deicers tested for the animals, the coop's "
     "drafts closed but its vents open, hay and feed laid in for the season. The vehicles' antifreeze, tires and "
     "battery checked; a winter kit in the truck. Ask MIA \"what should I do before an ice storm?\" for storms."),
    (r"\b(?:keep|keeping)\b[^?]*\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?|cows?|cattle|horses?)\b[^?]*"
     r"\b(?:cool|heat wave|hot weather)\b|\b(?:heat wave|hot weather)\b[^?]*\b(?:animals?|livestock|chickens?|goats?|"
     r"pigs?|rabbits?)\b",
     "Animals in a heat wave: shade, moving air and cool water above all. Extra waterers in the shade, refilled cool "
     "through the day (frozen jugs in them help); a fan in the coop or barn; work and move them only in the cool "
     "morning. Pigs need a wallow or a mister: they can't sweat. Rabbits suffer most: a frozen water bottle in the "
     "cage to lie against. Panting, wings held out and lethargy in hens, or staggering in any animal, is heat stress: "
     "cool it with water on the legs and feet (never ice water on the body) and call a vet if it doesn't improve."),
    (r"\b(?:keep|keeping|heat|heating|warm)\w*\b[^?]*\b(?:barn|coop|stable|shed)\b[^?]*\b(?:warm|heat\w*)\b|\b(?:barn|coop)"
     r"\b[^?]*\b(?:warm|heat\w*)\b",
     "Keeping the barn or coop warm: most livestock and hens don't need heat, only dry, draft-free shelter with "
     "fresh air. Close drafts at animal level but keep the vents up high open, or damp air brings frostbite and "
     "pneumonia. Deep, dry bedding (deep litter) makes its own warmth; extra hay keeps ruminants warm from the inside. "
     "Heat lamps start barn and coop fires every winter: if you must add heat (newborns, chicks), use a radiant "
     "panel made for it, secured, away from bedding, on a GFCI."),
    (r"\bwinteriz\w*\b[^?]*\b(?:house|home|cabin|place)\b|\b(?:house|home|cabin)\b[^?]*\bwinteriz\w*",
     "Winterizing the house: change the furnace filter and have it serviced, sweep the chimney, shut off and drain "
     "outdoor taps and hoses, insulate pipes in crawl spaces and outside walls, seal drafts at doors and windows "
     "(weatherstripping, caulk, plastic film), clean the gutters, test smoke and carbon monoxide alarms, and know "
     "where the main water shutoff is. A cabin left empty: shut off and drain the water, or keep the heat at least "
     "55 F."),
    (r"\bsnow\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\bsnow\b",
     "Snow on a greenhouse: brush it off from inside by pushing the roof gently with a broom, or from outside with a "
     "soft broom, after every few inches; wet snow is heavy and collapses hoop houses. Keep it a little warm inside "
     "during a storm so snow slides off, tighten the plastic (loose film holds snow), and add temporary posts under "
     "the hoops' middles before a big storm. Clear the sides too, or drifts push them in."),
    # firewood and wood heat (a sweep, 2026-12-10: each went to the model)
    (r"\b(?:fire ?wood|wood)\b[^?]*\b(?:dry enough|seasoned enough|ready to burn)\b|\bhow (?:do|can) (?:i|you) tell "
     r"(?:if|when) (?:my |the )?(?:fire ?wood|wood) is (?:dry|seasoned)\b",
     "Firewood dry enough to burn: a moisture meter on a freshly split face reads under 20 percent. Without one: the "
     "ends are grey and cracked, two pieces knocked together ring sharply instead of thudding, it feels light for its "
     "size, and the bark comes off easily. In the stove, wet wood hisses, steams and smokes, and builds creosote."),
    (r"\bwhat(?:'s| is) (?:a |one )?(?:full )?cord(?: of (?:fire ?)?wood)?\b|\bhow big is a cord\b",
     "A cord of firewood: a stack 4 feet high, 4 feet deep and 8 feet long, 128 cubic feet, tightly stacked. A face "
     "cord or rick is one row 4 feet high by 8 feet long, as deep as the pieces are long: with 16-inch pieces, about "
     "a third of a cord. Ask a seller which they mean before you pay."),
    (r"\b(?:burn|use)\b[^?]*\b(?:pine|softwood|fir|spruce|cedar)\b[^?]*\b(?:wood ?stove|stove|fireplace)\b|"
     r"\b(?:pine|softwood)\b[^?]*\b(?:safe|ok|okay|alright) to burn\b",
     "Pine and other softwoods are fine in a wood stove when they're seasoned: they burn hotter and faster than oak "
     "and leave less heat a load, so they're good for starting fires and for spring and fall. Creosote comes from wet "
     "wood and smouldering, not from pine itself. Burn it dry, burn it hot, and keep the chimney inspected yearly."),
    (r"\bsplit(?:ting)? (?:fire ?)?wood\b[^?]*\b(?:easier|faster|better|by hand)\b|\b(?:easier|best) way to split\b",
     "Splitting wood easier: split it in cold weather or green (freshly cut), when it pops apart; read the end for "
     "cracks and split along them, working from the edge of a big round inward rather than the middle. A splitting "
     "maul (6 to 8 lb) for rounds, an axe for kindling, a chopping block at knee height, and a tire on the block holds "
     "pieces upright. Feet apart, nobody near, eyes and shins protected. Knotty pieces: a wedge and sledge."),
    (r"\bstack(?:ing)? (?:fire ?)?wood\b|\b(?:fire ?)?wood ?pile\b[^?]*\b(?:dry|stack|cover)\b",
     "Stacking firewood so it dries: split first, then stack off the ground (pallets or rails), in a sunny, windy "
     "spot, in single rows with the bark side up, a few inches between rows. Cover only the top, never the sides: "
     "air has to move through. Cross-stacked ends hold the rows up. Keep it at least 20 to 30 feet from the house so "
     "it doesn't bring termites and fire close."),
    (r"\bwhat(?:'s| is) creosote\b|\bcreosote\b[^?]*\b(?:prevent|stop|avoid|less|build ?up|dangerous)\b",
     "Creosote: tar from wood smoke that condenses in a cool chimney, the cause of most chimney fires. It builds fast "
     "from wet wood, smouldering low fires and an oversized or cold flue. Less of it: dry wood under 20 percent, a hot "
     "fire for 15 to 20 minutes after each load, and no all-night smoulder with the air shut down. Have the chimney "
     "inspected yearly and swept at about 1/8 inch of buildup."),
    (r"\b(?:start|light|build|get)\w*\s+(?:a |the )?fire\b[^?]*\bin (?:the |my |our |a )?(?:wood ?stove|stove|"
     r"firebox)\b",
     "Lighting a wood stove: open the air control and the damper all the way. Crumpled newspaper or fire starters on "
     "the grate, a crisscross of dry kindling over them, then two or three small splits on top (a top-down fire: "
     "small splits under, kindling and paper on top, burns cleaner and needs no tending). Light it, leave the door "
     "cracked a minute or two until it catches, then close it. Add bigger splits once it's burning well, and turn the "
     "air down only after the stove is hot. A cold chimney that pushes smoke back: hold a lit roll of newspaper up "
     "the flue for a minute first to warm it."),
    (r"\b(?:wood ?stove|fire)\b[^?]*\b(?:all night|overnight|through the night)\b",
     "Keeping a wood stove going all night: an hour before bed, rake the coals toward the front, then load big, dense, "
     "dry splits (oak, hickory) tight together behind them; let it burn hot 15 to 20 minutes, then turn the air down "
     "most of the way, never fully shut: a starved fire smoulders and builds creosote. In the morning open the air, "
     "rake the coals and add small wood. A carbon monoxide alarm near where you sleep, always."),
    (r"\b(?:wood ?stove|stove|fireplace)\b[^?]*\bglass\b[^?]*\b(?:black|dirty|sooty|soot)\b|\bglass\b[^?]*\b(?:black|"
     r"soot)\b[^?]*\b(?:wood ?stove|stove)\b",
     "Wood stove glass going black: the fire is burning too cool, usually wet wood or the air turned down too far, or "
     "the wood is too close to the glass. Burn drier wood and hotter, and keep the air wash open. To clean it, cold "
     "only: a damp paper towel dipped in the fine white ash and rubbed in circles, then wiped clean, or a stove glass "
     "cleaner. Never an abrasive pad, and never water on hot glass."),
    (r"\bextension cords?\b[^?]*\b(?:table saw|miter saw|saw|compressor|power tools?|tools?|heater|welder)\b|"
     r"\b(?:gauge|size)\b[^?]*\bextension cords?\b",
     "An extension cord for a tool: check the tool's amps on its plate. Up to 50 feet: 14 gauge for up to 13 amps, 12 "
     "gauge for 13 to 15 amps (most table saws, compressors and miter saws). 50 to 100 feet: 12 gauge, or 10 gauge "
     "for a big saw or compressor. A smaller number is a thicker wire. Too thin a cord drops voltage, burns motors and "
     "heats up. Uncoiled, outdoor-rated outside, and a space heater never on a cord at all, straight into the wall."),
    # power (a power sweep, 2026-12-10: each went to the model)
    # its burn only, never storing gas for it (the gasoline rule below)
    (r"\bhow much (?:gas|fuel|gasoline)\b[^?]*\bgenerators?\b[^?]*\b(?:use|burn)s?\b|\bgenerators?\b[^?]*\b(?:use|burn)s?\b"
     r"[^?]*\b(?:gas|fuel|gasoline)\b",
     "What a generator burns: a 5,000 to 7,500 W portable about 0.5 to 0.75 gallons of gas an hour at half load, so "
     "6 to 9 gallons over 12 hours; a 2,000 W inverter generator about 0.1 to 0.2 gallons an hour. The load sets it "
     "more than the size: half load burns about two-thirds of full. Your manual gives yours; tell MIA your "
     "generator's gallons an hour and she counts the days your fuel lasts. Refuel only with it off and cool."),
    (r"\b(?:space )?heaters?\b[^?]*\bpower stations?\b|\bpower stations?\b[^?]*\b(?:space )?heaters?\b",
     "A space heater draws about 1,500 W on high and 750 W on low, so the power station's continuous output has to "
     "be more than that, and its battery goes fast: a 1,000 Wh station runs 1,500 W for about 35 minutes, or 750 W "
     "for about an hour and 10. Heat the person instead: an electric blanket or heated pad (50 to 100 W) runs all "
     "night on the same station."),
    (r"\bgenerators?\b[^?]*\b(?:surg\w*|hunt\w*|revving|rev up and down)\b",
     "A generator surging is most often old gas gumming the carburetor's small jets: drain it, refill with fresh gas "
     "and stabilizer, and clean the carburetor (or just its main jet). Next: a dirty air filter, low oil, or a sticky "
     "governor linkage. On an eco-throttle with almost no load some hunting is normal; put a load on it and see. "
     "Work on it only off and cool, with the plug wire pulled."),
    (r"\bpwm\b[^?]*\bmppt\b|\bmppt\b[^?]*\bpwm\b",
     "PWM against MPPT charge controllers: a PWM controller connects the panel straight to the battery, so the panel "
     "works at the battery's voltage and wastes the rest; it's cheap and fine for a small 12 V panel matched to a "
     "12 V battery. An MPPT controller turns the panel's extra voltage into extra amps, getting about 20 to 30% more "
     "in cold weather and letting you wire panels in series on thin wire. Anything over about 200 W, or panels whose "
     "voltage is well above the battery's, wants MPPT."),
    (r"\bwire\b[^?]*\b12 ?v(?:olts?)?\b[^?]*\b(?:lights?|lamps?|leds?|bulbs?)\b",
     "Wiring a 12 V light: battery positive through a fuse right at the battery (sized for the wire, often 5 to 10 A "
     "for lights), then a switch on the positive side, then the light, and its negative back to the battery's "
     "negative. 16 or 14 gauge wire covers a few LED lights over 20 ft or so; longer runs a size bigger. Connect the "
     "battery last, and never leave the fuse out: a short in unfused wire burns."),
    (r"\bcharg\w*\b[^?]*\b(?:car|truck|tractor|lead[- ]?acid|12 ?v(?:olt)?) batter(?:y|ies)\b[^?]*\bsolar\b|\bsolar\b[^?]*"
     r"\bcharg\w*\b[^?]*\b(?:car|truck|tractor) batter(?:y|ies)\b",
     "Yes. A small maintainer panel (5 to 10 W) can plug straight in to keep a battery topped up; anything bigger "
     "needs a charge controller between the panel and the battery, or it overcharges it. A 100 W panel gives about "
     "5 to 6 A in full sun, so a half-flat car battery (about 25 Ah down) takes about 5 hours of good sun. Fuse it "
     "near the battery, and connect the controller to the battery before the panel."),
    (r"\b(?:gauge|size|thick)\b[^?]*\bwire\b[^?]*\b(?:solar|panels?)\b|\b(?:solar|panels?)\b[^?]*\b(?:charge controller|"
     r"controller)\b[^?]*\b(?:gauge|size|wire)\b",
     "Wire from the panels to the charge controller: UV-rated PV wire, sized for the array's short-circuit amps "
     "times 1.25, and big enough to keep the voltage drop under about 2 to 3%. For one string at 18 to 40 V and "
     "under 10 A, 10 gauge covers runs up to about 50 ft; a 12 V panel or more amps needs bigger wire fast. Wiring "
     "panels in series raises the volts and keeps the wire small (with an MPPT controller). Fuse or breaker it at "
     "the controller, and cover the panels while you connect them: they're live in daylight."),
    # the tank and the barrel (a water sweep, 2026-12-10: each went to the model)
    # never a fish tank: on a homestead with aquaponics, bleach in "the tank" kills the fish
    (r"^(?![^?]*\b(?:fish|aquaponics|aquarium|grow ?beds?|sump)\b)[^?]*\bclean\w*\b[^?]*\b(?:rain ?barrels?|"
     r"rain(?:water)? tanks?|(?:water )?storage tanks?|drinking water tanks?|cisterns?|totes?)\b",
     "Cleaning a rain barrel or tank: empty it, scrub the inside with a brush and soapy water, and rinse. To sanitize "
     "one that holds drinking water, the CDC's mix is 1 teaspoon of unscented household bleach to a quart of water: "
     "wet every inside surface with it, let it stand 30 seconds, pour it out and let it air-dry. Never climb into a "
     "tank or cistern: it's a confined space with no air; clean it from outside with a long brush or a pressure "
     "washer. Do it once a year, and check the screens and the first flush while you're there."),
    (r"\bmosquito\w*\b[^?]*\b(?:rain ?barrels?|tanks?|cisterns?|totes?)\b|\b(?:rain ?barrels?|tanks?|cisterns?|"
     r"totes?)\b[^?]*\b(?:mosquito\w*|wigglers?|larvae)\b",
     "Mosquitoes in a barrel mean an opening: they go from egg to adult in about a week. Put fine mesh (window "
     "screen) over every inlet and the overflow and keep the lid tight. For water that's there now: use it on the "
     "garden within the week, or tip it out. In a barrel only for the garden, a Bti dunk kills the larvae and is safe "
     "for plants, pets and wildlife; never put one in water you drink."),
    (r"^(?![^?]*\b(?:fish|aquaponics|aquarium|grow ?beds?|sump|pool|pond)\b)[^?]*(?:\b(?:green|algae|slimy)\b[^?]*\b(?:"
     r"rain ?barrels?|rain(?:water)? tanks?|(?:water )?storage tanks?|drinking water tanks?|cisterns?|totes?)\b|\b(?:"
     r"rain ?barrels?|rain(?:water)? tanks?|(?:water )?storage tanks?|drinking water tanks?|cisterns?|totes?)\b[^?]*"
     r"\b(?:green|algae|slimy)\b)",
     "Water turning green means light is getting in and algae is growing. Paint the tank or wrap it in something "
     "opaque (a white tote is clear enough to grow it), and make sure the lid is tight. Drain it, scrub it and "
     "sanitize it (1 teaspoon of unscented bleach to a quart of water on every surface, then let it dry), then "
     "refill. Green water isn't for drinking until it's filtered and disinfected; for the garden it's fine."),
    (r"\b(?:freez\w*|froz\w*)\b[^?]*\b(?:water tanks?|tanks?|rain ?barrels?|cisterns?|totes?)\b|\b(?:water tanks?|"
     r"rain ?barrels?|cisterns?|totes?)\b[^?]*\b(?:freez\w*|froz\w*)\b",
     "Keeping water from freezing: a rain barrel is easiest emptied before the first hard freeze, its downspout "
     "turned back to the drain and its valve left open, or it splits. A tank you need all winter: bury it below "
     "frost, or set it in a shed or against the house and wrap it in insulation, with the pipes and valve wrapped "
     "and heat-taped. A stock tank heater or a tank de-icer keeps the animals' water open; plug it into a GFCI "
     "outlet. Moving water and a big volume freeze slowest."),
    (r"^(?!.*\b(?:after|boil\w*|filter\w*|treat\w*)\b)[^?]*\bcan (?:i|we|you) (?:drink|use)\b[^?]*\b(?:creeks?|streams?|"
     r"rivers?|ponds?|lakes?)\b",
     "Not untreated, even clear water from a fast mountain stream: Giardia, Cryptosporidium and bacteria come from "
     "animals upstream, and you can't see them. Filter it (a filter rated for those, or settle and strain cloudy "
     "water through cloth), then boil it a full minute, or 8 drops of unscented 6% bleach a gallon and 30 minutes. "
     "A pond or a creek below fields can also carry farm chemicals that boiling won't take out; a spring or a well "
     "tested by a lab is better for every day."),
    (r"\b(?:shock\w*|chlorinat\w*|disinfect\w*|sanitiz\w*)\b[^?]*\bwells?\b",
     "Shock chlorinating a well, by your county health department's or extension's sheet for the amount (it goes by "
     "the well's depth and width): bypass any filter or softener, mix unscented household bleach with water and pour "
     "it down the casing, then run a hose from a tap back into the casing until you smell chlorine, to wash its "
     "walls. Run every tap, hot and cold, until each smells of it, then leave it 12 to 24 hours unused. Flush it out "
     "through a hose onto gravel or a ditch, away from the septic, the garden and any creek, until the smell is gone, "
     "then have it lab-tested for coliform a week or two later. Never mix bleach with anything with ammonia, and keep "
     "the well head open air while you work."),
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


def _roof_sums(said: str) -> Optional[str]:
    """Pure logic. The two roof questions worked out from the roof he names (core/rain_catchment.py's `roof_sqft` and
    `gallons`): a first-flush diverter's gallons (core/salvage_rain_path.py's `first_flush_gallons`) and how many
    55-gallon barrels an inch of rain off it fills; None when it's neither, or no roof size is given."""
    flush = re.search(r"\bfirst[- ]?flush\b", said, re.I)
    barrels = re.search(r"\bhow many\b[^?]*\b(?:rain ?barrels?|barrels?|drums?)\b", said, re.I)
    if not (flush or barrels):
        return None
    from core import rain_catchment, salvage_rain_path

    sqft = rain_catchment.roof_sqft(said)
    if not sqft:
        return None
    inch = rain_catchment.gallons(sqft, 1)
    if flush:
        size = salvage_rain_path.first_flush_gallons(sqft)
        return (f"For a {sqft:,.0f} square foot roof, a first-flush diverter that dumps about {size:g} gallons: about "
                f"1 gallon for each 100 square feet, never less than 2. In 4-inch pipe that's about "
                f"{size / 0.65:.0f} ft (it holds about 0.65 gallons a foot); in 3-inch, about {size / 0.37:.0f} ft. "
                f"Give it a slow drain at the foot so it's empty for the next rain.")
    count = -(-inch // 55)
    return (f"A {sqft:,.0f} square foot roof gives about {inch:,.0f} gallons from each inch of rain (0.623 gallons a "
            f"square foot an inch, 80% kept), so about {count:.0f} 55-gallon barrels fill in a 1-inch rain. Link "
            f"them at the bottom, or use a bigger tank, and give the last one an overflow away from the house.")


def _inverter_bank(said: str) -> Optional[str]:
    """Pure logic. "How many batteries do I need for a 3000 watt inverter": the amps it draws at full load from a 12,
    24 and 48 V bank (watts over volts, at about 90% inverter efficiency), and the 100 Ah lithium batteries (each with
    a 100 A BMS, the usual) a 12 V bank needs to supply that; None when it's not that question or no watts are said."""
    if not re.search(r"\bbatter(?:y|ies)\b[^?]*\binverter\b", said, re.I):
        return None
    found = re.search(r"\b(\d[\d,]*(?:\.\d+)?)\s*-?\s*(k?)(?:w|watts?)\b", said, re.I)
    if not found:
        return None
    watts = float(found.group(1).replace(",", "")) * (1000 if found.group(2) else 1)
    amps = {v: watts / v / 0.9 for v in (12, 24, 48)}
    count = max(1, -(-int(amps[12]) // 100))
    return (f"At full load a {watts:,.0f} W inverter draws about {amps[12]:,.0f} A from a 12 V bank "
            f"({amps[24]:,.0f} A at 24 V, {amps[48]:,.0f} A at 48 V). A 12 V bank has to deliver that: at least "
            f"{count} 100 Ah lithium batteries in parallel (each's BMS usually allows 100 A), or a 24 or 48 V bank, "
            f"which is better past about 2,000 W. How long it runs is a separate sum: ask \"how many amp hours do I "
            f"need for 3 kWh a day?\". Size the cables and the fuse by the inverter's manual: at 12 V they're thick.")


def offgrid_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The roof's first-flush or barrel sums (`_roof_sums`) or an inverter's bank (`_inverter_bank`) when
    his words ask one, else the off-grid rule of thumb they ask about (`RULES`, first match), or None."""
    said = str(words or "")
    sums = _roof_sums(said) or _inverter_bank(said)
    if sums:
        return sums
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
