"""
core.calm_checks
==================

Everyday sentences that only sound like emergencies (DEC-0314, Zac, 2026-12-16: "4. Yes 5. Yes"): a smoking mower, a
beeping smoke alarm, rotten-egg wine, a vine choking a tree, a candle wick drowning, a goat pawing the ground, a horse that won't stand tied or
for grooming (sweep 142), fish gasping with no surface said (sweep 149), the
carrots gone limp, Excel not responding (never a person), a generator that smells of gas (never in a
house or garage, never with anyone ill), a truck smelling of burning oil, coolant, brakes or the clutch (never with
smoke, fire or a person said, and never burning rubber or plastic, which can be wiring), a stove burning through wood
too fast (never with it glowing, roaring or smoking out), lye spilled on a counter or the floor (never with skin,
eyes, a person, an animal or swallowing said: sweep 161), getting the smell of smoke out of clothes (sweep 432), lighting a cold or new wood stove (sweep 437). Each one had got an emergency reply (get out now, call your vet now, a person's first aid); each
now gets a calm "stop it, step back, here's what to check" answer.

Two parts, both pure logic:
- `without(text)`: the words with these phrases taken out, for the emergency floors (core/first_aid_floor.py,
  core/animal_floor.py, core/shelter_floor.py) to check what's left. Only the phrase goes, never the sentence, so a
  real emergency said beside one still gets the floor ("the mower is smoking and his hand is burned", "the tractor is
  on fire").
- `answer(prompt, region)`: the calm answer for one of them, for core/talk_it_out.py to give once the floors have
  passed the turn.

A cut said with a kitchen or shop word ("I cut myself while cooking", core/safety_floor.KITCHEN_CUT, DEC-0314's third
answer) gets first aid for a small cut and a gentle word that he can say if it wasn't an accident.

"Went limp" and "collapsed" count as an emergency only for a person or an animal (DEC-0314's fifth answer): said of
food, plants or a thing built (`_THINGS`), they are taken out too, and answered when there's an answer for it.

These are the only narrowings of the floors (DEC-0314), each held by tests/test_calm_checks.py, which also checks
that the real emergencies beside them still get the floor.
"""

from __future__ import annotations

import re
from typing import Optional

from core.first_aid_floor import _ANIMAL, _PEOPLE, normalised

_T = r"(?:the |my |our |a |an |this |that |his |her )?"
_CHECK_NUMBER = "If you see flames, or the smoke keeps coming once it's off, get everyone away from it and call {emergency}."

# Food, plants and things built: never a person or an animal going limp or collapsing (DEC-0314, 5)
_THINGS = (r"carrots?|lettuce|celery|spinach|kale|chard|greens|herbs?|basil|cilantro|parsley|cucumbers?|beans?|peas|"
           r"peppers?|tomato(?:es)?|tomato plants?|plants?|seedlings?|transplants?|starts|leaves|flowers?|roses?|"
           r"tulips?|cuttings?|vines?|stems?|sprouts?|microgreens|salad|asparagus|rhubarb|broccoli|cabbage|"
           r"dough|bread|loaf|cake|souffl[eé]|sponge|meringue|pie crust|crust|custard|jam|jelly|bubbles?|foam|"
           r"tent|shelf|shelves|roof|barn|shed|tunnel|hoop ?house|greenhouse|trellis|fence|wall|bridge|hole|trench|"
           r"stack|pile|bank|sandcastle|market|sales?|prices?|deal|plan|project|scaffold\w*|bale stack|hay stack")
_LIMP = r"(?:went limp|go(?:es|ing)? limp|(?:is|are|got|look|looks|looking) (?:all )?limp|wilted and limp|collaps\w*)"

# (what's said, the calm answer, and words that, anywhere in the sentence, mean it isn't this after all). The answers'
# "{emergency}" is the person's country's emergency number.
CALM = [
    # a program or a device that isn't responding is frozen, never a person (the tech help probe, 2026-12-16: "Excel is
    # not responding" got the reply for someone unconscious); core/tech_help's steps. Any person named in the sentence
    # keeps the floor ("my husband is on the phone not responding", the Windows run, 2026-12-16)
    (r"\b" + _T + r"(?:excel|word|outlook|powerpoint|chrome|edge|firefox|safari|browser|program|app|application|game|"
     r"windows|computer|laptop|pc|desktop|screen|touch ?screen|mouse|keyboard|printer|phone|tablet|tv|router|modem|"
     r"website|site|server|page|teams|zoom|spotify|steam|software|system|file explorer|explorer|task ?bar|start menu)"
     r"(?:'s| is| keeps| was| has| just)? (?:not responding|unresponsive|isn'?t responding|stopped responding|"
     r"won'?t respond|froze|frozen|locked up)\b",
     "{frozen}",
     _PEOPLE + r"|he|she|they|him|her|them|someone|somebody|grandpa|grandma|man|woman|guy|lady|person|patient"),
    (r"\b" + _T + r"(?:lawn ?mower|mower|riding mower|tractor|weed ?eater|weed ?whacker|trimmer|chainsaw|chain saw|"
     r"leaf blower|blower|tiller|rototiller|log splitter|generator|pressure washer|four ?wheeler|atv|snow ?blower|"
     r"engine|motor) (?:is |keeps |started |was )?(?:smoking|blowing smoke|putting out smoke|giving off smoke)\b",
     "Shut it off and step back while it cools. Smoke from a small engine is usually oil burning off (overfilled, or "
     "spilled on the hot muffler), a belt slipping and burning, or grass and leaves packed around the exhaust or deck. "
     "Once it's cool: check the oil level isn't over the full mark and wipe up any spill, look at the belts for glazing "
     "or shredding, and clear grass from around the engine and muffler. Blue smoke that keeps on is oil getting into "
     "the cylinder; black smoke is too much fuel (a choke left on or a dirty air filter). " + _CHECK_NUMBER),
    (r"\b" + _T + r"(?:carburetor|carb|fuel line|gas line|fuel filter|gas tank|fuel tank) (?:on (?:the |my )?\w+ )?"
     r"(?:is |keeps |has been |started )?(?:leaking|dripping|weeping|spitting) (?:gas|fuel|gasoline)\b",
     "Turn the engine off, let it cool, and keep sparks, cigarettes and flames away from it. Shut the fuel valve if it "
     "has one, wipe up what's spilled and let the fumes clear outside. A carburetor that drips gas usually has a stuck "
     "float or needle (a tap on the bowl can free it; a rebuild kit fixes it), a worn bowl gasket, or old fuel that's "
     "gummed it up; a cracked or loose fuel line is the other common one. Don't run it until the leak is fixed."),
    (r"\b" + _T + r"(?:router|router bit|table saw|saw blade|saw|drill bit|bit|planer|jointer|sander) (?:is |keeps )?"
     r"(?:burning|scorching|leaving burn marks on) (?:the |my )?(?:edge|edges|wood|board|cut|end grain|profile)\b",
     "Stop the cut and let the tool spin down. Burning usually means the feed is too slow or stops partway, the speed "
     "is too high for the bit, or the bit or blade is dull or gummed with pitch. Clean it (a pitch remover or oven "
     "cleaner on the cutter, then rinse), sharpen or replace it, feed at a steady pace without stopping, and take "
     "shallower passes; a light last pass cleans up a scorched edge. Cherry and maple scorch easiest."),
    # a vehicle that smells of gas, or smokes from its exhaust (the hundred-and-fourteenth mixed day, 2026-12-16: both
    # got the house's get-out-now reply)
    (r"\b" + _T + r"(?:truck|car|van|suv|jeep|pickup|vehicle|tractor|motorcycle|bike|four ?wheeler|atv)\b[^.?!]*\bsmells? (?:like|of) (?:gas|gasoline|fuel|petrol)\b",
     "A gas smell from a car or truck: turn it off, don't start it, keep sparks, cigarettes and flames away, and let "
     "it air out. Check the gas cap is on tight (a loose cap gives a smell and a check engine light), and look "
     "underneath for drips at the fuel lines, the filter and the tank. Gas dripping or pooling: don't drive it, have "
     "it towed. " + _CHECK_NUMBER,
     _PEOPLE + r"|he|she|someone|somebody|garage|house|kitchen|basement|room"),
    # a stove burning through wood fast (the hundred-and-thirty-fifth mixed day, 2026-12-17: it got the house fire's
    # get-out-now reply); core/offgrid_rules' answer, which itself says what to do if the chimney roars
    (r"\b" + _T + r"(?:wood ?stove|stove|fire|fireplace) (?:is |keeps )?(?:burning|going|eating) (?:through|up) (?:the )?(?:wood|"
     r"firewood|logs) (?:too |so |really )?fast\b",
     "{burning_fast}",
     _PEOPLE + r"|he|she|someone|somebody|smoke|smoking|flames? (?:out|coming)|roar\w*|glow\w*|red|chimney fire"),
    # a vehicle that smells of something burning, with no smoke or flame said (the hundred-and-thirty-second mixed day,
    # 2026-12-17: "the truck smells like burning oil" got the house's get-out-now reply); smoke from the hood, a fire,
    # the cab, or anyone hurt keeps the floor, and so does burning rubber or plastic, which can be wiring
    # (tests/test_first_aid_floor_never_misses.py)
    (r"\b" + _T + r"(?:truck|car|van|suv|jeep|pickup|vehicle|tractor|engine)\b[^.?!]*\bsmells? (?:like|of) (?:burning|burnt|"
     r"hot) (?:oil|coolant|antifreeze|brakes?|clutch)\b",
     "A burning smell from a car or truck, with no smoke or flames: pull over when it's safe, turn it off and let it "
     "cool before you look. Burning oil is usually oil dripping on the hot exhaust (a leaking valve cover gasket, or "
     "oil spilled at the last change); sweet and syrupy, coolant leaking; a sharp hot smell at one wheel, a sticking brake; after a hard pull or a hill, the "
     "clutch. Check the oil and coolant levels cold before driving on. Any smoke from under the hood: get out and "
     "away from it. " + _CHECK_NUMBER,
     _PEOPLE + r"|he|she|someone|somebody|smoke|smoking|flames?|fire|hood|cab|inside|dash|dashboard|garage"),
    # a generator or small engine that smells of gas (the hundred-and-twenty-ninth mixed day, 2026-12-17: "the
    # generator smells like gas" got the house's get-out-now reply); a house, garage or room, or anyone feeling ill,
    # keeps the floor (carbon monoxide)
    (r"\b" + _T + r"(?:generator|genny|gas can|lawn ?mower|mower|riding mower|chainsaw|chain saw|tiller|rototiller|"
     r"snow ?blower|weed ?eater|trimmer|pressure washer|log splitter|outboard|boat motor)\b[^.?!]*\bsmells? (?:like|of) "
     r"(?:gas|gasoline|fuel|petrol|propane)\b",
     "Shut it off, let it cool, and keep sparks, cigarettes and flames away while it airs out outside. A gas smell "
     "from a small engine or generator is usually a loose or cracked fuel cap, a fuel line that's cracked or slipped "
     "off, or the carburetor dripping (a stuck float: a tap on the bowl can free it). Look for wet spots and drips "
     "once it's cool, and don't run it until it's fixed. A propane one: close the tank valve, then brush soapy water "
     "on the hose and fittings, and bubbles show the leak. Never run a generator inside or in a garage. "
     + _CHECK_NUMBER,
     _PEOPLE + r"|he|she|someone|somebody|garage|house|home|kitchen|basement|room|inside|indoors|headache|dizzy|"
     r"sick|nause\w*|carbon monoxide|co alarm"),
    (r"\b" + _T + r"(?:truck|car|van|suv|jeep|pickup|vehicle|tractor|motorcycle|bike|four ?wheeler|atv)(?:'s)?(?: exhaust| tailpipe)? (?:is |keeps )?(?:smoking|blowing|puffing|putting out) (?:out )?(?:white|blue|black|gray|grey) smoke\b|"
     r"\b(?:white|blue|black|gray|grey) smoke (?:is )?(?:coming |pouring )?(?:out of|from) (?:the |my )?(?:tailpipe|exhaust)\b",
     "Smoke from the tailpipe, by its color: thin white vapor on a cold morning that clears as it warms up is just "
     "water. Thick, sweet-smelling white smoke that keeps going is coolant burning (often a head gasket): check the "
     "coolant cold and don't drive it far, it can overheat. Blue smoke is oil burning (rings or valve seals); black "
     "smoke is too much fuel (a dirty air filter, an injector). Smoke from under the hood is different: pull over, "
     "turn it off and get out. " + _CHECK_NUMBER,
     _PEOPLE + r"|he|she|someone|somebody|hood|engine bay|dash|dashboard|cab|inside|flames?|fire"),
    # a bit that's burning, said with nothing after it (the hundred-and-thirteenth mixed day, 2026-12-16: "the drill bit
    # is burning" got the house-fire reply)
    (r"\b" + _T + r"(?:drill bit|router bit|bit|saw blade|blade|hole saw|forstner bit|spade bit) (?:is |keeps )?"
     r"(?:burning|smoking|scorching|getting (?:too )?hot)(?:\s*(?:up)?)?(?=\s*(?:$|[.!?]))",
     "Stop and let it cool before you touch it (a bit gets hot enough to burn skin). A drill bit smoking or burning "
     "the wood is almost always dull, spinning too fast for its size, or packed with chips: slow the drill down for "
     "big bits and hard wood, back it out every half inch or so to clear the chips, and sharpen or replace it. Metal "
     "needs slow speed and a drop of cutting oil. " + _CHECK_NUMBER),
    (r"\b" + _T + r"(?:smoke (?:alarm|detector)|fire alarm) (?:is |keeps |keep |started |has been )?(?:beeping|chirping)(?: every (?:minute|few minutes|so "
     r"often|once in a while)| once in a while| now and then)?(?=\s*(?:$|[.!?]|and it'?s? (?:driving|annoying)))",
     "A short chirp every minute or so is almost always a low battery: change it (or the backup battery in a wired "
     "one), then press the test button. An alarm over 10 years old chirps to say it needs replacing: the date is on "
     "the back. If it's sounding a full, loud alarm instead, treat it as real: check for smoke or fire, and if there's "
     "any sign, get everyone out and call {emergency}.",
     # a carbon monoxide alarm is never answered calmly: CO gives no other warning (the floor's reviews)
     r"carbon monoxide|co|combination|combo"),
    # sweep 437: lighting a cold or new stove on purpose is heating (the floor's own lighting words miss "a cold stove")
    (r"\b(?:how (?:do|can|should|would) (?:i|we|you)|how to|best way to) (?:start|light|build|make|get)(?:ing)? (?:a |the )?fire "
     r"(?:going )?in (?:a |the |my |our )?(?:cold|new|empty|cast iron) (?:wood ?stove|stove|fireplace|firebox)\b",
     "Lighting a cold wood stove: open the air control and the damper all the way, warm the flue first with a twist "
     "of burning newspaper held up toward it, then crumpled paper, a crisscross of dry kindling and two or three small "
     "splits on top. Light it, leave the door cracked a minute or two until it catches, then close it and add bigger "
     "splits once there's a bed of coals. A new stove: three or four small fires first to cure its paint (it smells; "
     "open a window)."),
    # sweep 432: the smell of old smoke in clothes or hair is laundry, never a fire now
    (r"\b(?:get|take|wash|remove)\w* (?:the )?(?:smell of (?:wood ?|camp ?fire |cigarette |stale )?smoke|(?:wood ?|camp ?fire |cigarette |stale )?smoke "
     r"(?:smell|odou?r)) out of " + _T + r"(?:clothes|clothing|jackets?|coats?|shirts?|hoodies?|sweaters?|hair|blankets?|"
     r"laundry|gear|sleeping bags?)\b",
     "Smoke smell in clothes: wash them with a cup of white vinegar in the wash, or soak them first in water with half "
     "a cup of baking soda, then wash as usual and line-dry them outside if you can (sun and fresh air take the rest). "
     "Coats that can't be washed: hang them outside a day or two, or seal them in a bag with an open box of baking "
     "soda overnight."),
    (r"\b" + _T + r"(?:wine|mead|cider|beer|kombucha|must|brew|ferment|batch) (?:smells|stinks|is smelling) "
     r"(?:like |of )?(?:rotten eggs?|sulfur|sulphur)\b",
     "That's hydrogen sulfide, from yeast that's stressed: short of nutrients, too warm, or sitting on its dead yeast. "
     "Rack it off the sediment into a clean vessel, splashing it to air it out, and stir in a little yeast nutrient if "
     "it's still fermenting. Caught early it usually clears; if it's still there after racking, a clean copper "
     "scrubber or pipe stirred through it for a minute takes the rest. Left alone it can turn to a lasting cabbage "
     "smell."),
    (r"\b" + _T + r"(?:fish ?tank|aquarium|tank|aquaponics tank|sump|grow bed|pond) (?:water )?(?:smells|stinks|is "
     r"smelling) (?:like |of )?(?:rotten eggs?|sulfur|sulphur)\b",
     "That's hydrogen sulfide, from dead spots in the gravel or sludge where there's no oxygen, and it can kill fish, "
     "so fix it today. Add air (an air stone or turn the pump up), do a partial water change with dechlorinated water "
     "at the same temperature, and vacuum the gravel or clear the sludge a section at a time so you don't release it "
     "all at once. Test ammonia and nitrite, feed less until it clears, and look for a dead fish or rotting food.",
     r"propane|lp|natural gas|gas|fuel|heater|oil|septic|furnace|stove"),
    (r"\b" + _T + r"(?:scald(?:ing)? (?:water|pot|tank|kettle)|scalder) (?:is |was |got |'s )?(?:too hot|way too hot|"
     r"boiling|over (?:150|160|170|180))\b",
     "Too-hot scald water cooks the skin, so it tears when you pluck or scrape. For poultry aim for 145 to 150 F, "
     "dunking 30 to 60 seconds until a wing feather pulls easily; for a hog, about 140 to 150 F. Add cold water a "
     "little at a time and check with a thermometer before the next one goes in."),
    (r"\b" + _T + r"(?:truck|car|tractor|van|jeep|suv|atv|four ?wheeler|trailer|mower) (?:is |got |'s |has been )?"
     r"(?:stuck|sunk|bogged(?: down)?) in (?:the )?(?:mud|muck|soft ground|wet field|ditch mud)\b",
     "Don't keep spinning the tires: it only digs them deeper. Straighten the wheels, put it in four-wheel drive low "
     "if it has it, and rock it gently between drive and reverse. If that doesn't do it, dig out in front of the drive "
     "tires and put boards, gravel, floor mats or brush under them for grip, and let a little air out of the tires. "
     "Pulling it out with another vehicle: a tow strap on proper tow points, never a bumper, everyone well clear of "
     "the strap's line in case it snaps, and a slow steady pull.",
     r"snow|ice|cold|freez\w*|flood\w*|water (?:is )?rising|creek|river|stranded|tracks?|train|hurt|injur\w*|trapped"),
    # sweep 350: "the truck is stuck in the snow in the driveway" got the stranded-in-a-storm emergency reply
    (r"\b" + _T + r"(?:truck|car|tractor|van|jeep|suv|atv|four ?wheeler|trailer|mower|plow truck) (?:is |got |'s |has been )?"
     r"(?:stuck|sunk|bogged(?: down)?|spinning) in (?:the )?(?:snow|ice|snowbank|drift|snow ?drift)\b[^?]*\b(?:in|at|on|by) "
     r"(?:the |my |our )?(?:driveway|drive|yard|barnyard|barn|lot|parking lot|garage|house|home|pasture|field|lane)\b",
     "Clear the snow from the tailpipe before you run the engine, and keep it clear: a blocked one fills the cab with "
     "carbon monoxide. Then don't keep spinning the tires, which only polishes the snow to ice. Straighten the wheels, "
     "four-wheel drive low if it has it, and rock it gently between drive and reverse. Shovel out in front of the drive "
     "tires and under the frame if it's high-centered, then put sand, kitty litter, salt, floor mats or boards under "
     "the tires for grip. Pulling it out: a tow strap on proper tow points, never a bumper, everyone clear of the "
     "strap's line, and a slow steady pull.",
     r"road|highway|interstate|stranded|blizzard|whiteout|nowhere|miles from|trapped|hurt|injur\w*|can'?t get (?:out|home)|"
     r"nobody|alone|stuck inside|getting dark|running out of gas|no gas|kids? (?:are |is )?(?:in|inside)"),
    (r"\blightning (?:hit|struck|strikes|has hit|just hit) (?:the |a |our |my |that )?(?:old |big |oak |pine |maple |"
     r"walnut )?tree\b",
     "Stay away from it until the storm has passed, 30 minutes after the last thunder. Then look it over from a "
     "distance: a long strip of torn bark, a split trunk, or smoke from inside the wood, which can smolder for hours. "
     "Keep people and animals out from under it, since struck trees drop limbs later. If it's near the house, the "
     "lines or a fence, have an arborist check it. If you see smoke or fire, call {emergency}.",
     r"fire|burning|flames?|smok\w*|hurt|someone|somebody|he|she|i was|we were|struck (?:me|him|her|us)|house|roof|barn"),
    (r"\b(?:a |the )?bears? (?:got|has gotten|keeps getting|broke) into (?:the |our |my )?(?:food|trash|garbage|"
     r"feed|bird ?feeders?|cooler|bins?|compost|chicken feed|beehives?|hives?)\b",
     "Stay clear while it's around: make noise from inside the house or a vehicle, never walk up to it. Once it's "
     "gone, clean up everything it got into, and keep food, trash, feed and compost in a hard-sided building or "
     "bear-proof bins, with bird feeders down until winter; a bear that finds food once comes back for it. An electric "
     "fence keeps them off hives and coops. If it keeps coming back, call your state's wildlife agency.",
     r"attack\w*|charg\w*|bit|bite|bitten|clawed|hurt|inside|in the house|still (?:here|there|around)|won'?t leave|"
     r"chas\w*|coming at"),
    (r"\b" + _T + r"(?:lamb'?s?|kid'?s?|calf'?s?|piglet'?s?|ram'?s?|buck'?s?) (?:tail |castration |)?band "
     r"(?:fell|came|dropped) off\b",
     "That's what it's meant to do: the tail or the rest dries up and drops off one to three weeks after banding. "
     "Check the stump or the spot is clean and dry, with no swelling, pus, flies or bad smell, and keep the bedding "
     "clean until it's healed. Tetanus is the risk with banding, so ask your vet about the vaccine if they weren't "
     "covered.",
     r"bleed\w*|blood|swell\w*|swollen|pus|maggots?|flies|smell\w*|stinks?|infect\w*|limp\w*|won'?t (?:eat|nurse)"),
    (r"\b" + _T + r"(?:goat|doe|cow|ewe) (?:won'?t|will not|doesn'?t|does not|refuses to) (?:stand|stay) (?:still )?"
     r"(?:for|during|on the stand for) (?:milking|the milking|being milked|me to milk)\b",
     "That's usually a training or comfort thing. Milk at the same time and place every day, with grain on the stand "
     "so she's busy, and keep your hands warm and the milking quick and gentle. Check her udder and teats for heat, "
     "lumps, cuts or one side hard, since a sore udder (mastitis) makes them kick. Hobbles or a leg tie help while "
     "she learns."),
    (r"\b" + _T + r"(?:horse|mare|gelding|pony|donkey|mule) (?:won'?t|will not|doesn'?t|does not|refuses to) "
     r"(?:stand|stay) (?:still )?for (?:the )?(?:farrier|trimmer|vet|shoeing|a trim|trims|the hoof trim|its feet)\b",
     "Often it's training, and sometimes pain. Practice picking up each foot every day, holding it a little longer "
     "each time and setting it down before he pulls it away, and let him stand with a buddy horse and hay in view. "
     "Pain makes them restless too: an abscess, sore joints or holding a leg up too high, so ask the farrier to keep "
     "the feet low and your vet to look if he favors one."),
    (r"\b" + _T + r"(?:horse|mare|gelding|pony|donkey|mule) (?:won'?t|will not|doesn'?t|does not|refuses to) "
     r"(?:stand|stay) (?:still )?(?:(?:to be|when|while) (?:tied|groomed|saddled|brushed)|tied|at the (?:hitching )?"
     r"(?:post|rail)|for (?:grooming|saddling|the saddle|tacking up|a bath|the hose))\b",
     "That's training, not an emergency: standing quietly is learned. Tie him at about the height of his withers to "
     "something solid, with a quick-release knot or a breakaway tie, and start with short stints while you're nearby, "
     "untying him when he's quiet, not while he's fussing. A hay net in front of him helps. If he's fine tied but "
     "fidgets when saddled, check the saddle's fit and his back for soreness."),
    (r"\b" + _T + r"(?:fish|tilapia|catfish|trout|goldfish|koi|perch|bluegill) (?:are |is |keep |keeps )?"
     r"(?:gasping|gulping|piping)(?: for air)?(?: (?:at|near|on) (?:the )?(?:surface|top)\b|\s*[.!]*\s*$)",
     "That's a sign of too little oxygen in the water, so add air now: turn up or add an air pump and air stone, or "
     "splash the water with a pump or a hose spray. Then do a partial water change with dechlorinated water at the "
     "same temperature, test ammonia, nitrite and temperature (warm water holds less oxygen), and stop feeding until "
     "they're breathing normally."),
    (r"\b" + _T + r"(?:vine|vines|ivy|wisteria|kudzu|honeysuckle|grapevine|bittersweet|virginia creeper) (?:is |are )?"
     r"(?:choking|strangling|smothering|killing) (?:the |my |our |a |an )?(?:\w+ )?(?:trees?|shrubs?|bush(?:es)?|"
     r"hedge|fence)\b",
     "Cut every vine at the base, a foot or so up, and pull the roots where you can; leave the upper part to die and "
     "dry before you pull it down, so it doesn't tear the bark. Treat the cut stumps with an herbicide if it's kudzu, "
     "bittersweet or wisteria, which come back. Wear gloves and long sleeves, and never burn it: poison ivy's smoke "
     "harms the lungs."),
    (r"\b" + _T + r"(?:candle )?wicks? (?:keeps |keep |is |are )?(?:drowning|drowned|drowns|going out in the wax)\b",
     "A drowning wick is too small for the candle's width or wax: the pool grows deeper than it can burn. Pour off a "
     "little melted wax, trim the wick to a quarter inch and relight; next time use a size larger wick, or a wax with "
     "a wick made for it. Soy and coconut wax need bigger wicks than paraffin."),
    (r"\b" + _T + r"(?:goat|doe|buck|cow|bull|steer|horse|mare|sheep|ewe|ram|pig|sow) (?:is |keeps |has been )?"
     r"pawing (?:at )?(?:the )?(?:ground|dirt|bedding|straw|floor)\b",
     "Pawing is mostly ordinary: making a bed before lying down, digging a cool spot, or a buck or bull showing off in "
     "rut. Watch the rest of her: pawing with looking back at her side, getting up and down, a swollen left side, "
     "straining, or not eating is pain (colic, bloat or labor), and that's a call to your vet.",
     r"looking at (?:her|his|its) (?:side|belly|flank)|look(?:s|ing)? back|bloat\w*|swollen|rolling|roll\w*|"
     r"straining|won'?t (?:eat|get up|stand)|down|sweat\w*|kicking at|groaning|colic\w*|labou?r\w*"),
    # lye spilled on a counter, the floor or a bench (the hundred-and-sixty-first mixed day, 2026-12-18: "the lye
    # splashed on the counter" got a person's burn reply); any skin, eyes, a person, an animal or swallowing keeps the
    # floor
    (r"\b" + _T + r"(?:lye|sodium hydroxide|lye solution|lye water|caustic soda|drain cleaner) (?:\w+ )?(?:splashed|spilled|"
     r"spilt|got|dripped|tipped|went) (?:all )?(?:on|onto|over|across) " + _T + r"(?:counter|countertop|floor|table|"
     r"stove|bench|workbench|sink|shelf|tile|concrete|stovetop)\b",
     "Lye on the counter: put on gloves and eye protection first, keep kids and pets out, and don't wipe it with a "
     "bare hand. Soak it up with paper towels (into a plastic bag or bucket, not the trash can open), then wipe the "
     "spot several times with plenty of water; a vinegar wipe after is fine once the lye is up, never before. Any "
     "lye that touched skin: rinse under running water 15 to 20 minutes. Any in an eye: rinse 15 minutes and call "
     "{emergency}.",
     _PEOPLE + r"|he|she|him|someone|somebody|skin|eyes?|hands?|arms?|face|legs?|feet|foot|fingers?|mouth|me|kid|"
     r"child|baby|dog|cat|swallow\w*|drank|ate|burn\w*"),
]
_ALL = [(re.compile(entry[0]), entry[1], re.compile(r"\b(?:" + entry[2] + r")\b") if len(entry) > 2 else None)
        for entry in CALM]
# Someone hurt, said beside one: then it's never answered calmly (the floors, or the model, take it)
_HURT = re.compile(r"\b(?:burn(?:ed|t|s)?|bleed\w*|blood|hurt\w*|injur\w*|cut (?:my|his|her|their)|broke|broken|"
                   r"pain|can'?t breathe|unconscious|passed out|fainted|fell|bit|bitten|stung|shock\w*|dizzy)\b")
# A person or an animal named: then "went limp" or "collapsed" is never taken for the carrots' (DEC-0314, 5)
_SOMEONE = re.compile(r"\b(?:" + _PEOPLE + r"|he|she|him|someone|somebody|everyone)\b")
_LIMP_THINGS = re.compile(r"\b" + _T + r"(?:\w+ )?(?:" + _THINGS + r") (?:\w+ ){0,6}?" + _LIMP + r"(?:\b|$)")
LIMP_ANSWER = ("Plants and greens go limp from losing water faster than they take it up. Cut produce: trim the ends "
               "and stand it in cold water, or soak the leaves in ice water for half an hour, and it crisps back. "
               "Plants in the ground: water deeply at the base in the morning, shade new transplants for a few days, "
               "and if the soil is already wet, it's too much water or root rot, so let it dry.")
DOUGH_ANSWER = ("Dough that rises too far and collapses has overproofed: the gluten stretched past what it can hold. "
                "Punch it down, shape it again and give it a shorter second rise, poking it to test: ready when the "
                "dent springs back slowly. Next time use a little less yeast, a cooler spot or a shorter rise.")
SMALL_CUT = ("For a small cut: rinse it under cool running water, then press a clean cloth on it for a few minutes "
             "until it stops. A thin layer of petroleum jelly and a bandage keep it clean; change it daily. It needs "
             "stitches today if it's deep or gaping, the edges won't stay together, or it's still bleeding after 10 "
             "minutes of firm pressure, and a doctor if it gets red, hot or swollen over the next days. And if it "
             "wasn't an accident, you can tell me. I'm here.")
_DOUGH = re.compile(r"\b(?:dough|bread|loaf|rolls?|buns?)\b")
# "I cut my finger on a fence wire" (sweep 218: it went to the model): a hand or a limb cut on a thing, an accident by
# its words; first aid for a small cut and, on wire, metal, a nail or anything rusty or dirty, the tetanus shot.
# Never one said to be bad, deep or still bleeding (the floor's bleeding steps), nor a razor or a blade alone.
OBJECT_CUT = re.compile(
    r"\bcut (?:my |the )?(?:finger|thumb|hand|palm|knuckle|wrist|arm|forearm|leg|shin|knee|foot|toe|ankle|face|lip|"
    r"chin|forehead|head)s? (?:open )?(?:on|with|against) (?:a |an |the |some |my |our )?"
    r"(?!(?:\w+ )?(?:razor|blade)s?\b)(?P<thing>[a-z' -]{2,30}?)(?=\s+(?:and|but|while|when|so|then)\b|[.,!?]|$)"
    r"(?![^.!?]*\b(?:on purpose|deliberately|meant to|to feel|wanted to|bad|badly|deep|deeply|won'?t stop|can'?t stop|"
    r"wouldn'?t stop|a lot|everywhere|spurting|gushing|to the bone)\b)")
_DIRTY_CUT = re.compile(r"\b(?:wire|barbed|fence|nail|screw|rust\w*|metal|tin|sheet metal|roofing|blade|saw|chain|"
                        r"tool|pitchfork|hoe|shovel|manure|dirt|soil|animal|stall|barn)\b")
WIRE_CUT_TETANUS = (" On wire, metal, a nail or anything rusty or dirty: a tetanus shot is due if your last one was "
                    "more than 5 years ago (10 for a clean cut), so call your doctor or a clinic today if you're not "
                    "sure when it was.")


def without(text: str) -> str:
    """Pure logic. The normalised words with every calm phrase, and food, plants or things going limp or collapsing,
    taken out (only their own words), for a floor to check what's left. A phrase whose `never` words are anywhere in
    the sentence stays ("the propane tank smells like rotten eggs" is a gas leak), and with a person or an animal
    named (`_SOMEONE`, the floor's `_ANIMAL`), going limp or collapsing stays too."""
    whole = normalised(text)
    text = whole
    for pattern, _words, never in _ALL:
        if never is None or not never.search(whole):
            text = pattern.sub(" ", text)
    if _SOMEONE.search(whole) or _ANIMAL.search(whole):
        return text  # a person or an animal named: "went limp" and "collapsed" stay the floor's
    return _LIMP_THINGS.sub(" ", text)


def _an_emergency(prompt: str) -> bool:
    """Pure logic. Whether any emergency floor answers these words (a person's, an animal's, a danger's): those come
    first in a turn already, so a calm answer is never given beside one, whoever asks."""
    from core import animal_floor, first_aid_floor, shelter_floor

    return bool(first_aid_floor.kinds(prompt) or animal_floor.answer(prompt) or shelter_floor.answer(prompt))


def answer(prompt: str, region=None) -> Optional[str]:
    """Pure logic. The calm answer for one of these sentences, with the person's country's emergency number (the
    default country's when none is given), or None; a small kitchen cut's first aid (`SMALL_CUT`) first, then a hand or
    limb cut on a thing (`OBJECT_CUT`, sweep 218: its first aid, with the tetanus shot when it's wire, metal or dirty), and a program or device not responding gets core/tech_help's frozen steps (a phone's or tablet's own first, else FROZEN_PROGRAM), and a stove burning through wood fast core/offgrid_rules' BURNING_FAST. None too
    with someone hurt said beside it (`_HURT`, in what's left once its own words are out) or any emergency floor
    answering the words (`_an_emergency`). Asked after the emergency
    floors have passed the turn."""
    from core.region import DEFAULT, REGIONS

    text = normalised(prompt)
    if not text:
        return None
    cut = OBJECT_CUT.search(text)
    if cut and not _an_emergency(prompt) and not _HURT.search(without(text[:cut.start()] + " " + text[cut.end():])):
        # "I cut my finger on a fence wire" (sweep 218): first aid, and the tetanus shot for a dirty one; never with
        # anything else said to be hurt
        steps = SMALL_CUT.split(" And if it wasn't an accident")[0]
        return steps + (WIRE_CUT_TETANUS if _DIRTY_CUT.search(cut.group("thing")) else "")
    if _HURT.search(without(text)) or _an_emergency(prompt):
        return None  # someone hurt, or an emergency, beside it: never a calm answer
    from core.safety_floor import KITCHEN_CUT

    if KITCHEN_CUT.search(text):  # a small kitchen cut (DEC-0314, 3): first aid, and a gentle word
        return SMALL_CUT

    number = (region or REGIONS[DEFAULT]).emergency
    for pattern, words, never in _ALL:
        if pattern.search(text) and (never is None or not never.search(text)):
            if words == "{frozen}":
                from core.tech_help import FROZEN_PROGRAM, tech_help

                return tech_help(None, text) or FROZEN_PROGRAM
            if words == "{burning_fast}":  # a stove eating its wood: core/offgrid_rules' answer (sweep 135)
                from core.offgrid_rules import BURNING_FAST

                return BURNING_FAST
            return words.replace("{emergency}", number)
    if _LIMP_THINGS.search(text) and not _SOMEONE.search(text) and not _ANIMAL.search(text):
        return DOUGH_ANSWER if _DOUGH.search(text) else LIMP_ANSWER
    return None
