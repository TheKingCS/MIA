"""
core.offgrid_rules
====================

Living off grid, the systems and their rules of thumb, in code (an off-grid sweep, 2026-12-02: each went to the
model). A cold storage sweep (2026-12-12) put `COLD` first: an ice house, harvesting pond ice (`_ICE_SAFE`), a
pot-in-pot cooler, a cooler kept cold, dry ice's amount and gas, snow, a springhouse's temperature, a root cellar's
vents, mice and keepers, cabbage and onions over winter, eggs, butter and cheese without a fridge, camping without
ice and a basement's corner; the 40 F and 2 hour rule rides on each (`_COLD_RULE`). A water sweep two (2026-12-12) added `WATER`, after `POWER`: rain barrels (set-up, first flush, algae,
linking, winter), cisterns (building, chlorinating), gravity's pressure, a Berkey-style filter,
SODIS, testing, TDS, iron, hard water, sulfur, a UV system, dew and boiled pond water. A radio and communication
sweep (2026-12-12) added `RADIO`, after `WATER`: ham and GMRS licences (US rules said as that), FRS and GMRS, a
first radio, range, dipoles and J-poles, SWR, grounding, repeaters, programming, CB, 73, the phonetic alphabet,
simplex, weather radios, a crystal radio, shortwave, emergency frequencies, a family plan, Morse, Winlink, off-grid
power, the 2 m band, APRS, satellite messengers and cell signal, every antenna kept clear of power lines. A sanitation sweep (2026-12-12) added `SANITATION`, after `RADIO`: an
emergency toilet, washing and hair without running water, a handwashing station, hand sanitizer, dishes the
three-bucket way, bleach for dishes and a spray (never mixed, `_BLEACH`), garbage and burning it, a dead animal, flies,
cloth pads and diapers, camping and stored drinking water (a "water tank" stays out: it can be the fish tank,
where bleach kills the fish). `offgrid_rule` answers by what his words ask (`RULES`, each needing its subject, safety and local rules said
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
black stove glass (a thirty-fourth mixed sweep, 2026-12-14, adds wood heat's troubles to `WINTER`: a fire that
won't stay lit, draft, a pellet stove, a damper, stove pipe rust, splitting, moldy wood, a chimney cap, a rattle, a
stove fan; and a second round, 2026-12-11: a maul, the damper, stove pipe heat, ashes, a hearth pad, the door
gasket, a catalytic stove, pallets, cooking on it, firewood indoors without bugs),
and the extension cord a power tool needs. And (a power sweep, 2026-12-10) a generator's burn and surging, a space heater on a power station, PWM against MPPT,
wiring a 12 V light, charging a car battery from solar and wire from the panels; the amps an inverter draws and the
batteries a 12 V bank needs for it are worked out from its watts (`_inverter_bank`).
And (a preparedness sweep, 2026-12-11, `PREPARE`, checked first) a go-bag, a power outage, a generator's safety and
place, a tornado, a flood, an earthquake, water in the wild, storing propane, how much food to store, what lasts
longest, rotating it, a winter car kit, a family emergency plan, documents to keep, storing batteries and getting
ready for wildfire. And (an off-grid power sweep two, 2026-12-11, `POWER`, checked before winter's) pure against
modified sine, a freezer on solar, sizing a battery bank, LiFePO4, how deep to discharge, watering and equalizing
flooded batteries, a bank that won't hold a charge, which way and at what angle panels go, cleaning them, solar in
winter and clouds, a watt-hour, watts to amps, a transfer switch, never backfeeding, inverter against conventional
generators, grounding one, what a generator runs, a bank in the cold and where to put it, and using less.

Usual practice, said as such; his county's codes, a stove's own label and an installer's eye come first. A
battery's runtime and a panel's size are core/power_sums'. Read only.
A forty-fifth mixed sweep (2026-12-15) put at `PREPARE`'s head storm troubles said as they are: the power out, a
tree on the fence, a rising creek, hail coming, a freeze tonight, icy roads, heavy snow on the roof, a flooded yard
or garden, trees in ice, heat for the animals, a well pump without power, refueling a generator, a coop or greenhouse
blown over, storm-broken windows and a week of rain.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
# Water to catch, store, move and clean, checked after `POWER` (a water sweep, 2026-12-12: 19 of 40 went to the model,
# and "how do I install a UV water filter?" got the homemade sand filter).
# keeping food cold and stored without power (a cold storage sweep, 2026-12-12: 21 of 40 went to the model and the
# root cellar's vents, onions and mice got a course's drying page), checked first; the safety in each answer
_ICE_SAFE = (" Ice safety: 4 in of clear, solid ice to walk on, never alone, with a rope and ice picks on you; "
             "stay off grey, slushy or moving-water ice.")
_COLD_RULE = (" Perishables (meat, milk, cooked food, cut produce) above 40 F for more than 2 hours go, and never "
              "taste to check.")
COLD = (
    # a twenty-first mixed sweep (2026-12-14): off-grid troubles said as they are, each went to the model
    (r"\b(?:fire ?wood|wood|logs?|kindling|fire)\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:catch|light|start|burn|take)\w*\b",
     "Firewood that won't catch: it's wet, or there isn't enough small stuff under it. Split a few pieces thin (the "
     "inside of a wet log is often dry), build up from paper or a fire starter to pencil-thin kindling, then thumb-thick, "
     "then the splits, with air gaps between, and open the air control all the way until it's going well. Warm a cold "
     "flue first with a twist of burning paper held up the stovepipe. Wood that hisses or bubbles at the ends needs "
     "another season to dry."),
    (r"\b(?:house|home|cabin|room)\b[^?]*\b(?:cold|chilly|freezing)\b[^?]*\b(?:stove|fire|woodstove)\b[^?]*\b(?:going|lit|running|burning|on)\b",
     "A cold house with the stove going: the usual reasons, in order: wet wood (it spends its heat boiling water off), "
     "a stove too small for the space, the heat trapped in one room (a small fan pushing cool air low toward the stove "
     "moves the warm air out better than blowing warm air away), and drafts: cold air leaking in at doors, windows, "
     "the sill and the attic hatch. Burn dry wood hot, then turn it down, and keep doors open between rooms."),
    (r"\binverter\b[^?]*\b(?:keeps? (?:shutting|turning|cutting) (?:off|out|down)|shuts? (?:off|down)|tripping|beeping|"
     r"won'?t stay on)\b",
     "An inverter that keeps shutting off is protecting itself, and its light or code says from what: low battery "
     "voltage (charge the batteries; under load a weak bank sags below the cutoff), overload (too much running at once, "
     "or a motor's startup surge: a well pump or a fridge can draw 3 to 7 times its running watts), or overheating "
     "(clear its vents, give it shade and air). Loose or thin battery cables cause low-voltage shutdowns too: check "
     "them warm to the touch."),
    (r"\b(?:solar )?panels?\b[^?]*\b(?:covered (?:in|with)|under|full of) snow\b|\bsnow\b[^?]*\b(?:on|off) (?:the |my |our )?(?:solar )?panels?\b",
     "Snow on the solar panels: tilted panels usually shed it within a day or two of sun, and a dark panel warms "
     "and slides it off. If you clear them, do it from the ground with a soft roof rake or a foam snow broom, never "
     "metal or a shovel (it scratches the glass), and never climb on a snowy roof. Leave the frame's ice alone: hot "
     "water on cold glass can crack it."),
    (r"\bcharge controller\b[^?]*\b(?:error|code|fault|flashing|blinking|red light)\b",
     "A charge controller error: its manual has the code, and most are one of these: battery voltage too high or "
     "too low (the wrong battery type or voltage set in its menu), the panels' voltage over its limit (too many in "
     "series, worst on a cold, sunny morning), overheating, or a reversed or loose wire. Write down the code, and if "
     "you reset it, disconnect the panels first, then the battery, and reconnect the battery first."),
    (r"\b(?:water )?filter\b[^?]*\b(?:clogged|plugged|slow|barely flowing)\b",
     "A clogged water filter: a cartridge filter is replaced, not cleaned (sediment ones every few months on a well, "
     "sooner if the water is dirty: a pressure drop is the sign). A ceramic gravity filter is scrubbed with a "
     "scrubbing pad under clean water until the flow comes back, and replaced when it's worn thin. A sand filter is "
     "backwashed. Put a coarser sediment filter ahead of it if it clogs fast."),
    (r"\bapples?\b[^?]*\b(?:rotting|rotten|going bad|spoiling)\b[^?]*\b(?:storage|stored|cellar|basement|boxes?)\b",
     "Apples rotting in storage: one bad apple does spread it, so sort them now and pull any soft, bruised or spotted "
     "ones to use first. Keep them cold (about 32 to 40 F) and humid, wrapped singly in newspaper or not touching, and "
     "away from potatoes and other produce (apples give off ethylene that sprouts potatoes and ages the rest). Late "
     "keepers (Fuji, Granny Smith, Arkansas Black) last; early ones don't."),
    (r"\bsmokehouse\b[^?]*\b(?:too hot|hot|overheating)\b|\bsmoker\b[^?]*\btoo hot\b",
     "A smokehouse too hot: cold smoking needs it under about 90 F (cheese, fish, cured bacon), hot smoking about 225 "
     "F. Damp the fire down (less wood, more smoldering chips or sawdust, the firebox draft closed down), open the top "
     "vent, and lengthen the pipe from the firebox if it's always too hot. Smoke cold-smoked meat only after it's "
     "properly cured."),
    (r"\bdehydrat\w*\b[^?]*\b(?:sticky|tacky|still soft|not dry|leathery)\b|\b(?:sticky|tacky)\b[^?]*\bdehydrat\w*\b",
     "Dehydrated food still sticky: it isn't dry yet, or the air is too humid. Give it more time (fruit should be "
     "leathery with no beads of moisture when squeezed, vegetables brittle), slice thinner and evenly, and don't "
     "crowd the trays. Then condition it: fill jars two-thirds, shake daily for a week, and back in the dehydrator if "
     "any moisture shows."),
    (r"\bcanned (?:goods|food|jars?|vegetables)\b[^?]*\b(?:froze|frozen|freezing)\b|\b(?:jars?|cans)\b[^?]*\bfroze\b",
     "Canned goods that froze: check each one. A seal that's still tight, no cracks or bulging, and no leaking: it's "
     "safe, though the texture may be softer. A broken seal, a cracked jar, a bulging can, or one that leaked or "
     "spurts when opened: throw it out without tasting. Store them where it stays above freezing."),
    (r"\bwind (?:turbine|generator)\b[^?]*\b(?:noisy|loud|whining|grinding|vibrat\w*|shaking)\b",
     "A noisy wind turbine: a whine at speed is normal; a new grinding, knocking or shaking isn't. Stop it (brake it "
     "or short the leads if it's made to be) and lower or inspect it from the ground: a blade chipped, loose or iced "
     "(out of balance), loose bolts at the hub or the tower, a worn yaw bearing or tail. Don't climb a tower with "
     "the rotor free to spin."),
    (r"\b(?:log )?splitter\b[^?]*\b(?:won'?t|doesn'?t|can'?t|isn'?t) (?:split|go through|cut)\b",
     "A splitter that won't split a round: knotty or stringy wood (elm, gum) may never split cleanly: turn the round "
     "and come at it on a crack or from the edge, not through a knot. Then the splitter: hydraulic fluid low or cold "
     "(let it warm up), the engine at full throttle, the wedge sharp, and the relief valve's pressure. Never hold the "
     "round or reach in while the ram moves."),
    (r"\boutho?use\b[^?]*\b(?:smells?|stinks?|odou?r)\b|\b(?:privy|composting toilet)\b[^?]*\b(?:smells?|stinks?)\b",
     "A smelly outhouse or composting toilet: it needs more carbon and more air. Add a scoop of sawdust, wood "
     "ashes, peat or dry leaves after every use, keep urine out where you can (it makes most of the smell), put a "
     "vent pipe from the pit up past the roof (painted black, it draws better), and a screened gap at the top of the "
     "walls. Lime on the pile helps too."),
    (r"\b(?:woodpile|firewood|wood pile)\b[^?]*\btermites?\b|\btermites?\b[^?]*\b(?:woodpile|firewood|wood pile)\b",
     "Termites in the woodpile: burn that wood first, and keep the rest off the ground (on pallets or rails) and at "
     "least 20 ft from the house, never stacked against it. Never bring infested wood inside to store. Look over the "
     "house's foundation for mud tubes (pencil-wide), and if you find any, call a pest company."),
    (r"\bice ?house\b",
     "An ice house keeps ice from winter into summer by insulation and drainage, not by depth: a small shed or a pit "
     "on well-drained ground in shade, with a raised floor of poles or gravel so meltwater runs away, and a roof "
     "with vents at the gables. Stack the blocks tight and pack every gap and 12 in or more all round (sides, top "
     "and under) with dry sawdust, straw or wood shavings. Well packed, a stack of 10 tons or more keeps through "
     "summer; a small pile melts in weeks. Take ice out from the top and re-cover it each time." + _ICE_SAFE),
    (r"\b(?:harvest\w*|cut\w*|saw\w*) (?:blocks? of )?(?:the )?(?:pond |lake )?ice\b(?![^?]*\b(?:fish|hole)\b)|\bthick\w*\b[^?]*\bice\b[^?]*\b(?:cut|harvest)\w*\b|\bice blocks?\b",
     "Harvesting pond ice: cut when it's 8 to 12 in of clear ice, from clean water without much snow on top. Score a "
     "grid of blocks (about 12 by 18 in) with an ice saw, chisel or a chainsaw kept just for it (bar oil "
     "fouls the ice; use vegetable oil), float the blocks out along a channel and slide them up a ramp. Pack them "
     "away the same day." + _ICE_SAFE),
    (r"\b(?:zeer|pot[- ]in[- ]pot|clay pot (?:fridge|refrigerator|cooler)|evaporative (?:cooler|cooling))\b",
     "A pot-in-pot (zeer) cooler: one unglazed clay pot inside a bigger one, the gap of 1 to 2 in filled with wet "
     "sand, a wet cloth over the top, in shade where air moves. Keep the sand wet: as the water evaporates it cools "
     "the inner pot, by 15 to 25 F in hot dry air, much less in humid weather. It keeps vegetables and fruit for "
     "days instead of hours. It isn't a fridge: milk, meat and cooked food still need 40 F or below." + _COLD_RULE),
    (r"(?<!swamp )(?<!evaporative )\bcooler\b[^?]*\b(?:cold|longer|ice|last\w*)\b|\bkeep\w* (?:the )?food cold\b[^?]*\b(?:road trip|trip|drive|camping|in the car|in the truck)\b",  # a trip: sweep 529
     "Keeping a cooler cold longer: pre-chill it overnight with a bag of ice or in a cold room; use block ice or "
     "frozen jugs of water (they last far longer than cubes and don't flood the food); put cold food in cold, "
     "fill the gaps; keep it in shade off hot ground, covered with a blanket; open it seldom, and keep drinks in a "
     "second cooler. Drain meltwater only if food sits in it; the cold water itself helps." + _COLD_RULE),
    (r"\bdry ice\b",
     "Dry ice for a freezer: about 25 lb keeps a full 18 cubic ft freezer frozen 2 to 3 days with the door shut "
     "(more for a half-full one), set on top of cardboard over the food. Handle it with thick gloves (it burns "
     "skin at -109 F), never put it in a sealed container (it can burst), and keep it out of closed cars and small "
     "rooms: it turns into carbon dioxide gas, which can suffocate. Air the room before going in."),
    (r"\bsnow\b[^?]*\b(?:food|cold|cool|fridge|freez\w*)\b",
     "Snow keeps food cold outside in winter, with care: pack food in a closed cooler or bin set in a shaded snow "
     "bank, out of the sun (food in a sunny spot can thaw even on a freezing day) and away from animals. Clean "
     "snow packed around a cooler works as ice. Check it with a thermometer: 40 F or colder." + _COLD_RULE),
    (r"\bspring ?house\b[^?]*\b(?:cold|cool|temperature|temp)\b|\bhow cold\b[^?]*\bspring ?house\b",
     "A springhouse stays about as cold as the spring: usually 45 to 55 F all year, the ground's temperature where "
     "you are. That's cooler than a cellar in summer but warmer than a fridge, so it suits milk and butter for a day "
     "or two in crocks set in the running water, and eggs, cheese and vegetables longer; meat still needs a fridge "
     "or to be put by. Test the water if you drink it."),
    (r"\bvent\w*\b[^?]*\broot ?cellar\b|\broot ?cellar\b[^?]*\bvent\w*\b",
     "Venting a root cellar: two pipes, 3 to 4 in across: an intake that brings cold air in low near the floor, "
     "and an exhaust high near the ceiling on the far side, so warm, damp air and the gases fruit and vegetables "
     "give off rise out. Screen both against mice and insects, and fit dampers: open them on cold nights in fall "
     "to chill it, close them in deep cold to keep it above freezing. Aim for 32 to 40 F and 85 to 95% humidity."),
    (r"\b(?:mice|mouse|rats?|rodents?|voles?)\b[^?]*\b(?:root ?cellar|stor\w*)\b|\broot ?cellar\b[^?]*\b(?:mice|mouse|rats?|rodents?)\b",
     "Mice out of a root cellar: 1/4 in hardware cloth over every vent and drain, steel wool and mortar in gaps, a "
     "door that seals at the bottom; store food in metal bins or crates with hardware cloth, and roots in "
     "sand or sawdust in closed boxes. Set snap traps along the walls inside a box or a tunnel so pets can't "
     "reach them. Never poison where food is stored. Throw out anything gnawed or soiled: mice carry disease."),
    (r"\b(?:which|what)\b[^?]*\b(?:vegetables|veggies|produce|crops?|food)\b[^?]*\broot ?cellar\b",
     "Root cellar keepers: cold and damp (32 to 40 F, 90 to 95% humid): potatoes, carrots, beets, parsnips, turnips, "
     "rutabagas, cabbage, leeks, celeriac, apples and pears (apples and pears away from the vegetables). Cool and "
     "dry (35 to 40 F, 60 to 70%): onions and garlic. Warmer and dry (50 to 55 F): winter squash, pumpkins and sweet "
     "potatoes. Store only sound ones, never bruised or cut, and check them every week or two: one rotten one "
     "spreads."),
    (r"\bcabbages?\b[^?]*\b(?:stor\w*|keep\w*|winter)\b",
     "Storing cabbage over winter: late, dense heads keep best. Pull the whole plant, roots and all, and hang it "
     "upside down in a root cellar at 32 to 40 F and 90%+ humidity, or wrap each head in newspaper on a shelf: 3 to "
     "4 months. Its smell travels, so keep it away from apples and out of the house's cellar if you can. Peel off "
     "outer leaves that go bad; the inside is fine. In mild places, mulch heavily and leave it in the garden."),
    (r"\bonions?\b[^?]*\b(?:stor\w*|keep\w*|winter)\b|\b(?:stor\w*|keep\w*)\b[^?]*\bonions?\b|"
     r"^\s*(?:the |my |our )?onions are (?:going soft|getting soft)\s*[?.!]*\s*$",  # sweep 513
     "Storing onions over winter: cure them first: pull them when the tops fall over, dry them in an airy, shaded "
     "spot 2 to 3 weeks until the necks are tight and the skins papery. Then keep them cool and dry: 32 to 40 F and "
     "60 to 70% humidity, in mesh bags, braids or slatted crates, away from potatoes (each spoils the other). "
     "Storage kinds (yellow, pungent) keep 6 to 8 months; sweet onions only a few weeks. Use thick-necked ones first."),
    (r"\beggs?\b[^?]*\b(?:without|no) (?:a )?(?:fridge|refrigerat\w*)\b",
     "Eggs without refrigeration: only fresh eggs that were never washed, which keep their natural coating (the "
     "bloom). Unwashed, they keep about 2 weeks at cool room temperature; in a cool cellar longer; water glassing "
     "(pickling lime) keeps them for months. Store-bought eggs in the US are washed and must stay cold, and an egg "
     "that's been cold shouldn't sit out over 2 hours (it sweats, which lets germs in). Crack questionable ones into "
     "a separate bowl: a bad one smells."),
    (r"\bbutter\b[^?]*\b(?:without|no) (?:a )?(?:fridge|refrigerat\w*)\b",
     "Butter without a fridge: salted butter keeps a week or two on the counter below about 70 F, covered from light "
     "and air; a butter bell (a crock whose lid sits in an inch of cold water, changed every 2 to 3 days) keeps it "
     "soft and sweet longer. It goes off by turning rancid (a sour, cheesy smell), not by making you sick quickly. "
     "For months, ghee (clarified butter) keeps in a sealed jar in a cool dark place."),
    (r"\bcheese\b[^?]*\b(?:without|no|out of) (?:a )?(?:fridge|refrigerat\w*)\b",
     "Cheese without a fridge: hard, aged cheeses (parmesan, aged cheddar, gouda) keep weeks at cool room "
     "temperature, longer waxed or wrapped in cheesecloth in a cellar at 50 to 55 F; cut off any mold with an inch "
     "to spare. Soft and fresh cheeses (cream cheese, ricotta, brie, cottage cheese, mozzarella) need 40 F or "
     "below: no more than 2 hours out, and moldy soft cheese goes whole."),
    (r"\bcamp\w*\b[^?]*\b(?:without|no) ice\b|\b(?:without|no) ice\b[^?]*\bcamp\w*\b",
     "Food cool when camping without ice: pick foods that don't need it (hard cheese, cured sausage, nut butter, "
     "dried fruit, canned meat and fish, tortillas, dehydrated meals). Freeze the first night's meat solid at home "
     "and eat it first. Keep things cooler in a wet cloth in the shade where the wind blows, or in a sealed bag "
     "sunk in a cold stream (tied down, out of reach of animals)." + _COLD_RULE),
    (r"\bbasement\b[^?]*\b(?:produce|vegetables|veggies|harvest|potatoes|apples|stor\w*)\b|\b(?:produce|vegetables|veggies|harvest|potatoes|apples)\b[^?]*\bbasement\b",
     "Storing produce in a basement: wall off a corner on the north side, away from the furnace, insulate the "
     "inside walls and ceiling (not the outside walls: their cold is what you want), and vent it to the outside "
     "through a window with an intake pipe low and an exhaust high. Keep it dark, 32 to 40 F if you can, and humid: "
     "a dirt or gravel floor wetted down, or roots packed in damp sand. A heated basement at 55 to 60 F still suits "
     "winter squash, pumpkins, sweet potatoes, onions and garlic."),
)


WATER = (
    # an eighty-second mixed day (2026-12-15): a UV lamp out, which went to the model
    (r"\buv\b[^?]*\b(?:burn(?:ed|t) out|went out|is out|died|dead|stopped working|not working|isn'?t working|alarm\w*|beep\w*)\b",
     "A UV lamp that's out means the water isn't being treated: boil it or drink bottled water until it's fixed. "
     "Turn the power off, swap the lamp (handle it by the ends, never bare fingers on the glass) and clean the quartz "
     "sleeve while it's out. Then disinfect the plumbing after the UV unit with a chlorine shock, since germs may "
     "have got past while it was off. Lamps last about a year and dim before they quit, so change it yearly."),
    # sweep 556: whether collecting rainwater is legal, gutter size (the model's; rainwater on the garden is
    # core/crop_growing's, never these: tests/test_eightieth_sweep.py)
    (r"\b(?:legal|illegal|allowed|against the law|permit\w*|law)\b[^?]*\b(?:collect\w*|catch\w*|harvest\w*|sav\w*|stor\w*)\b[^?]*\brain ?(?:water|fall)?\b|"
     r"\brain ?water (?:collection|harvesting|catchment)\b[^?]*\b(?:legal|illegal|allowed|law)\b",
     "Collecting rainwater: in the US it's legal in every state. A few limit or regulate it (Colorado allows two barrels, "
     "110 gallons in all, for a house; some western states want a permit for a big system), and many states, counties "
     "and cities give rebates for barrels. Your state's water resources or environmental office says what's allowed "
     "where you live, and an HOA may have its own rules."),
    (r"\bwhat size\b[^?]*\bgutters?\b|\bgutters?\b[^?]*\b(?:size|how (?:big|wide)|5[- ]inch|6[- ]inch)\b|\bhow (?:big|wide)\b[^?]*\bgutters?\b",
     "Gutter size: 5-inch K-style gutters with 2 by 3 inch downspouts suit most houses. Go to 6-inch with 3 by 4 inch "
     "downspouts for a large or steep roof, a long run, a metal roof or heavy downpours. One downspout for every 30 to "
     "40 ft of gutter, and a slope of about 1/4 inch every 10 ft toward it."),
    (r"\b(?:set\w* up|install\w*|put\w* in|start)\b[^?]*\brain ?barrels?\b|\brain ?barrels?\b[^?]*\bset ?up\b",
     "Setting up a rain barrel: a food-grade barrel (55 gallons is common) with a screened lid, set level on blocks or "
     "a stand 1 to 2 ft high (for pressure, and room for a watering can) under a downspout. Cut the downspout to feed "
     "the lid's screen, or fit a diverter. A spigot near the bottom, an overflow near the top piped away from the "
     "house's foundation. A full barrel weighs about 450 lb: a solid base."),
    (r"\bfirst[- ]flush\b",
     "A first-flush diverter sends the first dirty runoff from the roof (bird droppings, dust, pollen) away before "
     "water reaches the tank: a vertical pipe off the downspout that fills first, with a ball that floats up to seal it, "
     "then the clean water passes on. About 1 to 2 gallons per 100 square feet of roof. Empty it after each rain."),
    (r"\balgae\b[^?]*\b(?:rain ?barrel|barrel|cistern|tank)s?\b|\b(?:rain ?barrel|cistern|tank)s?\b[^?]*\balgae\b",
     "Keeping algae out of a rain barrel: block the light: an opaque, dark barrel (or paint or wrap a clear one), a "
     "tight lid, and shade. Clean it yearly. For garden water algae does no harm; for drinking water, light-proof "
     "tanks matter, and treat it anyway."),
    (r"\b(?:connect|link|join|daisy[- ]chain)\w*\b[^?]*\brain ?barrels?\b|\brain ?barrels?\b[^?]*\b(?:connect|link|together)\w*\b",
     "Connecting rain barrels: set them level at the same height and join them near the bottom with a short hose or "
     "pipe and bulkhead fittings, so they fill and drain together; or link the overflow of the first to the top of the "
     "next, so they fill in turn. The last one's overflow goes away from the house."),
    (r"\bwinteri[sz]\w*\b[^?]*\brain ?barrels?\b|\brain ?barrels?\b[^?]*\b(?:winter|freez\w*)\b",
     "Winterizing a rain barrel: before hard freezes, drain it, leave the spigot open, disconnect it from the "
     "downspout (reattach the downspout extension), and turn it upside down or store it inside. Ice cracks barrels "
     "and spigots."),
    (r"\b(?:build|make)\w*\b[^?]*\bcisterns?\b",
     "Building a cistern: a food-grade poly tank is simplest (above or below ground, rated for burial if buried); "
     "or a ferrocement or concrete tank. A level, compacted base (a full 1,500 gallon tank weighs over 12,000 lb), a "
     "first-flush diverter and screen on the inlet, a light-proof tight lid, a vent and overflow screened against "
     "insects, an outlet a few inches off the floor, and a drain. Never climb into one without someone outside: "
     "confined spaces can kill."),
    (r"\bchlorinat\w*\b[^?]*\b(?:cistern|tank)\b|\b(?:cistern|tank)\b[^?]*\bchlorin\w*\b",
     "Chlorinating a cistern: plain unscented household bleach, about 1/4 cup of 6% bleach per 100 gallons for "
     "routine treatment (about 0.5 to 1 ppm free chlorine after 30 minutes, checked with pool strips); more (up to 1 "
     "cup per 100 gallons) to disinfect after cleaning, then let it sit and flush. Mix it in, wait 30 minutes before "
     "drinking."),
    (r"\bgravity[- ]?(?:fed|feed)\b|\bgravity\b[^?]*\b(?:water system|pressure)\b|\bpressure\b[^?]*\bgravity\b",
     "A gravity-fed water system: a tank higher than where the water is used. Every 2.31 ft of height gives 1 psi, so "
     "a tank 23 ft above the tap gives about 10 psi; a house wants 40 to 60 psi (about 90 to 140 ft of head), so most "
     "gravity systems feed garden lines, stock troughs or a low-pressure cabin, or a booster pump makes up the rest. "
     "Larger pipes lose less to friction."),
    (r"\bhow high\b[^?]*\b(?:water )?tank\b|\btank\b[^?]*\bhow high\b",
     "How high a water tank needs to be: 2.31 ft of height for every psi you want at the tap. A garden hose and drip "
     "irrigation work at about 10 to 20 psi (23 to 46 ft up); a shower or house about 40 psi (about 92 ft). A tank on a "
     "10 ft stand gives only about 4 psi: enough for drip, not a sprinkler."),
    (r"\bberkey\b|\bgravity (?:water )?filter\b|\bceramic (?:water )?filter\b",
     "A Berkey-style gravity filter: two food-grade buckets stacked, the top one with ceramic or carbon filter elements "
     "fitted through holes in its floor and into the bottom one, which has a spigot. Water poured in the top drips "
     "through. Use certified filter elements (NSF/ANSI 53 or 401); a homemade carbon layer isn't enough for viruses. "
     "Disinfect too if the source is risky."),
    (r"\bsodis\b|\bsolar (?:water )?disinfection\b",
     "SODIS (solar water disinfection): fill clear plastic PET bottles (2 litres or smaller) with clear water, lay them "
     "on a reflective surface in full sun for 6 hours (2 days if it's cloudy). The sun's UV and heat kill most "
     "germs. It doesn't work on cloudy water (filter it first) or remove chemicals. A WHO-recognised method."),
    (r"\btest\w*\b[^?]*\b(?:my |the |well |drinking )?water\b",
     "Testing your water: once a year for a private well, for coliform bacteria and nitrates at least, and when it "
     "changes taste, color or smell, after flooding, or a new baby is coming. Your county health department or a "
     "state-certified lab gives sterile bottles; add arsenic, lead, iron, hardness, pH and others by what's common "
     "near you. Home strips are only a first look."),
    (r"\btds\b",
     "TDS (total dissolved solids) is the minerals and salts in water, in ppm: under 300 is excellent, 300 to 500 is "
     "fine (the US guideline is under 500), over 1,000 tastes salty. A TDS meter says how much, not what: a lab test "
     "says whether any of it is harmful."),
    (r"\biron\b[^?]*\bwater\b|\bwater\b[^?]*\biron\b|\borange stains?\b",
     "Iron in well water (orange stains, metallic taste): test how much first. Under about 3 ppm, a water softener can "
     "take it; more needs an iron filter (an air-injection or manganese greensand filter), or a chlorine feed and "
     "filter for iron bacteria (slimy, reddish). Shock the well if iron bacteria are in it."),
    (r"\bhard water\b|\bwater softener\b|\bsoft(?:en)?\w*\b[^?]*\bwater\b|\bwater is (?:really |so |very )?hard\b",
     "Hard water (calcium and magnesium: scale on fixtures, spots, soap that won't lather): a salt-based ion-exchange "
     "softener is the usual fix, sized by your hardness (grains per gallon) and household use, with a bypass for "
     "outdoor and drinking taps if you like. Vinegar dissolves scale on fixtures."),
    (r"\bsulfur\b|\brotten egg\w*\b",
     "A rotten egg (sulfur) smell in water is hydrogen sulfide. Only on hot water: the water heater's anode rod "
     "(replace it with an aluminum-zinc one, and flush the tank). On cold water too: shock-chlorinate the well (it's "
     "often sulfur bacteria); if it comes back, an aeration system or an oxidizing filter. Test for coliform too."),
    (r"\b(?:install|put in|set up)\w*\b[^?]*\buv\b|\buv\b[^?]*\b(?:filter|light|lamp|system|steril\w*)\b",
     "A UV water system: it kills bacteria, viruses and protozoa but only in clear water, so a 5 micron sediment "
     "filter goes before it (and a softener or iron filter if you need them). Install it on the main line after the "
     "pressure tank and filters, before any branch, with a bypass, sized for your flow in gallons a minute. Shock the "
     "plumbing after installing. Replace the lamp yearly and clean the quartz sleeve; a power alarm tells you it's off."),
    (r"\bcollect\w*\b[^?]*\bdew\b|\bdew\b[^?]*\b(?:collect|drink|water)\b",
     "Collecting dew: at dawn, wipe it off grass and leaves with a clean cloth (tie cloths round your ankles and walk "
     "through tall grass) and wring it into a container. A tarp or a car's surface also collects some. Avoid "
     "poisonous plants and sprayed fields; boil or treat it if you can. It's slow: a cupful takes a while."),
    (r"\b(?:drink|use)\b[^?]*\bpond water\b|\bpond water\b[^?]*\b(?:drink|boil\w*|safe)\b",
     "Pond water, boiled: boiling kills germs (a rolling boil for 1 minute, 3 above 6,500 ft), so in an emergency, "
     "yes. Let it settle and filter it through cloth first. Boiling doesn't remove chemicals (farm runoff, fuel) or "
     "blue-green algae toxins: skip water that's green-scummed, smells of fuel, or is below a field or road."),
)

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
    (r"\b(?:prepare|prep|ready|put)\w*\b[^?]*\bgarden\b[^?]*\b(?:winter|to bed|for the fall)\b|\bgarden\b[^?]*\bwinteriz\w*|"
     r"\bwhat (?:do|should) (?:i|we) do (?:with|to) (?:the |my |our )?garden (?:in|for|over) (?:the )?winter\b",  # sweep 464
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
    (r"\bwinteriz\w*\b[^?]*\b(?:house|home|cabin|place)\b|\b(?:house|home|cabin)\b[^?]*\bwinteriz\w*|"
     # the seasonal sweep (2026-12-12): "what should I check before winter on my house?" went to the model
     r"\b(?:check|do|get done|look at|inspect)\b[^?]*\bbefore winter\b[^?]*\b(?:house|home|cabin)\b|"
     r"\b(?:house|home|cabin)\b[^?]*\b(?:check|ready|prepare)\w*\b[^?]*\b(?:before|for) winter\b",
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
    # sweep 477: what a face cord is (the model's)
    (r"\bwhat(?:'s| is| are)\b[^?]*\b(?:face|rick|stove|fireplace) cords?\b|\b(?:face|rick) cords?\b[^?]*\b(?:mean|vs\.?|versus|or a (?:full )?cord|compared)\b",
     "A face cord (also a rick or stove cord) is one row of firewood 4 ft high by 8 ft long, as deep as the pieces "
     "are cut: with 16 in pieces that's a third of a full cord (a full cord is 4 by 4 by 8 ft, 128 cubic feet). Its "
     "size depends on the length, so ask the piece length and price it against a full cord: 3 face cords of 16 in "
     "wood make one cord."),
    (r"\b(?:fire ?wood|wood)\b[^?]*\b(?:dry enough|seasoned enough|ready to burn)\b|\b(?:ok|okay|safe|bad|alright)\b[^?]*\bburn\w* (?:wet|green|unseasoned|fresh[- ]cut) (?:fire ?)?wood\b|\bhow (?:do|can) (?:i|you) tell "
     r"(?:if|when) (?:my |the )?(?:fire ?wood|wood) is (?:dry|seasoned)\b|\bhow (?:do|can) (?:i|you) know (?:if|when) (?:my |the )?"
     r"(?:fire ?wood|wood) is (?:dry|seasoned)\b",  # burning wet wood: sweep 477
     "Firewood dry enough to burn: a moisture meter on a freshly split face reads under 20 percent. Without one: the "
     "ends are grey and cracked, two pieces knocked together ring sharply instead of thudding, it feels light for its "
     "size, and the bark comes off easily. In the stove, wet wood hisses, steams and smokes, and builds creosote. "
     "Lumber to build with needs drier: about 6 to 8 percent for indoor furniture, 9 to 14 for outdoor work."),
    (r"\bwhat(?:'s| is) (?:a |one )?(?:full )?cord(?: of (?:fire ?)?wood)?\b|\bhow big is a cord\b",
     "A cord of firewood: a stack 4 feet high, 4 feet deep and 8 feet long, 128 cubic feet, tightly stacked. A face "
     "cord or rick is one row 4 feet high by 8 feet long, as deep as the pieces are long: with 16-inch pieces, about "
     "a third of a cord. Ask a seller which they mean before you pay."),
    (r"\b(?:burn|use)\b[^?]*\b(?:pine|softwood|fir|spruce|cedar)\b[^?]*\b(?:wood ?stove|stove|fireplace)\b|"
     r"\b(?:pine|softwood)\b[^?]*\b(?:safe|ok|okay|alright) to burn\b|"
     # sweep 355: "is it ok to burn pine", cedar, and whether pine makes creosote (the model's)
     r"\b(?:ok(?:ay)?|safe|alright|bad|fine|can (?:i|we))\b[^?]*\bburn(?:ing)? (?:pine|cedar|spruce|fir|softwood|hemlock)\b|"
     r"\b(?:pine|softwood|cedar|spruce|fir)\b[^?]*\bcreosote\b",
     "Pine and other softwoods are fine in a wood stove when they're seasoned: they burn hotter and faster than oak "
     "and leave less heat a load, so they're good for starting fires and for spring and fall. Creosote comes from wet "
     "wood and smouldering, not from pine itself. Burn it dry, burn it hot, and keep the chimney inspected yearly."),
    (r"\bburn(?:ing)?\b[^?]*\b(?:cardboard|boxes|junk mail|magazines|pizza box\w*)\b|\b(?:cardboard|boxes)\b[^?]*\b(?:wood ?stove|"
     r"stove|fireplace)\b",  # sweep 373
     "Cardboard in a wood stove: a little plain brown cardboard torn up to start a fire is fine. Don't stuff it full: "
     "cardboard flares fast and hot, can overfire the stove and start a chimney fire, and its ash floats up the flue. "
     "No glossy, printed, waxed or taped boxes, pizza boxes with grease, or magazines; those go in the recycling."),
    (r"\bsplit(?:ting)? (?:fire ?)?wood\b[^?]*\b(?:easier|faster|better|by hand)\b|\b(?:easier|best) way to split\b|"
     r"\bsplit\w*\b[^?]*\bknott?y\b|\bknott?y (?:wood|rounds?|logs?|pieces?)\b",  # knotty wood: sweep 477
     "Splitting wood easier: split it in cold weather or green (freshly cut), when it pops apart; read the end for "
     "cracks and split along them, working from the edge of a big round inward rather than the middle. A splitting "
     "maul (6 to 8 lb) for rounds, an axe for kindling, a chopping block at knee height, and a tire on the block holds "
     "pieces upright. Feet apart, nobody near, eyes and shins protected. Knotty pieces: a wedge and sledge."),
    (r"\bstack(?:ing)? (?:fire ?)?wood\b|\b(?:fire ?)?wood ?pile\b[^?]*\b(?:dry|stack|cover)\b|\bcover\w*\b (?:my |the |a |our )?"
     r"(?:fire ?wood|wood ?pile|(?:fire ?)?wood ?pile|wood ?stack)\b",
     "Stacking firewood so it dries: split first, then stack off the ground (pallets or rails), in a sunny, windy "
     "spot, in single rows with the bark side up, a few inches between rows. Cover only the top, never the sides: "
     "air has to move through. Cross-stacked ends hold the rows up. Keep it at least 20 to 30 feet from the house so "
     "it doesn't bring termites and fire close."),
    (r"\bwhat(?:'s| is) creosote\b|\bcreosote\b[^?]*\b(?:prevent|stop|avoid|less|build ?up|dangerous)\b"
     r"|\b(?:chimney|flue|stove ?pipe)\b[^?]*\b(?:has|have|got|full of|lot of|lots of) (?:some |a lot of )?creosote\b"
     r"|\bcreosote (?:is )?(?:building|built) up\b",  # a seventh mixed sweep
     "Creosote: tar from wood smoke that condenses in a cool chimney, the cause of most chimney fires. It builds fast "
     "from wet wood, smouldering low fires and an oversized or cold flue. Less of it: dry wood under 20 percent, a hot "
     "fire for 15 to 20 minutes after each load, and no all-night smoulder with the air shut down. Have the chimney "
     "inspected yearly and swept at about 1/8 inch of buildup."),
    # sweep 437: the wood stove (each went to the model)
    (r"\bfire in (?:the |my |our |a )?(?:wood ?stove|stove|firebox)\b[^?]*\b(?:keeps|kept|always) (?:going|dying) (?:out|down)\b"
     r"(?![^?]*\b(?:overnight|at night|spread|smoke|flames?|floor|wall|room|house))",  # "overnight" stays sweep 34's
     "A stove fire that keeps going out: wet wood first (hissing, steam or sap bubbling at the ends: it needs a year "
     "split and stacked, under 20 percent on a meter). Then too little air (open the air control until it's going "
     "well, then turn it down a bit at a time), too few coals before the big splits go in, or a cold or blocked flue. "
     "Load splits close enough to keep each other burning, with a little gap for air."),
    (r"\b(?:what|which) (?:fire)?wood\b[^?]*\b(?:burns? (?:the )?hott(?:est|er)|most heat|best heat|best (?:for|to burn))\b|"
     r"\bhottest (?:burning )?(?:fire)?wood\b",
     "Hottest firewood, by heat a cord: osage orange, hickory, black locust, white oak, sugar maple, ironwood and beech "
     "lead; red oak, ash, cherry and birch are close behind and easier to split. Poplar, willow, basswood and pine burn "
     "fast and light: fine for starting a fire or a mild day. Dry matters more than kind: wet oak gives less heat "
     "than dry pine."),
    (r"\b(?:kettle|pot|pan|steamer|water)\b[^?]*\b(?:on|atop) (?:the |my |our )?(?:wood ?stove|stove)\b[^?]*\bhumid\w*|"
     r"\bhumid\w*\b[^?]*\b(?:kettle|pot|steamer)\b[^?]*\b(?:wood ?stove|stove)\b",
     "A kettle on the wood stove for humidity: yes, a cast iron kettle or steamer adds moisture to dry winter air. "
     "Keep it topped up (an empty one can crack or warp), use a trivet if the top runs very hot, and keep it back from "
     "the edge where it can be knocked. Aim for 30 to 50 percent humidity; windows running with water mean it's "
     "too much."),
    (r"\b(?:start|light|build|get)\w*\s+(?:a |the )?fire\b[^?]*\bin (?:the |my |our |a )?(?:wood ?stove|stove|"
     r"firebox)\b|\btop[- ]down (?:fire|burn|start)\b",
     "Lighting a wood stove: open the air control and the damper all the way. Crumpled newspaper or fire starters on "
     "the grate, a crisscross of dry kindling over them, then two or three small splits on top (a top-down fire: "
     "small splits under, kindling and paper on top, burns cleaner and needs no tending). Light it, leave the door "
     "cracked a minute or two until it catches, then close it. Add bigger splits once it's burning well, and turn the "
     "air down only after the stove is hot. A cold chimney that pushes smoke back: hold a lit roll of newspaper up "
     "the flue for a minute first to warm it."),
    # sweep 564: a fire that smokes a lot (the model's); smoke in the room is a draft problem, said too
    (r"\bwhy (?:is|does) (?:my |the |our )?(?:camp ?fire|fire)\b[^?]*\b(?:smok\w*|smoky)\b(?![^?]*\b(?:alarm|detector|house|room|inside|coming in|smell)\b)"
     r"|\b(?:my |the |our )?(?:camp ?fire|fire) (?:is|keeps) (?:so |really |too )?(?:smoky|smoking)\b(?![^?]*\b(?:alarm|detector|house|room|inside)\b)",
     "A smoky fire is almost always wet wood or too little air. Burn seasoned wood (split, gray, cracked at the ends, "
     "under 20 percent moisture); green or wet wood hisses and smokes. Give it air: open the stove's air control and "
     "damper, don't smother it with big logs, and build small to large so it burns hot. Smoldering leaves, punky or "
     "painted wood smoke too. If a stove pushes smoke into the room, that's a draft problem: a cold chimney (warm it "
     "with lit newspaper up the flue), a closed damper or a blocked cap, so check the chimney before you burn again."),
    (r"\b(?:wood ?stove|fire)\b[^?]*\b(?:all night|overnight|through the night)\b",
     "Keeping a wood stove going all night: an hour before bed, rake the coals toward the front, then load big, dense, "
     "dry splits (oak, hickory) tight together behind them; let it burn hot 15 to 20 minutes, then turn the air down "
     "most of the way, never fully shut: a starved fire smoulders and builds creosote. In the morning open the air, "
     "rake the coals and add small wood. A carbon monoxide alarm near where you sleep, always."),
    (r"\bclean\w*\b (?:a |my |the )?(?:wood ?stove|stove|fireplace)(?: door)?(?:'s)? glass\b|\bclean\w*\b the glass (?:on|of) "
     r"(?:a |my |the )?(?:wood ?stove|stove|fireplace)\b|"
     r"\b(?:wood ?stove|stove|fireplace)\b[^?]*\bglass\b[^?]*\b(?:black|dirty|sooty|soot)\b|\bglass\b[^?]*\b(?:black|"
     r"soot)\b[^?]*\b(?:wood ?stove|stove)\b|"
     # the glass on the stove's door: sweep 460 (a glass stovetop is the kitchen's)
     r"\bglass on (?:the |my |our )?(?:wood ?stove|stove)(?:'s)? door\b[^?]*\b(?:black|dirty|sooty|soot\w*)\b",
     "Wood stove glass going black: the fire is burning too cool, usually wet wood or the air turned down too far, or "
     "the wood is too close to the glass. Burn drier wood and hotter, and keep the air wash open. To clean it, cold "
     "only: a damp paper towel dipped in the fine white ash and rubbed in circles, then wiped clean, or a stove glass "
     "cleaner. Never an abrasive pad, and never water on hot glass."),
    # wood heat, a second round (a firewood sweep, 2026-12-11: each went to the model)
    (r"\b(?:best|good|which|what)\b[^?]*\b(?:splitting )?mauls?\b|\bmaul\b[^?]*\b(?:or|vs\.?|versus)\b[^?]*\baxe\b|"
     r"\baxe\b[^?]*\b(?:or|vs\.?|versus)\b[^?]*\bmaul\b|\bdifference between (?:an? )?(?:axe|maul) and (?:an? )?(?:axe|maul)\b",  # sweep 477
     "A splitting maul: 6 to 8 lb with a wide wedge head for splitting rounds; a lighter splitting axe (3 to 5 lb, "
     "thinner and faster) for smaller, straight-grained wood; a felling axe is for cutting across the grain, not "
     "splitting. A fiberglass or composite handle survives over-strikes better than wood; about 32 to 36 in long for "
     "most people. Heavier isn't always better: a maul you can swing accurately all afternoon splits more. Keep a "
     "wedge and a sledge for knotty pieces, never a maul struck with a hammer."),
    (r"\b(?:damper|air control|air intake|primary air)\b[^?]*\b(?:wood ?stove|stove|chimney|flue)\b|"
     r"\b(?:wood ?stove|stove)\b[^?]*\b(?:damper|air control)\b",
     "Using a wood stove's damper and air: open both all the way to light it and after each new load. Once the wood "
     "is burning well and the stove is hot (15 to 20 minutes, or the pipe thermometer in its good range), turn the air "
     "down in steps: flames should stay lively and lazy, not die to smoke. A pipe damper, if you have one, partly "
     "closed slows heat going up the chimney. Never shut both fully: a starved fire smoulders, builds creosote and "
     "can push carbon monoxide into the room. Open the damper before opening the door to reload."),
    (r"\b(?:stove ?pipe|flue|chimney)\b[^?]*\b(?:thermometer|temp(?:erature)?s?|how hot)\b|\bhow hot\b[^?]*\b(?:stove ?pipe|flue)\b|"
     r"\b(?:magnetic|stove ?top|stove) thermometer\b",
     "Stove pipe temperature: a magnetic thermometer on single-wall pipe about 18 in above the stove (or a probe "
     "thermometer through double-wall pipe) shows the range. On a surface thermometer, about 250 to 475 F is the "
     "good burn; below about 250 F the smoke condenses into creosote; above about 500 to 600 F is overfiring: turn "
     "the air down, and never add wood. A probe reads flue gas, which runs hotter (good about 400 to 900 F); follow "
     "the scale on the thermometer you have. A stove top thermometer reads the stove itself, often good at 400 to 700 F."),
    (r"\b(?:(?:wood ?stove|stove|fireplace) )?ash(?:es)?\b[^?]*\b(?:dispose|empty|store|get rid|clean out)\b|"
     r"\bwhat (?:do|should|can) (?:i|we|you) do with (?:the |my |our )?(?:wood ?stove |stove |fireplace |wood )?ash(?:es)?\b|"
     r"\b(?:empty|dispose|clean out|get rid of|store)\w*\b[^?]*\b(?:wood ?stove |stove |fireplace )?ash(?:es)?\b|"
     r"\bclean\w* (?:the |my )?ash(?:es)? out\b|"  # sweep 494
     r"\b(?:ash pan|ash drawer|ash bin|ash box)\b[^?]*\b(?:is |'s )?full\b",
     "Wood stove ashes: let the stove burn down, shovel them into a metal can with a tight metal lid (never plastic, a "
     "box or a bag), set on bare ground or concrete outside, at least 10 ft from the house, the deck and the woodpile. "
     "Coals stay live for days, so wait at least four days before dumping or spreading them. Leave an inch of ash on "
     "the firebox floor: it insulates the coals. Cold ash can go on the garden lightly (it raises pH)."),
    (r"\bhearth (?:pad|board|protector)s?\b|\b(?:what|which)\b[^?]*\b(?:goes |go |put )?(?:under|beneath)\b[^?]*\b(?:wood ?stove|stove)\b",
     "A hearth pad is the non-combustible floor under and in front of a wood stove, there to stop embers and heat "
     "reaching a burnable floor. The stove's label says what it needs: ember protection only, or a thermal rating "
     "(an R-value) as well. Most ask for it to reach about 16 to 18 in in front of the door (in the US; 18 in in "
     "Canada) and about 8 in to the sides and back. Tile over cement board or a listed hearth pad; tile laid on "
     "plywood alone isn't enough. Your local code and inspector come first."),
    (r"\b(?:gasket|rope seal|door seal)\b[^?]*\b(?:wood ?stove|stove|door)\b|\b(?:wood ?stove|stove)\b[^?]*\b(?:gasket|rope seal|door seal)\b",
     "Replacing a wood stove's door gasket: the stove cold. Test first: close the door on a dollar bill all the way "
     "round; if it pulls out easily anywhere, the gasket's done. Pull the old rope out, scrape the channel clean down "
     "to metal (a wire brush or screwdriver), and buy the diameter and type the manual names (often 5/8 or 3/4 in, "
     "rope or tape). Run a bead of high-temperature gasket cement in the channel, press the new rope in without "
     "stretching it, cut it to butt the ends, close the door to seat it, and let it cure a day before a small fire."),
    (r"\bcatalytic\b[^?]*\b(?:wood ?stove|stove|combustor)\b|\bcatalytic combustor\b|\b(?:wood ?stove|stove)\b[^?]*\bcatalytic\b",
     "A catalytic wood stove burns the smoke a second time on a coated honeycomb (the combustor), which lights off at "
     "about 500 F: long, steady, low burns and very clean. Burn it hot with the bypass open until the stove is up to "
     "temperature, then close the bypass to send smoke through the combustor; open it again to reload. It needs dry "
     "wood and nothing but wood (no trash, painted wood or treated lumber, which poison the coating), and a new "
     "combustor every few years. A non-catalytic stove burns the smoke with preheated air instead: simpler, hotter "
     "flames, shorter burns."),
    (r"\b(?:burn\w*|use)\b[^?]*\b(?:pallets?|pallet wood)\b|\bpallets?\b[^?]*\b(?:burn|firewood|wood ?stove|stove)\b",
     "Pallets in a wood stove: plain heat-treated ones (stamped HT) are dry softwood and burn fine as kindling or a "
     "quick hot fire, in small amounts, nails removed from the ash later with a magnet. Never burn pallets stamped "
     "MB (methyl bromide), painted or colored pallets, or ones that carried chemicals, and never plywood, particle "
     "board, painted or pressure-treated wood: they give off toxic fumes. They burn fast and hot: don't overfire the stove."),
    (r"\b(?:cook\w*|boil\w*|bake\w*|heat\w* (?:food|water))\b[^?]*\b(?:on|in|with) (?:a |my |the |our )?(?:wood ?stove|wood[- ]burning stove)\b",
     "Cooking on a wood stove: the flat top works like a burner, hottest in the middle and over the firebox, cooler "
     "toward the edges, so move the pot to change the heat. Cast iron or heavy steel pots; a stove top thermometer "
     "helps (400 to 600 F for frying, less for simmering). A kettle on top adds moisture and keeps hot water ready. "
     "Bake inside the firebox only in a covered Dutch oven on a bed of coals, or with a stove top oven. Keep pot "
     "handles turned in and children away."),
    (r"\b(?:fire ?wood|wood)\b[^?]*\b(?:inside|indoors|in the house|in the basement|in the garage)\b[^?]*\b(?:bugs?|insects?|termites?|ants?|spiders?)\b|"
     r"\b(?:bugs?|insects?|termites?)\b[^?]*\b(?:fire ?wood|wood ?pile)\b|"
     r"\b(?:fire ?wood|wood ?pile)\b[^?]*\b(?:has|have|got|is full of|full of) (?:bugs|beetles|insects|ants)\b",
     "Keeping bugs out of the house with firewood: keep the main pile outside, at least 20 to 30 ft from the house and "
     "off the ground, and bring in only a day or two's worth at a time, in a rack or a tote. Knock each piece before "
     "bringing it in, and burn it in that time rather than storing it indoors, where the warmth wakes the insects up. "
     "Never spray firewood with insecticide; it burns into fumes. Moving firewood far spreads pests: buy or cut it locally."),
    (r"^(?![^?]*\bspace heaters?\b)[^?]*\bextension cords?\b[^?]*\b(?:table saw|miter saw|saw|compressor|power tools?|tools?|heater|welder)\b|"  # a space heater: house_fixes' never (sweep 484)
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
    # wiring a panel to a battery (an electrical sweep, 2026-12-13: it went to the model)
    (r"\b(?:wire|connect|hook)\w*\b[^?]*\bsolar panels?\b[^?]*\bbatter(?:y|ies)\b",
     "Wiring a solar panel to a battery: always through a charge controller sized for the panel's amps (and its "
     "voltage), never panel straight to battery. Order: controller to the battery first (with a fuse on the positive "
     "wire right at the battery, sized for the wire), then the panel to the controller (cover the panel or work in the "
     "dark: it's live in light), then loads to the controller's load terminals or the battery through their own "
     "fuses. Wire thick enough for the amps and length; red positive, black negative, and check polarity twice."),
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


# Getting ready and getting through (a preparedness sweep, 2026-12-11: 16 of 40 went to the model), checked before
# `RULES`, so each is as narrow as its route. Ready.gov's, FEMA's, the CDC's and the USGS's practice, said as such; a
# danger now is core/first_aid_floor's and core/storm_ready's, never these.
# winter's own questions (a winter sweep two, 2026-12-11: 28 of 40 went to the model), checked first; the danger first
# radios, licences, antennas and staying in touch when the phones are down (a radio and communication sweep,
# 2026-12-12: 36 of 40 went to the model, and "do I need a license for GMRS?" got "Compliance isn't kept"); US rules
# (the FCC) said as that, with "your country's radio authority" for anywhere else. An antenna is never put up near a
# power line (`_LINES`).
_LINES = ("Keep every antenna, mast and wire well clear of power lines, at least twice its own length away: touching "
          "one while putting it up kills people every year.")
_ELSEWHERE = "Those are US rules (the FCC); elsewhere your country's radio authority sets its own."
RADIO = (
    (r"\b(?:get|getting|need)\b[^?]*\bham (?:radio )?licen[cs]e\b|\bham (?:radio )?licen[cs]e\b[^?]*\b(?:get|how|test|exam)\b|\btechnician (?:licen[cs]e|exam|test)\b",
     "A ham radio license (US): the first one is the Technician license, a 35-question multiple-choice exam (pass with "
     "26). The whole question pool is public, so study it with a free practice site or app for a few weeks; no Morse "
     "code is needed. Take it at a Volunteer Examiner session (a local radio club, or online), get an FCC Registration "
     "Number first, and your call sign arrives by email in a week or two, good for 10 years. It opens VHF and UHF "
     "(local and repeaters); the General license adds long-distance HF. " + _ELSEWHERE),
    (r"\bgmrs\b[^?]*\bfrs\b|\bfrs\b[^?]*\bgmrs\b",
     "FRS and GMRS share the same 22 channels around 462 and 467 MHz. FRS needs no license, but the radios are low "
     "power (2 watts on most channels, half a watt on 8 to 14) with fixed antennas: a mile or two. GMRS needs a "
     "license (no exam) and allows up to 50 watts on the main channels, better removable antennas and repeaters: many "
     "miles. FRS and GMRS radios can talk to each other. " + _ELSEWHERE),
    (r"\blicen[cs]e\b[^?]*\bgmrs\b|\bgmrs\b[^?]*\blicen[cs]e\b",
     "GMRS needs a license in the US, but no exam: apply online with the FCC (their licensing system), and it covers "
     "you and your immediate family for 10 years, under one call sign you say when you transmit. FRS radios, CB and "
     "listening need no license. " + _ELSEWHERE),
    (r"\b(?:what|which|first)\b[^?]*\bham radio\b[^?]*\b(?:buy|get|start)\b|\b(?:buy|get)\b[^?]*\bfirst ham radio\b|\bbest (?:first |beginner )?ham radio\b",
     "A first ham radio: a dual-band (2 m and 70 cm) handheld reaches local repeaters and friends, and the cheap ones "
     "are fine to start, with a better antenna than the one in the box (the biggest single improvement) and a "
     "programming cable. Next, a 50-watt dual-band mobile radio with an outside antenna, at home or in the truck, "
     "reaches much farther. HF for long distance comes after the General license. Study for the license before you "
     "buy, and transmit only once you have your call sign."),
    (r"\bhow far\b[^?]*\b(?:handheld|walkie[- ]?talkies?|hand ?held radios?|two[- ]way radios?|frs|gmrs)\b",
     "A handheld radio's reach is about line of sight: 1 to 3 miles over flat ground with trees and buildings, 5 or "
     "more from a hilltop to the valley, and 20 to 50 through a repeater on a high hill. The box's \"35 miles\" "
     "is mountain to mountain. Height beats power: a radio held higher, or a better antenna, gains more than more "
     "watts. Hills, buildings and metal (inside a vehicle) cut it sharply."),
    (r"\b(?:improve|increase|boost|extend|better)\b[^?]*\b(?:walkie[- ]?talkies?|handheld|two[- ]way radios?|frs|gmrs|radio)'?s? range\b",
     "Improving a walkie-talkie's range: get high (a hill, a second floor, a roof), step out of the vehicle or building, "
     "hold the antenna straight up and away from your body, use fresh batteries and the high-power setting, and pick a "
     "spot where you can see toward the other person. On GMRS, a better or longer antenna, an outdoor base antenna, "
     "or a repeater does the most. " + _LINES),
    (r"\bdipole\b[^?]*\b(?:long|length|size|cut)\b|\b(?:long|length)\b[^?]*\bdipole\b",
     "A dipole's length: total length in feet = 468 ÷ the frequency in MHz, half on each side of the center. About "
     "65 ft for 7.2 MHz (40 m), 33 ft for 14.2 MHz (20 m), 16 ft for 28.4 MHz (10 m). Cut it a little long, raise it, "
     "check the SWR and trim both ends equally: SWR lowest above the band means it's too short, below means too long."),
    (r"\b(?:make|build|put up|string)\b[^?]*\bdipole\b|\bdipole antenna\b",
     "A dipole antenna: two equal lengths of wire, fed in the middle by coax (center conductor to one wire, shield to "
     "the other, through a center insulator or a 1:1 balun), with insulators and rope at the far ends. Total length "
     "in feet is about 468 ÷ the frequency in MHz. Hang it as high and straight as you can (a flat line or an "
     "inverted V from one mast), then tune it with an SWR meter. " + _LINES),
    (r"\bj[- ]?pole\b",
     "A J-pole antenna: a half-wave vertical fed by a quarter-wave matching section, made from copper pipe or 300-ohm "
     "ladder line, for 2 m about 57 in for the long element and 19 in for the short one, with the coax tapped about "
     "2 in up from the bottom. Slide the tap and trim the top to bring the SWR down at 146 MHz. Mount it as high as "
     "you can on a non-metal or grounded mast. " + _LINES),
    (r"\b(?:check|test|measure|read)\w*\b[^?]*\bswr\b",
     "Checking SWR: put an SWR meter (or an antenna analyzer) in the coax between the radio and the antenna, set the "
     "radio to low power, and key up briefly in the middle and at both ends of the band, reading each. Lowest at the "
     "top of the band means the antenna's too short; at the bottom, too long. Adjust and check again. Never transmit "
     "with no antenna connected."),
    (r"\bswr\b|\bstanding wave ratio\b",
     "SWR (standing wave ratio) says how well the antenna matches the radio: 1:1 is perfect, under 1.5:1 good, under 2:1 "
     "fine. Above about 3:1, much of the power bounces back into the radio and can damage it, so don't transmit "
     "until it's fixed (the antenna's length, a bad connector or a broken coax)."),
    (r"\bground\w*\b[^?]*\b(?:antenna|mast|tower)s?\b|\blightning\b[^?]*\b(?:antenna|radio|mast)s?\b",
     "Grounding a radio antenna: run heavy copper wire (6 AWG or bigger) from the mast to an 8 ft ground rod at its "
     "base, put a coax lightning arrestor where the cable enters the house (grounded to the same rod), and bond that "
     "rod to the house's electrical ground (codes require it, so stray current has one path). Disconnect the coax "
     "when storms come. An electrician if you're unsure about the bond. " + _LINES),
    (r"\bwhat(?:'s| is| are)\b[^?]*\brepeaters?\b|\bhow (?:do|does) (?:a )?repeaters? work\b|\buse (?:a )?repeater\b",
     "A repeater is a radio station on a high hill or tower that hears you on one frequency and re-sends you on another "
     "at more power, so handhelds reach 20 to 50 miles. To use one, set your radio to its output frequency, its offset "
     "(usually 600 kHz on 2 m, 5 MHz on 70 cm) and its access tone (CTCSS); a local radio club lists theirs. Listen "
     "first, then give your call sign. Ham repeaters need a license; GMRS repeaters, a GMRS license and the owner's OK."),
    (r"\bprogram\w*\b[^?]*\b(?:baofeng|uv-?5r|handheld|ham radio|two[- ]way radio)\b|\bchirp software\b",
     "Programming a handheld (a Baofeng or the like): easiest with free CHIRP software and a programming cable. Read "
     "the radio first and save that file, add each channel's frequency, offset, direction and tone, then write it back. "
     "By the keypad: put it in frequency (VFO) mode, type the frequency, then set the menu's offset, shift direction "
     "and transmit tone, and save it to a channel. Many cheap radios can transmit outside the ham bands: only "
     "transmit where your license allows (those radios aren't legal for FRS or GMRS)."),
    (r"\bcb\b[^?]*\b(?:emergency|channel 9)\b|\bemergency channel\b[^?]*\bcb\b",
     "CB's emergency channel is 9, kept for emergencies and travelers needing help; channel 19 is the highway channel, "
     "where truckers talk and will often relay help. CB needs no license in the US (4 watts on AM). In an emergency, "
     "say where you are first."),
    (r"\bhow far\b[^?]*\bcb\b|\bcb\b[^?]*\b(?:range|reach)\b",
     "A CB's reach: about 3 to 20 miles from a vehicle or base with a good antenna, 1 to 5 from a handheld, depending "
     "on terrain and the antenna more than anything. On some days the signal skips off the sky hundreds of miles, "
     "which is luck, not reliable."),
    (r"\b(?:best|which|what)\b[^?]*\bcb antenna\b|\bantenna\b[^?]*\bfor (?:a |my )?cb\b",
     "A CB antenna: the longest you can mount works best. A 102 in steel whip (a full quarter wave) center-mounted on "
     "the roof or bumper is the classic; a 4 to 5 ft fiberglass antenna is the practical one. Mount it high, with a "
     "good ground to the vehicle's metal, and tune the SWR with a meter. " + _LINES),
    (r"\b73\b[^?]*\b(?:radio|mean)\w*\b",
     "73 on the radio means \"best regards,\" said at the end of a contact. Others: 88 is love and kisses, QSL is "
     "\"received\" or a confirmation card, QTH your location, QRZ \"who's calling me?\" and CQ a call to anyone."),
    (r"\bphonetic alphabet\b|\bnato alphabet\b",
     "The phonetic alphabet: Alfa, Bravo, Charlie, Delta, Echo, Foxtrot, Golf, Hotel, India, Juliett, Kilo, Lima, "
     "Mike, November, Oscar, Papa, Quebec, Romeo, Sierra, Tango, Uniform, Victor, Whiskey, X-ray, Yankee, Zulu. Numbers "
     "are said plainly (\"niner\" for 9). Spell call signs, names and addresses with it so letters aren't misheard."),
    (r"^(?![^?]*\blicen[cs]e\b)[^?]*(?:\b(?:talk|speak|transmit)\b[^?]*\bham radio\b|\bham radio\b[^?]*\betiquette\b)",
     "Talking on a ham radio: listen first to be sure the frequency's free, then say \"[your call sign] listening\" "
     "or, to someone, \"[their call], this is [yours].\" Key the mic, wait a second, speak across it, not into it, and "
     "release. Say your call sign at least every 10 minutes and at the end. No music, profanity, coded talk or "
     "business. Keep it short on repeaters so others can get in, and pause between turns for anyone with an emergency."),
    (r"\bsimplex\b",
     "Simplex is radio to radio on one frequency, no repeater in between: shorter range, but it works when repeaters "
     "are down. The US national simplex calling frequencies are 146.520 MHz on 2 m and 446.000 MHz on 70 cm."),
    (r"\bset(?:ting)? up\b[^?]*\bweather radio\b|\bweather radio\b[^?]*\bset ?up\b|\bsame code\b",
     "Setting up a weather radio: put batteries in for backup, find the channel that comes in clearest (it scans the "
     "seven), and enter your county's SAME code (the National Weather Service lists them by county) so it alarms only "
     "for you; add neighbouring counties storms come from. Choose alarm, voice or light, and leave it on standby in "
     "the bedroom. It sounds a test most Wednesdays, which shows it works."),
    (r"\bwhat(?:'s| is)\b[^?]*\bweather radio\b|\bnoaa weather radio\b",
     "A NOAA weather radio receives the National Weather Service's broadcast, 24 hours a day, on one of seven "
     "frequencies from 162.400 to 162.550 MHz, and sounds an alarm for warnings even when it's on standby. Get one "
     "with SAME coding, so it alarms only for your county, and battery backup. It works when the power, internet and "
     "phones don't. (US; Canada's is Weatheradio.)"),
    (r"\bcrystal radio\b|\bfoxhole radio\b",
     "A crystal radio needs no battery: a long wire antenna (50 to 100 ft, high and insulated), a ground wire to a "
     "rod or a cold-water pipe, a coil (wire wound around a tube) with a slider or a variable capacitor to tune, a "
     "germanium diode (1N34A) and a high-impedance crystal earpiece. It plays strong AM stations. Disconnect the "
     "antenna in a storm. " + _LINES),
    (r"\b(?:listen\w*|get|hear)\b[^?]*\bshort ?wave\b",
     "Listening to shortwave: a shortwave receiver (one with SSB hears hams too) and a long wire strung outside do "
     "much better than the built-in antenna. Lower frequencies (under 10 MHz) come in at night, higher ones by day. "
     "International broadcasters, hams, aviation weather and time signals (WWV on 5, 10 and 15 MHz) are out there; "
     "schedules are online. Listening needs no license."),
    (r"\bfrequenc\w*\b[^?]*\b(?:monitor|listen to)\b[^?]*\bemergenc\w*\b|\bemergency frequenc\w*\b",
     "Frequencies to monitor in an emergency (US): NOAA weather radio (162.400 to 162.550 MHz); your local AM news "
     "station; ham 146.520 MHz simplex and your county's emergency (ARES) repeater; CB channels 9 and 19; FRS/GMRS "
     "channels 1 and 3 (many neighbourhood plans use 3); marine VHF 16 near water; and your county's police and fire "
     "on a scanner. Write them down on paper, by the radios."),
    (r"\bcommunicat\w* plan\b|\b(?:family|emergency) (?:contact|comms?) plan\b",
     "A family communication plan: one out-of-area contact everyone calls or texts (long distance often works when "
     "local lines jam; texts get through when calls don't), two meeting places (near home, and outside the "
     "neighbourhood), and radio channels and times agreed (say FRS channel 3 at the top of each hour for 5 minutes). "
     "Write it on a wallet card for each person with the numbers, since phones die. Practice it twice a year."),
    (r"\blearn\w*\b[^?]*\bmorse\b",
     "Learning Morse code: by sound, never from a chart of dots and dashes. The Koch method: start with two letters at "
     "full speed (about 20 words a minute), add one when you copy 90%, with wide spaces (Farnsworth) between "
     "letters. Ten or fifteen minutes a day beats an hour on Sunday. Free apps and sites send practice; a local "
     "radio club's code class helps."),
    (r"\b(?:send|key|tap)\w*\b[^?]*\bmorse\b",
     "Sending Morse code: a dah is three dits long, the gap inside a letter one dit, between letters three, between "
     "words seven. Use a straight key (up-down) or paddles with a keyer. Send a little slower than you can receive, "
     "evenly; spacing matters more than speed. SOS is ...---... sent as one. On ham bands it needs a license; with a "
     "flashlight, mirror or whistle, anyone can."),
    (r"\bwinlink\b",
     "Winlink is email over ham radio: messages go by radio to a gateway station that passes them to the internet, "
     "so you can send and receive email with no internet where you are, over HF (hundreds of miles) or VHF (local). "
     "It's used by emergency services and ARES. It needs a ham license, Winlink Express or similar software, and a "
     "sound card interface or packet modem between computer and radio."),
    (r"\bpower\w*\b[^?]*\b(?:ham |cb |two[- ]way )?radios?\b[^?]*\b(?:off[- ]grid|battery|solar)\b",
     "Powering a radio off-grid: mobile radios run on 12 volts (13.8 nominal), so a deep-cycle or LiFePO4 battery does "
     "it, with a fuse in both leads at the battery, charged by a solar panel through a charge controller. A 100 amp-hour "
     "battery runs a 50-watt radio mostly listening for days. Handhelds charge from USB or 12 V; keep a spare battery "
     "pack, or an AA battery case for each. Lithium batteries are charged only with a charger made for them."),
    (r"\b2 ?(?:meter|metre|m) band\b|\btwo[- ]meter band\b",
     "The 2-meter band is 144 to 148 MHz in the US, open to Technician hams: most local FM talk and repeaters live "
     "there, line of sight, handheld to handheld a few miles, through repeaters much farther. 146.520 MHz is the "
     "national simplex calling frequency. Its neighbour, 70 cm (420 to 450 MHz), works much the same."),
    (r"\bham\b[^?]*\bwithout (?:a )?licen[cs]e\b|\bwithout (?:a )?licen[cs]e\b[^?]*\bham\b",
     "Without a license, anyone may listen to ham radio, but transmitting on ham bands needs one, with one exception: "
     "in a real life-or-death emergency, when no other way works, anyone may use any radio to call for help. For "
     "everyday talk without a license: FRS radios and CB. " + _ELSEWHERE),
    (r"\baprs\b",
     "APRS (Automatic Packet Reporting System) is ham radio's digital network for positions, short messages and "
     "weather: a radio sends a short packet (in the US on 144.390 MHz), relayed by digipeaters and gated to the "
     "internet, where it shows on public maps. Handy for tracking a vehicle or hiker over radio. It needs a license."),
    (r"\bsatellite (?:messenger|communicator)\b|\bpersonal locator beacon\b",
     "A satellite messenger sends texts and an SOS by satellite where there's no cell signal; it needs a clear view of "
     "the sky and (for two-way messages) a subscription, and pairs with your phone for typing. The SOS goes to a rescue "
     "coordination center with your position. A personal locator beacon (PLB) is SOS-only, no subscription; register "
     "it. Charge it, test a message before you leave, and keep it on you, not in the pack. Newer phones also text "
     "emergency services by satellite."),
    (r"\bcell (?:signal )?booster\b|\bsignal booster\b",
     "Making a cell booster work: it only boosts a signal that's there. Put the outside antenna as high as you can, "
     "pointed at the nearest tower (find the strongest spot with your phone's field-test reading), keep the cable "
     "short, and set the inside antenna far from it, ideally 20 ft or more apart vertically, or it feeds back and "
     "shuts down. Register a consumer booster with your carrier (US rules ask it)."),
    (r"\bcell (?:signal|service|reception)\b[^?]*\b(?:remote|rural|weak|woods|country)\b|\b(?:get|improve)\b[^?]*\bcell (?:signal|service)\b",
     "Getting a cell signal in a remote area: go higher and outdoors, and face toward the nearest tower (map apps show "
     "them). Text instead of calling: a text gets through on one bar that drops a call. Use Wi-Fi calling where "
     "there's internet. A booster with an outside antenna helps if there's a weak signal to work with. Many newer "
     "phones can text emergency services by satellite with no signal at all."),
)

# keeping clean and keeping disease out when the water or the toilet doesn't run (a sanitation sweep, 2026-12-12:
# 27 of 40 went to the model; a "water tank" stays out, since it can be the aquaponics fish tank). Bleach is plain
# unscented household bleach (6 to 8.25%), never mixed with ammonia,
# vinegar or other cleaners (`_BLEACH`). Lice and scabies stay health questions, not here.
_BLEACH = ("Plain unscented bleach only, and never mix it with ammonia, vinegar or other cleaners: the fumes are "
           "poisonous.")
SANITATION = (
    # an eighty-second mixed day (2026-12-15): sanitation and drains, each went to the model
    (r"\burine (?:diverter|separator|hose|tube|line|pipe)s?\b[^?]*\b(?:clog\w*|block\w*|slow|crust\w*|scal\w*|"
     r"smells?|stinks?|backed up|backing up)\b",
     "A clogged urine diverter: urine salts crust the hose and trap. Pour a cup of white vinegar or a citric acid "
     "solution down it, let it sit an hour, then rinse with hot water; a bottle brush or a length of flexible tubing "
     "clears the hose. A weekly splash of vinegar keeps it clear, and a short, steep hose with no tight bends crusts "
     "least. The same buildup is what makes it smell."),
    (r"\b(?:sawdust (?:bucket|bin|pail|barrel)|cover material)\b[^?]*\b(?:empty|ran out|run out|out|gone|low)\b|"
     r"\b(?:out of|ran out of|run out of|no more) (?:sawdust|cover material)\b[^?]*\b(?:toilet|bucket|outhouse|privy)\b",
     "Out of cover material for the toilet: any dry carbon works: shredded dry leaves, peat moss or coco coir, wood "
     "shavings, pine pellets (they crumble when wet), chopped straw, or shredded cardboard and paper. Get sawdust from "
     "a sawmill or a woodworker, untreated wood only (no plywood, treated lumber or MDF), and keep a covered bin of it "
     "beside the toilet."),
    (r"\b(?:composting toilet|compost toilet|bucket toilet|sawdust toilet|outhouse|privy)s?\b[^?]*\b(?:flies|fly|gnats?|maggots?)\b",
     "Flies in a composting toilet come for waste that isn't covered: bury every deposit fully under sawdust, keep "
     "the lid shut, and screen the vent with fine mesh. A sticky trap inside catches the rest; empty it more often in "
     "summer. Gnats mean it's too wet: more cover and a dry handful of coir."),
    (r"\b(?:composting toilet|compost toilet|bucket toilet|sawdust toilet)s?\b[^?]*\b(?:too wet|wet|soggy|soupy|liquid|sloppy|runny)\b",
     "A composting toilet that's too wet: it needs more carbon and less liquid. Add a good handful of sawdust or coco "
     "coir after each use, keep urine out of it if it can be separated, and run the vent fan if it has one. A bucket "
     "with liquid in the bottom: mix in dry peat or coir before emptying it into the compost bin."),
    (r"\bhumanure\b[^?]*\b(?:not|isn'?t|won'?t|never|doesn'?t)\b[^?]*\b(?:heat\w*|hot|warm\w*)\b|\bhumanure\b[^?]*\bcold\b",
     "A humanure pile that won't heat: it needs size (about a cubic yard), moisture like a wrung-out sponge, and a "
     "mix: toilet deposits with their sawdust, kitchen scraps and weeds, covered each time with straw or hay. Too dry, "
     "water it; too wet, more straw. In winter it waits until spring. A pile that never got hot still works, given "
     "the full extra year of aging before it's used."),
    (r"\b(?:grey ?water|gray ?water)\b[^?]*\b(?:clog\w*|block\w*|slow|backed up|backing up|plugged)\b",
     "A clogged greywater line: lint, hair and soap scum. Put a lint filter on the washer's hose (a mesh bag tied on "
     "the end), a hair catcher in the shower, and flush the line with a garden hose. Keep the outlets under mulch "
     "shields so soil and roots can't plug them, and replace the mulch in the basins each year as it fills."),
    (r"\b(?:grey ?water|gray ?water)\b[^?]*\b(?:smells?|stinks?|odou?r|rotten)\b",
     "Greywater smells when it sits: it goes septic in about a day. Send it straight to the plants with no tank, or "
     "empty and rinse the surge tank; keep the outlets under mulch so it soaks in, not pools; and keep kitchen-sink "
     "water with food bits out of it."),
    (r"\bemergency toilet\b|\b(?:toilet|sewer)\b[^?]*\b(?:doesn'?t|does not|won'?t|isn'?t|not) (?:work|flush)\w*\b|\b(?:human )?waste\b[^?]*\b(?:disaster|emergency|toilet (?:doesn'?t|won'?t|isn'?t))\b",
     "An emergency toilet: a 5-gallon bucket lined with two heavy trash bags, a seat or the old toilet seat on top. "
     "After each use, cover the waste with sawdust, kitty litter, peat or dry dirt, and keep a lid on. Pee in a "
     "separate container if you can (it's what makes the bucket smell and fill), poured away from water. Tie off a "
     "bag when it's a third full and store bagged waste sealed, away from water and the house, until it can be "
     "collected or buried 2 ft deep and 200 ft from any well or stream. Wash hands every time; disease spreads fast "
     "this way. Don't flush a toilet when the sewer's backed up."),
    (r"\b(?:bath|bathe|wash (?:up|myself))\b[^?]*\bwithout (?:running )?water\b|\bsponge bath\b|\bbucket bath\b",
     "A bath without running water: a basin of warm water and a washcloth: face first, then down, armpits, groin and "
     "feet last, rinsing with a second cloth or a cup of clean water. About a gallon does it. Wipes or a little rubbing "
     "alcohol on a cloth between washes. Wash hands with soap even when the rest waits."),
    (r"\bwash\w*\b[^?]*\bhair\b[^?]*\bwithout (?:running )?water\b|\b(?:no[- ]water|dry) shampoo\b",
     "Washing hair without running water: lean over a basin and pour a pitcher of warm water over it, a little "
     "shampoo, then rinse with a second pitcher, a gallon or two in all. Dry shampoo between: cornstarch or "
     "arrowroot (with a little cocoa for dark hair) worked into the roots and brushed out."),
    (r"\bhand ?washing station\b|\btippy[- ]?tap\b|\bwash\w* (?:my )?hands\b[^?]*\bwithout (?:running )?water\b",
     "A handwashing station (a tippy tap): a jug with a small hole near the cap hangs from a stick on two posts; a "
     "string from the jug's handle to a foot pedal tips it, so you wash without touching it. A cooler or jug with a "
     "spigot on a table works too, with soap on a string and a bucket below. Wash 20 seconds with soap; soap and water "
     "beat sanitizer, especially on dirty hands."),
    (r"\b(?:make|homemade)\b[^?]*\bhand sanitizer\b",
     "Hand sanitizer (the World Health Organization's simple way): 2/3 cup 99% isopropyl rubbing alcohol and 1/3 cup "
     "aloe vera gel. It must end up at least 60% alcohol to work, so don't use 70% alcohol or add water. Label it and "
     "keep it away from children and flames. Soap and water are better whenever you have them."),
    (r"\b(?:three|3)[- ](?:bucket|basin|tub|sink)s?\b|\bdish\w*\b[^?]*\bwithout (?:running )?water\b|\bwash\w* dishes\b[^?]*\b(?:camp\w*|off[- ]grid|no water)\b",
     "Dishes without running water, the three-bucket way: scrape plates clean first. Bucket 1, hot soapy water to "
     "wash; bucket 2, clean water to rinse; bucket 3, sanitizing water (1 tablespoon plain unscented bleach per "
     "gallon of cool water, a minute's soak). Air dry; no towel. Wash cleanest to dirtiest, and dump the grey water "
     "away from any well or stream. " + _BLEACH),
    (r"\bsaniti[sz]\w*\b[^?]*\bdishes\b[^?]*\bbleach\b|\bbleach\b[^?]*\bdishes\b",
     "Sanitizing dishes with bleach: wash and rinse first (bleach doesn't work on dirty dishes), then soak them a "
     "minute in 1 tablespoon of plain unscented bleach per gallon of cool water (hot water drives it off). Air dry; "
     "don't rinse or towel. Make the solution fresh each day. " + _BLEACH),
    (r"\b(?:make|homemade|mix)\b[^?]*\b(?:disinfectant|bleach) (?:spray|solution|cleaner)\b",
     "A disinfecting spray: 4 teaspoons of plain unscented bleach in a quart of water (1/3 cup per gallon), mixed "
     "fresh each day, since it weakens. Clean the surface first, spray it, leave it wet a minute, then wipe. Label the "
     "bottle. " + _BLEACH),
    (r"\bgarbage\b|\btrash\b[^?]*\b(?:off[- ]grid|rural|country|no pickup)\b|\brubbish\b",
     "Garbage off-grid: shrink it first: food scraps to compost or chickens, paper and cardboard to compost or kindling, "
     "metal and glass rinsed for the recycling run, so what's left is mostly plastic. Keep that in a lidded metal can "
     "away from animals, and haul it to the county transfer station; many rural counties run one. Burning trash is "
     "banned in many places (ask \"how do I burn trash safely?\")."),
    (r"\bburn\w*\b[^?]*\b(?:trash|garbage|rubbish)\b|\bburn barrel\b",
     "Burning trash: check first: many states and counties ban burning household trash, and most ban it during fire "
     "danger. Where it's allowed, burn only paper, cardboard and untreated wood, never plastic, foam, treated wood, "
     "rubber or batteries (the smoke is toxic). Use a burn barrel with a screen lid, 50 ft from buildings, on a calm "
     "day, with water and a shovel at hand, and stay with it until it's out cold."),
    (r"\b(?:dispose|get rid|bury|burial)\w*\b[^?]*\bdead (?:animals?|livestock|chickens?|goats?|sheep|pigs?|cows?|deer|carcass\w*)\b|\bcarcass\w*\b[^?]*\b(?:dispose|bury|get rid)\w*\b",
     "A dead animal: wear gloves. Bury it at least 3 ft deep (4 for big animals), away from wells, streams and wet "
     "ground, covered well so dogs and coyotes don't dig; a layer of lime under the soil helps. Or compost it in a big "
     "pile of wood chips or sawdust, or call a rendering service for cattle and horses. States regulate disposal. An "
     "animal that died suddenly or of something unknown: call your vet before you move it; some diseases must be "
     "reported, and some (anthrax, rabies) are dangerous to handle."),
    (r"\b(?:keep|get rid of|control|reduce|stop)\b[^?]*\bflies\b|\bflies\b[^?]*\b(?:around|house|barn|yard|manure)\b",
     "Keeping flies down: take away where they breed: clean up manure and wet bedding at least weekly (they hatch in "
     "about a week), cover the compost and garbage, and fix leaks that keep ground wet. Screens on doors and windows, "
     "fly traps and sticky strips in the barn, fly predators (tiny wasps, bought) for livestock, and a fan where "
     "people sit outside."),
    (r"\bfly traps?\b|\b(?:make|homemade)\b[^?]*\btrap\b[^?]*\bflies\b",
     "A fly trap: cut the top off a plastic bottle, set it upside down in the bottom like a funnel, and bait it with "
     "a little water and sugar, vinegar and a drop of dish soap, or a bit of meat or fish for barn flies. Flies go in "
     "and can't find the way out. Hang it away from where people sit, since it stinks; empty it weekly."),
    (r"\b(?:reusable |cloth )(?:menstrual |period )?pads?\b|\bmenstrual pads?\b",
     "Reusable menstrual pads: two layers of absorbent cotton (flannel or old towel) with a leak-proof layer (PUL or "
     "fleece) on the bottom, sewn into a pad shape with wings that snap under. Rinse in cold water right after (hot sets "
     "blood), soak in cold water, then wash with the laundry and dry in the sun. Change every few hours, like any pad."),
    (r"\bcloth diapers?\b",
     "Washing cloth diapers by hand: knock solids into the toilet or bucket toilet, then keep them in a lidded pail "
     "(dry, or with water and a little baking soda). Every 2 days: rinse in cold water, wash in hot water with "
     "detergent, agitating well (a plunger in a bucket works as a washer), rinse twice until no soap is left, and dry "
     "in the sun, which bleaches stains and kills germs. No fabric softener; it stops them absorbing."),
    (r"\b(?:keep|stay)\w* clean\b[^?]*\b(?:camp\w*|backpack\w*|trail|woods)\b|\bhygiene\b[^?]*\bcamp\w*\b",
     "Keeping clean while camping: wash hands before food and after the toilet (a little soap and water, or "
     "sanitizer); a wipe-down with a cloth and a little water each evening; clean, dry socks every day; brush teeth "
     "and spit away from camp. Wash yourself and dishes 200 ft from lakes and streams with biodegradable soap, "
     "scattering the water, and dig a cat hole for the toilet."),
    (r"\bstor\w*\b[^?]*\b(?:drinking )?water\b[^?]*\b(?:safe\w*|drink\w*|emergenc\w*)\b|\bwater storage\b[^?]*\b(?:drink\w*|safe)\b",
     "Storing drinking water: a gallon per person per day, two weeks' worth if you can. Use food-grade containers "
     "(water jugs, new food-grade barrels, bottles), never milk jugs (they break down) or anything that held "
     "chemicals. Fill from a safe tap; city water keeps as is, well water gets 1/8 teaspoon plain unscented bleach per "
     "gallon. Seal, date, keep cool and dark and off concrete, and replace every 6 months."),
)

WINTER = (
    # a propane tank in the cold (a mixed sweep, 2026-12-14); solar batteries flat by morning (a seventh)
    # a thirty-fourth mixed sweep (2026-12-14): wood stove and firewood troubles said as they are, each went to the model
    # a sixty-eighth mixed sweep, 2026-12-15: the wood stove and winter heating said as they are
    (r"\b(?:back|far|end|upstairs|other) (?:rooms?|bedrooms?)\b[^?]*\b(?:are |is |stay |stays )?(?:cold|freezing|chilly)\b|\b(?:house|cabin)\b[^?]*\bcold in the (?:back|far|other) rooms?\b",
     "Back rooms cold with a wood stove: heat doesn't travel around corners. A small fan on the floor in the "
     "cold room's doorway, blowing cold air low toward the stove, works better than blowing warm air out; a "
     "stove-top fan spreads heat in the stove's room. Leave doors open, seal drafts in those rooms, and close "
     "off a room you don't use. For good, a stove in the middle of the house, or a ceiling fan on low in "
     "reverse."),
    (r"\b(?:firebox|fire box|fire ?bricks?|wood ?stove)\b[^?]*\b(?:is |are |got |has a )?crack(?:ed|s)?\b(?![^?]*\b(?:glass|window)\b)|\bcrack(?:ed)? (?:firebox|fire brick|firebrick)\b",
     "A cracked firebox: first, which part. Cracked firebricks are normal wear: they're loose liners, so swap "
     "in new ones (same size, from a stove shop) when a crack opens wide or a piece falls out. A crack in the "
     "steel or cast iron body itself lets air and sparks in and can't be trusted: stop using the stove until a "
     "stove shop looks at it. Cast iron can sometimes be repaired with furnace cement or brazing; welded steel "
     "needs a welder."),
    (r"\b(?:wood ?stove|woodstove|wood burner)\b[^?]*\b(?:is |running |getting )?(?:too hot|overfir\w*|red hot|glowing)\b|\boverfir\w*\b",
     "A wood stove running too hot (overfiring): close the air control all the way and leave the door shut; "
     "don't open it and never throw water in. Overfiring warps parts and can start a chimney fire. Watch a "
     "stove thermometer: about 400 to 700 F on the stove top is normal, much over 800 F is too hot. Causes: too"
     " much small, dry wood at once, the air left open, a leaky door gasket. If the stovepipe or chimney is "
     "roaring or glowing, that's a chimney fire: get everyone out and call your emergency number."),
    (r"\bpropane tank\b[^?]*\b(?:is |getting |running )?(?:low|almost empty|nearly empty|empty)\b|\b(?:low on|running out of|almost out of) propane\b",
     "A propane tank running low: call for a fill before it's under 20 to 30% (that gauge on top reads "
     "percent), since delivery can take days in winter and an empty tank means a leak check before relighting. "
     "Turn the thermostat down a few degrees to stretch it. A small tank or a full exchange cylinder can bridge"
     " it for a stove or heater. If you smell gas, leave the house and call the gas company from outside."),
    (r"\bbaseboard (?:heater|heat)s?\b[^?]*\b(?:isn'?t|not|won'?t|stopped|quit) (?:working|heating|coming on|turning on|getting hot)\b",
     "A baseboard heater not working: check the breaker (240-volt heaters have a double breaker), then the "
     "thermostat (turn it all the way up and listen for a click). Wall thermostats fail often and are cheap to "
     "replace. A heater that clicks on but stays cold may have a tripped high-limit or a burned-out element. "
     "Turn the breaker off before taking any cover off, and test the wires dead with a tester. Keep furniture "
     "and curtains a few inches off it."),
    (r"\bfloors?\b[^?]*\b(?:is |are |always |so )?(?:cold|freezing|ice cold)\b",
     "Cold floors: the cold is coming from below. Insulate under the floor (unfaced batts or rigid foam between"
     " the joists from the crawlspace or basement, held up with wire or strapping), seal gaps around pipes and "
     "the rim joist with foam, and close crawlspace vents in winter. Rugs help right away. A crawlspace with a "
     "dirt floor needs a plastic vapor barrier too."),
    (r"\bpellet stove\b[^?]*\b(?:keeps? |is )?(?:jamming|jammed|clogging|clogged|getting stuck)\b|\bpellets?\b[^?]*\b(?:jamming|jammed)\b[^?]*\b(?:auger|stove|hopper)\b",
     "A pellet stove jamming: usually the pellets. Long pellets, fines (dust) and wet or swollen pellets bridge"
     " in the hopper or jam the auger. Unplug it, empty the hopper, vacuum the fines from the hopper and auger "
     "tube, and clear the jam by hand. Use good pellets (low fines, stored dry), shake out the bag's dust, and "
     "clean the burn pot and ash every day or two. An auger that hums but won't turn after that needs a stove "
     "tech."),
    (r"\b(?:outdoor )?wood boiler\b[^?]*\b(?:is )?(?:smok\w*|smoky)\b|\boutdoor (?:wood )?(?:furnace|boiler)\b[^?]*\bsmok\w*\b",
     "An outdoor wood boiler smoking a lot: it's burning wet wood, damping down too long, or loaded too full in"
     " mild weather. Burn wood seasoned under 20% moisture, load less and more often when it's warm out, keep "
     "the stack taller than nearby roofs, and clean the firebox and heat exchanger. Smoldering makes the most "
     "smoke, and smoke drifting onto neighbors is what gets them regulated."),
    (r"\b(?:firewood|wood|logs?|splits?)\b[^?]*\b(?:is |are )?too long (?:for|to fit)\b",
     "Firewood too long for the stove: cut it to about 3 in shorter than the firebox so it fits with room to "
     "load. Measure the firebox, mark your chainsaw bar or use a stick for a length guide, and cut the rest of "
     "the pile to that. For pieces now, buck them on a sawbuck; most stoves take 16 in, small ones 12 to 14."),
    (r"\b(?:fire|wood ?stove|stove|fireplace)\b[^?]*\b(?:won'?t|will not|doesn'?t|can'?t) (?:stay lit|keep going|stay going)\b|"
     r"\bfire (?:keeps|is) (?:dying|going out)\b(?![^?]*\bovernight\b)",
     "A fire that won't stay lit: wet wood first (it should be under 20% on a meter, cracked at the ends, and sound "
     "hollow knocked together). Then air: open the stove's air control fully until it's going, and the damper. "
     "Build it with more small stuff: paper, a good handful of finger-thin kindling, then wrist-thick, then splits, "
     "loosely so air gets through, and add bigger wood only once the small is burning hard. A cold flue pulls badly: "
     "warm it with a twist of burning paper held up in the pipe first."),
    (r"\b(?:chimney|flue|stove|wood ?stove|fireplace)\b[^?]*\b(?:draft\w* (?:poorly|badly)|won'?t draft|doesn'?t draft|"
     r"poor draft|bad draft|no draft|isn'?t drafting)\b",
     "A chimney drafting poorly: a cold flue (warm it with burning paper up the pipe), a tight house (crack a window "
     "near the stove when lighting, or an outside air kit), or a blocked flue: creosote, a bird's nest or a clogged "
     "cap screen, so have it swept and inspected. A chimney too short (at least 3 ft above the roof and 2 ft "
     "higher than anything within 10 ft), or one on an outside wall that stays cold, pulls poorly too. Smoke in the "
     "house you can't clear: open windows, let it burn down, and carbon monoxide alarms on every floor."),
    (r"\bfireplace\b[^?]*\b(?:drafty|cold air|letting (?:in )?cold|draft coming)\b",
     "A drafty fireplace: close the damper whenever there's no fire (check it seals: hold a lit incense stick up to "
     "it). A damper that won't seal: a top-sealing damper at the chimney cap, or an inflatable chimney balloon in "
     "the flue (always take it out before a fire). Glass doors cut it too. An unused fireplace: an insulated cover, "
     "or a wood or pellet insert, which turns it into real heat instead of a hole in the house."),
    (r"\b(?:wood ?stove|wood burning stove|fireplace|chimney)\b[^?]*\b(?:smells?|stinks?)\b(?![^?]*\b(?:gas|propane|rotten eggs?)\b)",
     "A wood stove that smells: the first fires in a new stove burn off its paint (open windows, a few hot fires, "
     "it passes). A smoky or tarry smell when it isn't lit, especially in summer or humid weather, is creosote in "
     "the chimney, so have it swept; a cap stops rain making it worse. Dust burning on the stove top and pets' hair "
     "smell too. Smoke smell while it burns is a draft problem. A rotten egg smell is gas, not the stove: get out "
     "and call from outside."),
    (r"\bpellet stove\b[^?]*\b(?:won'?t|will not|doesn'?t|isn'?t) (?:light|ignite|start|come on)\b",
     "A pellet stove that won't light: the hopper's pellets and lid shut (a switch there stops it), the burn pot "
     "scraped clean of ash and clinkers so the igniter's air holes are open, and the ash pan in place. Then dry "
     "pellets (damp ones swell and crumble), the door gasket sealing, and power to it. It may run through a cycle "
     "and lock out after a failed start: let it reset per the manual. Still nothing: the igniter or the feed auger, "
     "a dealer's repair."),
    (r"\bpellet stove\b[^?]*\b(?:keeps? |is )?(?:shut\w* (?:off|down)|turn\w* off|going out|cuts? out)\b",
     "A pellet stove shutting off: most often dirty. Clean the burn pot, the heat exchanger tubes (the rod or "
     "scraper), the ash traps and the exhaust vent, since a vacuum switch shuts it off when the air won't flow. "
     "Then the pellets: wet or poor ones with lots of fines bridge in the hopper or clog the pot. A low hopper and "
     "a tripped high-limit switch (it overheated: let it cool, find why) do too. A clogged vent can leak carbon "
     "monoxide: an alarm near it."),
    (r"\bdamper\b[^?]*\b(?:stuck|won'?t (?:open|close|move|budge)|jammed|seized)\b",
     "A stuck damper: the stove or fireplace cold. Often it's rust or creosote: work the handle back and forth "
     "gently, a little penetrating oil on the pivot where you can reach it, and a light tap with a rubber mallet. "
     "Look up with a flashlight for a fallen brick or a nest. Don't force it hard: a broken damper plate can fall "
     "shut. If it won't open, never light a fire: a chimney sweep can free it or fit a new one."),
    (r"\bstove ?pipe\b[^?]*\b(?:rust\w*|corrod\w*|holes?|thin|flaking)\b",
     "A rusty stove pipe: surface rust on the outside, wire brush and stove paint. Rust from inside, flaking, thin "
     "spots, holes, or a pipe that's been through a chimney fire: replace it before the next fire, since single-wall "
     "pipe is cheap and a hole lets smoke and sparks out. Rust usually means condensation from cool fires and "
     "wet wood, or rain down the chimney: a cap, and hotter, drier fires."),
    (r"\b(?:wood|rounds?|logs?|firewood|oak|elm)\b[^?]*\b(?:(?:won'?t|doesn'?t|will not|can'?t get it to)|is too (?:wet|green|stringy|tough) to) split\b(?![^?]*\bsplitter\b)",
     "Wood that won't split: split it frozen (it pops apart in the cold) or well seasoned, not green and wet. Read the "
     "round: aim at the checks (cracks) on the end, and split from the edge in, taking slabs off the sides rather "
     "than the middle. Knots, crotches and stringy woods (elm, sweetgum) fight back: a wedge driven into a check, then "
     "a second, or noodle it with a chainsaw. A maul, not an axe, and safety glasses and boots."),
    (r"\b(?:maul|axe|ax|wedge)\b[^?]*\b(?:stuck|wedged|jammed)\b",
     "A maul stuck in a round: don't pound the handle or the head with a sledge. Drive a wedge into the crack "
     "beside it, or a second one, until it lets go, or roll the round over and split it from the other side. Never "
     "lift the round on the maul and slam it down overhead. Next time, go for a check on the end, and a maul with "
     "a wide wedge head sticks less than an axe."),
    (r"\b(?:fire ?wood|wood ?pile|logs?)\b[^?]*\b(?:moldy|mouldy|has mold|has mould|white fuzz|fungus)\b",
     "Moldy firewood: surface mold on wood that got wet is common and burns off; let it dry, bark side up, in the "
     "sun and wind, then burn it outside the house's air (carry it straight to the stove). Bring in only a day or "
     "two's worth at a time. Soft, punky, crumbling wood is rotten, gives little heat and smokes: burn it outdoors "
     "or compost it. Stack it off the ground, top covered, sides open, so it doesn't happen again."),
    (r"\bchimney cap\b[^?]*\b(?:blew off|fell off|came off|missing|gone|broke\w*)\b",
     "A chimney cap that blew off: don't burn until it's back if you can help it, since rain will soak the flue and "
     "rust a metal liner, and birds and animals get in. Look in the yard for it; if it isn't damaged, a stainless "
     "replacement or the old one, screwed or clamped firmly. On a steep or high roof, or with no harness, that's a "
     "chimney sweep's or roofer's job."),
    (r"\b(?:wood ?stove|stove|stove ?pipe)\b[^?]*\b(?:rattl\w*|ticking|clanking|banging|popping)\b",
     "A wood stove rattling or ticking: ticking and pinging as it heats and cools is the metal expanding, and "
     "normal. A rattle is often a loose baffle or fire bricks inside (cold, check they're seated), a loose pipe "
     "joint or damper, or the door's latch. Tighten the pipe screws. A roar and a rattling pipe, or a pipe glowing "
     "red, is a chimney fire: close the air and the door, get everyone out and call your emergency number."),
    (r"\b(?:fire|wood ?stove|stove|wood)\b[^?]*\b(?:burns?|burning|goes) (?:too fast|way too fast|up too fast|so fast)\b",
     "A fire burning too fast: too much air. Once it's going well, turn the air control down in steps (most stoves "
     "run best about a third to half open), and keep the door shut and its gasket sealing. Dense hardwood (oak, "
     "maple, hickory) burns longer than pine, and bigger splits packed tightly burn slower. Too strong a draft from a "
     "tall chimney: a pipe damper. Never so low that it smolders, which builds creosote."),
    (r"\b(?:wood ?stove |stove (?:top )?|heat (?:powered )?|eco ?)fan\b[^?]*\b(?:stopped|won'?t (?:spin|turn)|isn'?t "
     r"(?:spinning|turning|working)|not (?:spinning|working))\b",
     "A stove top fan that stopped: they turn only when the stove's top is hot enough (often 150 to 200 F at its "
     "base) and slow or stop when the room is warm. Check it sits flat on a clean spot. Spin it by hand: stiff or "
     "noisy means the motor's bearings are worn, and a motor is a cheap part. Never above about 650 F: it melts "
     "the motor. A blade bent or touching the guard: bend it back gently."),
    (r"\b(?:solar |battery )?(?:batter(?:y|ies)|bank)\b[^?]*\b(?:die|dies|dead|flat|empty|run down|runs? out)\b[^?]*\b(?:overnight|by morning|at night|every night)\b|"
     r"\bsolar batter(?:y|ies)\b[^?]*\b(?:dying|draining|die|drain|going dead|running down) (?:fast|quick\w*|too fast|early)\b",  # a twenty-first
     "Solar batteries flat by morning, the usual causes: the loads at night are bigger than you think (add up each "
     "device's watts times its hours, and look for a fridge, a well pump, an inverter left on with nothing running, "
     "which can draw 20 to 50 W by itself); the panels aren't filling them in the day (short winter days, shade, dirty "
     "panels: check the charge controller reaches absorb or float by afternoon); or the batteries are worn (lead-acid "
     "past a few years, or ones run below half too often hold far less). Fix the cause: cut night loads, add panels, "
     "or replace the bank; and set the inverter's low-voltage cutoff so it never drains lead-acid below about 50%."),
    (r"\bpropane (?:tanks?|bottles?|cylinders?)\b[^?]*\b(?:freez\w*|frost\w*|icing|in the cold)\b|\bpropane\b[^?]*\b(?:freezing up|frosting up|frozen)\b",
     "A propane tank in the cold: propane boils off as gas less in the cold, so the pressure drops and a small tank "
     "frosts over and can't keep up. Keep it at least 30% full in winter, clear snow off it so the sun can reach it, "
     "and use a bigger tank, or two tanks together, for a big draw. Never heat a tank with a flame or a heater; "
     "a tank blanket made for it is the safe way. Frost on the outside only shows the liquid level and that it's "
     "working hard."),
    # draining irrigation lines before the freeze (a fall sweep, 2026-12-13)
    (r"\b(?:drain\w*|blow\w* out|winteriz\w*)\b[^?]*\b(?:irrigation|drip|sprinkler)\b|\b(?:irrigation|drip|sprinkler)\b[^?]*\b(?:drain\w*|blow\w* out|winteriz\w*)\b",
     "Draining irrigation lines before the freeze: shut the water off at the supply, open "
     "the drain valves or the end caps at the low points and let it run out, and pull filters, pressure regulators "
     "and timers to store inside. Drip tubing on the surface can stay out once it's drained, with its ends open. A "
     "buried sprinkler system needs blowing out with compressed air at low pressure (about 40 to 50 psi for poly "
     "pipe), zone by zone, and a backflow preventer drained and insulated; a landscaper does it if you have no "
     "big compressor. Wear eye protection when blowing out lines."),
    (r"\b(?:propane|kerosene|gas|buddy|camp|patio|space)\b[^?]*\bheaters?\b[^?]*\b(?:indoors?|inside|in the house|in a tent|"
     r"in the garage|safe)\b|\b(?:safe|indoors?|inside)\b[^?]*\b(?:propane|kerosene) heaters?\b",
     "Propane or kerosene heaters indoors: only ones made and labeled for indoor use (like the Mr. Heater Buddy), with "
     "an oxygen-depletion shutoff and tip-over switch, a window cracked for fresh air, a working carbon monoxide alarm "
     "in the room, 3 ft clear of anything that burns, and never while you sleep. Never a patio heater, a camp stove, a "
     "grill or a generator inside: carbon monoxide kills without a smell. Headache, dizziness or nausea: get everyone "
     "out to fresh air and call your emergency number."),
    (r"\bheat\w*\b[^?]*\bone room\b|\b(?:stay|keep) warm\b[^?]*\b(?:outage|power (?:is )?out|no power)\b[^?]*\broom\b",
     "Heating one room through an outage: pick a small inside room, with the fewest windows (south-facing is a bonus), "
     "close it off, hang blankets over the doorway and windows, and put everyone there. A wood stove or an indoor-rated "
     "heater with a window cracked and a CO alarm; never a grill, camp stove or generator inside. Layers, hats, and "
     "sleeping bags; a tent pitched in the room holds body heat. Drip the taps elsewhere in the house."),
    (r"\b(?:winteri[sz]\w*|store|put away)\b[^?]*\b(?:garden )?hoses\b|\b(?:garden )?hoses?\b[^?]*\b(?:winter|freez)\w*\b",
     "Winterizing garden hoses: before the first hard freeze, unhook them (a hose left on a faucet traps water and "
     "splits the pipe inside the wall), drain them by laying them out straight on a slope or walking the coil "
     "overhead, coil them loosely and store them out of the sun and frost: a shed or garage, not left on the ground. "
     "Shut off and drain the outdoor faucets too, or fit frost-free ones; a hose you need all winter for animals gets "
     "drained after every use and hung in the barn."),
    (r"\b(?:winteri[sz]\w*|protect\w*|shut\w* off|drain\w*)\b[^?]*\b(?:outdoor|outside|hose|exterior) (?:faucets?|spigots?|bibs?|taps?)\b|"
     r"\bhose ?bibs?\b[^?]*\b(?:freez\w*|winter\w*)\b",
     "Winterizing an outdoor faucet: unhook the hose (a hose left on traps water and splits the pipe). Shut the inside "
     "valve that feeds it, open the outdoor faucet to drain, and leave it open; open the small bleed cap on the inside "
     "valve to let the last water out. A foam faucet cover on top. A frost-free spigot just needs the hose off."),
    (r"\b(?:stock|water) (?:tank|trough)\b[^?]*\bfreez\w*\b|\bfreez\w*\b[^?]*\b(?:stock|water) (?:tank|trough)\b",
     "Keeping a stock tank from freezing: a floating or sinking tank heater made for it (with a guard so animals can't "
     "chew the cord, on a GFCI outlet), or a heated waterer. Without power: a bigger tank freezes slower, a black tank in "
     "the sun, a lid over part of it, and break the ice twice a day. Floating a ball keeps a hole open in a light "
     "freeze. Animals drink more in winter: a cow up to 10 gallons a day, so keep it open."),
    (r"\bdriv\w*\b[^?]*\b(?:on|in) (?:ice|snow|black ice|icy roads)\b|\bicy roads?\b",
     "Driving on ice: slow way down and leave 3 times the gap. Accelerate, brake and steer gently, one at a time; brake "
     "before curves, not in them. Bridges and shade freeze first. With anti-lock brakes, press firmly and steer; without, "
     "pump gently. Watch for black ice where the road looks wet. Good tires matter most; four-wheel drive helps you go, "
     "not stop."),
    (r"\b(?:car|truck|vehicle)\b[^?]*\b(?:slid\w*|skid\w*|spin\w*)\b|\b(?:slid\w*|skid\w*)\b[^?]*\b(?:on ice|ice)\b",
     "If the car slides on ice: ease off the gas and don't slam the brakes. Look and steer where you want to go (the "
     "rear sliding right: steer right). With anti-lock brakes, press firmly and steady once it's straight. Let it "
     "slow before you correct again; small movements."),
    (r"\b(?:start\w*)\b[^?]*\b(?:car|truck|engine|vehicle)\b[^?]*\b(?:extreme|very|bitter|really) cold\b|\bcold start\b[^?]*\b(?:car|truck)\b",
     "Starting a car in extreme cold: everything off (lights, heater, radio), key to on for a few seconds to prime the "
     "fuel pump, then crank no more than 10 seconds and wait a minute between tries so the battery recovers. A block "
     "heater plugged in 2 to 4 hours ahead and a full-strength battery do the most. Keep the tank at least half full. "
     "Once it starts, drive gently; long idling doesn't warm it much."),
    (r"\b(?:keep|stop)\b[^?]*\b(?:car|truck)\b[^?]*\bfreez\w*\b|\b(?:car|truck)\b[^?]*\bready for winter\b|\bwinteri[sz]\w*\b[^?]*\b(?:car|truck)\b",
     "Getting a car ready for winter: antifreeze checked to about -34 F (a 50/50 mix), a battery load-tested, winter "
     "washer fluid, good tires (or winter tires), and the gas tank kept half full so the fuel line doesn't freeze. Park "
     "out of the wind or in a garage, lift the wipers or cover the windshield, and keep a winter kit in it."),
    # sweep 406: salt on the driveway and snow sticking to the shovel (the model's)
    (r"\b(?:use|put|spread)\b[^?]*\bsalt\b[^?]*\b(?:driveway|walk\w*|steps|sidewalk|path)\b",
     "Salt on the driveway: rock salt works down to about 15 F and is cheapest, but it pits concrete less than a "
     "year or two old, rusts cars, kills grass along the edges and burns dogs' paws. Shovel first and use a little, "
     "just to break the bond, not to melt it all. Calcium chloride works colder (to about -25 F) and gentler on "
     "concrete; sand, grit or wood ashes give traction without melting. On new concrete, use only sand."),
    (r"\bsnow\b[^?]*\bstick\w*\b[^?]*\bshovel\b|\bshovel\b[^?]*\b(?:snow )?(?:stick\w*|clump\w*)\b",
     "Snow sticking to the shovel: spray the blade with cooking spray or silicone spray, or rub on car or "
     "candle wax, and it slides right off; redo it every hour or so of wet snow. A plastic blade sticks less than "
     "metal, and keeping the shovel outside in the cold stops snow melting and freezing onto a warm blade."),
    (r"\bmelt\w*\b[^?]*\bice\b[^?]*\bwithout (?:rock )?salt\b|\b(?:alternative|instead of)\b[^?]*\b(?:rock )?salt\b[^?]*\bice\b|\bpet[- ]safe ice\b|"
     r"\bmelt\w*\b[^?]*\bice\b[^?]*\b(?:hurt\w*|harm\w*|safe for|bad for)\b[^?]*\b(?:the |my |our )?(?:dogs?|pets?|cats?|paws)\b",  # the dog: sweep 462
     "Melting ice without rock salt: calcium magnesium acetate or a pet-safe melter (gentler on concrete, plants and "
     "paws), or for grip, sand, wood ash, kitty litter or fine gravel. Best of all, shovel before it packs down and "
     "freezes. Sugar beet brine works for pre-treating. Never antifreeze."),
    # sweep 381: a snow day (each went to the model)
    (r"\bshovel\w*\b[^?]*\b(?:back|hurt\w*|safely|heart|right way|properly)\b|\b(?:back|heart)\b[^?]*\bshovel\w*\b",
     "Shoveling without hurting your back: warm up first, use a light, curved-handle shovel, and push the snow rather "
     "than lift it. When you must lift, small loads, bend at the knees, keep it close, and turn your feet instead of "
     "twisting. Shovel every few inches as it falls, wet snow especially, and rest often. Stop and call for help with "
     "chest pain, pressure or shortness of breath: shoveling brings on heart attacks."),
    (r"\b(?:should|do) (?:i|we) salt\b[^?]*\b(?:driveway|drive|walk\w*|steps|porch|sidewalk|path)\b|\bsalt(?:ing)? (?:the |my |our )?"
     r"(?:driveway|walkway|sidewalk|steps|porch)\b",
     "Salting the driveway: spread it before the snow or right after shoveling, a thin scatter (a coffee mug covers "
     "about 10 square yards), never piled. Rock salt stops working below about 15 F (calcium chloride works to -20). It "
     "pits new concrete (under a year old) and hurts plants and paws, so on those use sand, wood ash or a pet-safe "
     "melter, and shovel first so it has less to melt."),
    (r"\b(?:gate|door|latch|lock|barn door)\b[^?]*\bfreez\w*\b[^?]*\b(?:shut|closed|stuck)\b|\bfroze(?:n)? shut\b[^?]*\b(?:gate|barn door)\b|"
     r"\b(?:the |my |our )?(?:gate|barn door)\b[^?]*\bfrozen (?:shut|closed|stuck)\b",  # "is frozen shut": sweep 462
     "A gate or barn door freezing shut: keep the bottom clear of snow and ice, and set the gate so it swings an inch "
     "or two off the ground (a block or a raised hinge). Spray the latch and hinges with silicone or graphite (never "
     "water-based oil), and break it free with a rubber mallet or warm (not boiling) water, then dry it. A sliding "
     "door's track: chip it clear and sprinkle sand so it slides."),
    (r"\b(?:snow|drifts?)\b[^?]*\bdrift\w*\b[^?]*\b(?:barn|door|gate|coop|shed|driveway|house)\b|\bdrifts?\b[^?]*\b(?:against|in front of|"
     r"blocking)\b",
     "Snow drifting against a door: dig the door clear first, then stop the drift where it forms. A snow fence (or a "
     "row of straw bales or pallets) set 30 to 50 ft upwind makes the snow drop there instead; a windbreak of trees or "
     "a row of round bales works the same, longer term. Keep a shovel inside the barn so you can always dig out."),
    (r"\b(?:rock )?salt\b[^?]*\b(?:bad|hurt|damage|ruin)\w*\b[^?]*\bconcrete\b|\bconcrete\b[^?]*\b(?:rock )?salt\b",
     "Rock salt and concrete: it does damage concrete over time, mostly by making more freeze-thaw cycles, and worst on "
     "new concrete (no salt the first winter) or concrete that's not air-entrained. Use it sparingly, shovel off the "
     "slush, and seal the concrete every few years. Calcium magnesium acetate is gentler; never ammonium nitrate or "
     "sulfate melters."),
    (r"\bice dams?\b|\bgutters?\b[^?]*\b(?:full of ice|frozen|iced up|froze)\b",
     "Ice dams come from heat leaking into the attic melting snow that refreezes at the cold eaves. The fix is a cold "
     "roof: seal the attic's air leaks (lights, pipes, the hatch), add insulation, and keep soffit and ridge vents open. "
     "Meanwhile, rake the bottom few feet of snow off from the ground with a roof rake, and heat cables along the eaves "
     "help. Don't chip the ice with a hammer: it ruins shingles."),
    (r"\b(?:remov\w*|get|clear\w*|rak\w*|shovel\w*)\b[^?]*\bsnow\b[^?]*\broof\b|\broof\b[^?]*\bsnow\b[^?]*\b(?:remov\w*|rake|clear\w*)\b",
     "Getting snow off a roof: from the ground with a roof rake (a long pole, pulled downward from the edge), never "
     "climbing onto a snowy roof. Take off the bottom 3 to 4 ft and leave a couple inches so you don't tear shingles. "
     "Watch for power lines above and the slide coming down. A flat or high roof with heavy snow: hire a roofer."),
    (r"\bhow much snow\b[^?]*\broof\b|\broof\b[^?]*\b(?:collapse|cave)\w*\b[^?]*\bsnow\b|\bsnow load\b",
     "How much snow a roof holds: most homes are built for about 20 to 40 lb per sq ft, more in snowy country (your "
     "local code sets it). Fresh, light snow weighs about 1 lb per sq ft per inch of depth (so about 2 to 3 ft); "
     "packed snow about 3 to 5 lb an inch (2 to 4 ft); ice about 5 lb an inch. Wet snow on top of ice is the danger. "
     "Doors sticking, cracks or creaking: get out, and call a roofer."),
    # sweep 393: frostbite's signs and wind chill (the model's)
    (r"\b(?:signs?|symptoms?)\b[^?]*\bfrost ?bit\w*\b|\bwhat (?:is|does)\b[^?]*\bfrost ?bit\w*\b(?![^?]*\b(?:combs?|chickens?|hens?)\b)",
     "Frostbite's signs: first frostnip, red, cold, stinging skin that recovers when warmed. Then numb, white or "
     "grayish-yellow skin that feels waxy or hard, often the nose, ears, cheeks, fingers and toes; blisters come after "
     "it's rewarmed. Get out of the cold and warm it gently in warm (not hot) water or against skin, never rubbing it "
     "or using a fire or heater, which burns numb skin. Don't thaw it if it could freeze again. Hard, white or numb "
     "skin needs a doctor."),
    # sweep 602: a watch or a warning, showering in a thunderstorm, and a storm's signs (each went to the model)
    (r"^(?![^?]*\btornado\b)[^?]*\b(?:watch\b[^?]*\bwarning|warning\b[^?]*\bwatch)\b",
     "A watch or a warning (the National Weather Service's words, for storms, tornadoes, floods and winter weather): "
     "a watch means the weather could produce it, so get ready and keep alerts on; a warning means it's happening or "
     "about to, where you are, so act now (shelter, leave a flood area, stay off the roads). An advisory is a lesser "
     "one: a nuisance that can still be dangerous if you're careless."),
    (r"\b(?:shower|bath|bathe|dishes|wash\w*)\b[^?]*\b(?:thunderstorm|lightning|storm)\b|\b(?:thunderstorm|lightning)\b[^?]*\b(?:shower|bath|bathe)\b",
     "Showering in a thunderstorm: better not. Lightning that hits a house or the lines can travel through metal pipes "
     "and the water in them, so wait for the storm to pass before a shower or bath, washing dishes by hand, or using a "
     "corded phone; stay away from outlets and plugged-in gear too. Wait 30 minutes after the last thunder."),
    (r"\b(?:how (?:do|can) (?:i|you) (?:tell|know)|signs?)\b[^?]*\b(?:storm|thunderstorm)\b[^?]*\b(?:coming|on the way|brewing|approaching)\b"
     r"|\bsigns? of (?:a |an )?(?:coming |approaching )?(?:storm|thunderstorm)\b",
     "Signs a storm is coming: tall, anvil-topped clouds building in the afternoon, the sky darkening and turning "
     "green or dark gray, a sudden cool gust and the wind shifting, the air going still and heavy, thunder (any you "
     "can hear means lightning can reach you: go in), and the barometer falling fast. Animals go quiet and the leaves "
     "show their pale undersides. A weather radio or your phone's alerts are the surest."),
    (r"\bwhat(?:'s| is)\b[^?]*\bwind ?chill\b|\bwind ?chill\b[^?]*\b(?:mean|means|work)\b",
     "Wind chill is how cold it feels on bare skin, because wind strips away the thin layer of warm air the body "
     "holds. At 0 F with a 15 mph wind it feels like -19 F, and frostbite can start on exposed skin in about 30 "
     "minutes; at a wind chill of -35 F, in about 10. It doesn't make things colder than the air (a pipe or an "
     "engine only cools faster), so it's about people and animals: cover skin and get out of the wind."),
    (r"\b(?:signs?|symptoms?)\b[^?]*\bhypotherm\w*\b|\bwhat (?:is|does)\b[^?]*\bhypotherm\w*\b",
     "Hypothermia's signs: shivering, numb hands, fumbling and slurred speech, then confusion, sleepiness and, worse, "
     "the shivering stopping (\"the umbles\": stumbles, mumbles, fumbles, grumbles). Call your emergency number. Get "
     "them somewhere warm and out of wet clothes, warm the middle of the body first (blankets, skin to skin, warm "
     "drinks if they're awake), and handle them gently. Don't rub the arms and legs or put them in hot water."),
    (r"\b(?:dress\w*|layer\w*|what to wear|wear)\b[^?]*\b(?:cold|winter|freezing|below zero|sub ?zero)\b|"  # zero: sweep 393
     r"\bbase ?layers?\b(?![^?]*\b(?:paint|primer|gravel|soil|bed|compost)\b)",  # a base layer: sweep 467
     "Dressing for the cold, in layers: a base layer of wool or synthetic against the skin (never cotton: wet, it "
     "steals heat), a warm middle layer (fleece, wool, a puffy), and a windproof, waterproof shell. Hat, neck gaiter, "
     "mittens (warmer than gloves), wool socks and boots with room for your toes. Shed a layer before you sweat, and "
     "keep a dry spare."),
    (r"\bwarm\w*\b[^?]*\b(?:cold )?(?:hands|fingers)\b|\b(?:cold|numb)\b[^?]*\b(?:hands|fingers)\b|\bkeep\w*\b[^?]*\b(?:hands|fingers) warm\b",
     "Warming cold hands: tuck them in your armpits or against your belly, swing your arms in big circles to push "
     "blood out to them, or hold them in warm (not hot) water. Mittens over glove liners, hand warmers, and a warm core: "
     "a hat and a layer help hands too. White, hard or numb patches that don't come back: frostbite, so warm them gently "
     "and get them seen."),
    (r"\b(?:keep|warm)\w*\b[^?]*\b(?:feet|toes)\b[^?]*\b(?:warm|cold|winter)\b|\b(?:cold|freezing) (?:feet|toes)\b|"
     r"\bwool socks?\b[^?]*\b(?:worth|good|better|warm\w*)\b",  # wool socks: sweep 467
     "Keeping feet warm: wool or synthetic socks (never cotton), one good pair rather than two tight ones, boots big "
     "enough that toes can wiggle, and a dry spare pair of socks. Keep the boots dry inside (a liner, dried each night), "
     "a thick insole against cold ground, toe warmers, and a hat: a warm core sends warmth to the feet."),
    (r"\bphones?\b[^?]*\b(?:cold|freez\w*|winter)\b|\bcold\b[^?]*\bphones?\b",  # a battery bank's is its own
     "Keeping a phone's battery alive in the cold: keep the phone in an inside pocket against your body, not an outside "
     "one or the car. Low power mode, the screen dim, and Bluetooth and Wi-Fi off. A warm battery pack in the same "
     "pocket. A phone that shut off in the cold usually comes back once it warms up; don't charge it while it's freezing."),
    (r"\b(?:mobile|manufactured|trailer) home\b[^?]*\b(?:pipes?|freez\w*)\b|\b(?:pipes?|freez\w*)\b[^?]*\b(?:mobile|manufactured|trailer) home\b",
     "A mobile home's pipes: they run under the floor, so close the skirting tight all around (no gaps or open vents in "
     "a freeze), heat tape rated for it on the supply line from the ground up into the home (on a GFCI outlet), and the "
     "underbelly kept whole and insulated. Drip the taps and open the cabinet doors on the coldest nights. A small "
     "heater under the home only if rated for it and well clear of anything that burns."),
    (r"\boverwinter\w*\b[^?]*\bfig\b|\bfig\b[^?]*\b(?:winter|cold|freez\w*)\b",
     "Overwintering a fig: in a pot, after the leaves drop, move it to an unheated garage or basement (above about 20 "
     "F) and water it once a month. In the ground where winters dip below about 10 F, wrap it once dormant: tie the "
     "branches together, mulch the base deeply, and wrap in burlap with straw or leaves, then a waterproof top. Unwrap "
     "after the hard freezes end. Hardy kinds like Chicago Hardy come back from the roots even if they freeze."),
    (r"\boverwinter\w*\b[^?]*\bgeraniums?\b|\bgeraniums?\b[^?]*\b(?:winter|inside|indoors)\b",
     "Overwintering geraniums: before frost, pot them up and keep them in a sunny window, a bit dry, and cut back by "
     "half; or take 4 in cuttings to root; or the old way, hang the dug plants upside down in a cool, dark basement, "
     "soaking the roots once a month. Back outside after your last frost."),
    (r"\b(?:store|storing|dig\w*|overwinter\w*|keep\w*)\b[^?]*\b(?:dahlias?|dahlia tubers|canna|glads?|gladiolus)\b",
     "Storing dahlia tubers: after the first frost blackens the tops, cut the stems to 4 to 6 in and dig the clump "
     "gently. Rinse or brush off the soil, let them dry a day or two upside down, label them, and pack them in "
     "barely damp peat, vermiculite or wood shavings in a box, somewhere 40 to 50 F. Check monthly: mist if they shrivel, "
     "cut out any rot. Replant after your last frost."),
    (r"\bmulch\w*\b[^?]*\b(?:for|in|before|over) (?:the )?winter\b|\bwinter mulch\w*\b",
     "Mulching for winter: wait until the ground has frozen an inch or two (mulching early invites mice and keeps the "
     "soil from settling into dormancy), then 3 to 6 in of straw, shredded leaves or pine needles over perennials, "
     "strawberries, garlic and roses' bases. The point is to keep the soil frozen evenly so it doesn't heave plants out. "
     "Pull it back in spring as growth starts."),
)


PREPARE = (
    # a forty-fifth mixed sweep, 2026-12-15: weather and storm troubles said as they are
    # a seventy-sixth mixed day (2026-12-15): weather on the homestead, said as it happened
    (r"\b(?:wildfire|forest fire) smoke\b|\bsmoke from (?:the )?(?:wildfires?|forest fires?|fires)\b|\b(?:air quality|aqi)\b[^?]*\b(?:smoke|smoky|wildfires?)\b|\b(?:smoke|smoky)\b[^?]*\b(?:air quality|aqi)\b",
     "Wildfire smoke: stay inside with windows and doors shut, run air conditioning on recirculate, and run a "
     "HEPA air purifier in the room you sleep in (a box fan with a MERV 13 furnace filter taped to its back "
     "works too). Outside, a well-fitted N95 mask helps; cloth and paper masks don't. Put off hard outdoor "
     "work, and keep anyone with asthma, heart or lung trouble, older people, kids and anyone pregnant indoors."
     " Animals feel it too: limit their exercise and keep plenty of fresh water out. Check the air quality "
     "index (AQI): over 150 is unhealthy for everyone. If the fire itself is near, have bags and animals ready "
     "and leave as soon as an evacuation order comes."),
    (r"^\s*(?:hey mia,? )?what (?:do|should) (?:i|we) do (?:when|if) the (?:power|electricity) (?:goes|is|went) (?:out|off)\b|"  # sweep 376
     r"^\s*(?:hey mia,? )?(?:the |our |my )?(?:power|electricity) (?:is|went|has gone|just went) (?:out|off)(?: (?:from|because of|after|in) (?:the )?(?:storm|wind|ice|snow))?\s*[?.!]*\s*$|^\s*(?:hey mia,? )?we (?:lost|have no) power\s*[?.!]*\s*$",
     "The power's out: check your breakers first; if the neighbors are dark too, report it to the power company (their"
     " outage line or app). Keep the fridge and freezer shut (a full freezer holds about 48 hours, a fridge about 4). "
     "Flashlights, not candles. Unplug electronics so the surge when it comes back doesn't hurt them, and leave one "
     "light on to know. A generator runs outside only, 20 ft from doors and windows, never in a garage, and never "
     "plugged into a house outlet. Stay well away from any downed line."),
    # sweep 376: the outage's other questions (each went to the model, or to unplugging for standby power); the power
    # going out or coming back stays the model's, for its outage clock (sweeps 21, 45, 129)
    (r"\bflush\w*\b[^?]*\btoilet\b[^?]*\b(?:no water|without water|water (?:is )?(?:off|out)|power (?:is )?out|no power|well)\b",
     "Flushing with no water: pour about a gallon of water (from a stored jug, the bathtub, rain or snow melt, or the "
     "creek) quickly into the bowl, not the tank, and it flushes. Fill the bathtub before a storm for this. 'If it's "
     "yellow, let it mellow' stretches what you have."),
    (r"\bhow much water\b[^?]*\b(?:store|stored|storing|keep|on hand|emergency|for an? (?:outage|storm|emergency))\b",
     "Emergency water: at least 1 gallon a person a day, for drinking and cooking, for 2 weeks if you can (3 days at the "
     "least), more for heat, illness or nursing, plus about 1 gallon a day for each dog and much more for livestock. "
     "Store it in clean food-grade jugs, dated, in the dark, and swap it every 6 months; a filled bathtub covers "
     "flushing."),
    (r"\b(?:unplug|turn off|switch off)\b[^?]*\b(?:outage|power (?:is )?out|power goes out|no power|blackout|storm)\b",
     "During an outage, unplug computers, TVs and anything with electronics, and switch off big loads, so the surge "
     "when it comes back doesn't hurt them; leave one lamp switched on so you know when it's back. A surge protector "
     "helps, but unplugged is surer, and in a lightning storm unplugged is best."),
    (r"\b(?:report|call (?:about|in))\b[^?]*\b(?:power outage|outage|power (?:is )?out|blackout|downed (?:power )?lines?)\b",
     "Reporting a power outage: your power company's outage line or app (the number is on your bill and their "
     "website; many take a text), with your address or account number. If the neighbors are lit, check your own "
     "breakers first. A downed line: stay 35 ft away, keep animals away, and call the power company or emergency "
     "services."),
    (r"\bkeep\b[^?]*\b(?:phones?|cell(?: phone)?)\b[^?]*\bcharged\b",  # charging one without power is core/fix_rules'
     "Keeping a phone charged in an outage: low-power mode and the screen dim, Wi-Fi and Bluetooth off, and only "
     "use it when you need to. Charge it from a power bank, the car (running, outdoors, never in a closed garage), a "
     "solar charger, your battery bank or the generator."),
    (r"\btrees?\b[^?]*\b(?:fell|fallen|came down|is down|blew down)\b[^?]*\b(?:on|across|onto)\b[^?]*\bfence\b",
     "A tree down on the fence: get the animals in or away from the gap first, and look up and around for power lines "
     "before going near it (a line in the branches: stay back 35 ft and call the power company). Put up a temporary "
     "panel, a gate or electric tape across the gap. Cutting a tree that's down under tension is dangerous: branches "
     "and the trunk can spring when cut, so cut from the side, never stand where it can roll, and wear chaps and a "
     "helmet, or call someone with experience. Check your insurance before you clear it."),
    (r"\b(?:creek|river|stream|water|pond)\b[^?]*\b(?:is |are )?(?:rising|coming up|over (?:its|the) banks?|flooding)\b(?![^?]*\b(?:stuck|trapped|roof|attic|can'?t get out)\b)",
     "A creek rising: move animals, feed and vehicles to high ground now, while it's easy, and open gates so stock can"
     " climb out of low pastures. Never drive or walk through moving water: six inches knocks you down and a foot "
     "floats a car. Watch your local flood warnings, and if water may cut off your road, leave before it does. Trapped"
     " by water: call your emergency number and go to the highest place, never the attic without a way out."),
    (r"\bhail\b[^?]*\b(?:coming|on the way|forecast|tonight|today|tomorrow|warning|storm)\b|\b(?:there'?s|it'?s going to) hail\b",
     "Hail on the way: cars and machines under a roof, or covered with blankets and a tarp. Cover tender plants with "
     "buckets, a tarp on stakes, or row cover doubled; bring in hanging baskets and pots. Animals into the barn or a "
     "shelter. Stay indoors away from windows while it falls. Afterward, photograph any damage before you clean up, "
     "for insurance."),
    (r"\b(?:going to |gonna |will |supposed to |could )(?:freeze|frost|get below freezing|drop below freezing)\b|\bfreez\w* tonight\b|\bhard (?:freeze|frost)\b[^?]*\b(?:tonight|coming)\b",
     "A freeze tonight, a quick round: cover tender plants by evening (sheets or row cover to the ground, never "
     "plastic touching leaves) and water the soil first, since moist soil holds heat. Disconnect hoses and drain them;"
     " let a faucet on an outside wall drip if pipes are at risk, and open cabinets under sinks. Heated water for the "
     "animals or plan to break ice in the morning. Bring in potted plants and anything that freezes (paint, some "
     "sprays)."),
    (r"\b(?:roads?|driveway|highway|streets?)\b[^?]*\b(?:is |are )?(?:icy|iced over|covered in ice|slick|black ice)\b",
     "Icy roads: stay home if you can. If you must go: slow down and leave triple the distance, brake and turn gently,"
     " and take bridges, overpasses and shady spots as the iciest. In a skid, ease off the gas and steer where you "
     "want to go. Keep a blanket, water, a shovel, kitty litter or sand for grip, a charged phone and a full tank. "
     "Tell someone your route."),
    (r"\bsnow\b[^?]*\b(?:too heavy|piled up|so deep|really heavy)\b[^?]*\broof\b|\broof\b[^?]*\b(?:too much|heavy) snow\b",
     "Too much snow on the roof: pull it off from the ground with a roof rake, working from the edge in a few feet at "
     "a time, and never climb up on a snowy roof. Leave a couple of inches so you don't tear the shingles. Signs it's "
     "close to failing: doors inside sticking that didn't, cracking or popping sounds, a sagging ceiling or roof line,"
     " new cracks in drywall. With any of those, get everyone out and call a contractor. Barns and wide flat roofs go "
     "first."),
    (r"\b(?:yard|lawn|pasture|field|garden|beds?)\b[^?]*\b(?:is |are |got )?(?:flooded|under water|underwater|waterlogged)\b",
     "A flooded yard or garden: stay off it until it drains (walking on wet soil packs it hard). Floodwater carries "
     "sewage and chemicals: throw out leafy greens, berries and anything eaten raw that it touched, and wait about 90 "
     "days before picking food crops in soil it covered unless they'll be cooked. Wash hands and boots after. Later, "
     "find where the water came from: a swale, a French drain or a rain garden moves it next time."),
    (r"\b(?:trees?|branches|power lines?|everything)\b[^?]*\b(?:covered in ice|coated (?:in|with) ice|iced over|ice storm)\b|\bice storm\b[^?]*\b(?:broke|snapped|took down|brought down|downed)\b",
     "Trees covered in ice: stay out from under them and keep cars and animals away, because limbs snap without "
     "warning. Don't shake or knock the ice off; it breaks more limbs than it saves. Watch for lines pulled down by "
     "branches and stay 35 ft from any. Once it melts, cut broken limbs back cleanly to the branch collar, and leave a"
     " big tree that's split or hanging over the house to an arborist."),
    (r"\bheat\b[^?]*\b(?:stress\w*|getting to|is hard on)\b[^?]*\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?|cows?|cattle|sheep|horses?|dogs?|flock|herd)\b|\b(?:too hot|heat wave|heatwave|scorcher|hot spell)\b[^?]*\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?|cows?|cattle|sheep|horses?|dogs?|flock|herd)\b|\b(?:animals?|livestock|chickens?|hens|goats?|pigs?|rabbits?)\b[^?]*\b(?:too hot|in the heat|heat stress\w*|overheating)\b|\bheat wave\b[^?]*\b(?:coming|on the way|this week)\b",
     "A heat wave for the animals: shade over every pen and run, more fresh cool water than usual in several places "
     "(check it twice a day), and air moving, with fans in the barn and coop. Chores and handling only in the early "
     "morning. Chickens pant and hold wings out when hot: a shallow pan to stand in, frozen water bottles, and treats "
     "of cold watermelon. Pigs need a wallow or a sprinkler; rabbits a frozen bottle to lie against. An animal "
     "staggering, down or breathing hard with its mouth open needs cooling with cool (not icy) water now and a vet."),
    (r"\bwell (?:pump)?\b[^?]*\b(?:lost power|no power|power (?:is )?out|without power)\b|\bno water\b[^?]*\bpower (?:is )?out\b",
     "A well pump without power: there's no water until power's back, so use what's stored (a gallon a person a day, "
     "more for animals) and a pressure tank's few gallons for drinking first. A generator can run it only through a "
     "transfer switch or interlock an electrician installed, never by backfeeding a house outlet, which can kill a "
     "lineworker. Most 240 volt well pumps need a generator of about 5,000 watts or more to start. Fill tubs and jugs "
     "when a storm is forecast."),
    (r"\bgenerator\b[^?]*\b(?:out of|ran out of|low on|needs?) (?:gas|fuel|gasoline|diesel|propane)\b|\b(?:refuel|fill)\w*\b[^?]*\bgenerator\b",
     "Refueling a generator: turn it off and let it cool for 10 to 15 minutes first, because gas spilled on a hot "
     "engine catches fire. Fill it outdoors, with fresh gas from an approved can, wipe up spills, and keep the can "
     "well away from the running generator. Never refuel it while it's running, and never run it indoors or in a "
     "garage. Fresh fuel with stabilizer stores best."),
    (r"\b(?:wind|storm)\b[^?]*\bblew (?:the |our |my )?(?:greenhouse|hoop ?house|coop|chicken coop|shed|hutch|cold frame|carport|tent|canopy) (?:over|away|down)\b|\b(?:greenhouse|hoop ?house|coop|chicken coop|shed|hutch|cold frame|carport|tent|canopy)\b[^?]*\b(?:blew over|blown over|blew away|tipped over|flipped|came down|collapsed)\b|\b(?:wind|storm)\b[^?]*\b(?:blew|tore|ripped) (?:the )?(?:\w+ )?roof off\b|\b(?:shed|coop|barn|greenhouse) roof\b[^?]*\b(?:blew|ripped|tore) off\b",
     "A coop, greenhouse or shed blown over or its roof torn off: animals first, catch and count them and check for injuries, and get them "
     "somewhere sheltered. Stay clear of broken glass, sharp metal and any power line, and wait for the wind to drop "
     "before lifting it. Then stand it back up with help and anchor it: ground anchors (screw-in earth anchors) or "
     "cable to stakes at each corner, and heavy blocks or a skirt of boards for a coop. Photograph damage first for "
     "insurance."),
    (r"\b(?:hail|storm|wind|branch|tree)\b[^?]*\b(?:broke|smashed|shattered|cracked)\b[^?]*\bwindows?\b|\bwindows?\b[^?]*\b(?:broken|smashed|shattered) by (?:the )?(?:hail|storm|wind)\b",
     "Windows broken by hail or a storm: take photos before cleaning up, for insurance. Keep kids and pets away, wear "
     "thick gloves and shoes, and pull loose glass out of the frame from the outside in. Close the opening for now "
     "with plywood screwed to the frame, or heavy plastic stapled over a board frame. Vacuum carefully; tiny glass "
     "travels. Then call your insurer and a glass company."),
    (r"\b(?:raining|rained|rain)\b[^?]*\b(?:for (?:a week|days|weeks|a month)|every day|nonstop|won'?t stop|all week)\b",
     "A week of rain, the things to watch: the sump pump running and its discharge clear, gutters and downspouts "
     "flowing away from the house, the basement and crawl space for water. Animals need a dry place to stand: muddy "
     "pens bring foot rot and hoof trouble, so add gravel, wood chips or a pallet floor. In the garden, stay off wet "
     "beds, watch for slugs and rot, and pick ripe fruit before it splits."),
    (r"\b(?:bug[- ]?out|go|get[- ]?home|grab[- ]and[- ]go|evacuation) bags?\b",
     "A bug-out (go) bag, for 72 hours away from home, one per person, light enough to carry: water (a liter or two) "
     "and a filter or tablets; 3 days of food that needs no cooking; a change of clothes, rain gear, a warm layer and "
     "sturdy shoes; a flashlight or headlamp, a radio and spare batteries; a first aid kit and a week of any "
     "medicines and glasses; a knife or multitool, lighter and matches, duct tape, a tarp and cordage; cash in small "
     "bills; copies of your IDs and papers and a phone charger with a power bank; a paper map with two ways out of "
     "town marked, and your family's meeting place. Check it twice a year: food, water and medicine dates, and "
     "clothes for the season."),
    (r"\bwhat (?:should|do) (?:i|we|you) do (?:in|during|when there'?s|when the power goes out in|if there'?s|for) "
     r"(?:a |the )?power (?:outage|out|failure|cut)\b|\bwhat to do (?:in|during) a power (?:outage|failure|cut)\b"
     r"|\b(?:prepare|prep|get ready|ready)\b[^?]*\bpower (?:outage|outages|failure|cut)s?\b",  # a winter sweep two
     "In a power outage: check whether it's just you (the breakers) or the street, and report it to the utility. Keep "
     "the fridge and freezer shut. Unplug electronics and big appliances, and leave one light on to know when it's "
     "back. Flashlights, never candles if you can help it. A generator only outside, 20 feet from the house, never in "
     "a garage. Never heat with a gas oven or a grill indoors: carbon monoxide kills, so keep a battery CO alarm. Keep "
     "warm or cool in one room, and check on anyone who needs power for medical gear. Downed lines: stay 30 feet away "
     "and call the utility. Ask \"how long is food in the freezer good without power?\" for the food."),
    (r"\b(?:safe(?:ly)?|safety)\b[^?]*\b(?:use|run|using|running)\b[^?]*\bgenerator\b|"
     r"\bgenerator safety\b|\bwhere (?:should|do|can) (?:i|we|you) (?:put|place|set up|run|keep) (?:my |the |a )?"
     r"(?:portable )?generator\b|\bhow far (?:from the house|away) (?:should|does) (?:my |the |a )?generator\b",
     "A portable generator, safely: outside only, at least 20 feet from the house, its exhaust pointed away from "
     "doors, windows and vents, never in a garage, a shed, a porch or a basement, even with the door open: its carbon "
     "monoxide kills in minutes, and you can't smell it. Keep battery CO alarms inside. Keep it dry under an open "
     "canopy, not in the rain. Shut it off and let it cool before refueling. Plug things in with heavy outdoor cords "
     "rated for the load, or power the house only through a transfer switch or an interlock an electrician installs: "
     "never a cord into a wall outlet (it backfeeds the lines and can kill a lineworker). Headache, dizziness or "
     "nausea near it: get into fresh air and call your emergency number."),
    (r"^\W*(?:hey mia,? )?what (?:should|do) (?:i|we|you) do (?:in|during) (?:a |an )?tornado\b",
     "In a tornado warning: "),  # filled with core/storm_ready.TORNADO_NOW below
    (r"^\W*(?:hey mia,? )?what (?:should|do) (?:i|we|you) do (?:in|during) (?:a |an )?flood\b",
     "In a flood: get to higher ground and go when you're told to evacuate. Never walk or drive into moving or "
     "flooded water: 6 inches of moving water can knock you down, a foot can float a car, and it can hide a washed-out "
     "road or a live wire (turn around, don't drown). If water is rising in the house, go up, but not into a closed "
     "attic you can't get out of; go onto the roof only if you have to, and call your emergency number. Before it "
     "comes: move animals, feed and fuel to high ground, and shut off the power at the main if you can do it dry. "
     "After: stay out until it's safe, keep off the power until an electrician checks it, and treat well water as "
     "unsafe until it's shocked and tested."),
    (r"^\W*(?:hey mia,? )?what (?:should|do) (?:i|we|you) do (?:in|during) (?:a |an )?earthquake\b",
     "In an earthquake: drop, cover and hold on. Get down on your hands and knees, cover your head and neck under a "
     "sturdy table or desk (or against an inside wall), and hold on until the shaking stops. Stay inside: don't run "
     "out, as falling glass and walls hurt most people. In bed, stay there and cover your head with a pillow. "
     "Outside, move away from buildings, trees and power lines. Driving, pull over away from bridges and overpasses "
     "and stay in the car. After: expect aftershocks, check for gas (smell it or hear it: shut the gas off and get "
     "out), stay off damaged structures, and call your emergency number for anyone hurt."),
    (r"\bhow (?:do|can|would) (?:i|we|you) find water (?:in the wild|in the woods|outdoors|in the wilderness|"
     r"in a survival situation)\b",
     "Finding water in the wild: go downhill. Valleys, game trails and birds at dawn and dusk lead to it. Green, "
     "lusher plants, cattails and willows grow near it; dig in the outside bend of a dry creek bed. Catch rain on a "
     "tarp, wring morning dew from grass with a cloth, and tie a clear bag over a leafy branch in the sun. Then make "
     "it safe, always: boil it at a rolling boil for 1 minute (3 above 6,500 feet), or filter and treat it. Never "
     "drink seawater or urine, and eat snow only melted (it chills you)."),
    (r"\b(?:store|storing|keep|keeping)\b[^?]*\bpropane\b|\bpropane (?:tanks?|cylinders?)\b[^?]*\b(?:store|stored|"
     r"storage|keep|kept)\b",
     "Storing propane: outside, upright, on a flat non-flammable surface, in the shade and out of the weather, at "
     "least 10 feet from the house and anything that sparks, never indoors, in a garage, a shed or a basement (a leak "
     "pools low and explodes), and never in a hot car. Close the valve when not in use and cap it. Check the "
     "cylinder's date: a 20 lb one needs requalifying 12 years after it was made. Smell rotten eggs: no flames or "
     "switches, shut the valve if you can, get away and call the gas company or your emergency number from outside."),
    (r"\bhow much food (?:should|do) (?:i|we|you) (?:store|keep|stock|have)\b|\bhow much food (?:storage|to store)\b",
     "How much food to store: Ready.gov says at least 3 days a person; FEMA and most preparedness guides aim for 2 "
     "weeks; a deeper pantry is 3 months of what you already eat, then a year of staples (wheat, rice, beans, oats, "
     "sugar, salt, oil, powdered milk). A year's staples for one adult run roughly 300 lb of grains, 60 lb of beans and "
     "legumes, 60 lb of sugar or honey, 8 lb of salt and 10 quarts of oil. Count about 2,000 calories a person a day, "
     "plus pets and anyone with special diets, and a gallon of water each a day. Store what you eat, and eat what you "
     "store."),
    (r"\bwhat (?:foods?|food items) (?:lasts?|keeps?|stores?) (?:the )?(?:longest|forever|longer|a long time)\b|"
     r"\b(?:longest|long) lasting foods?\b",
     "Foods that last longest, stored sealed, cool, dry and dark: honey, salt, sugar and white vinegar last "
     "indefinitely; white rice, wheat berries, dry beans, rolled oats and pasta sealed with oxygen absorbers keep 20 "
     "to 30 years; freeze-dried food 25; powdered milk 20; store-canned goods about 2 to 5 years (high-acid ones "
     "sooner); home-canned a year or so for best quality. Brown rice, whole wheat flour, nuts and oil go rancid "
     "within a year. Throw out any can that's bulging, leaking or badly dented on the seam."),
    (r"\brotat\w*\b[^?]*\b(?:food storage|food stores|pantry|stockpile|stored food|preps|canned (?:food|goods))\b",
     "Rotating food storage: first in, first out. Load new food at the back or the top, and eat from the front. Write "
     "the date bought on every can and bag in marker. Keep a list (Inventory) and check it each season, using "
     "whatever comes due in the next 6 months. Store only what you already eat, so it moves on its own, and plan a "
     "pantry meal a week from the oldest. Give the near-dated to a food bank before it expires, and replace what you "
     "use on the next shopping trip."),
    (r"\b(?:car|truck|vehicle)\b[^?]*\bwinter\b[^?]*\b(?:kit|have|keep|carry|pack)\b|"
     r"\bwinter\b[^?]*\b(?:car|truck|vehicle) (?:kit|emergency kit|survival kit)\b|\bwhat should (?:i|we) (?:have|keep|carry) "
     r"in (?:my |the |our )?(?:car|truck|vehicle) for (?:the )?winter\b",
     "A winter car kit: blankets or a sleeping bag, warm hats, gloves and boots; water and high-calorie food; a "
     "flashlight with spare batteries and a phone charger; a snow brush and scraper, a small shovel, sand or kitty "
     "litter for traction; jumper cables; a first aid kit; a bright cloth for the antenna; hand warmers. Keep the tank "
     "at least half full. Stuck: stay with the car, run it about 10 minutes an hour for heat with the tailpipe "
     "cleared of snow and a window cracked (carbon monoxide), and call your emergency number."),
    (r"\b(?:make|create|write|have|put together)\b (?:a |our |my )?(?:family |household )?emergency plan\b|"
     r"\bfamily (?:emergency|disaster) plan\b",
     "A family emergency plan (Ready.gov's): who you'd call. Pick one out-of-town contact everyone texts, as local lines "
     "jam. Where you'd meet: one place near home and one out of the neighborhood. How you'd get out: two ways out of "
     "each room and the house, and two routes out of town, with the car's tank kept half full. Who needs what: "
     "medicines, glasses, a baby's or an elder's needs, and the animals (carriers, feed, where they'd go). Where the "
     "water, gas and power shut-offs are and how to work them. Write it on a card for every wallet, keep a copy with "
     "your kit, and practice it twice a year."),
    (r"\b(?:documents|papers|records)\b[^?]*\b(?:emergency|disaster|evacuat\w*|grab and go|bug ?out)\b|"
     r"\b(?:emergency|disaster) (?:documents|papers|binder)\b",
     "Documents to keep for an emergency: copies of IDs and passports, birth and marriage certificates, Social "
     "Security cards, the deed or lease, insurance policies (house, car, health, life), car titles, wills and powers "
     "of attorney, medical records and a list of medicines and doctors, bank and credit card numbers with their phone "
     "numbers, the animals' records, and photos or video of your house and things for insurance. Keep the originals "
     "in a fireproof, waterproof box, copies in your go-bag, and an encrypted copy on a USB drive. Add some cash in "
     "small bills."),
    (r"\b(?:store|storing|keep|keeping)\b (?:my |the |spare |extra )?(?:\w+ )?batter(?:y|ies)\b(?! bank)",
     "Storing household batteries: cool and dry, at room temperature (heat drains them; the fridge doesn't help and "
     "damp hurts), in their package or a case so the ends can't touch metal, keys or each other. Tape the ends of 9 "
     "volts and loose lithium ones. Don't mix old and new in a device, and take them out of anything stored for months "
     "(leaks ruin it). Alkalines keep 5 to 10 years, lithium AAs about 20; store rechargeable lithium-ion packs about "
     "half charged."),
    (r"^\W*(?:hey mia,? )?(?:how (?:do|can|should) (?:i|we) (?:prepare|get ready|plan|prep) (?:my (?:house|home|"
     r"property|land|family) )?for|what should (?:i|we) do (?:before|to prepare for|to get ready for)) (?:a |the )?"
     r"(?:wildfire|wild fire|forest fire|brush fire|grass fire)(?: season)?s?\s*[?.!]*\s*$|^\W*(?:hey mia,? )?how (?:do|can) "
     r"(?:i|we) (?:protect|fireproof|firewise) (?:my |our |the )?(?:house|home|property|land) (?:from|against) "
     r"(?:a |the )?(?:wildfire|wild fire|forest fire|brush fire|grass fire)s?\s*[?.!]*\s*$",
     "Getting ready for wildfire (Ready.gov's and Firewise USA's): clear the 5 feet around the house of anything that "
     "burns (mulch, firewood, dead plants), keep gutters and the roof clean, screen vents with 1/8-inch metal mesh, and "
     "keep 30 feet out mowed, trees limbed up 6 to 10 feet and spaced. Firewood and propane 30 feet from the house. "
     "Have a go-bag, two ways out, the animals' plan (trailers hitched early) and a place to go; sign up for your "
     "county's alerts. When told to go, go early, before the roads jam. A fire near you now: get out and call your "
     "emergency number."),
)


# solar, batteries and generators, a second round (an off-grid power sweep two, 2026-12-11), checked before
# WINTER and PREPARE so a battery bank's winter isn't answered as a drawer of AAs
POWER = (
    # a fifty-second mixed sweep, 2026-12-15: solar, batteries and generators said as they are
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:drain\w*|dead|empty|flat)\b[^?]*\b(?:overnight|at night|by morning)\b",
     "Batteries draining overnight: add up what runs at night. The inverter itself draws 20 to 50 watts idling (turn "
     "it off or use its search mode when nothing's on), and fridges, chargers, phantom loads on TVs and routers, and "
     "the well pump add up fast. A battery monitor or a clamp meter on the battery cable shows the draw with "
     "everything off. Then check the bank is getting full each day: if it never reaches absorption, it's undersized or"
     " the panels are."),
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:low on water|need water|water (?:is )?low|dry cells?|plates? (?:are )?showing)\b",
     "Flooded batteries low on water: top them up with distilled water only, after a full charge (the level rises as "
     "they charge), to about 1/8 inch below the fill ring, never over. Plates showing above the water get damaged, so "
     "fill to just cover them first if they're exposed, then charge. Wear eye protection and gloves: it's acid. Check "
     "monthly, more often in summer or if they're gassing a lot (overcharging)."),
    (r"\bgenerators?\b[^?]*\b(?:is |are )?(?:smoking|blowing smoke|puffing smoke|smokes)\b",
     "A generator smoking: shut it off if it's heavy, and read the color. White smoke that clears is condensation at "
     "startup; blue-white is oil burning (overfilled oil, tipped on its side, or worn rings); black is too rich (a "
     "clogged air filter, choke on, or overloaded). Check the oil level and air filter first. Smoke from the body, a "
     "burning smell or sparks: shut it off, keep away, and have it looked at. Always outdoors, 20 ft from windows."),
    (r"\bgenerators?\b[^?]*\b(?:won'?t|can'?t|doesn'?t|will not) (?:power|run|start|handle)\b[^?]*\b(?:well pump|pump|air conditioner|ac|furnace)\b",
     "A generator that won't run the well pump: a pump needs about 2 to 3 times its running watts to start (a 1 hp "
     "pump runs near 1,000 W but surges to 3,000 or more). Turn everything else off and start the pump first, then add"
     " loads. A 240-volt pump needs a generator with 240-volt output and the right outlet or a transfer switch, never "
     "a backfeed cord. A soft starter on the pump lets a smaller generator start it."),
    (r"\blights?\b[^?]*\bflicker\w*\b[^?]*\b(?:inverter|solar|battery|generator)\b|\b(?:inverter|generator)\b[^?]*\blights?\b[^?]*\bflicker\w*\b",
     "Lights flickering on an inverter or generator: a cheap modified sine wave inverter makes LEDs and dimmers "
     "flicker (a pure sine wave one fixes it), so does a battery bank sagging under load (low voltage, loose or "
     "corroded cables, wire too thin between battery and inverter). Flicker when a big load starts is the voltage "
     "dipping. On a generator, it's speed hunting: old gas or a dirty carburetor."),
    (r"\blithium\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) charg\w*\b[^?]*\b(?:cold|winter|freez\w*)\b|\blithium\b[^?]*\bcold\b[^?]*\bcharg\w*\b",
     "A lithium battery that won't charge in the cold is protecting itself: charging lithium (LiFePO4 too) below about"
     " 32 F plates lithium inside and ruins it, so its BMS blocks charging. It can still discharge. Keep it in an "
     "insulated box or a warmer space, or buy a self-heating battery. It charges again once it warms above freezing."),
    (r"\bsolar (?:output|production|power|panels?)\b[^?]*\b(?:dropped|went down|is (?:way )?down|lower|less|low)\b",
     "Solar output dropping: compare the same time on a similar sunny day first. Winter sun is lower and shorter, so "
     "output can halve. Then look for new shade (trees grow), dirt or snow, a loose or corroded connector, a tripped "
     "breaker or blown fuse on one string, and a charge controller that's full (output drops when the batteries are "
     "full, which is normal). One panel much lower than the rest: check its connections."),
    (r"\bwind (?:turbine|generator)\b[^?]*\b(?:isn'?t|is not|not|won'?t|stopped|doesn'?t) (?:spinning|turning|spin|turn)\b",
     "A wind turbine that isn't spinning: check the wind first (most need about 7 to 9 mph to start). Many have a "
     "brake switch that shorts the generator to stop it; make sure it's off. A full battery bank can stop it if the "
     "controller brakes it or dumps power. If it's stiff by hand (from the ground, never climb a tower while it can "
     "turn), the bearings or a frozen yaw need service. Ice on the blades stops them too."),
    (r"\btransfer switch\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:switch|work\w*|transfer|move)\b",
     "A transfer switch that won't switch: a manual one needs the generator running and up to speed first, and the "
     "main breaker or utility side off (an interlock blocks it otherwise). An automatic one waits for stable voltage "
     "and frequency from the generator, so an underpowered or surging generator stops it. Check its breakers and "
     "fuses. Don't force or bypass it: it's what keeps power from backfeeding the lines and hurting a line worker."),
    (r"\bbattery (?:monitor|meter|gauge|bank)\b[^?]*\b(?:says|shows|reads|at|is at)\b[^?]*\b(?:50|fifty)\s?(?:%|percent)\b",
     "A battery bank at 50 percent: for lead-acid, that's the bottom you want to go: below it, they wear out much "
     "faster, so cut loads now and charge (generator or sun) until it's full, ideally the same day. Lithium (LiFePO4) "
     "is fine down to 10 or 20 percent. Lead-acid needs a full charge regularly; living at half charge sulfates the "
     "plates."),
    (r"\bsolar panels?\b[^?]*\b(?:shaded|in (?:the )?shade|shade)\b|\bpanels? (?:are|is|get|gets|getting) shaded\b",
     "Panels shaded in the afternoon lose more than you'd think: shade on one cell of a panel cuts the whole panel, "
     "and in a series string it can drag down the rest. Trim the trees if you can, wire shaded panels on their own "
     "string or charge controller, or use panels with bypass diodes, microinverters or optimizers. Mostly, the best "
     "hours are 10 to 3: a little shade outside them costs less."),
    (r"\b(?:solar|panel|pv|battery) (?:wires?|wiring|cables?)\b[^?]*\b(?:chewed|chewed up|cut|damaged)\b|\b(?:chewed|rodents?|squirrels?)\b[^?]*\bsolar\b",
     "Chewed solar wire: shut it down before touching it. Cover the panels or wait for dark (panels make voltage in "
     "any light), turn off the PV disconnect or breaker, then the battery breaker. Replace the damaged section with "
     "UV-rated PV wire and proper MC4 connectors, not tape, and run it in conduit or wire mesh, with critter guard "
     "around the panel edges. On a roof or above 48 volts, an electrician is the safe call."),
    (r"\bgenerators?\b[^?]*\b(?:ran out of|out of|low on|no) oil\b|\bgenerator\b[^?]*\blow oil (?:light|shutoff|shut ?off)\b",
     "A generator that ran out of oil: most shut off on a low-oil switch before damage. Let it cool, set it level, and"
     " fill to the full mark with the oil its manual says (often 10W-30); check it every refuel, and change it after "
     "the first 20 hours, then every 50 to 100. If it ran dry and knocked or seized, don't keep restarting it: the "
     "engine may be damaged."),
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:froze|frozen|freezing)\b",
     "A frozen battery: don't charge or jump it until it thaws, it can burst. Bring it somewhere above freezing and "
     "let it warm slowly. A bulged or cracked case, or leaking acid, means it's done: recycle it. A full lead-acid "
     "battery won't freeze until about -70 F; a flat one freezes near 20 F, so keep them charged through winter."),
    (r"\bsolar\b[^?]*\b(?:breaker|fuse|disconnect)\b[^?]*\b(?:tripped|blew|blown|keeps tripping|off)\b",
     "A solar breaker that tripped: reset it once. If it trips again, don't keep resetting it: it's an overload or a "
     "fault. Check for a wire that's chewed, wet or loose (a hot or melted connector), panels wired for more current "
     "than the breaker, or a failing charge controller. Turn the PV side off before the battery side, and work on DC "
     "wiring only with the panels covered."),
    (r"\bpower (?:bank|station)\b[^?]*\b(?:won'?t|isn'?t|not|doesn'?t) (?:charg\w*|hold\w*|turn\w* on)\b",
     "A power bank or power station that won't charge: try another cable and charger (the cable is the usual fault), "
     "the right input port and wattage, and a wall outlet before the car. In the cold it may block charging; let it "
     "warm up. Many need a reset (holding the power button 10 seconds). A swollen, hot or hissing one: stop using it "
     "and keep it outside away from anything that burns."),
    (r"\bpropane (?:tank|bottle|cylinder)\b[^?]*\b(?:is |went |ran )?(?:empty|out|dry)\b|\bran out of propane\b|\bout of propane\b",
     "An empty propane tank: close the tank valve and the appliance controls first. Exchange or refill it (a big "
     "leased tank: call the supplier, who may need to leak-test the system before refilling). After refilling, open "
     "the valve slowly, then relight pilots by the appliance's instructions. Smell gas (rotten eggs)? Leave the house "
     "and call the supplier or fire department from outside."),
    (r"\b(?:pure|true) sine\b|\bmodified sine\b",
     "Pure sine against modified sine inverters: a pure sine inverter makes power as clean as the grid's, so "
     "anything runs on it. A modified sine one is cheaper but its stepped wave makes motors, fridges and fans run "
     "hot and hum, can upset CPAP machines, chargers, clocks, dimmers and some medical gear, and wastes power. For a "
     "fridge, freezer, pump or anything with electronics, buy pure sine; modified sine is fine for lights, heaters "
     "and simple tools."),
    (r"\b(?:fridge|refrigerator|freezer)s?\b[^?]*\b(?:on|off|from|with) (?:solar|(?:a |my )?(?:battery|batteries|"
     r"inverter|power station))\b|\b(?:solar|power station)\b[^?]*\b(?:run|power)\b[^?]*\b(?:fridge|refrigerator|"
     r"freezer)",
     "A fridge or freezer on solar: yes, it's one of the best uses. A modern chest freezer uses about 0.5 to 1 kWh a "
     "day and an upright fridge about 1 to 2, so look at its yellow EnergyGuide label (kWh a year, divided by 365). "
     "Plan on about 400 to 600 W of panels and 2 to 3 kWh of battery for a small efficient freezer, a pure sine "
     "inverter sized for its start-up surge (about 3 to 5 times its running watts), and a shaded, cool spot for it. "
     "A chest freezer can be turned into a very thrifty fridge with an outside thermostat."),
    (r"\b(?:size|how big|how many batter(?:y|ies))\b[^?]*\bbattery bank\b|\bbattery bank\b[^?]*\b(?:size|how big)\b",
     "Sizing a battery bank: add up the watt-hours you use in a day (each thing's watts times its hours), multiply "
     "by the days you want to ride out without sun (2 to 3 is usual), then divide by how deep the battery may go: "
     "about 0.8 for lithium (LiFePO4), 0.5 for lead-acid. Divide that by the bank's voltage for amp-hours. For "
     "example, 2,000 Wh a day for 2 days on lithium is 5,000 Wh, about 400 Ah at 12 V or 100 Ah at 48 V. Above about "
     "2,000 W of load, a 24 V or 48 V bank keeps the wires and fuses sane."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\b(?:lifepo4|lfp|lithium iron phosphate)\b",
     "LiFePO4 (lithium iron phosphate, LFP) is the lithium battery used for solar and RVs: about 3,000 to 6,000 "
     "cycles, usable to about 80 to 90% of its rating, half the weight of lead-acid, no watering or gassing, and far "
     "less prone to fire than the lithium in phones. It costs more up front and must not be charged below freezing "
     "(32 F) unless it has a heater; its built-in BMS protects it. It needs a charger and controller set for "
     "lithium."),
    (r"\b(?:how (?:deep|far|low)|depth of discharge|dod)\b[^?]*\b(?:discharge|drain|run down|batter(?:y|ies))\b",
     "How deep to discharge: a lead-acid battery lasts longest kept above about 50% (around 12.2 V at rest on a 12 V "
     "battery), and taking it to empty often cuts its life to a few hundred cycles; recharge it fully soon after. "
     "LiFePO4 can go to about 10 to 20% every day without harm. Never leave lead-acid sitting discharged: it "
     "sulfates and loses capacity."),
    (r"\b(?:water|refill|top (?:off|up))\b[^?]*\b(?:flooded|lead[- ]acid|wet[- ]cell|golf cart|forklift) batter(?:y|ies)\b|"
     r"\bbatter(?:y|ies)\b[^?]*\b(?:add|need) (?:distilled )?water\b",
     "Watering flooded batteries: check monthly, after a full charge (the level rises as it charges), and top each "
     "cell with distilled water only to about 1/8 inch below the fill well's bottom, with the plates always covered. "
     "Never tap water or acid. Wear goggles and gloves, keep flames and sparks away (they give off hydrogen), and "
     "have baking soda and water at hand for spills."),
    (r"\bequali[sz](?:e|ing|ation)\b[^?]*\bbatter",
     "Equalizing batteries: only for flooded lead-acid (never sealed AGM, gel or lithium). It's a controlled "
     "overcharge, about 15 to 15.5 V on a 12 V bank for 1 to 3 hours, that stirs the acid and knocks off sulfate. "
     "Start from full, check the water first, vent the room, keep sparks away, and stop when the specific gravity "
     "stops rising. Monthly or when cells read uneven; follow the battery maker's numbers first."),
    (r"\bbatter(?:y|ies)\b[^?]*\b(?:not|won'?t|doesn'?t|don'?t) (?:hold(?:ing)?|keep(?:ing)?) (?:a |their )?charge\b",
     "Batteries not holding a charge: first charge fully and let them rest a few hours, then check each one's "
     "voltage (a 12 V lead-acid should rest at 12.6 to 12.8; under 12.4 after rest is weak). Look for loose or "
     "corroded terminals, low water in flooded ones, a charger or controller set for the wrong type, and one bad "
     "battery dragging a bank down (test each alone). Sulfated lead-acid batteries that sat flat often can't be "
     "saved. Replace a bank all together, never one new battery among old ones."),
    (r"\b(?:which (?:way|direction)|face|facing|point)\b[^?]*\bsolar panels?\b|\bsolar panels?\b[^?]*\b(?:which (?:way|"
     r"direction)|face|facing)\b",
     "Solar panels face true south in the northern hemisphere (true north in the southern), not magnetic south: "
     "check your compass's declination. Up to about 20 degrees east or west loses little; facing west shifts power "
     "to the afternoon. Shade matters more than direction: even a branch over one panel can drag the whole string "
     "down, so watch the spot through the day, and in winter when the sun is low."),
    (r"\b(?:angle|tilt|pitch)\b[^?]*\bsolar panels?\b|\bsolar panels?\b[^?]*\b(?:angle|tilt)\b",
     "Solar panel angle: about your latitude for the best all year. Tilt steeper, latitude plus about 15 degrees, "
     "for the most in winter (and to shed snow), or flatter, latitude minus 15, for summer. Adjustable mounts "
     "changed twice a year gain about 5%; a roof's own pitch is usually close enough."),
    (r"\bclean(?:ing)?\b[^?]*\bsolar panels?\b|\bsolar panels? (?:are|is|got|get) (?:dirty|dusty|covered in (?:dust|pollen|bird droppings))\b",
     "Cleaning solar panels: rain does most of it, so clean when dust, pollen or bird droppings build up, in the "
     "early morning or evening when they're cool. Plain water and a soft brush or sponge, mild soap if needed; never "
     "a pressure washer, abrasive pads or harsh cleaners. Do it from the ground with a long-handled brush where you "
     "can, never on a wet roof."),
    (r"\bsolar (?:panels? )?(?:work|make (?:power|electricity))\b[^?]*\b(?:winter|cold|snow|cloud\w*|overcast|rain\w*)\b|"
     r"\b(?:winter|cloudy|overcast)\b[^?]*\bsolar\b[^?]*\bwork",
     "Solar panels do work in winter and in clouds, but less. Cold itself helps (panels are more efficient cold), "
     "but the days are short and the sun low, so expect about a third to half of summer's output. Overcast cuts "
     "output to about 10 to 25%, thin clouds less. Snow blocks them until it slides off (a steep tilt helps). Size "
     "the battery bank and panels for winter, or keep a generator for long gray spells."),
    (r"\bwhat(?:'s| is| are) (?:a )?(?:watt[- ]hours?|kilowatt[- ]hours?|kwh|wh)\b",
     "A watt-hour (Wh) is energy: one watt used for one hour. A 100 W bulb on for 10 hours uses 1,000 Wh, which is "
     "one kilowatt-hour (kWh), the unit on a power bill. Watts are how fast power is used; watt-hours are how much "
     "over time, which is what batteries are rated in (a 12 V, 100 Ah battery holds about 1,200 Wh)."),
    (r"\b(?:convert|change|turn|figure)\b[^?]*\bwatts?\b[^?]*\bamps?\b|\bamps?\b[^?]*\bto watts?\b|\bwatts? to amps?\b",
     "Watts to amps: amps = watts divided by volts. A 1,200 W heater draws 10 A at 120 V, but 100 A from a 12 V "
     "battery through an inverter (plus about 10% for the inverter's losses). Watts = volts times amps, so the same "
     "power at a higher voltage needs fewer amps and thinner wire."),
    (r"\bwhat(?:'s| is| are) (?:a |an )?(?:manual |automatic |generator |breaker )?(?:transfer switch|interlock)",
     "A transfer switch connects a generator to chosen house circuits while cutting them off from the grid, so "
     "the generator can never feed power back down the line (which can kill a lineworker and burn out the "
     "generator when power returns). A manual one is a small panel of switches; an automatic one starts a standby "
     "generator itself. A breaker interlock kit does the same job on the main panel more cheaply. A licensed "
     "electrician installs either, usually with a permit."),
    (r"\bback ?feed|\bsuicide cord\b|\b(?:male[- ]to[- ]male|double[- ]male)\b|\bgenerator\b[^?]*\b(?:dryer|wall) "
     r"(?:outlet|plug|receptacle)",
     "Never backfeed a house through a dryer or wall outlet with a double-male cord. It sends power out to the "
     "lines, where it can kill a lineworker, it leaves live bare prongs on the cord, and when grid power returns it "
     "can wreck the generator or start a fire. It's illegal almost everywhere. The safe ways: an inlet box with a "
     "transfer switch or breaker interlock put in by an electrician, or extension cords from the generator straight "
     "to the things you need."),
    (r"\binverter generators?\b[^?]*\b(?:or|vs\.?|versus|against)\b|\b(?:or|vs\.?|versus)\b[^?]*\binverter generators?\b|"
     r"\bwhat(?:'s| is)\b[^?]*\binverter generator\b",
     "Inverter generator against a regular one: an inverter generator makes clean power safe for electronics, "
     "throttles down with the load so it's quieter and uses far less fuel, and is lighter, but costs more per watt "
     "and tops out around 2,000 to 4,000 W (two can be paralleled). A conventional open-frame generator gives more "
     "watts for the money for running a well pump, freezer and house circuits, but is loud and thirsty. For "
     "computers, a fridge's electronics and quiet, inverter; for big loads cheaply, conventional."),
    (r"\bground(?:ing)?\b[^?]*\b(?:portable )?generator\b|\bgenerator\b[^?]*\bground(?:ing| rod)\b",
     "Grounding a portable generator: most need no ground rod when used on their own with cords plugged into the "
     "generator, because the frame is bonded inside (the manual says so). It does need one when it feeds a building "
     "through a transfer switch that switches the neutral, or when the manual calls for it: an 8 ft copper rod "
     "driven by the generator, with 10 or 12 gauge copper wire to its grounding lug. Follow the manual and your "
     "electrician; never ground it to a gas line."),
    (r"\bwhat (?:can|will|could) (?:i |a |my )?(?:run|power)\b[^?]*\b\d[\d,]* ?(?:watt|w)\b[^?]*\bgenerator\b|"
     r"\b\d[\d,]* ?(?:watt|w) generator\b[^?]*\b(?:run|power)\b",
     "What a generator runs: add the running watts of everything on at once and keep it under about 80% of the "
     "generator's running rating, then make sure the biggest motor's start-up surge (2 to 3 times its running "
     "watts) fits under the peak rating, starting the biggest load first. About 2,000 W runs a fridge (about 700 "
     "running, 2,000 to start), lights, phones, a TV and a fan, or a small space heater alone; not a well pump, "
     "electric water heater, central AC or electric stove. Tell me the generator's watts and what you'd run, and I "
     "can add it up."),
    (r"^(?![^?]*\b(?:car|truck|phone|aa|aaa)\b)[^?]*\b(?:keep|warm|protect|heat)\b[^?]*\bbatter(?:y|ies)\b[^?]*\b(?:winter|cold|freez\w*)\b|"
     r"\bbattery bank\b[^?]*\b(?:winter|cold|freez\w*)\b",
     "A battery bank in winter: lead-acid loses capacity in the cold (about half near 0 F) and a discharged one can "
     "freeze and crack, so keep it charged and insulated, in a box off the cold floor, and vented. LiFePO4 must not "
     "be charged below 32 F unless it has a built-in heater, so keep it in the heated space or a heated, insulated "
     "box. Aim for about 50 to 80 F. Never a space heater in a battery box."),
    (r"\bwhere\b[^?]*\b(?:put|keep|place|install|mount)\b[^?]*\bbattery bank\b|\bbattery bank\b[^?]*\bwhere\b",
     "Where to put a battery bank: as close to the inverter as you can (short, thick cables), somewhere dry, "
     "50 to 80 F, off a concrete floor, out of reach of children and pets, and never in a living or sleeping space "
     "if it's flooded lead-acid (they give off hydrogen: vent the box up and out). Lithium is cleaner but still "
     "wants a fused main disconnect, a fire-resistant spot and clearance around it. A garage, utility room or "
     "insulated shed is usual; your local code may set more."),
    (r"\b(?:reduce|cut|lower|save)\b[^?]*\b(?:power|electricity|energy) (?:use|usage|bill)?\b[^?]*\b(?:off[- ]grid|"
     r"solar|batter(?:y|ies))\b|\boff[- ]grid\b[^?]*\b(?:reduce|cut|lower|save)\b[^?]*\b(?:power|electricity|energy)\b",
     "Cutting power use off grid: heat, cooling and hot water are the big ones, so do those with wood, propane or "
     "the sun instead of electricity. Then: LED lights, an efficient chest freezer or fridge, a well pump on a "
     "pressure tank, power strips to kill phantom loads, and big jobs (laundry, pumping, charging tools) in the "
     "sunny middle of the day. A cheap plug-in watt meter shows what each thing really uses; measure before you "
     "buy more panels."),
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


WEATHER_TWO = (  # a hundred-and-seventeenth mixed day (2026-12-16): the weather said as it is, last, where nothing else
    # answers; a frost coming and a hot week take the freeze's and the heat's own answers (`_weather_two`)
    (r"\b(?:there'?s|there is) (?:a )?(?:frost|freeze|hard frost|hard freeze) (?:coming|tonight|on the way|expected)\b|\bfrost (?:is )?coming\b", "{freeze}"),
    (r"\b(?:going to|gonna|supposed to|will) be (?:really |very |so )?hot (?:this week|tomorrow|all week|this weekend)\b|\bhot week (?:coming|ahead)\b", "{heat}"),
    (r"\b(?:going to|gonna|supposed to|will) snow (?:tomorrow|tonight|this week|this weekend)\b|\bsnow (?:is )?coming\b|\b(?:snowstorm|blizzard) (?:is )?coming\b",
     "Snow on the way, a quick round: fuel in the truck and the generator, the shovel and sand or salt by the door, "
     "feed and water where you can reach them in deep snow, hay where the animals can get it, the hens' water heater "
     "plugged in, and phones charged. Shovel early and often; push the snow, don't lift it, and take breaks: "
     "shoveling brings on heart attacks."),
    (r"\b(?:it'?s|it is) (?:really |very |so )?windy\b|\b(?:high|strong|big) winds? (?:today|tonight|coming)\b",
     "A windy day: tie down or bring in what can blow (tarps, buckets, trampolines, the hoop house's sides rolled "
     "down), close barn and coop doors on the windward side, skip ladders and roofs, and burn nothing: wind carries "
     "sparks. Stay clear of dead trees and big limbs. If a power line comes down, stay 35 ft away."),
    (r"\b(?:hasn'?t|has not) rained (?:in|for) (?:weeks|days|a month|ages|a while)\b|\bno rain (?:in|for) (?:weeks|days|a month)\b|\b(?:there'?s|there is|we'?re in|we are in) (?:a )?drought\b",
     "A dry spell: water the garden deep and less often (about an inch a week, early, at the roots: soaker hose or "
     "drip), mulch thick, and save the water for the crops that matter most. Watch the well and the stored water, "
     "check stock tanks twice a day, and rest the pasture (rotate, or feed hay before it's grazed to dirt). No burning: "
     "check for a burn ban."),
    (r"\b(?:the )?power (?:might|could|may|is going to|will probably) go out\b",
     "If the power might go out: charge phones and power banks, fill water jugs and the bathtub (for flushing), turn "
     "the fridge and freezer colder and keep their doors shut, put flashlights and batteries where you'll find them "
     "in the dark, and fuel and test the generator (outside only, 20 ft from doors and windows). Say \"the power went "
     "out\" when it goes, and I'll keep the time for the food. \"A storm is coming\" gets the checklist from your "
     "records."),
    (r"\btornado watch\b",
     "A tornado watch means the weather could make one; a warning means one is happening or close, and then you "
     "take shelter. Now: pick the shelter (a basement, or a small inside room on the lowest floor away from windows), "
     "put shoes, a flashlight, helmets or pillows and your phone there, keep alerts or a weather radio on, and get the "
     "animals in while there's time. A mobile home isn't safe: know where you'd go."),
    (r"\b(?:going to|gonna|supposed to|will) (?:be|get|go) (?:below|under) zero\b|\b(?:below|sub) ?zero (?:tonight|tomorrow|this week|coming)\b",
     "Below zero: drip the faucets on outside walls and open the sink cabinets, keep the well's pump house above "
     "freezing, check the animals' water twice a day (heated buckets or a tank heater), give them extra hay (digesting "
     "it warms them) and a dry shelter out of the wind, plug in the truck's block heater, and dress in layers: in "
     "wind, frostbite starts on bare skin in minutes."),
    (r"\b(?:too|really|so) cold (?:for|out for) (?:the |my |our )?(?:goats?|chickens?|hens|pigs?|cows?|cattle|sheep|rabbits?|horses?|animals?|livestock|ducks?|turkeys?|calves|lambs)\b",
     "Cold for the animals: most livestock handle cold well if they're dry and out of the wind. Give a draft-free "
     "shelter with deep, dry bedding, extra hay (digesting it makes heat), water that isn't frozen (heated buckets or "
     "tank heaters, checked twice a day), and extra care for the very young, the old and the thin. Shivering, "
     "huddling or ice on a wet coat: get them in and dry them."),
    (r"\bwind\b[^?]*\b(?:knocked|blew|took|pushed) (?:over |down )?(?:the |my |our |a )?fence\b|\bfence\b[^?]*\bblew (?:over|down)\b",
     "The wind took a fence down: get the animals in or away from the gap first, then a quick fix: stand the posts up, "
     "brace or tie them, and run a temporary electric strand or panels across the gap. Reset the posts properly once "
     "the ground allows: deeper, tamped in layers, with braced corners."),
    (r"\b(?:the )?(?:driveway|steps|walk|walkway|sidewalk|porch|path) (?:is|are) (?:icy|slick|slippery|iced over)\b",
     "An icy driveway or steps: sand, kitty litter or wood ash for grip (safe for concrete and animals), ice melt on "
     "the paths you walk, and clear snow before it gets packed down. Walk flat-footed with short steps, and keep a "
     "hand free for the rail."),
    (r"\bair quality is (?:bad|poor|terrible|unhealthy)\b",
     "Bad air (smoke or ozone): stay in with the windows shut, run the AC on recirculate and an air purifier if you "
     "have one, skip hard outdoor work or do it early, and wear an N95 if you must work outside (a cloth mask doesn't "
     "stop smoke). Give the animals shade, water and rest. Trouble breathing or a tight chest: call your emergency "
     "number."),
    (r"\b(?:it'?s|it is) (?:really |so |very )?foggy\b|\b(?:thick|heavy|dense) fog (?:out|outside|today|this morning)\b",
     "Driving in fog: low beams (high beams bounce back at you), slow down and leave lots of room, follow the right "
     "edge line, and put the hazards on if you pull over, well off the road. Thick fog: wait it out if you can."),
)


def _weather_two(answer: str) -> str:
    """WEATHER_TWO's answer, with a frost coming given the freeze's own answer and a hot week the heat's."""
    if answer in ("{freeze}", "{heat}"):
        start = "A freeze tonight" if answer == "{freeze}" else "A heat wave for the animals"
        return next(a for _, a in PREPARE + WINTER + RULES if isinstance(a, str) and a.startswith(start))
    return answer


POWER_TWO = (  # a hundred-and-twenty-ninth mixed day (2026-12-17): solar, batteries and generators said as they are;
    # checked last, so the older rows' answers stand
    (r"\bgenerator\b[^?]*\b(?:runs?|running|starts?)\b[^?]*\b(?:no (?:power|electricity|output|voltage)|nothing comes out|"
     r"won'?t power|not putting out|isn'?t putting out|no juice)\b",
     "A generator that runs but puts out no power: first the breakers on the generator itself (reset them) and the "
     "outlet's GFCI button; then the cord and what's plugged in. Still nothing: a generator that sat a long time can "
     "lose the small magnetism it needs to start making power, and is \"flashed\" back (a drill run backwards "
     "plugged into it while it runs, or a 12 volt battery on the field leads, by its manual); after that, worn brushes "
     "or a failed voltage regulator. Test with a meter, and only a person who knows the inside of one goes in."),
    (r"\b(?:battery bank|batteries|battery)\b[^?]*\b(?:is |are |'s |getting |running )(?:low|almost dead|nearly dead|"
     r"almost empty|down to \w+)\b",
     "A low battery bank: cut the loads to the essentials now (the fridge or freezer, a few lights, the water pump "
     "only when needed), and charge it: run the generator through the charger or inverter-charger until it's full, "
     "not just a little. Lead-acid batteries hurt by sitting low: try not to take them below half, and bring them to "
     "full often. Lithium can go lower, to its own cutoff. A bank low every morning is one too small for the night's "
     "loads, or panels too small to refill it."),
    (r"\blights?\b[^?]*\b(?:flicker\w*|dim\w*|blink\w*)\b[^?]*\b(?:pump|fridge|freezer|compressor|well|motor|saw|"
     r"microwave|kicks? on|starts?)\b",
     "Lights dimming or flickering when the pump or a motor starts: the motor's starting surge (several times its "
     "running draw) pulls the voltage down for a moment. Common causes: wire too small or too long between the "
     "batteries and the inverter, loose or corroded connections (check them warm to the touch), an inverter near its "
     "limit, or a weak battery bank. Tighten and clean the connections, size the cables up, and a soft starter on the "
     "pump cuts its surge. Flickering on the grid when a big motor starts is the same, and a loose neutral is the "
     "dangerous one: an electrician."),
    (r"^(?![^?]*\b(?:fence|gate|door|cabinet|wall|siding|curtain|privacy)\b)[^?]*\b(?:solar )?panels?\b[^?]*\b(?:less power|low output|not making (?:enough|much)|making less|under ?perform\w*|"
     r"only (?:making|putting out|getting))\b",
     "Panels making less than their rating is normal: in real sun they make about 70 to 80% of it, and less when hot, "
     "low in the sky, or in winter. Beyond that, check: shade on any part (even a little on one cell cuts a whole "
     "string), dirt, pollen or snow (wash them with water and a soft brush early or late), the tilt, and every "
     "connection and fuse from the panels to the charge controller. Compare each string with a meter in full sun: one "
     "low string has the fault."),
    (r"\binverter\b[^?]*\b(?:is |gets |getting |running |feels )?(?:hot|warm|overheat\w*|too hot)\b",
     "A hot inverter: it's working near or past its limit, or it can't breathe. Give it room and airflow (not in a "
     "closed cabinet, its fan not blocked by dust), keep it out of the sun and a hot room, and check the load against "
     "its continuous rating: a heater, kettle or microwave on a small inverter overheats it. Most shut down to protect "
     "themselves; a burning smell or melting means turn it off and disconnect it."),
    (r"\bextension cords?\b[^?]*\b(?:warm|hot|melt\w*|burning|soft)\b",
     "A warm extension cord is carrying more than it's made for, and can start a fire: unplug it. Use a heavier one "
     "(12 gauge for heaters, tools and anything over about 10 amps; 10 gauge for long runs), unrolled all the way "
     "(a coiled cord heats up), never under a rug, and one thing on it rather than a power strip. A hot plug or "
     "outlet is a loose or worn connection: replace that end or have the outlet looked at."),
    (r"^(?![^?]*\b(?:fence|gate|door|cabinet|wall|siding|curtain|privacy)\b)[^?]*\b(?:solar )?panel\b[^?]*\b(?:cracked|broken|shattered|chipped)\b|\b(?:cracked|broken|shattered)\b[^?]*\bsolar panel\b",
     "A cracked solar panel still makes power, so the frame and wires stay live in daylight: wear gloves, and cover "
     "it with something opaque before you disconnect it. Water gets in through the crack and corrodes it, and it can "
     "cause a ground fault, so plan to replace it with a matching one (same voltage and current). A clear sealant "
     "or tape keeps water out for a while; check the warranty and home insurance for hail."),
    (r"^(?![^?]*\b(?:fence|gate|door|cabinet|wall|siding|curtain|privacy)\b)[^?]*\b(?:solar )?panels?\b[^?]*\b(?:shade|"
     r"shaded|shadow\w*)\b",
     "Shade costs more than you'd think: shade on part of one panel can cut a whole string. Trim or remove what casts "
     "it if you can, and move panels where the sun reaches 9 to 3. If the shade can't be helped: wire panels so the "
     "shaded ones are on their own string or in parallel, or use microinverters or optimizers so one shaded panel "
     "doesn't pull the others down. Afternoon shade costs less in the morning-sun months; track it through the year."),
    (r"\bgenerator\b[^?]*\b(?:leak\w*|dripping|losing) (?:oil)?\b|\boil\b[^?]*\b(?:leak\w*|dripping)\b[^?]*\bgenerator\b",
     "A generator leaking oil: on level ground, check it isn't overfilled (extra oil is pushed out the breather), "
     "then wipe it clean and run it a few minutes to see where it starts: the drain plug and its washer, the oil "
     "filter if it has one, the fill cap's seal, or the crankcase gasket. A tilted or tipped-over generator leaks oil "
     "into the air filter: clean or replace it. Keep oil off the hot muffler, and don't run it low."),
    (r"\bpropane (?:generator|heater|tank)\b[^?]*\b(?:cold|freez\w*|winter)\b|\b(?:cold|freez\w*|winter)\b[^?]*\bpropane "
     r"(?:generator|tank)\b",
     "Propane in the cold: below about 20 F a tank makes vapor slowly, and a small tank (a 20 or 30 lb cylinder) can't "
     "keep up with a generator, so it sputters or quits, worse as the tank empties. Use a larger tank (100 lb or more) "
     "or two tied together, keep it over 30% full, and keep it out of the wind; a tank blanket made for it helps. "
     "Never heat a tank with a flame or a heat gun. Frost on the outside of the tank shows it's struggling."),
)


STORM_TWO = (  # a hundred-and-thirty-fourth mixed day (2026-12-17): a storm's damage said as it is; last of all
    (r"\b(?:limb|branch|widow ?maker)\b[^?]*\b(?:hanging|hung up|caught|cracked|broken)\b[^?]*\b(?:over|above|on|near) (?:the |my |our )?"
     r"(?:house|roof|porch|driveway|shed|barn|coop|deck|power lines?|lines?)\b",
     "A limb hanging over the house: stay out from under it, and keep everyone else out too (a hung limb, a "
     "widowmaker, can drop with no warning). Never climb up to it or cut it from a ladder. Near a power line: call "
     "the power company and stay 30 ft away. Over the roof or a building: a tree service or arborist with a bucket or "
     "climbing gear takes it down in pieces; your insurance often pays for one that fell or is threatening the house."),
    (r"^(?![^?]*\b(?:on|across|onto|into|through) (?:the |my |our |a )?(?:house|fence|truck|car|roof|lines?|power lines?|"
     r"barn|shed|coop|someone|him|her|them)\b)[^?]*?(?:\b(?:wind|storm)\b[^?]*\b(?:knocked|blew|brought|took) (?:down|over)\b"
     r"[^?]*\btrees?\b|\b(?:wind|storm)\b[^?]*\b(?:knocked|blew|brought) (?:a |the |some |two |three )?trees? (?:down|over)\b|"
     r"\btrees? (?:blew|came|went|fell) (?:down|over)\b)",
     "A tree down from the wind: look up and around first, for power lines in it (stay 30 ft away and call the power "
     "company) and for limbs still hanging. Cutting a blown-down tree is the most dangerous chainsaw work there is: "
     "the trunk and branches are bent under tension and can spring or roll. Cut the small limbs first, stand on the "
     "uphill side, watch which way the wood is pinched, and never cut a root plate still attached (it can tip back "
     "upright). Big or tangled ones are a job for someone with experience; it'll be firewood either way."),
    (r"\bsnow\b[^?]*\b(?:too deep|too much)\b[^?]*\b(?:get out|go anywhere|drive|leave|get to)\b|\b(?:snowed|drifted) in\b|"
     r"\bcan'?t get out (?:of the driveway|for the snow)\b",
     "Snowed in: stay put if you can, since the roads are usually worse than the driveway. Clear a path to the "
     "animals, the woodpile and the generator first, and keep the furnace, dryer and generator exhausts clear of "
     "snow (carbon monoxide). Shovel in layers, pushing rather than lifting, and rest often: heart attacks while "
     "shoveling are common. Water for the animals and fuel come next. If someone needs a doctor, call your emergency "
     "number rather than try to drive out."),
    (r"\b(?:barn|shed|coop|garage|stall|gate) (?:door )?(?:blew|blown|flew|swung) (?:open|off|shut)\b|\b(?:wind|storm)\b[^?]*\b"
     r"(?:ripped|tore) (?:off )?(?:the |my |our )?(?:barn|shed|coop|garage) door\b",  # never "blew the door open"
     # (tests/test_mixed_day_sweep_seventy_six.py)
     "A barn or shed door blown open: get the animals counted and back in first, and look for anything loose they "
     "could get into (feed, chemicals) or out through. Close it with the wind at your back, not between you and "
     "it, and hold it with a drop pin, a hook and eye, or a board across until you can fix the latch. A sliding door "
     "needs a stop at the bottom track so it can't swing out of it; a hinged one, a heavier hinge or a cane bolt."),
    (r"\btrampoline\b[^?]*\b(?:blew|blown|flew|tipped|took off|went flying)\b",
     "A trampoline that blew away: check it didn't land on a power line, a car or a fence first. Look it over before "
     "anyone uses it again: bent legs or a torn mat make it unsafe. Next time, stake it down with a trampoline "
     "anchor kit (corkscrew stakes and straps, one per leg) before storm season, or take it apart and lay the frame "
     "flat when high wind is coming."),
    (r"\b(?:coop|chicken coop|hen house|run|duck house|rabbit hutch|hutch)\b[^?]*\b(?:flooded|got flooded|under water|"
     r"underwater|soaked|wet inside)\b",
     "A flooded coop: get the birds onto dry ground or into a dry shed or garage first, with dry bedding, food and "
     "water, and dry off any that are soaked (a towel and a warm spot; chicks need heat). Throw out wet bedding and "
     "any feed that got wet, since it molds and can make them sick. Let the coop dry fully, clean and sanitize it, "
     "then raise it on blocks or move it to higher ground before the next storm, and check the birds for a few days "
     "for sneezing or droopiness."),
    (r"\b(?:garden|plants|tomatoes|crops|beans|corn|squash|lettuce)\b[^?]*\b(?:hailed on|got hail|hail damage|hail "
     r"(?:shredded|hit|beat|got|ruined|wrecked))\b|\bhail\b[^?]*\b(?:shredded|beat up|ruined|wrecked|hit|got) (?:the |my |our )?"
     r"(?:garden|plants|tomatoes|crops)\b",
     "A garden hit by hail: wait a few days before deciding what's lost; plants often recover more than it looks the "
     "first morning. Trim off shredded leaves and broken stems with clean cuts (torn ones let disease in), and pick "
     "bruised fruit before it rots. A light feeding helps them regrow. Plants snapped at the base, or young ones "
     "flattened early in the season, are worth replanting; there's often time for a quick crop like beans, lettuce "
     "or squash."),
)


def _same_as(start: str) -> str:
    """The answer an older row already gives, found by its first words, so a new wording reuses it: this file's
    tables first, then core/house_fixes' (cleaning a chimney lives there) and core/woods_rules' (wood too wet to burn,
    sweep 154); neither imports anything of this file's."""
    from core import house_fixes, woods_rules

    tables = [COLD, POWER, WATER, RADIO, SANITATION, WINTER, PREPARE, RULES]
    tables += [t for module in (house_fixes, woods_rules) for t in vars(module).values()
               if isinstance(t, tuple) and t and all(isinstance(r, tuple) and len(r) == 2 for r in t)]
    return next(answer for table in tables for _, answer in table
                if isinstance(answer, str) and answer.startswith(start))


BURNING_FAST = ("A wood stove eating through wood fast: too much air, first: once the fire is going well, turn the air "
                "control down a step at a time until the flames are lazy but not smoky. Then the wood: small splits and "
                "softwood burn fast, so load bigger splits of seasoned hardwood (oak, maple, hickory), packed tight, "
                "for long burns. Air sneaking in also does it: test the door gasket with a dollar bill shut in the door "
                "(it should drag) and look for cracks. The stovepipe glowing, roaring or the stove top red: shut the "
                "air all the way, keep the door closed, and if the chimney roars, call your emergency number.")

WOODHEAT_TWO = (  # a hundred-and-thirty-fifth mixed day (2026-12-17): wood heat said as it is; last of all, where an older
    # row's answer fits it's reused (`_same_as`)
    (r"\bchimney\b[^?]*\b(?:needs?|due for|overdue for) (?:a )?(?:cleaning|clean|sweep\w*)\b", _same_as("Cleaning a chimney yourself")),
    (r"\b(?:there'?s|there is|lots of|full of|a lot of) creosote\b|\bcreosote (?:is )?(?:in|build\w*|built up)\b", _same_as("Creosote:")),
    (r"\b(?:fire|stove)\b[^?]*\b(?:hard|tough|slow) to (?:start|light|get going)\b", _same_as("Lighting a wood stove")),
    (r"\bwood ?stove (?:is )?(?:way |too |really |so )+hot\b|\bwood ?stove (?:is )?(?:running|getting) (?:too )?hot\b",  # a bare
     # "the stove" may be the kitchen's (tests/test_mixed_day_sweep_sixty_eight.py)
     _same_as("A wood stove running too hot")),
    (r"\b(?:stove|fire|fireplace)\b[^?]*\b(?:burn\w*|go\w*|eat\w*) (?:through|up) (?:the )?(?:wood|firewood|logs) (?:too |so |really )?"
     r"fast\b", BURNING_FAST),
    (r"\b(?:running|getting|we'?re|i'?m) (?:low|short) on (?:fire ?wood|wood)\b|\b(?:fire ?wood|wood ?pile)\b[^?]*\b(?:running "
     r"low|almost gone|nearly gone|won'?t last)\b",
     "Running low on firewood: a typical house heated by wood burns 3 to 6 cords a winter, roughly a cord a month in "
     "the cold. Buy or cut now rather than later (seasoned wood sells out by midwinter); kiln-dried bundles or "
     "compressed wood bricks fill a gap. Green wood bought now won't burn well until next year, so mix it with dry, or "
     "split it small and stack it near (not against) the stove to dry. Stretch what's left by closing off rooms, "
     "sealing drafts, and burning hot fires with the air turned down once going."),
    (r"\b(?:log )?splitter\b[^?]*\b(?:hard to start|won'?t start|doesn'?t start)\b",
     "A log splitter that's hard to start: in the cold, the hydraulic fluid is thick, so put the lever in neutral and "
     "let it idle a few minutes before splitting. For the engine: fresh gas (old gas is the usual cause), the choke "
     "on cold, the fuel valve open, oil at the full mark (many shut off when low), and a clean spark plug and air "
     "filter. Still nothing: drain the carburetor bowl; varnish from old fuel clogs it."),
    (r"\b(?:wood|logs|fire in the (?:wood ?)?stove)\b[^?]*\b(?:smolder\w*|smoulder\w*|just smokes|won'?t flame|won'?t catch)\b",  # a
     # bare "the fire is smoldering" may be outside (tests/test_mixed_day_sweep_thirty_four.py)
     "A fire that smolders: it's starved of air or the wood is wet. Open the air control and damper all the way until "
     "it flames well, and split the wood smaller. Wood that hisses or bubbles at the ends is too wet (over 20% on a "
     "meter). Rake the coals toward the front where the air comes in, and add two or three pieces with gaps between, "
     "never one tight log on a weak fire. Smoldering builds creosote fast, so get it burning hot."),
    (r"\bchimney\b[^?]*\b(?:draft\w*|draw\w*|blow\w*) (?:backwards?|down|the wrong way|in)\b|\b(?:back ?draft|down ?draft)\b",
     "A chimney drafting backwards: the house is pulling air down it. Crack a window near the stove before you light "
     "it, and turn off exhaust fans and the dryer. Warm the flue first with a rolled-up newspaper lit and held up at "
     "the damper until you feel the draw, then light. A chimney shorter than the roof's peak or nearby trees can "
     "cause downdrafts in wind: a taller chimney or a wind cap fixes it. A tight new house may need an outside air "
     "kit for the stove."),
    (r"\bstove\b[^?]*\b(?:smells?|stinks?)\b[^?]*\b(?:when|after|as) (?:i )?(?:light|start|fire)\w*\b|\bnew stove\b[^?]*\bsmell",
     "A stove that smells when lit: a new stove, or one newly painted, smells for the first few fires while the paint "
     "cures: open the windows and run a few small fires, then a hot one. An old stove smelling at the first fire of "
     "the season is dust burning off. A smell of smoke or creosote every time means a draft problem or a dirty "
     "chimney; a sharp chemical or hot-metal smell, look for something too close to the stove."),
    (r"\b(?:fire ?wood|wood|logs)\b[^?]*\b(?:moldy|mouldy|mold|mould|fungus|mushrooms)\b",
     "Moldy firewood: surface mold on wood stacked outside is common and burns off, if the wood is dry inside (split "
     "one and feel it; a meter should read under 20%). Don't bring it into the house to store, since the spores "
     "can bother anyone with asthma or allergies, and keep only a day's wood inside. Wood that's soft, punky or "
     "crumbling has rotted and gives little heat. Stack it off the ground, bark up, covered on top and open on the sides."),
    (r"\b(?:out of|no|all out of|ran out of) kindling\b|\bkindling (?:is )?(?:all )?(?:gone|used up)\b",
     "Out of kindling: split a dry piece of softwood (pine, cedar) into thin sticks, thumb-thick and smaller, with a "
     "hatchet or a kindling splitter. Dry pine cones, fatwood, cardboard, egg cartons and dry bark all work too. "
     "Keep a box of it by the stove and refill it while you're splitting."),
)


WOODHEAT_THREE = (  # a hundred-and-fifty-fourth mixed day (2026-12-17): wood heat said as it is; last of all, older answers
    # reused (`_same_as`)
    (r"\b(?:wood ?stove|stove|chimney|fireplace|flue)\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not|never) draw\w*\b",
     "A stove that won't draw: the flue is cold, blocked or starved of air. Warm it first with a rolled-up newspaper "
     "lit and held up at the damper until you feel it pull. Open the damper and air control all the way. Crack a "
     "window near the stove and turn off exhaust fans and the dryer, which pull against it. Still poor: check for "
     "a blocked cap (bird nests, creosote, a screen clogged with soot) once it's cold, and have it swept. A chimney "
     "lower than the roof's peak or on an outside wall draws badly in the cold and the wind."),
    (r"\b(?:wood ?pile|wood ?shed|fire ?wood|wood ?stack)\b[^?]*\b(?:mice|mouse|rats?|snakes?)\b",
     "Mice in the woodpile: they'll always find it, so keep them from bringing it inside. Stack it at least 20 ft "
     "from the house and off the ground (on pallets or rails), bring in only a day's wood at a time and knock each "
     "piece first, and keep the indoor rack away from walls. Set snap traps under a board or in a box at the stack. "
     "Watch for snakes that follow the mice: wear gloves and lift pieces from the top."),
    (r"\b(?:fire ?wood|wood|logs)\b[^?]*\b(?:(?:too|still) green|green\s*[.!]*\s*$|fresh(?:ly)? cut|unseasoned|not "
     r"seasoned)\b(?![^?]*\bspoons?\b)",
     _same_as("Wood too wet to burn well")),
    (r"\bcord\b[^?]*\b(?:looks? |seems? |is |came |was )?(?:short|small|light|not (?:a )?full)\b",
     "Checking a cord: stack it tight and measure. A full cord is 128 cubic feet, a stack 4 ft high, 4 ft deep and "
     "8 ft long (length times height times depth). A face cord or rick is one row of 16 in pieces, 4 by 8 ft, about "
     "a third of a cord. Loosely thrown wood in a truck takes about 180 cubic feet to make a stacked cord. Short: "
     "show the seller the measurement and ask for the rest or a refund; many states make the seller give you a "
     "receipt stating the amount."),
    (r"\b(?:wood ?stove|stove|fireplace insert)'?s? door\b[^?]*\b(?:won'?t|doesn'?t|not) (?:close|shut|seal|latch)\w*\b",
     _same_as("Replacing a wood stove's door gasket")),
)


COLD_WEAR = (  # sweep 467: dressing for the cold (each went to the model; layers, hands, feet, the phone and wet boots
    # were older rows, widened instead); last of all, so older winter rows win
    (r"\bdry\w*\b[^?]*\b(?:gloves?|mittens?)\b|\b(?:gloves?|mittens?) (?:are|is|got) (?:all )?(?:wet|soaked|damp)\b",
     "Wet gloves or mittens: pull the liners out and dry them fingers-down on a rack or a boot dryer's glove arms, "
     "at room temperature, never right against a stove or heater (leather cracks and shrinks, and synthetics melt). "
     "Keep a dry spare pair in a pocket and switch as soon as a pair is damp: wet hands lose heat fast."),
    (r"\bfrostnip\b",
     "Frostnip is the first stage of cold injury: skin that goes red then pale, numb or tingling, often the cheeks, "
     "nose, ears or fingertips. Get out of the wind and warm it gently with body heat (fingers in your armpits, a warm "
     "hand over your face); don't rub it. It comes back fully, with pins and needles. Skin that stays white, gray, "
     "hard or waxy, or blisters, is frostbite: get medical care."),
    (r"\b(?:keep\w*|stay\w*)\b[^?]*\bface\b[^?]*\bwarm\b|\b(?:face|cheeks|nose|ears)\b[^?]*\b(?:cold|freezing) (?:outside|in the wind)\b",
     "Keeping your face warm: a neck gaiter or balaclava (fleece or wool) pulled up over the nose and cheeks, a hat "
     "over the ears, and ski goggles in blowing snow. Turn your back to the wind when you can. Watch a partner's face "
     "for pale patches, the first sign of frostnip."),
)


def offgrid_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The roof's first-flush or barrel sums (`_roof_sums`) or an inverter's bank (`_inverter_bank`) when
    his words ask one, else keeping food cold and stored without power (`COLD`), else solar, batteries and
    generators (`POWER`), else water caught, stored, moved and
    cleaned (`WATER`), else radios and staying in touch (`RADIO`), else keeping clean (`SANITATION`), else winter's own (`WINTER`), else getting ready and getting through (`PREPARE`, the tornado's
    from core/storm_ready), else
    the off-grid rule of thumb they ask about (`RULES`, first match), else the weather said as it is (`WEATHER_TWO`:
    snow, wind, a dry spell, an outage ahead, a tornado watch, below zero, cold animals, a fence blown down, ice on the
    steps, bad air, fog; frozen ground and deep snow are core/land_rules' and core/animal_care's), else power troubles
    said as they are (`POWER_TWO`: a generator with no output, a low bank, flickering lights, panels making less or
    shaded or cracked, a hot inverter or extension cord, an oil leak, propane in the cold: sweep 129), else a storm's damage said as it is (`STORM_TWO`: a limb hanging over the
    house, a tree blown down, snowed in, a barn door blown open, a trampoline blown away, a flooded coop, a garden hit by
    hail: sweep 134), else wood heat said as it is (`WOODHEAT_TWO`: a chimney due for cleaning, creosote, a fire hard to
    start, a stove too hot or burning fast, firewood running low, a splitter that won't start, smoldering, a backward
    draft, a smell when lit, moldy wood, no kindling: sweep 135; then `WOODHEAT_THREE`: a stove that won't
    draw, mice in the woodpile, green wood, a short cord, a stove door that won't close: sweep 154; then `COLD_WEAR`,
    wet gloves, frostnip and a cold face: sweep 467), or None."""
    said = str(words or "")
    sums = _roof_sums(said) or _inverter_bank(said)
    if sums:
        return sums
    for pattern, answer in COLD + POWER + WATER + RADIO + SANITATION:  # keeping food cold first (a cold storage sweep, 2026-12-12)
     # radio after (a radio sweep, 2026-12-12); solar, batteries and generators first (an off-grid power sweep two, 2026-12-11), then water (a water sweep, 2026-12-12)
        if re.search(pattern, said, re.I):
            return answer
    for pattern, answer in WINTER:  # winter's own first (a winter sweep two, 2026-12-11)
        if re.search(pattern, said, re.I):
            return answer
    for pattern, answer in PREPARE:  # a preparedness sweep's rows first (2026-12-11)
        if re.search(pattern, said, re.I):
            if answer == "In a tornado warning: ":
                from core import storm_ready
                return answer + storm_ready.TORNADO_NOW
            return answer
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    for pattern, answer in WEATHER_TWO:
        if re.search(pattern, said, re.I):
            return _weather_two(answer)
    for pattern, answer in POWER_TWO + STORM_TWO + WOODHEAT_TWO + WOODHEAT_THREE + COLD_WEAR:  # solar, batteries and generators said as they are
        # (sweep 129), then a storm's damage (sweep 134), then wood heat (sweep 135), last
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
