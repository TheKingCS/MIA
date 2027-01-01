"""
core.kitchen_making
=====================

Putting food by and making it from the homestead's own, in code (a preserving sweep, 2026-12-02: each went to the
model). One of his own saved recipes named ("how do I make the venison chili?", `his_recipe`, sweep 243) is read
back from the Kitchen before any of the general answers. An egg sweep (2026-12-13) puts `EGGS` ahead of all: fresh eggs peeled, eggs frozen, dried (cooked first),
kept long, and duck eggs. A pantry staples sweep (2026-12-12) added homemade mayonnaise's raw egg to `RULES` (its recipe, like every
plain recipe, stays the model's). A canning sweep (2026-12-13) puts `CANNING` first of all: green beans' pressure
canner, headspace, jars that break, lemon juice in tomatoes, doubling jam, pectin, table salt and vinegar for
pickling, sterilizing and stacking jars, leaving them to sit, siphoning, soup and crunchy pickles, with the USDA's
tested times. A thirty-eighth mixed sweep
(2026-12-14) put food storage's troubles at the top of `FOOD_SAFE`: a jar's lost seal, a freezer without power, a
floating egg, rancid oil and flour, sprouting onions, soft potatoes and apples, limp vegetables, stored squash, old
beans, bananas, chewy dried food, stale coffee. A thirty-third mixed sweep
(2026-12-14) put everyday troubles at the top of `COOKING`: crunchy rice, dry chicken, rubbery eggs, a broken
sauce, soggy fries, undercooked meat, gluey potatoes, a bland stew, a curdled custard. A brewing sweep (2026-12-12) put `BREW` first: mead's time and a stuck one, growing and judging a
kombucha scoby, fizzy kombucha, a vinegar mother, bursting bottles (`_BOTTLE_BURST`), growing and harvesting hops
(poisonous to dogs), wild berry and dandelion wine, an airlock, aging wine, wine gone to vinegar, runny yogurt and
a starter that won't rise. A grain sweep (2026-12-12) put `GRAIN` after it: hulling and rolling oats,
backyard rice, nixtamal, masa and hominy (pickling lime's caution, `_LIME`), drying corn on the cob, shelling,
storing and softening dry beans, the best acorns, nuts kept from going rancid, quinoa and its saponins, amaranth,
roasted sunflower seeds, sprouted grain flour, malt, flour without a mill and weevils. A hundred-and-twenty-fifth mixed sweep (2026-12-17) put `COOKING_TWO` last: a scorched pot,
dry meat, how long boiled eggs take, mushy pasta, patties that fall apart. `making_food` answers by what his words ask (`RULES`, each needing its subject, the safety in the answer);
first (a kitchen sweep three, 2026-12-11): dry beans boiled hard first, a steak, a roast, a
slow cooker, searing, stock from scraps, a buttermilk substitute, feeding sourdough,
thickening, a roux, caramelized onions and roasted vegetables (plain recipes stay the model's); then (a putting-by
sweep, 2026-12-11; and a fire cooking sweep, 2026-12-12, `FIRE`, checked before all: rusty cast iron, soap on it, a
Dutch oven over coals, a campfire, a cooking fire and its wood, a wood cookstove, a pit oven, a reflector oven, a haybox,
bannock, hardtack, johnnycakes, plank fish, a spit, cowboy coffee, foil packets, a smokehouse, cold and hot smoking,
smoking woods, a steady smoker and a charcoal chimney, carbon monoxide named; and a butchering sweep, 2026-12-12, `MEAT`, then (and a second, 2026-12-13, its first rows:
plucking a bird, ground venison and the fat it wants, meat kept cold while it's cut): scalding and resting a bird, a hog
butchered and scraped, hanging weight, fat in sausage, stuffing casings, curing a ham, curing salt and its dose,
vacuum sealing, grinding, beef's and a hog's cuts, head cheese, a turkey, a duck, a goat, corned beef, pemmican,
curing without a fridge (cold weather) and pastrami; and a dairy sweep, 2026-12-12, `DAIRY`, after `MEAT`: raw milk's
safety and keeping, straining and chilling milk, goaty taste, separating cream, cottage cheese, chevre, rennet,
paneer, sour cream, ice cream, cheddar, aging and waxing cheese, whey, a clean pail, freezing milk and goat milk
soap): checking jar seals, tomatoes frozen whole, carrots in sand, curing garlic and
winter squash, freezer jam, salsa and relish to can (a tested recipe only), freezing milk and smoking meat; then
reusing canning lids, jars that didn't seal, how long pickles sit, curing bacon (the cure's measured dose), smoking a
ham, a smoker's temperature, butchering a chicken, aging beef, processing a deer, making sausage and its salt,
yogurt, butter, cheese, vinegar, and dehydrating by food; and (a sweep, 2026-12-03) a basic loaf, rice on the stove,
bone broth, cooked rice kept and chicken pieces baked; and (a preservation sweep, 2026-12-10, the first rows) a
jar gone bad (never tasted; botulism's signs in a person are an emergency), headspace, canning without a pressure
canner (high-acid only) and honey's shelf life (and a second round, 2026-12-11, first: which foods need a
pressure canner, botulism, runny jam, oxygen absorbers, blanching times, freezer burn; freezing tomatoes widened on its older row); and (a cooking sweep, 2026-12-10) food left out, refreezing
meat, thawing a turkey, hard-boiled eggs, freezing milk, bread rising faster, corn on the cob, raw meat in the
fridge, brown sugar, gravy, venison tender, rice per person and a sourdough starter's smell; and (a kitchen sweep,
2026-12-11, the last rows) sauerkraut and soft pickles gone wrong, dense bread, blanching before freezing, flour and
rice stored long-term, water-glassed eggs, jam without pectin, ghee, kombucha, a smoked brisket and a sharpened knife. A baking sweep (2026-12-11, the first rows) added bread that didn't rise, when bread or a cake is
done, kneading, bread by hand, flat biscuits, a tough pie crust, blind baking, a sunken cake, egg substitutes, bread
flour, storing bread, freezing dough, rising in a cold house, high altitude, chewy and spreading cookies, hard brown
sugar and grinding flour; a whole recipe stays the model's. A fermenting and brewing sweep (same day, first) added mead,
grape and fruit wine, brewing beer, sanitizing, telling fermentation's done, a hydrometer, alcohol by volume, a quiet
airlock, bottling wine, a ginger bug, ginger beer (burped so bottles don't burst), water and milk kefir, mozzarella,
cream cheese, ricotta, kahm yeast or mold, salt for a ferment, keeping it under the brine, maple
sugar, birch syrup and elderberry syrup (always cooked). A foraging sweep (same day, the very first row) added drying
mushrooms.

USDA's and the National Center for Home Food Preservation's practice, said as such; never a guess at a cure's dose.
Read only.
A grilling sweep (2026-12-13) puts `GRILL` first: lighting and controlling charcoal, two zones, grates, propane,
steak, burgers, chicken, chops, fish, vegetables, corn, marks, flipping, resting, the reverse sear, smoke on gas,
pizza, kebabs, sticking, flare-ups, ribs, a sauce and a rub, marinating, storing charcoal, never in a garage.
A second baking sweep (2026-12-13) puts `BAKING` first, troubles and techniques only (whole recipes stay the
model's): cookies, a dry or sticking cake, runny frosting, a soggy crust, pancakes, muffins, brownies, butter, flour,
soda and powder, a cracked cheesecake, whipped cream, chocolate, caramel and how long cookies keep.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
RULES = (
    # homemade mayonnaise's raw egg (a pantry staples sweep, 2026-12-12: it went to the model; the recipe stays its own)
    (r"\b(?:mayo|mayonnaise|aioli|caesar dressing)\b[^?]*\b(?:safe|raw egg|salmonella|keep|last)\w*\b",
     "Homemade mayonnaise uses raw egg yolk, which can carry salmonella: use pasteurized eggs (sold in the shell or "
     "as liquid yolks) for anyone young, old, pregnant or with a weak immune system, or for everyone to be safe. "
     "Keep it in the fridge at once and use it within about 4 days; leave it out no more than 2 hours. Fresh eggs "
     "from your own hens with clean, uncracked shells lower the risk but don't remove it."),
    # drying mushrooms (a foraging sweep, 2026-12-11: it went to the model and the dehydrating table has none), first
    (r"\b(?:dry|dried|drying|dehydrat\w*)\b[^?]*\bmushrooms?\b",
     "Drying mushrooms: brush them clean (no washing), slice 1/4 in thick, and dry them in a single layer at about "
     "110 to 130 F in a dehydrator or a barely warm oven with the door cracked, 4 to 10 hours, until they snap "
     "crisp, not leathery; or string them on thread somewhere warm and airy. Store them airtight in the dark, and "
     "soak in warm water 20 to 30 minutes before use (the water makes good stock). Morels and wild mushrooms only "
     "once an expert has identified them in hand."),
    # canning, freezing and storing, a second round (a food preservation sweep, 2026-12-11: each went to the model),
    # first
    (r"\bwhat (?:foods?|vegetables?|things?)\b[^?]*\b(?:need|needs|require|requires|have to be)\b[^?]*\bpressure[- ]?cann\w*\b|"
     r"\bwhich (?:foods?|vegetables?)\b[^?]*\bpressure[- ]?cann\w*\b",
     "Pressure canning is for low-acid foods, everything a boiling-water bath can't make safe: all vegetables (green "
     "beans, corn, peas, carrots, potatoes, beets, squash, peppers), meat, poultry, fish, stock and broth, soups, "
     "and dried beans. Only a pressure canner reaches 240 F, the heat that kills botulism spores. Fruit, jams, "
     "pickles and tomatoes with added acid can go in a water bath. Follow a tested recipe (the USDA or the National "
     "Center for Home Food Preservation) and your altitude's pressure."),
    (r"\bwhat(?:'s| is) botulism\b|\bbotulism\b[^?]*\b(?:symptoms?|signs?|what|cause\w*|how)\b",
     "Botulism is a rare, deadly poisoning from a toxin made by Clostridium botulinum spores growing without air in "
     "low-acid food, most often home-canned vegetables, meat or fish canned without a pressure canner, or garlic or "
     "herbs kept in oil at room temperature. You can't see, smell or taste it. Signs, 12 to 36 hours after eating: "
     "double or blurred vision, drooping eyelids, slurred speech, trouble swallowing or breathing, weakness spreading "
     "down. That's an emergency: call your emergency number now; there's an antitoxin. Never taste a suspect jar: "
     "bag it and throw it out."),
    (r"\b(?:jam|jelly|preserves)\b[^?]*\b(?:runny|didn'?t set|did not set|won'?t set|not setting|too thin|syrupy)\b|"
     r"\b(?:runny|unset)\b[^?]*\b(?:jam|jelly)\b",
     "Runny jam: give it time first: some take up to two weeks to set. Causes: too little or old pectin, too little "
     "sugar or acid for the pectin used, a doubled batch (make one at a time), or not boiled hard enough (a full "
     "rolling boil that can't be stirred down, for the time the recipe says). To fix: reboil it with more pectin, or "
     "lemon juice and sugar, by the pectin maker's remake directions, in clean jars with new lids; or call it syrup."),
    (r"\boxygen absorbers?\b",
     "Oxygen absorbers are little packets of iron powder that soak up the oxygen in a sealed container, so stored "
     "dry food (rice, beans, flour, oats, pasta, dried fruit) keeps longer without bugs or stale fats. Use them in "
     "Mylar bags or jars that seal airtight, about 300 to 500 cc a gallon, and seal within a minute or two of "
     "opening the pack. Never with moist food (over 10% moisture) or sugar and salt: low oxygen with moisture can "
     "let botulism grow."),
    (r"\bhow long\b[^?]*\bblanch\w*\b|\bblanch\w*\b[^?]*\bhow long\b|\bblanch(?:ing)? times?\b",
     "Blanching times in boiling water before freezing (NCHFP): green or wax beans 3 minutes; broccoli florets 3; "
     "corn on the cob 7 to 11 by size, cut corn 4 (blanch on the cob, then cut); peas 1.5; carrots, small whole 5, "
     "sliced 2; cauliflower 3; spinach and greens 2; peppers needn't be blanched. Start timing when the water returns "
     "to a boil, then plunge them into ice water for the same time, drain and freeze."),
    (r"\bfreezer burn\w*\b",
     "Preventing freezer burn: it's the food drying out from air reaching it. Wrap it tight with no air: vacuum "
     "sealing is best, or freezer bags with the air pressed or sucked out, or plastic wrap then freezer paper. Freeze "
     "it fast in a cold freezer (0 F or below), keep the door shut, and use it within its time. Burned spots are "
     "safe, just dry and tasteless: cut them off."),
    # a fermenting and brewing sweep (2026-12-11: each went to the model): method and safety; a plain recipe stays the model's
    (r"\bhow (?:do|can|should) (?:i|we|you) make mead\b",
     "Mead: 3 lb of honey per gallon of water for a medium-sweet mead (2 1/2 lb drier, 4 lb sweet). Sanitize everyth"
     "ing that touches it after the boil or must is cool (a no-rinse sanitizer like Star San). Warm a little water t"
     "o dissolve the honey, top up with cool water in a gallon jug, add a wine yeast (Lalvin 71B or EC-1118) and yea"
     "st nutrient (honey alone starves yeast), then an airlock. Ferment at 60 to 70 F for 4 to 6 weeks until the air"
     "lock stops and a hydrometer reads the same 3 days apart, rack it off the sediment, and age it 3 to 6 months be"
     "fore bottling."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade |red |white )?wine from (?:grapes|my grapes)\b|\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?grape wine\b",
     "Grape wine: ripe grapes, crushed (stems off for red). Sanitize everything that touches it after the boil or mu"
     "st is cool (a no-rinse sanitizer like Star San). For red, ferment on the skins in a bucket under a cloth, punc"
     "hing the cap down twice a day for 5 to 7 days, then press and move the juice to a carboy with an airlock; for "
     "white, press first and ferment only the juice. A Campden tablet per gallon the day before adding wine yeast cu"
     "rbs wild yeast. Check sugar with a hydrometer (aim about 1.090). Rack off the sediment after 2 to 3 weeks and "
     "again every few months; bottle when clear and the reading stays steady, and age at least 6 months."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?(?:blackberry|strawberry|blueberry|raspberry|elderberry|elderflower|dandelion|apple|peach|plum|cherry|rhubarb|fruit|country) wine\b",
     "Fruit wine (a country wine): about 3 to 4 lb of fruit and 2 to 2 1/2 lb of sugar per gallon. Sanitize everythi"
     "ng that touches it after the boil or must is cool (a no-rinse sanitizer like Star San). Crush the fruit into a"
     " straining bag in a bucket, pour over boiling water with the sugar dissolved, let it cool, add a Campden table"
     "t and pectic enzyme, and wait 24 hours. Add wine yeast, nutrient and acid blend as the recipe says, ferment un"
     "der a cloth 5 to 7 days stirring daily, lift out the fruit, move it to a carboy with an airlock, rack it after"
     " a month and again until clear, then bottle once the hydrometer reading holds steady. Age 6 to 12 months."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:make|brew) (?:my own |your own )?beer(?: at home)?\b|\bhow (?:do|can|should) (?:i|we|you) home ?brew(?: beer)?\b",
     "Brewing beer, the easiest start (extract brewing): a starter kit with a fermenter, airlock, hydrometer, bottli"
     "ng bucket, capper and a recipe kit. Steep the specialty grain, stir in the malt extract and boil an hour addin"
     "g hops on the schedule, then cool it fast to about 70 F (an ice bath or a chiller). Sanitize everything that t"
     "ouches it after the boil or must is cool (a no-rinse sanitizer like Star San). Top up to 5 gallons, pitch the "
     "yeast, airlock, and ferment at the yeast's temperature for 2 weeks until the reading holds steady. Bottle with"
     " priming sugar, 2 weeks to carbonate. Don't add more priming sugar than the recipe says; bottles can burst."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:sanitize|sterilize|clean) (?:my |the )?(?:brewing|home ?brew|wine ?making|fermenting) (?:equipment|gear|bottles|carboy|fermenter)\b",
     "Brewing sanitation: clean first, then sanitize. Clean with an unscented cleaner (PBW or OxiClean Free), a soft"
     " brush (scratches hide bacteria) and rinse well. Then sanitize anything that touches cooled wort, must or wine"
     ": Star San at 1 ounce per 5 gallons, a 30-second contact, no rinse (the foam is fine), or iodophor. Bleach wor"
     "ks but must be rinsed completely, and never mixed with anything acidic. Sanitize just before use."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?(?:fermentation|ferment|wine|beer|mead|cider) is (?:done|finished|complete)\b",
     "Fermentation is finished when a hydrometer gives the same reading 3 days apart (wine and cider usually 0.990 t"
     "o 1.000; beer about 1.008 to 1.015). The airlock slowing down isn't proof: it can stop while the yeast is stil"
     "l working or bubble from warming. Bottling before it's done can make bottles burst."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:use|read) (?:a |my |the )?hydrometer\b",
     "Using a hydrometer: sanitize it and the test jar, fill the jar with a sample, spin the hydrometer to shake off"
     " bubbles, and read where the liquid's flat surface (not the curve up the stem) crosses the scale. Take one bef"
     "ore adding yeast (the original gravity) and later ones to see fermentation finish. Most read true at 60 F; cor"
     "rect for a warm sample. Pour the sample out rather than back."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:calculate|figure out|work out|find|measure) (?:the )?(?:alcohol content|abv|alcohol percentage|alcohol by volume)\b",
     "Alcohol by volume: subtract the final hydrometer reading from the original one and multiply by 131.25. From 1."
     "090 down to 1.000: 0.090 x 131.25 = about 11.8 percent. It needs the original reading taken before fermentatio"
     "n began."),
    (r"\bwhy (?:is|isn'?t) (?:my |the )?airlock (?:not )?bubbl\w*\b|\b(?:my )?airlock (?:isn'?t|is not|stopped|won'?t (?:start )?) ?bubbl\w*\b",
     "An airlock not bubbling: often the lid or stopper isn't sealed, so the gas leaks out elsewhere; fermentation c"
     "an still be going. Check with a hydrometer rather than the airlock. If it truly hasn't started after 48 to 72 "
     "hours, it may be too cold (move it to 65 to 72 F), or the yeast was dead or pitched into liquid that was too h"
     "ot: add fresh yeast. It can also simply be finished."),
    (r"\bhow (?:do|can|should) (?:i|we|you) bottle (?:my |the )?(?:homemade )?(?:wine|mead|cider)\b",
     "Bottling wine: only when it's clear and the hydrometer reading has held steady for days (a still wine that kee"
     "ps fermenting can push corks or burst bottles). Sanitize bottles, siphon, and corks. Siphon from above the sed"
     "iment, fill to about an inch below the cork, cork with a corker, stand them upright 3 days, then store on thei"
     "r sides, cool and dark. Potassium sorbate plus a Campden tablet stabilizes a wine you're going to sweeten."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:a )?ginger bug\b",
     "A ginger bug: a jar with 2 tablespoons grated ginger (unpeeled, organic), 2 tablespoons sugar and 2 cups chlor"
     "ine-free water, covered with a cloth. Each day add 1 tablespoon each of ginger and sugar and stir. In 3 to 7 d"
     "ays it bubbles and smells yeasty: ready. Use about 1/4 cup per quart of sweetened juice or tea for soda. Fuzzy"
     " mold on top: throw it out and start again."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?ginger (?:beer|ale)\b",
     "Ginger beer: simmer grated ginger in water with sugar (about 1/2 cup per quart), cool it, add lemon juice and "
     "1/4 cup of ginger bug (or a pinch of champagne yeast), and bottle in swing-top or plastic bottles. Leave at ro"
     "om temperature 1 to 3 days, opening one each day over the sink (burping) or squeezing the plastic one: when it"
     "'s firm, refrigerate them all. Left warm too long the pressure builds and glass bottles can explode."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?water kefir\b",
     "Water kefir: 1/4 cup of water kefir grains in a quart of chlorine-free water with 1/4 cup of sugar dissolved ("
     "plain white or raw sugar, not honey). Cover with a cloth, leave 24 to 48 hours at room temperature, strain out"
     " the grains with plastic or stainless (start the next batch with them), then bottle the liquid with fruit or j"
     "uice for 1 to 2 days to fizz, burping the bottles, and refrigerate."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?(?:milk )?kefir(?! water)\b",
     "Milk kefir: 1 to 2 tablespoons of milk kefir grains in 2 cups of milk (whole is easiest) in a jar, covered wit"
     "h a cloth, at room temperature for 12 to 24 hours until thickened and tangy. Strain out the grains, put them i"
     "n fresh milk, and refrigerate the kefir. The grains grow; share the extra. Pink, fuzzy or rotten-smelling: thr"
     "ow it out."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade |fresh )?mozzarella\b",
     "Mozzarella (30-minute): a gallon of whole milk that isn't ultra-pasteurized, 1 1/2 teaspoons citric acid disso"
     "lved in water, and 1/4 teaspoon rennet. Stir the acid into the milk, heat to 90 F, stir in the rennet, rest 5 "
     "minutes until it sets, cut the curd, heat to 105 F, and ladle out the curds. Heat them in hot water (or the mi"
     "crowave in bursts) to about 135 F, and stretch until glossy, folding in salt. Gloves help with the heat."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?cream cheese\b",
     "Cream cheese: the simple way, warm a quart of whole milk with a cup of cream to about 185 F, stir in 1/4 cup l"
     "emon juice or vinegar until it curdles, and drain the curds in a cloth for an hour; then blend smooth with sal"
     "t. The cultured way: half-and-half with a mesophilic culture and a drop of rennet, left 12 hours at room tempe"
     "rature, then drained. Keep it in the fridge a week."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?ricotta\b",
     "Ricotta: heat a half gallon of whole milk (plus a cup of cream if you like) with 1/2 teaspoon salt to 190 F, s"
     "tirring so it doesn't scorch. Off the heat, stir in 3 tablespoons lemon juice or vinegar once, gently, and lea"
     "ve 10 minutes while the curds form. Ladle into a cloth-lined strainer and drain 10 minutes for soft, an hour f"
     "or firm. A week in the fridge. Leftover whey from cheesemaking works too."),
    (r"\b(?:is )?(?:a )?white (?:film|layer|stuff|scum)\b[^?]*\b(?:ferment|brine|sauerkraut|kimchi|pickles)\w*\b|\bwhat is kahm(?: yeast)?\b|\bkahm yeast\b",
     "A flat white film on a ferment is usually kahm yeast: harmless, but it can taste off. Skim it off, make sure t"
     "he vegetables stay under the brine, and keep it cooler. Mold is different: fuzzy, raised, and colored (blue, g"
     "reen, black, pink). With mold on a ferment, throw it out; don't just scoop it off. When in doubt, throw it out"
     "."),
    (r"\bhow much salt (?:for|in|do (?:i|we|you) (?:need|use) (?:for|in)) (?:a |my |the )?(?:ferment|fermenting|fermentation|brine|kimchi|fermented (?:pickles|vegetables)|lacto[- ]?ferment\w*)\b",
     "Salt for fermenting: about 2 percent of the vegetables' weight for sauerkraut (1 1/2 teaspoons fine salt per p"
     "ound of cabbage). For brine poured over whole vegetables, 2 to 3.5 percent: about 1 to 2 tablespoons of salt p"
     "er quart of water (more for cucumbers in warm weather so they stay crisp). Use salt without iodine or anti-cak"
     "ing agents, and weigh it if you can."),
    (r"\bhow (?:do|can|should) (?:i|we|you) keep (?:my |the )?(?:ferments?|vegetables|veggies|kraut|sauerkraut|pickles) (?:under|below|submerged in) (?:the )?brine\b",
     "Keeping a ferment under the brine: a glass fermentation weight, a small jar or zip bag filled with brine press"
     "ing on top, or a cabbage leaf tucked over and weighed down. Leave an inch or two of headspace, top up with bri"
     "ne (same salt strength) if it drops, and an airlock lid keeps air out. Anything poking above the brine is wher"
     "e mold starts."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make maple sugar\b",
     "Maple sugar: boil maple syrup well past the syrup stage to about 255 to 260 F (watch closely; it foams and sco"
     "rches), take it off the heat and stir hard without stopping until it turns grainy and dry, then break up any l"
     "umps. At about 235 to 240 F and stirred less you get maple cream or candy instead. 1 gallon of syrup makes abo"
     "ut 8 lb of sugar."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:make|tap) birch (?:syrup|sap|trees)\b",
     "Birch syrup: tap birch trees in early spring right after the maples finish, the same way (a spile in a 7/16 ho"
     "le). Birch sap is much thinner: about 100 to 150 gallons of sap per gallon of syrup (maple is about 40), so mo"
     "st people drink the sap or make a little. Boil it down gently and finish below a full boil, since its fruit su"
     "gars scorch easily. It tastes like molasses and caramel."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:homemade )?elderberry syrup\b",
     "Elderberry syrup: only ripe black or blue elderberries, stems removed (stems, leaves and unripe or raw berries"
     " can make you sick), and always cooked. Simmer 1 cup of berries in 3 to 4 cups of water with a little ginger a"
     "nd cinnamon for 45 minutes until reduced by half, mash, strain, and stir in honey once it's warm, not hot. Kee"
     "p in the fridge 2 to 3 months. Honey syrups are not for babies under 1."),
    # a baking sweep (2026-12-11: each went to the model): troubleshooting and technique; a whole recipe stays the model's
    (r"\bwhy (?:didn'?t|did not|won'?t|doesn'?t) (?:my |the )?(?:bread|dough|rolls|loaf) rise\b",
     "Bread that didn't rise: most often the yeast was dead (old, or the water was over about 120 F; it should feel "
     "just warm on your wrist), the kitchen was cold, or it needed more time. Test yeast by stirring it into warm wa"
     "ter with a pinch of sugar: it should foam within 10 minutes. Salt straight on the yeast, too much flour, or to"
     "o little kneading also weigh it down. Let it rise until doubled, not by the clock."),
    # sweep 478: dough proofed, a crisp crust, all-purpose flour for bread (the model's)
    (r"\b(?:know|tell)\b[^?]*\b(?:dough|bread|loaf|sourdough)\b[^?]*\b(?:proofed|done (?:proofing|rising)|ready to bake)\b|\b(?:over|under)[- ]?proof\w*\b(?![^?]*\bspread)|"
     r"\bpoke test\b",
     "Dough proofed and ready to bake: the poke test. Flour a finger and press it about half an inch in: if the dent "
     "springs back slowly and leaves a small dimple, bake it. Springs back at once: underproofed, give it more time. "
     "Stays put or the dough sighs and sinks: overproofed; reshape it and give it a short second rise, or bake it in a "
     "pan. It should look about 1 1/2 to 2 times its size, puffy and light, by the dough, not the clock."),
    (r"^(?![^?]*\b(?:pie|pizza|tart|graham|cheesecake|quiche|pot pie|cobbler|crumb)\b)(?:[^?]*\b(?:crisp\w*|crunchy|hard|better) crust\b|[^?]*\bcrust\b[^?]*\b(?:crisp\w*|crunchy|soft|too soft)\b)",  # bread's only
     "A crisp bread crust: steam in the first 15 to 20 minutes (bake in a preheated Dutch oven with the lid on, or put "
     "a pan of boiling water or a handful of ice cubes on the oven floor), then dry heat to finish, at 450 to 475 F. "
     "Bake it dark, to 205 to 210 F inside, and cool it on a rack, not in a bag. Leave it in the turned-off oven "
     "with the door cracked 10 minutes for an extra-crisp crust. A soft crust instead: brush with butter after baking."),
    (r"\b(?:use|make|bake)\b[^?]*\ball[- ]purpose flour\b[^?]*\bbread\b|\ball[- ]purpose\b[^?]*\b(?:instead of|vs\.?|or) bread flour\b|"
     r"\bbread flour\b[^?]*\b(?:vs\.?|or|instead of)\b[^?]*\ball[- ]purpose\b",
     "All-purpose flour for bread: yes, it works. It has a little less protein (about 10 to 12% against bread "
     "flour's 12 to 14%), so the loaf is a bit softer and less chewy and the dough slightly slacker: use a tablespoon "
     "or two less water per loaf. For more chew, take out a tablespoon of flour a cup and add a tablespoon of vital "
     "wheat gluten. Sourdough and sandwich loaves both turn out fine."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?(?:bread|loaf) is (?:done|baked|ready)\b|"
     r"\bwhat (?:internal )?temp\w*\b[^?]*\b(?:bread|loaf)\b[^?]*\bdone\b|\b(?:bread|loaf)\b[^?]*\bdone at\b",  # a temperature: sweep 478
     "Bread is done when the inside reaches about 190 to 200 F on an instant-read thermometer (enriched breads with "
     "butter and eggs, 180 to 190 F), the crust is deep golden, and the loaf sounds hollow when you tap the bottom. "
     "Let it cool at least an hour before cutting, since it finishes setting as it cools."),
    (r"\bhow long (?:should|do) (?:i|we|you) knead (?:the )?(?:bread|dough)\b|\bhow (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:my |the )?dough is kneaded enough\b",
     "Kneading: about 10 minutes by hand, 5 to 7 in a mixer, until the dough is smooth and springs back when poked. "
     "The windowpane test: stretch a small piece thin; if it lets light through without tearing, it's ready. Whole w"
     "heat and rye take less stretch and stay a bit sticky."),
    # sweep 553: bread in a Dutch oven (the model's)
    (r"\b(?:make|bake|baking|making)\b[^?]*\bbread\b[^?]*\b(?:in|with) (?:a |the |my )?dutch oven\b|\bdutch oven bread\b",
     "Bread in a Dutch oven (no-knead): 3 cups flour, 1 1/2 teaspoons salt, 1/4 teaspoon yeast and 1 1/2 cups warm "
     "water, stirred shaggy, covered, and left 12 to 18 hours at room temperature. Fold it into a ball on a floured "
     "counter and rest it 1 to 2 hours on parchment. Heat the empty pot with its lid in a 450 F oven for 30 minutes, "
     "drop the dough in on its parchment, bake 30 minutes covered, then 15 to 20 uncovered until deep brown (about "
     "205 F inside). Cool it an hour before cutting. Use oven mitts: the pot and lid are at 450 F."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:make|knead) bread (?:without a (?:stand )?mixer|by hand)\b",
     "Bread by hand: mix in a big bowl with a wooden spoon until shaggy, rest it 20 minutes (the flour soaks and it "
     "gets easier), then knead on a lightly floured counter: push away with the heel of your hand, fold back, turn a"
     " quarter, for about 10 minutes. Add as little extra flour as you can; slightly sticky dough makes better bread"
     ". Or skip kneading: a wetter dough left 12 to 18 hours does the work itself."),
    (r"\bwhy (?:are|were|did) (?:my |the )?biscuits (?:so )?(?:flat|spread|not rise|hard|dense)\b|\bbiscuits (?:are|were|came out) (?:so |too )?(?:flat|dense|hard)\b|"
     r"\b(?:make|get)\b[^?]*\bbiscuits\b[^?]*\b(?:fluffy|fluffier|rise|rise higher|tall|taller|flaky|flakier)\b",  # fluffy: sweep 514
     "Flat biscuits: the butter got warm (keep it and the buttermilk cold, and work fast), the dough was handled too"
     " much, the baking powder was old (it should fizz in hot water), or you twisted the cutter (press straight down"
     "). Bake them touching each other in a hot oven, 425 to 450 F, so they push each other up."),
    (r"\bwhy (?:is|was) (?:my |the )?pie crust (?:so )?(?:tough|hard|chewy|shrinking|soggy)\b|\bwhy did (?:my |the )?pie crust shrink\b|\b(?:my |the )?pie crust (?:shrank|shrunk|has shrunk)\b|"
     r"\b(?:my |the )?pie crust (?:is|was|came out) (?:so |too |really )?(?:tough|hard|chewy)\b",
     "A tough pie crust comes from too much water or too much handling, which builds gluten. Keep everything cold, c"
     "ut the fat in until pea-sized pieces remain, add ice water a tablespoon at a time just until it holds when squ"
     "eezed, and rest it in the fridge at least an hour before rolling. Shrinking is the same gluten pulling back: r"
     "est it again in the pan before baking. A soggy bottom: bake on the lowest rack, or blind bake first."),
    (r"\bhow (?:do|can|should) (?:i|we|you) blind bake (?:a |the |my )?(?:pie )?crust\b|\bblind bak\w* (?:a )?(?:pie )?crust\b",
     "Blind baking: roll the crust into the pan, crimp, prick the bottom with a fork, and chill 30 minutes. Line it "
     "with foil or parchment and fill to the top with pie weights, dry beans or rice. Bake at 400 F for 15 to 20 min"
     "utes, lift out the weights, then 5 to 10 more for a partly baked crust (filling to be baked) or 15 more until "
     "golden for a fully baked one."),
    (r"\bwhy (?:did|does) (?:my |the )?cake (?:sink|fall|collapse)\w*(?: in the (?:middle|center))?\b|"
     r"^\s*(?:my|our|the) cake (?:sank|sunk|fell|collapsed|caved in)\b",
     "A cake that sinks: usually underbaked, or the oven door opened early, so the center fell before it set. Other "
     "causes: too much baking powder or soda (it rises fast then collapses), batter overbeaten, an oven running cool"
     " (an oven thermometer tells), or high altitude. Bake until a toothpick comes out clean and the top springs bac"
     "k."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:know|tell) (?:when|if) (?:a |my |the )?cake is (?:done|baked|ready)\b",
     "A cake is done when a toothpick in the center comes out clean or with a few dry crumbs, the top springs back w"
     "hen pressed lightly, and the edges pull away from the pan. Most cakes read about 200 to 210 F inside. Cool 10 "
     "minutes in the pan before turning out."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:substitute|replace) eggs? (?:in |when )?(?:baking|a recipe|a cake|cookies|bread)\b|\bwhat can (?:i|we) use instead of eggs?\b",
     "Egg substitutes, each replacing 1 egg: 1 tablespoon ground flax mixed with 3 tablespoons water and left 5 minu"
     "tes (good in muffins, cookies, pancakes); 1/4 cup applesauce or mashed banana (moist cakes and quick breads, a"
     "dds flavor); 3 tablespoons aquafaba (chickpea liquid). They work where eggs bind or add moisture, less well wh"
     "ere eggs are the structure, like sponge cake or custard."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make bread flour(?: (?:from|out of|with) all[- ]purpose(?: flour)?)?\b",
     "Bread flour from all-purpose: for each cup of all-purpose flour, take out 1 tablespoon and add 1 tablespoon of"
     " vital wheat gluten, then whisk. Or just use all-purpose as is: bread comes out a little softer with less rise"
     ", and may need slightly less water."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:store|keep) (?:homemade )?bread (?:so (?:it )?(?:doesn'?t|won'?t) mold|from molding|fresh(?:er)?(?: longer)?)\b|"
     r"\bhow (?:do|can|should) (?:i|we|you) store (?:my |our )?(?:homemade |home ?made |fresh )?bread\s*[?.!]*$",  # sweep 443
     "Storing bread: at room temperature in a bread box, paper bag or cloth, cut side down, for 2 to 3 days. In a pl"
     "astic bag it stays soft but molds sooner in a warm, humid house. The fridge keeps mold off but makes it stale "
     "faster. For longer, slice it and freeze it in a bag, toasting slices straight from the freezer. Moldy bread go"
     "es out whole."),
    (r"\bhow (?:do|can|should) (?:i|we|you) freeze (?:bread |pizza |roll |cookie )?dough\b",
     "Freezing bread dough: after the first rise, shape it, wrap it tightly in oiled plastic and a freezer bag, and "
     "freeze up to 1 month (a little extra yeast in the recipe helps it survive). Thaw it overnight in the fridge, s"
     "hape it in the pan, and let it rise at room temperature until doubled (2 to 4 hours) before baking."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:proof|rise|raise) (?:bread|dough)(?: in a cold (?:house|kitchen))?\b|\bhow (?:do|can|should) (?:i|we|you) get (?:my )?(?:bread|dough) to rise in a cold (?:house|kitchen)\b",
     "Rising dough in a cold house: the oven with only the light on (about 75 to 85 F), or the oven off with a pan o"
     "f boiling water on the rack below. Near (not on) a wood stove, on top of the fridge, or in a cooler with a jar"
     " of hot water. Or just let it rise slowly, which gives better flavor: overnight in a cool room or the fridge i"
     "s fine."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:bake|adjust (?:recipes|baking)) (?:at|for) high altitude\b|\bhigh altitude baking\b",
     "Baking above about 3,000 feet: things rise faster and dry out. For each teaspoon of baking powder use about 1/"
     "8 to 1/4 teaspoon less, cut sugar by a tablespoon or two per cup, add 1 to 4 tablespoons more liquid, and rais"
     "e the oven 15 to 25 F while baking a few minutes less. Yeast dough rises faster: watch it, not the clock, and "
     "punch it down once for better flavor."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:my |the )?cookies (?:more )?(?:chewy|chewier|soft|softer)\b",
     "Chewy cookies: more brown sugar than white, melted butter, an extra egg yolk, a little cornstarch, and bread f"
     "lour or less flour overall. Bake until the edges are set but the middle still looks a bit underdone, and let t"
     "hem finish on the hot pan. Store them with a slice of bread in the container."),
    (r"\bwhy (?:are|do|did) (?:my |the )?cookies (?:keep )?(?:spread\w*|go flat|flatten\w*|come out flat)\b|"
     r"^\s*(?:my|our|the) cookies (?:spread|keep spreading|went flat|came out flat|are flat)\b",
     "Cookies that spread: butter too soft or melted, a warm pan (let it cool between batches), too little flour (sp"
     "oon it into the cup and level it), or greased pans. Chill the dough 30 minutes to an hour before baking, and c"
     "heck your oven isn't running cool."),
    (r"\bhow (?:do|can|should) (?:i|we|you) soften (?:hard |my )?brown sugar\b",
     "Softening brown sugar: put it in a bowl with a damp paper towel over it and microwave 20 to 30 seconds. Or sea"
     "l it overnight with a slice of bread or apple. To keep it soft, store it airtight with a terra cotta sugar sav"
     "er soaked in water."),
    (r"\bhow (?:do|can|should) (?:i|we|you) grind (?:my own |your own |our own )?(?:flour|wheat|grain|wheat berries)\b",
     "Grinding flour: a grain mill (a hand-crank one works with no power; electric impact or stone mills are faster)"
     " or, in small batches, a high-speed blender. Hard red or white wheat berries for bread, soft white for pastry "
     "and cakes; about 1 cup of berries gives 1 1/2 cups of flour. Fresh whole grain flour goes rancid: use it withi"
     "n days or keep it in the freezer. Whole berries keep for years in sealed buckets."),
    # a kitchen sweep three (2026-12-11: each went to the model), food safety in the answer; plain recipes stay the model's
    (r"\b(?:cook\w*|soak\w*|prepar\w*|make)\b[^?]*\b(?:dry|dried) beans\b|\b(?:dry|dried) beans\b[^?]*\b(?:cook\w*|soak\w*)\b",
     "Cooking dry beans: sort out stones, rinse, and soak overnight in plenty of water (or boil 2 minutes and soak an "
     "hour). Drain, cover with fresh water by 2 in, and boil hard for at least 10 minutes first (raw or undercooked "
     "kidney beans carry a toxin that a slow cooker alone doesn't destroy), then simmer until soft, 1 to 2 hours by the "
     "bean. Salt near the end. A pound of dry makes about 6 cups cooked; they freeze well in their liquid."),
    (r"\bhow (?:do|can|should) (?:i|we|you) cook (?:a |the )?steaks?\b|\bsteaks?\b[^?]*\b(?:done|temperature|temp|rare|medium)\b",
     "Cooking a steak: out of the fridge 30 minutes, patted dry, salted well. A cast iron pan or grill very hot with a "
     "little oil; 3 to 5 minutes a side for a 1 in steak, turning once, then rest it 5 minutes. By a thermometer: rare "
     "125 F, medium rare 135, medium 145 (the USDA's safe minimum, with a 3 minute rest), well 160. Ground beef is "
     "always 160."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:cook|make) (?:a )?(?:pot |chuck |beef |pork |venison )?roast\b",
     "A pot roast (chuck, venison or other tough cuts): salt it, sear all sides in a hot pot, then add onions, carrots, "
     "a cup or two of broth, and cover. Oven at 300 to 325 F or low on the stove for about 3 to 4 hours, until a fork "
     "slides in and it pulls apart (about 195 to 205 F inside). Tender cuts (rib, sirloin) roast uncovered at 350 F to "
     "135 F for medium rare, then rest 15 minutes."),
    (r"\b(?:use|using|cook\w*)\b[^?]*\b(?:slow cooker|crock ?pot)\b|\b(?:slow cooker|crock ?pot)\b[^?]*\b(?:how|safe|use)\b",
     "Using a slow cooker: fill it half to two-thirds, vegetables on the bottom, meat on top, liquid to about halfway. "
     "Thaw meat first (frozen meat sits too long in the danger zone), keep the lid on, and cook on low 7 to 9 hours or "
     "high 4 to 5, to safe temperatures (chicken 165 F). Boil dry kidney beans hard 10 minutes before they go in. Never "
     "keep or reheat leftovers in it: cool them in the fridge and reheat on the stove or microwave."),
    (r"\bhow (?:do|can|should) (?:i|we|you) sear\b|\bsear\w*\b[^?]*\b(?:meat|steak|roast|chicken)\b",
     "Searing meat: pat it dry (wet meat steams), salt it, and get a heavy pan (cast iron) very hot with a little "
     "high-heat oil until it shimmers. Lay the meat in away from you, don't crowd the pan, and don't move it until it "
     "lets go on its own, 2 to 4 minutes a side, for a deep brown crust. Searing adds flavor; it doesn't seal in juices, "
     "and it isn't cooking it through."),
    (r"\b(?:stock|broth)\b[^?]*\b(?:scraps|peels|leftover vegetables|veggie scraps)\b|\b(?:scraps|peels)\b[^?]*\b(?:stock|broth)\b",
     "Stock from scraps: keep a freezer bag for onion ends and skins, carrot and celery trimmings, herb stems, mushroom "
     "stems, and bones or a carcass. When it's full, cover with cold water, add a bay leaf and peppercorns, and simmer "
     "(don't boil) 1 hour for vegetables, 4 to 12 for bones. Skip cabbage and broccoli (bitter) and anything moldy. "
     "Strain, cool fast, and keep it 4 days in the fridge or months frozen, or pressure can it."),
    (r"\b(?:substitut\w*|replace\w*|instead of|out of)\b[^?]*\bbuttermilk\b|\bbuttermilk (?:sub\w*|replacement)\b|"
     r"\bmake (?:my own |homemade |your own )?buttermilk\s*[?.!]*\s*$",  # "buttermilk biscuits" is a recipe, the model's
     "Buttermilk substitute: 1 tablespoon of lemon juice or white vinegar in a cup, filled to 1 cup with milk; let it "
     "stand 5 to 10 minutes until it curdles slightly. Or thin plain yogurt or sour cream with milk to buttermilk's "
     "thickness. Works in biscuits, pancakes and cornbread."),
    (r"\bfeed\w*\b[^?]*\bsourdough\b|\bsourdough starter\b[^?]*\b(?:feed\w*|care|keep\w*|maintain\w*)\b|\bhow often\b[^?]*\bfeed\b[^?]*\bstarter\b|"  # sweep 478
     r"^(?![^?]*\b(?:car|truck|engine|motor|mower|tractor|battery|fire|charcoal|lawn|solenoid)\b)[^?]*?\b(?:keep|maintain|care for)\b[^?]*\b(?:sourdough )?starter\b[^?]*\b(?:alive|going|healthy)\b",  # alive: sweep 514
     "Feeding a sourdough starter: discard all but about 1/4 cup, then add equal weights of flour and water (about 1/2 "
     "cup flour and 1/4 cup water). On the counter, feed once or twice a day; it's ready to bake with when it doubles in "
     "4 to 8 hours and smells pleasantly sour. In the fridge, feed it once a week. Liquid on top (hooch) is hunger: pour "
     "it off and feed. Pink or orange streaks: throw it out."),
    (r"\bthicken\w*\b[^?]*\b(?:soup|stew|sauce|gravy|chili)\b|\b(?:soup|stew|sauce|gravy|chili)\b[^?]*\btoo (?:thin|runny|"
     r"watery)\b",
     "Thickening soup or stew: a slurry (1 tablespoon of cornstarch stirred into 2 of cold water, whisked in and simmered "
     "a minute), a roux (equal butter and flour cooked together), mashing some of the potatoes or beans in the pot, or "
     "simmering it uncovered to reduce. Add a little at a time; it thickens more as it cools."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:a )?roux\b|\bwhat is (?:a )?roux\b",
     "A roux: equal parts fat and flour by weight (about 2 tablespoons of each for a cup of liquid) cooked together over "
     "medium heat, stirring. A white roux, 2 to 3 minutes, for white sauce; blond or brown, longer, for gravy; dark "
     "brown, 30 minutes or more, for gumbo. Whisk in warm liquid slowly so it doesn't lump, and simmer a few minutes."),
    (r"\bcarameli[sz]\w*\b[^?]*\bonions?\b",
     "Caramelizing onions: slice them evenly, then cook slowly in butter or oil over medium-low heat with a pinch of salt, "
     "stirring now and then, for 30 to 45 minutes until deep golden brown and sweet. If they stick, a splash of water "
     "lifts the browned bits. High heat just burns them; there's no shortcut."),
    (r"\broast\w*\b[^?]*\bvegetables\b|\broast(?:ed)? (?:veggies|carrots|potatoes|squash)\b",
     "Roasting vegetables: cut them in even pieces, toss with oil and salt, and spread in one layer on a sheet pan, not "
     "crowded (crowding steams them). 400 to 425 F: about 20 to 30 minutes for soft ones, 35 to 45 for roots and squash, "
     "turned halfway, until browned at the edges."),
    # a putting-by sweep (2026-12-11: each went to the model), first; the tested way, said as such
    (r"\b(?:know|tell|check|test)\w*\b[^?]*\b(?:jars?|lids?)\b[^?]*\bseal\w*\b|\bhow (?:do|can) (?:i|you) tell if (?:a |my )?(?:jar|lid) (?:is )?seal\w*\b",
     "Checking jar seals, 12 to 24 hours after canning, jars cooled undisturbed: press the lid's center; it shouldn't "
     "flex or pop back. Tap it with a spoon: a sealed lid rings clear, a dull thud may not be sealed. Then take the "
     "band off and lift the jar an inch by the lid's edge: a sealed lid holds. Store them without bands, wiped clean, "
     "labeled and dated."),
    (r"\bfreez\w*\b[^?]*\btomato\w*\b[^?]*\bwhole\b|\bwhole tomato\w*\b[^?]*\bfreez\w*\b|\b(?:how (?:do|can|should) (?:i|we|you) "
     r"freeze|freezing) (?:fresh |raw |my |the |garden )?tomato(?:es)?\b",
     "Yes, tomatoes freeze whole: wash, core, and freeze them on a tray, then bag them. Run a frozen one under warm water "
     "and the skin slips right off. They're soft once thawed, so for sauce, soups and stews, not slicing. About 8 to "
     "12 months."),
    (r"\b(?:store|keep|pack)\w*\b[^?]*\bcarrots?\b[^?]*\b(?:sand|sawdust|peat)\b|\b(?:sand|sawdust)\b[^?]*\bcarrots?\b",
     "Carrots in sand: dig them on a dry day, cut the tops to about 1/2 in, and don't wash them, just brush the dirt off "
     "(any nicked ones go to the kitchen first). Layer them in a bucket or box in slightly damp sand (or sawdust or "
     "peat), not touching, and keep it cold, about 32 to 40 F, like a root cellar or an unheated garage that won't "
     "freeze. They keep 4 to 6 months. Beets, parsnips and turnips store the same way."),
    (r"\bcur\w*\b[^?]*\bgarlic\b|\bgarlic\b[^?]*\bcur\w*\b",
     "Curing garlic: dig (don't pull) when the bottom third of the leaves are brown, brush off the soil, and don't wash "
     "it. Hang it in bunches or lay it in one layer, leaves on, somewhere airy, dry and out of the sun, 3 to 4 weeks, "
     "until the necks are tight and the skins papery. Then trim the roots and stems to an inch and keep it cool and dry "
     "with airflow, about 50 to 60 F, never the fridge. Save the biggest heads to plant this fall."),
    (r"\bcur\w*\b[^?]*\b(?:winter squash|squash|pumpkins?|butternut|acorn squash)\b|\b(?:winter squash|pumpkins?|butternut)\b[^?]*\bcur\w*\b",
     "Curing winter squash and pumpkins: cut them with 2 to 4 in of stem (never carry them by it), wipe off dirt, and "
     "keep them warm, about 80 to 85 F, for 10 days to 2 weeks (a sunny porch or by the stove) so the skins harden. "
     "Then store at 50 to 55 F, dry, not touching. Butternut keeps 3 to 6 months or more; acorn squash doesn't need "
     "curing and keeps only 1 to 2."),
    (r"\bfreezer jam\b|\b(?:no[- ]cook|uncooked) jam\b",
     "Freezer jam: use a freezer jam pectin and its own recipe (the sugar matters for the set). Crush the fruit, stir "
     "in the sugar and pectin as the box says, let it stand, then ladle into clean jars or containers, leaving 1/2 in "
     "headspace. Let them sit 24 hours on the counter to set, then freeze, up to a year, or keep in the fridge about "
     "3 weeks. No canner, and the fruit tastes fresh."),
    (r"\bsalsa\b[^?]*\b(?:can|canning|canned|jars?)\b|\b(?:can|canning)\b[^?]*\bsalsa\b",
     "Canning salsa: only from a tested recipe (the National Center for Home Food Preservation, the USDA guide or the "
     "Ball book), followed exactly. Salsa mixes low-acid onions and peppers with tomatoes, so the added vinegar, lemon or "
     "lime juice is what makes it safe: never cut it, and never add more onions, peppers or garlic than the recipe says "
     "(swapping one pepper for another is fine). No thickening with flour or cornstarch before canning. Your own recipe "
     "is for the fridge or the freezer."),
    (r"\b(?:make|making|can|canning)\b[^?]*\brelish\b|\brelish\b[^?]*\b(?:recipe|can\w*)\b",
     "Making relish to can: a tested recipe (sweet pickle relish, corn relish or the like, from the National Center "
     "for Home Food Preservation or the Ball book). The usual way: chop the cucumbers or vegetables fine, salt them and "
     "let them stand a few hours, rinse and drain well, then simmer in the recipe's vinegar, sugar and spices, pack hot "
     "into hot jars with 1/2 in headspace, and process in a water bath for its time (often 10 minutes, more at your "
     "altitude). Keep the vinegar amount as written."),
    (r"\bfreez\w*\b[^?]*\bmilk\b|\bmilk\b[^?]*\bfreez\w*\b",
     "Freezing milk: yes. Pour a little out for room (it expands, or the jug splits), freeze it up to about 3 months, "
     "thaw in the fridge, and shake it well: it can separate a little and suits cooking and baking best. Raw or whole "
     "milk's cream rises; fresh goat milk freezes well too."),
    (r"\bhow (?:do|can|should) (?:i|we|you) smoke (?:meat|a pork shoulder|pork|a brisket|ribs|chicken|a turkey|sausage)\b|\bsmok\w* meat\b",
     "Smoking meat to eat (hot smoking): a smoker held at about 225 to 275 F with a fruit or nut wood (apple, cherry, "
     "hickory, oak), the meat cooked to a safe inside temperature by a thermometer, not time: poultry 165 F, ground "
     "meat 160, whole cuts of pork, beef or lamb 145 with a rest, and pork shoulder or brisket taken to about 195 to "
     "205 to fall apart. Cold smoking (under about 90 F, for flavor over days) doesn't cook: it needs the meat cured "
     "with curing salt first, by a tested recipe."),
    # everyday cooking and keeping (a cooking sweep, 2026-12-10: each went to the model), food safety first
    (r"\b(?:left|leave|sit|sat)\b[^?]*\b(?:chili|soup|stew|leftovers|cooked \w+|rice|pizza|casserole|meat|chicken|"
     r"pasta|turkey|ham|takeout|food)\b[^?]*\b(?:out|counter|overnight|room temp\w*)\b|\b(?:chili|soup|stew|leftovers|"
     r"cooked \w+|rice|pizza|casserole|meat|chicken|pasta|turkey|ham|takeout|food)\b[^?]*\b(?:left|sat|been) out\b|"
     r"\bhow long can\b[^?]*\b(?:chili|soup|stew|food|meat|chicken|pizza|leftovers|casserole)\b[^?]*\b(?:out|sit)\b",
     "Cooked food left out: 2 hours at room temperature, 1 hour above 90 F, then it goes in the fridge or the trash. "
     "Overnight on the counter is out, even reheated: some bacteria make toxins that heat doesn't kill. A big pot of "
     "chili or soup cools faster divided into shallow containers. Kept in the fridge, leftovers are good 3 to 4 days."),
    (r"\b(?:re-?freeze|freeze (?:it |them )?again)\b",
     "Refreezing meat: thawed in the fridge, it can go back in the freezer raw (a little texture lost). Thawed in cold "
     "water or the microwave, cook it first, then you can freeze the cooked food. Left out over 2 hours: neither, it "
     "goes. Cooked meat from frozen raw meat can be frozen once more."),
    (r"\b(?:thaw|defrost)\w*\b[^?]*\bturkey\b|\bturkey\b[^?]*\b(?:thaw|defrost)\w*\b",
     "Thawing a turkey: in the fridge, a day for every 4 to 5 pounds (a 16 lb bird takes 4 days), on a tray. Faster, "
     "in cold water in its wrapper, breast down, 30 minutes a pound, changing the water every 30 minutes, then cook it "
     "right away. Never on the counter. Still frozen inside on the day: it can be roasted from frozen, about half "
     "again as long, to 165 F in the thickest part of the breast and thigh."),
    (r"\b(?:hard[- ]?boiled|boiled) eggs?\b[^?]*\b(?:last|keep|good|fridge)\b",
     "Hard-boiled eggs: a week in the fridge, peeled or not (peeled, in a covered container), refrigerated within 2 "
     "hours of cooking. A sulfur smell when you peel one is normal; a slimy or sour one goes. They don't freeze well "
     "whole (the white goes rubbery); the yolks alone freeze fine."),
    (r"\bfreeze\b[^?]*\b(?:milk|cream|half and half)\b|\b(?:milk|cream)\b[^?]*\bfreeze\b",
     "Freezing milk: yes, up to about 3 months. Pour a little out first (it expands), thaw it in the fridge and shake "
     "it well, since the fat separates. Best for cooking and baking; drinking, it can be a little grainy. Cream "
     "freezes for cooking but won't whip well after. Raw milk freezes the same way."),
    (r"\b(?:bread|dough)\b[^?]*\brise\b[^?]*\b(?:faster|quicker|warm)\b|\b(?:make|get) (?:bread|dough) (?:to )?rise\b",
     "Bread rising faster: a warm spot, 75 to 85 F. An oven with only the light on, or turned to its lowest for a "
     "minute then off, with a pan of hot water on the rack below; or on top of the fridge. Water for the yeast at "
     "about 105 to 110 F (warm, never hot: 130 F kills it). A little sugar feeds it, and too much salt touching the "
     "yeast slows it. Slower rises taste better, though."),
    (r"\bcorn on the cob\b|\b(?:boil|cook)\w*\b[^?]*\b(?:sweet )?corn\b",
     "Corn on the cob: into a big pot of boiling water (no salt: it toughens the kernels), 4 to 7 minutes for fresh "
     "sweet corn, until bright and tender. Grilled: husks on, soaked 15 minutes, 15 to 20 minutes turning. The sooner "
     "after picking, the sweeter: its sugar turns to starch within a day."),
    (r"^(?![^?]*\b(?:cooked|leftovers?|smoked|cured|stock|broth|soup)\b)(?:[^?]*\bground (?:beef|pork|turkey|meat|venison)\b[^?]*\b(?:fridge|"  # stock, broth: sweep 568
     r"good|last|keep)\b|[^?]*\bhow long\b[^?]*\b(?:raw )?"
     r"(?:chicken|steak|pork chops?|fish|hamburger)\b[^?]*\bfridge\b)",
     "Raw meat in the fridge, at 40 F or below: ground meat and poultry 1 to 2 days, fish 1 to 2 days, steaks, chops "
     "and roasts 3 to 5 days. Frozen, ground meat keeps its quality 3 to 4 months, steaks and roasts 4 to 12 months "
     "(safe indefinitely at 0 F, only drier). Grey, slimy or sour-smelling: throw it out."),
    (r"\bbrown sugar\b[^?]*\b(?:soft|hard|clump\w*|rock)\b",
     "Brown sugar soft: an airtight container with a slice of bread, a few apple slices or a terra cotta sugar saver "
     "(soaked 20 minutes) inside. Already hard: a damp paper towel over it in the microwave 20 to 30 seconds, or "
     "overnight with a slice of bread in a sealed bag."),
    (r"^(?![^?]*\b(?:sausage|biscuits? and|country|sawmill|milk) gravy\b)[^?]*\b(?:make|making)\b[^?]*\bgravy\b|\bgravy\b[^?]*\b(?:make|from drippings)\b",  # lumpy gravy: COOKING's own row (2026-12-14)
     "Gravy from drippings: for each cup of gravy, 2 tablespoons of fat and 2 of flour, whisked in the pan over medium "
     "heat a minute or two (longer and browner for a darker gravy), then a cup of broth or the pan juices whisked in "
     "slowly. Simmer until it thickens, scraping up the browned bits, and season. Lumpy: strain it or whisk hard."),
    (r"\b(?:venison|deer meat|elk)\b[^?]*\b(?:tough|tender|gamey|cook)\w*\b",
     "Venison tender: it's very lean, so cook steaks and backstrap hot and fast to medium-rare (about 130 to 135 F) "
     "and let them rest; well done goes tough and livery. Tough cuts (shoulder, shank, neck) low and slow, braised in "
     "liquid for hours until they fall apart. Gamey taste comes mostly from fat and silver skin: trim them off. "
     "Ground, add 10 to 20 percent pork fat."),
    (r"\bhow much (?:dry |uncooked )?rice\b[^?]*\b(?:per|a|each) (?:person|people|serving)\b",
     "Rice per person: about 1/4 to 1/3 cup uncooked for a side, 1/2 cup for a main dish; a cup of uncooked white "
     "rice makes about 3 cups cooked, enough for 3 or 4 sides. For a crowd, about a pound uncooked for 8 to 10 people."),
    (r"\b(?:sourdough )?starter\b[^?]*\b(?:smells?|smelling)\b|\bstarter\b[^?]*\b(?:nail polish|acetone|hooch|liquid "
     r"on top)\b",
     "A sourdough starter smelling of nail polish (acetone) or with grey liquid on top (hooch) is hungry, not bad: pour "
     "off the liquid, keep a spoonful, and feed it equal weights of flour and water, twice a day for a day or two. "
     "Pink, orange or fuzzy mould: throw it out and start again."),
    # canning's own questions (a preservation sweep, 2026-12-10: the first went to the pressure canner's lesson, the
    # rest to the model)
    (r"\b(?:know|tell)\b[^?]*\b(?:canned|jars?|home[- ]canned)\b[^?]*\b(?:bad|spoiled|safe|gone off)\b|\b(?:canned|"
     r"home[- ]canned) (?:food|goods|jars?)\b[^?]*\b(?:gone bad|spoiled|bad)\b",
     "Signs a jar has gone bad: a lid that bulges or pops up and down when pressed (the seal broke), leaking or "
     "liquid spurting when opened, mold, foam or bubbles rising, cloudy or slimy liquid, or an off smell. Never taste "
     "one to check: botulism can be in a jar that looks and smells fine, so a low-acid jar (vegetables, beans, meat) "
     "not pressure canned by a tested recipe goes out unopened. Put a bad jar in a sealed bag in the trash, and clean "
     "anything it touched with 1 part bleach to 5 parts water (the USDA's). Anyone who ate from one and has blurred "
     "or double vision, drooping eyelids or trouble swallowing needs emergency care now."),
    (r"\bhead ?space\b",
     "Headspace (the gap between the food and the jar's rim), by the usual tested recipes: jams and jellies 1/4 inch; "
     "fruit, tomatoes, pickles and salsa 1/2 inch; low-acid vegetables, beans and meat in the pressure canner 1 inch. "
     "Your recipe's own figure comes first. Too little and food boils out and the lid won't seal; too much and air "
     "left in can darken the food or stop the seal."),
    (r"\b(?:can|canning|preserve)\b[^?]*\bwithout\b[^?]*\bpressure canner\b|\bdon'?t have a pressure canner\b",
     "Yes, for high-acid foods: fruit, jams and jellies, pickles, sauerkraut, and tomatoes with lemon juice or citric "
     "acid added go in a boiling-water bath, by a tested recipe. Never low-acid foods (vegetables, beans, meat, "
     "soups, stock): a water bath never reaches the 240 F that kills botulism spores, and those need a pressure "
     "canner. Without one, freeze or dry them. An electric pressure cooker (an Instant Pot) isn't a canner."),
    (r"\bhoney\b[^?]*\b(?:last|keep|go bad|expire|shelf life|spoil)\b",
     "Honey keeps for years, close to forever, sealed and dry: it only spoils if water gets in (it can ferment). "
     "Crystallizing is normal: set the jar in warm water (not over about 110 F) to loosen it. Never give honey to a "
     "baby under a year old: it can carry botulism spores their gut can't handle."),
    # a sweep, 2026-12-03: each went to the model
    (r"\b(?:cooked|leftover)\s+rice\b[^?]*\b(?:last|keep|good|fridge|refrigerat\w*|sit out|left out|out)\b|\brice\b[^?]*"
     r"\b(?:last|keep|good)\b[^?]*\b(?:fridge|refrigerat\w*)\b",
     "Cooked rice: cool it within an hour (spread it out), then it keeps 3 to 4 days in the fridge and about 6 months "
     "frozen. Rice left out warm grows Bacillus cereus, whose toxin reheating doesn't kill: if it sat out more than 2 "
     "hours, throw it out. Reheat it until steaming, once."),
    # a whole bird is core/kitchen_sums.cook_time's, by its weight
    # raw pieces in the oven, never cooked chicken kept, dried, canned, air-fried or a dog's (the review)
    (r"^(?![^?]*\b(?:whole|turkey|duck|goose|cooked|leftover|dehydrat\w*|dried|can|canning|canned|fridge|freez\w*|air "
     r"fr\w*|dogs?|cats?|last|keep|smok\w*|grill\w*)\b)[^?]*?(?:\b(?:bake|baking|cook|cooking|roast|roasting)\b[^?]*"
     r"\bchicken(?: "
     r"(?:breasts?|thighs?|legs?|drumsticks?|wings?|pieces?|tenders?))?\b|\bchicken (?:breasts?|thighs?|legs?|"
     r"drumsticks?|wings?)\b[^?]*\b(?:bake|baking|in the oven|how long)\b)",
     "Baking chicken pieces at 400 F: boneless breasts about 20 to 25 minutes, bone-in breasts 35 to 45, thighs and "
     "drumsticks 35 to 45, wings 40 to 50 (turned once); a whole chicken about 20 minutes a pound at 350 F (tell me its "
     "weight). Done is 165 F inside at the thickest part, never touching bone: a thermometer, not the clock. Rest it 5 "
     "minutes."),
    # pork chops, on the stove or in the oven (a hundred-and-sixty-eighth mixed sweep, 2026-12-18: it went to the
    # model); never smoked, kept or a dog's
    (r"^(?![^?]*\b(?:smok\w*|last|keep|fridge|freez\w*|dogs?|cats?|leftover|cooked)\b)[^?]*\bhow long\b[^?]*\b(?:cook|"
     r"bake|fry|pan[- ]?fry|sear|roast)\w*\b[^?]*\bpork chops?\b",
     "Pork chops: about 1 inch thick, sear 4 to 5 minutes a side in a hot pan, or bake at 400 F for 15 to 20 minutes "
     "(bone-in a little longer, thin ones less). Done is 145 F inside at the thickest part, then rest 3 minutes: a "
     "little pink is fine at that temperature. A thermometer, not the clock, keeps them from drying out."),
    # on the stove, never cooked rice or a pressure cooker's (the review)
    (r"^(?![^?]*\b(?:cooked|leftover|sit|out|pressure|instant pot|rice cooker|microwave)\b)[^?]*?(?:\bhow (?:do|should|"
     r"can|to) (?:i |we |you )?(?:cook|make) (?:white |brown |plain )?rice\b|\bhow (?:much water|long)\b[^?]*\b(?:cook|"
     r"boil)\w*\b[^?]*\brice\b|\brice\b[^?]*\b(?:water ratio|to water)\b)",
     "Rice on the stove: rinse 1 cup of white rice, put it in a pot with 1 1/2 to 2 cups of water and a pinch of salt, "
     "bring it to a boil, cover, turn it to the lowest heat for 15 to 18 minutes, then off the heat, still covered, 10 "
     "more; fluff with a fork. Brown rice: 2 1/4 to 2 1/2 cups of water and about 45 minutes. A cup of dry rice makes "
     "about 3 cooked."),
    (r"^(?![^?]*\b(?:vegetable|veggie|mushroom|vegan|miso)\b)[^?]*?(?:\b(?:bone )?broth\b[^?]*\b(?:make|making|how)\b|"
     r"\b(?:make|making)\b[^?]*\b(?:bone )?broth\b|\bstock from (?:bones|a carcass)\b|"
     # sweep 459: its fridge time, simmering, skimming and stock from a chicken's carcass
     r"\bhow long\b[^?]*\b(?:bone )?broth\b[^?]*\b(?:last|keep|good)\b|\bsimmer\w*\b[^?]*\b(?:bone |beef |chicken )?broth\b|"
     r"\bskim\w*\b[^?]*\bbroth\b|\bstock from (?:a |the )?(?:chicken |turkey )?carcass\b|"
     r"\bhow long\b[^?]*\b(?:chicken |beef |turkey |bone )stock\b[^?]*\b(?:last|keep|good)\b|"  # stock: sweep 504
     r"\bhow long (?:can|should|do|will) (?:i|we|you) (?:keep|store)\b[^?]*\b(?:(?:bone )?broth|(?:chicken |beef |turkey |bone )stock)\b)",  # "keep broth": sweep 568
     "Bone broth: roast the bones (a chicken carcass or 3 to 4 lb of beef or pork bones) at 400 F for 30 to 45 minutes, "
     "put them in a big pot with an onion, carrots, celery and a splash of vinegar, cover with cold water, and keep it "
     "at a bare simmer, never boiling: chicken 12 to 24 hours, beef 24 to 48 (a slow cooker on low works). Skim the "
     "top, strain, cool it fast (an ice bath), and skim the fat once cold. It keeps 4 to 5 days in the fridge, months "
     "frozen, or pressure-canned (10 lb at sea level, 20 min pints, 25 quarts) for the shelf."),
    # a whole-turn sweep, 2026-12-03: it went to the model
    (r"^(?![^?]*\bwith (?:yeast|instant yeast|dry yeast)\b|[^?]*\bpizza\b)(?:[^?]*\bbread\b[^?]*\b(?:without|with no|no) "
     r"yeast\b|[^?]*\b(?:no|without)[- ]yeast bread\b|[^?]*\bsoda bread\b|[^?]*\b(?:make|making) (?:a |some )?flat ?breads?\b)",
     "Bread with no yeast: soda bread is the quickest loaf: 4 cups of flour, 1 tsp baking soda, 1 tsp salt and about 1 "
     "3/4 cups of buttermilk (or milk with a tablespoon of vinegar), mixed just until it holds, shaped into a round, "
     "an X cut on top, 30 to 40 minutes at 425 F until it sounds hollow underneath. Flatbread: 2 cups of flour, 1 tsp "
     "baking powder, a pinch of salt, 2 tbsp oil and about 3/4 cup of water, rolled thin and cooked a minute or two a "
     "side in a hot dry skillet. For a risen loaf without store yeast, a sourdough starter: ask \"how do I make a "
     "sourdough starter?\""),
    # a yeast loaf, never pickles, pudding, crumbs or a yeastless bread (the review)
    (r"\bhow (?:do|can|should|to) (?:i |we |you )?(?:make|bake) (?:a |homemade |basic |simple |white |sandwich )?(?:loaf of )?"
     r"bread\s*[?.!]*\s*$|\b(?:basic|simple|easy) bread recipe\b",
     "A basic loaf: 3 cups (about 375 g) of flour, 1 1/2 tsp salt, 2 1/4 tsp (one packet) of yeast and 1 1/4 cups of "
     "warm water (about 110 F). Mix, knead 8 to 10 minutes until smooth and springy (or leave it 12 to 18 hours wet "
     "and no-knead), let it rise covered until doubled (about an hour), shape it, rise again 30 to 45 minutes, and bake "
     "at 425 F about 30 minutes, until it sounds hollow when tapped (190 to 200 F inside). Cool before slicing."),
    # a jar that didn't seal first: "my lid didn't seal, can I reuse it?" is the reprocessing answer (the review)
    (r"^(?![^?]*\b(?:tupperware|containers?|ziploc|bags?)\b)[^?]*?(?:\b(?:jars?|lids?)\b[^?]*\b(?:didn'?t|did not|won'?t|"
     r"not|never) seal\w*\b|\b(?:didn'?t|did not|won'?t) (?:my |the |our )?(?:jars?|lids?)\b[^?]*\bseal\w*\b|\bunsealed "
     r"jars?\b)",
     "Jars that didn't seal: check them 12 to 24 hours after canning. Within 24 hours you can reprocess with a new lid "
     "(wipe the rim, check it for nicks, right headspace, the full time again), or put them in the fridge and eat them "
     "within a few days, or freeze them. Usual causes: food or grease on the rim, the wrong headspace, an old or reused "
     "lid, a band too tight or loose, or cutting the processing time short. Never store an unsealed jar on the shelf."),
    # sweep 550: canning without salt and canning milk (the model's)
    (r"\b(?:can|canning|pickl\w*)\b[^?]*\b(?:without|no|less|low) (?:the )?salt\b|\bsalt[- ]free\b[^?]*\bcann\w*\b|\bleave (?:out )?the salt\b[^?]*\bcann\w*\b",
     "Canning without salt: yes for vegetables, meat, tomatoes and fruit: the salt in those recipes is only for "
     "flavor, so leave it out and the processing time stays the same. Not for fermented pickles and sauerkraut, "
     "where salt is what keeps them safe, or quick pickles, whose brine you shouldn't change; salt-free pickle "
     "recipes from a tested source are made for it. Use canning or pickling salt, not table salt, when you do add it."),
    (r"\bcan (?:i|we|you) (?:can|pressure can|water bath) (?:milk|dairy|cheese|butter|cream)\b|\bcanning (?:milk|dairy|cheese|butter|cream)\b",
     "Canning milk, butter, cream or cheese at home: no. There's no tested safe process for them (the fat shields "
     "bacteria and botulism spores from the heat), so the USDA and the National Center for Home Food Preservation "
     "say don't. Freeze milk and butter, make hard cheese that ages, or keep shelf-stable powdered or store-canned "
     "milk for the pantry."),
    # sweep 600: canning without a canner (it went to the model)
    (r"\b(?:can|canning|put up|preserve)\b[^?]*\bwithout (?:a |an )?(?:real |proper |water ?bath |pressure )?canner\b"
     r"|\b(?:stock ?pot|big pot|regular pot)\b[^?]*\b(?:canning|as a canner|to can)\b",
     "Canning without a canner: for high-acid food only (jam, jelly, fruit, pickles, tested tomato and salsa recipes "
     "with their added acid), a big stockpot works as a water bath: deep enough for 1 to 2 in of water over the jars "
     "plus room to boil, with a rack or a folded towel (or canning rings) under the jars so they don't sit on the "
     "bottom. Process by a tested recipe's time. Low-acid food (green beans, corn, meat, plain vegetables, soups) "
     "needs a pressure canner, always: nothing else kills botulism spores. Never oven canning, the dishwasher, open-"
     "kettle (just hot-filling jars), or a steam-only pot for low-acid food. No canner: refrigerator pickles, "
     "freezer jam, or freezing are the safe ways."),
    (r"^(?![^?]*\b(?:grease|nails|screws|bolts|tupperware|containers?)\b)[^?]*?(?:\b(?:reuse|re-use|use again|second "
     r"time)\b[^?]*\b(?:canning )?lids?\b|\blids?\b[^?]*\b(?:reuse|re-use|again)\b)",
     "Canning lids: never reuse the flat lids for canning (the sealing compound only seals once, and a failed seal is "
     "spoiled food); the rings (bands) reuse for years if they aren't rusted or bent. Used lids are fine for dry "
     "storage and fridge jars. Reusable two-piece lids (like Tattler) are made to be reused, by their own steps."),
    (r"\bhow long\b[^?]*\bpickles?\b[^?]*\b(?:sit|wait|before (?:eating|they'?re ready)|until (?:ready|good)|cure|ferment)\b",
     "How long pickles sit: refrigerator pickles are good after 24 to 48 hours, best after a week; canned vinegar "
     "pickles are safe once sealed but taste best after 3 to 5 weeks on the shelf; fermented (crock) pickles take 3 to "
     "4 weeks at 70 to 75 F, or 5 to 6 weeks at 60 to 65 F (the National Center for Home Food Preservation), until "
     "they're sour through and the bubbling stops, then into the fridge."),
    (r"\bcur(?:e|ed|es|ing)\b[^?]*\bbacon\b|\bbacon\b[^?]*\bcur(?:e|ed|es|ing)\b|\bhow (?:do|can) (?:i|we|you) make (?:my own "
     r"|homemade )?bacon\b",
     "Curing bacon (a pork belly, skin off): a dry cure of curing salt #1 (pink salt, sodium nitrite) at exactly 1 "
     "level teaspoon per 5 lb of meat (about 0.25% of its weight, never more: it's toxic in excess), plus about 2.5% "
     "of the weight in kosher salt and some sugar. Weigh the belly and measure the cure, rub it all over, bag it, and "
     "keep it in the fridge at 34 to 40 F for about 7 days (5 to 10 by its thickness), flipping it daily. Rinse, dry "
     "it uncovered a day in the fridge, then smoke it at 200 to 225 F to 150 F inside, or roast it. Without the cure "
     "it's salt pork, cooked like fresh pork."),
    (r"\bsmok(?:e|ed|ing)\b[^?]*\bham\b(?! radio)|\bham\b(?! radio)[^?]*\bsmok(?:e|ed|ing)\b",
     "Smoking a ham: for a cured, smoked ham, a fresh ham is cured first (a brine with curing salt #1 at the tested "
     "recipe's exact dose, injected near the bone, about a day a pound in the fridge), then rinsed and smoked at about "
     "225 F to 145 F inside with a 3 minute rest to eat (or 150 F to cook again later). Without a tested cure recipe, "
     "smoke it as fresh pork to 145 F. A cooked ham packed in a USDA-inspected plant just needs heating to 140 F (about "
     "225 to 250 F for a couple of hours takes the smoke well); leftover or repackaged cooked ham to 165 F."),
    (r"^(?![^?]*\b(?:brisket|turkey|chicken|pork|ribs|shoulder|butt|salmon|fish|ham|done)\b)[^?]*?(?:\b(?:what|which)\b"
     r"[^?]*\b(?:temp\w*|heat)\b[^?]*\bsmoker\b|\bsmoker\b[^?]*\b(?:temp\w*|how hot)\b|\bhow hot\b[^?]*\bsmoker\b)",
     "A smoker for hot smoking runs about 225 to 250 F for most meats (brisket, pork shoulder, ribs), 250 to 275 F for "
     "poultry (crisper skin), each cooked to its own safe inside temperature, read with a probe (ask \"what's the safe "
     "temperature for ...\"). Cold smoking (under about 90 F, for cheese and cured bacon) is only for food that's cured "
     "or that won't spoil: meat cold-smoked without a cure is unsafe, and cold-smoked fish needs a tested recipe and "
     "the fridge after (listeria and botulism)."),
    (r"^(?![^?]*\b(?:hawks?|owls?|eagles?|falcons?|foxe?s?|coyotes?|raccoons?|possums?|opossums?|weasels?|snakes?|rats?|"
     r"predators?|mites|lice|halloween|costume|dog|cat)\b)[^?]*?\b(?:butcher(?:ing)?|process(?:ing)?|dress(?:ing)?|"
     r"slaughter(?:ing)?)\b (?:a |my |the |our |\d+ |some )?(?:chickens?|meat birds?|broilers?|roosters?|meat chickens?)\b",
     "Processing a chicken: no feed for 8 to 12 hours before (water yes). A killing cone and a sharp knife across the "
     "neck's arteries, the head down so it bleeds out quickly; scald at 145 to 150 F for 30 to 60 seconds, until a "
     "wing feather pulls easily; pluck by hand or a plucker; cut off the feet and the oil gland above the tail; open "
     "the vent and draw the insides out whole (don't cut the gut). Chill the bird in ice water to under 40 F within 4 "
     "hours, rest it a day in the fridge before cooking or freezing (it's tougher before), and clean everything that "
     "touched it."),
    (r"^(?![^?]*\bjerky\b)[^?]*?(?:\b(?:age|aging|ageing|dry[- ]age\w*)\b[^?]*\bbeef\b|\bbeef\b[^?]*\b(?:age|aging|"
     r"ageing)\b|\bhang\w*\b[^?]*\bbeef (?:carcass|quarters?|halves|sides?)\b)",
     "Aging beef: a whole carcass or quarters hang 7 to 14 days (up to 21) at 34 to 38 F with air moving; that's the "
     "butcher's job unless you have a cooler that holds that. At home, cuts dry-age safely only with steady "
     "temperature and air: a spare fridge at 34 to 38 F with a fan, or dry-aging bags (like UMAi), for 3 to 6 weeks, "
     "trimming the dried outside before cooking. Above 40 F it's spoiling, not aging."),
    (r"^(?![^?]*\b(?:hide|skin|cost|price|charge|pay)\b)[^?]*?\b(?:process|butcher|cut up|break down|quarter)(?:ing)?\b"
     r"[^?]*\b(?:deer|venison|elk)\b",
     "Processing a deer: field dress it right away, cool it fast (hang it at 34 to 40 F for 3 to 7 days, or quarter it "
     "into a fridge or coolers with ice kept off the meat if it's warmer). Skin it, then take the backstraps, the "
     "tenderloins from inside, the hindquarters (roasts and steaks) and the front shoulders (roasts or grind); trim "
     "all fat, silverskin and bloodshot meat (venison fat tastes bad). Grind trimmings with 10 to 20% pork fat. Gloves "
     "on, and where chronic wasting disease is found, have it tested and don't cut through the spine or brain."),
    (r"\bhow much salt\b[^?]*\bsausages?\b(?! gravy)|\bsausages?\b[^?]*\bhow much salt\b",
     "Salt for fresh sausage: about 1.5 to 2% of the meat and fat's weight, about 7 to 9 g a pound: about 1 1/4 to 1 "
     "1/2 teaspoons of table salt, 1 1/2 to 2 of Morton kosher, or 2 1/2 to 3 of Diamond Crystal kosher. Weigh it for "
     "the sure figure, and fry a small patty to taste before casing. Curing salt #1 for smoked or cooked sausage, at "
     "its exact dose (1 level teaspoon per 5 lb); dry-cured sausage like salami needs curing salt #2 and a tested "
     "recipe that controls its drying."),
    (r"\b(?:make|making)\b (?:my own |homemade |fresh |some )?sausages?\b(?! gravy| balls| rolls| biscuits| casserole)",
     "Making fresh sausage: pork shoulder (about 25 to 30% fat), everything ice cold (the meat, the grinder parts, "
     "even the bowl), cubed, salted at about 1.5 to 2% of the weight (ask \"how much salt for sausage?\") and spiced, "
     "ground through a medium plate, mixed with a little ice water until sticky, a test patty fried, then stuffed into "
     "casings or made into patties. Cook it to 160 F (165 F with poultry). Fresh sausage keeps 1 to 2 days in the "
     "fridge, months frozen."),
    (r"\b(?:make|making)\b (?:my own |homemade |fresh |some |greek )?yog(?:h)?urt\b|\bhow long does (?:homemade )?"
     r"yog(?:h)?urt take\b",
     "Yogurt: heat milk to 180 F (it makes it thicker, and pasteurizes raw milk), cool to 110 to 115 F, stir in 2 "
     "tablespoons of plain yogurt with live cultures a quart, and hold it at 100 to 110 F for 6 to 12 hours (an oven "
     "with the light on, a cooler with warm water, or an Instant Pot's yogurt setting) until set; longer is tangier. "
     "Chill it; save 2 tablespoons for the next batch. Strain it for Greek."),
    (r"\b(?:make|making|churn\w*)\b (?:my own |homemade |fresh |some )?butter\b(?! cookies| cream| sauce| chicken)",
     "Butter: heavy cream at about 55 to 60 F, shaken in a jar or run in a mixer until it breaks into yellow grains and "
     "buttermilk (10 to 20 minutes). Pour off the buttermilk, then wash the butter in ice water, kneading, until the "
     "water runs clear (leftover buttermilk sours it), salt it if you like, and press it into a dish. A quart of cream "
     "makes about a pound. Cream skimmed from your own raw milk: pasteurize it first (165 F for 15 seconds, or 145 F "
     "for 30 minutes) and cool it before churning."),
    # sweep 472: how long homemade butter keeps, and what to do with buttermilk (the model's)
    (r"\bhow long\b[^?]*\b(?:homemade|home[- ]made|fresh|churned|my own)\b[^?]*\bbutter\b(?!milk)|\b(?:homemade|home[- ]made|churned) butter\b[^?]*\b(?:last|keep|good for)\b",
     "Homemade butter keeps about as well as it was washed: worked in ice water until the water runs clear, it keeps "
     "1 to 2 weeks in the fridge unsalted, 2 to 3 weeks salted (about 1 1/2 teaspoons salt a pound), and 6 to 9 months "
     "frozen, wrapped tight. Buttermilk left in it sours it in days. From raw cream not pasteurized, keep it cold and "
     "use it sooner."),
    (r"\bwhat (?:do|can|should) (?:i|we) (?:do|make) with (?:the |my |leftover |real |fresh )?buttermilk\b|\buses? for (?:the |leftover )?buttermilk\b|"
     r"\b(?:leftover|extra) buttermilk\b(?![^?]*\b(?:substitut|instead|replace)\w*)",
     "Buttermilk, from churning or cultured: pancakes, biscuits, cornbread and soda bread (it reacts with baking soda "
     "to rise them), a marinade that tenders chicken overnight before frying, ranch dressing, and a starter for "
     "cultured buttermilk or sour cream (2 tablespoons in 2 cups of cream, 24 hours warm). Churned buttermilk is thin "
     "and only lightly sour; it keeps about a week in the fridge, or freeze it in measured cups for baking. The pigs "
     "and chickens like it too."),
    (r"\b(?:make|making)\b (?:my own |homemade |fresh |some |a |my first )?cheese\b(?! (?:board|sauce|plate|ball|dip|"
     r"cake|tray|platter|last|keep|stay|melt|cave|press|grater|toast|sandwich|crisps?|straws?|biscuits?))",
     "A first cheese: farmer's cheese or queso blanco. Heat a gallon of milk to 185 F (that pasteurizes raw milk too), "
     "take it off the heat, stir in 1/4 to 1/3 cup of vinegar or lemon juice until it curdles, rest 10 minutes, drain "
     "the curds in cloth, salt them and press them an hour: about a pound. Then mozzarella (citric acid and rennet, "
     "about 30 minutes), then aged cheeses with cultures, rennet and a press. Ask \"how much cheese from a gallon of "
     "milk?\" for the yields."),
    # sweep 560: vanilla extract (the model's)
    (r"\b(?:make|making)\b[^?]*\bvanilla (?:extract|essence)\b|\bhomemade vanilla\b",
     "Vanilla extract: 5 or 6 vanilla beans (about 1 oz, Grade B is fine) split lengthwise, in 1 cup of 70 to 80 "
     "proof vodka (or bourbon or rum) in a clean glass jar. Keep it dark at room temperature, shake it now and then, "
     "and wait at least 8 weeks, better 6 months, until it's dark brown and smells of vanilla, not alcohol. Top it up "
     "with vodka as you use it, and add a fresh bean now and then; the beans keep giving for a year or two."),
    (r"\b(?:make|making)\b (?:my own |homemade |fresh |some |apple cider |fruit )?vinegar\b",
     "Vinegar: start from hard cider or wine (or fruit scraps fermented with sugar and water), add a vinegar mother or "
     "a splash of raw vinegar with the mother, cover with cloth, and keep it at 70 to 80 F in the dark for 4 to 8 "
     "weeks until it's sour. Strain, and keep a little mother for the next batch. Homemade vinegar's acidity is "
     "unknown: never use it for canning or safe pickling, which need tested 5% vinegar."),
    # meat dried is jerky's own, with its 160 F step (core/kitchen_sums.jerky_time), never the fruit chart
    (r"\bdehydrat\w*\b[^?]*\b(?:meat|venison|deer|beef|jerky|chicken|turkey|fish)\b", None),
    (r"\b(?:dehydrat\w*|dry(?:ing)?)\b (?:my |the |some )?(?:apples?|tomato(?:es)?|bananas?|peaches|pears|berries|"
     r"strawberries|herbs?|onions?|peppers?|vegetables?|veggies|fruits?|mushrooms?|zucchini|carrots?|corn|potato(?:es)?)\b",
     "Dehydrating, by the food (the National Center for Home Food Preservation dries most at 140 F): fruit (apples, "
     "pears, peaches, bananas) about 6 to 12 hours, sliced 1/4 in and dipped in lemon water against browning, until "
     "leathery; tomatoes 6 to 12 hours, until leathery to crisp; vegetables 4 to 12 hours, most blanched first, until "
     "brittle; herbs low, 95 to 115 F for 1 to 4 hours, until they crumble. Meat and jerky are their own (heated to "
     "160 F first): ask \"how long does jerky take?\". Cool and jar them; beads of moisture in the first week mean dry "
     "them more."),
    # a kitchen sweep (2026-12-11: 12 of 40 went to the model), each by its subject, the safety in the answer
    (r"\b(?:sauerkraut|kraut|kimchi|ferment|fermented (?!pickles?\b)\w+)\b[^?]*\b(?:slimy|slime|soft|mushy|pink|moldy|mold)\b",
     "Sauerkraut gone wrong (the National Center for Home Food Preservation's causes): slimy or rotten-smelling kraut "
     "fermented too warm (above 75 F), with too little salt, or not kept under the brine. Throw it out: don't taste "
     "it. Soft kraut: too little or uneven salt, too warm, or air pockets. Pink: yeast, from too much or uneven salt or "
     "a poor cover; pink and slimy, throw it out. Next batch: weigh the salt (about 3 tablespoons per 5 lb of cabbage), "
     "pack it down so the brine covers it, and ferment at 70 to 75 F (60 to 65 F is slower and crisper)."),
    (r"\bpickles?\b[^?]*\b(?:soft|mushy|limp|hollow|not crunchy|not crisp|aren'?t crunchy|aren'?t crisp)\b|"
     r"\b(?:keep|make) (?:my )?pickles? (?:crunchy|crisp)\b",
     "Soft pickles, by the usual causes: the blossom end left on (it holds an enzyme that softens them: cut 1/16 inch "
     "off it), cucumbers that weren't fresh (pickle within 24 hours of picking, pickling varieties, not slicers), "
     "vinegar too weak, or processed too long. For crisper ones: ice-water soak the cucumbers 4 to 5 hours, add "
     "calcium chloride (Pickle Crisp) by its label, or use the tested low-temperature pasteurization (180 to 185 F for "
     "30 minutes, watched with a thermometer). Never cut the vinegar or skip processing to keep them crisp. Fermented "
     "pickles that go soft and slimy have spoiled: throw them out."),
    (r"\b(?:bread|loaf|loaves|sourdough|rolls)\b[^?]*\b(?:dense|heavy|gummy|brick|didn'?t rise|not rising|won'?t rise|"
     r"flat)\b",
     "Dense bread, by the usual causes: too much flour (scoop it and a cup can weigh 30% extra: spoon and level, or "
     "weigh about 120 to 125 g a cup), not kneaded enough (stretch a piece thin: it should go see-through without "
     "tearing), under-proofed (a poke should spring back slowly, not at once) or over-proofed (it sinks), a cold room "
     "(rising wants 75 to 80 F), or dead yeast. Test yeast in 110 F water with a pinch of sugar: foamy in 10 minutes "
     "is alive. Water over 130 F kills it. Whole wheat is heavier by nature: swap in half white flour, or add vital "
     "wheat gluten."),
    (r"\bblanch\w*\b[^?]*\b(?:before|to|for) freez\w*\b|\bdo (?:i|you|we) (?:need|have) to blanch\b",
     "Blanching before freezing: yes for most vegetables. It stops the enzymes that turn them dull, tough and "
     "off-tasting in the freezer. Boil, then plunge into ice water for the same time, drain and freeze: green beans 3 "
     "minutes, broccoli 3, peas 1 1/2, carrots (sliced) 2, corn cut off the cob 4, corn on the cob 7 to 11 by size, "
     "greens 2. Under-blanching is worse than none. Peppers, onions and herbs freeze raw; tomatoes for cooking can "
     "too."),
    (r"\b(?:store|storing|keep|keeping)\b[^?]*\bflour\b[^?]*\b(?:long[- ]term|for years|a long time|prepper|emergency)\b",
     "Storing flour long-term: white flour keeps about a year in a cool pantry; whole wheat only 1 to 3 months (its "
     "oil goes rancid), 6 months or more frozen. For longer: freeze it 3 days first (kills weevil eggs), then seal it "
     "in mylar bags with oxygen absorbers inside food-grade buckets, kept cool, dry and dark, off a concrete floor: "
     "several years for white flour. Better still for the long haul: whole wheat berries keep 25 years or more the same "
     "way, and you grind them as you need flour."),
    (r"\b(?:store|storing|keep|keeping)\b[^?]*\brice\b[^?]*\b(?:long[- ]term|for years|a long time|prepper|emergency)\b",
     "Storing rice long-term: white rice sealed in mylar bags with oxygen absorbers, inside food-grade buckets, kept "
     "under 70 F, dry and dark, off a concrete floor, keeps 25 to 30 years (Brigham Young University's tests). Brown "
     "rice keeps only 6 months to a year (its oil goes rancid): keep it frozen or eat it first. Never seal anything "
     "moist with oxygen absorbers: they're for dry foods only."),
    (r"\bwater ?glass\w*\b[^?]*\beggs?\b|\beggs?\b[^?]*\b(?:pickling lime|in lime|water ?glass)\b",
     "Water glassing eggs (an old method, not tested by the USDA): 1 oz of pickling lime (calcium hydroxide) by weight "
     "per quart of water. Only fresh, clean, uncracked eggs that were never washed (the bloom seals them), set pointy "
     "end down in a food-grade glass, crock or bucket, covered completely by the lime water, lidded, kept cool and dark. "
     "Folks report 12 to 18 months. Rinse before using, crack each into its own bowl first, and throw out any that "
     "smells off. Pierce the shell before boiling or it may crack. Lime is caustic: wear gloves and keep it out of your "
     "eyes."),
    (r"\b(?:jam|jelly|preserves|marmalade)\b[^?]*\b(?:without|no|w/?o) pectin\b",
     "Jam without pectin, the long-boil way: crush the fruit, add sugar (about 3/4 cup per cup of fruit; less and it "
     "may not set or keep) and lemon juice for low-pectin fruit (strawberries, peaches, cherries), and boil hard, "
     "stirring, until it gels: 220 F, or 8 F above water's boiling point at your altitude, or a spoonful on a frozen "
     "plate wrinkles when pushed. Apples, cranberries, currants, gooseberries and citrus have the most pectin of their "
     "own. Jar it hot with 1/4 inch headspace and process in a boiling water bath by a tested recipe's time, adjusted "
     "for altitude."),
    (r"\b(?:make|making)\b (?:my own |homemade |some )?(?:ghee|clarified butter)\b",
     "Ghee: melt unsalted butter over low heat and let it simmer gently, 15 to 25 minutes for a pound. It foams, then "
     "goes quiet as the water cooks off; the milk solids sink and turn golden brown, and it smells nutty. Strain it "
     "through cheesecloth into a clean, dry jar. Keep water out of the pan (it spatters hot fat). It keeps a few weeks "
     "covered at room temperature, months in the fridge. Never home-can butter or ghee: there's no tested safe process."),
    (r"\b(?:make|making|brew|brewing)\b (?:my own |homemade |some )?kombucha\b",
     "Kombucha: brew a gallon of sweet tea (8 tea bags, black or green, and 1 cup of sugar), cool it to room "
     "temperature, then add a SCOBY and 2 cups of kombucha from the last batch (its acid protects the new one from "
     "mold). Cover it with tight cloth and keep it at 68 to 78 F for 7 to 14 days, until it's tart. Use a glass jar, "
     "never metal or glazed pottery (the acid can pull lead from a glaze). Dry, fuzzy spots on top (green, blue, black "
     "or white fuzz) are mold: throw it all out, SCOBY too. Bottled for fizz, it builds pressure: use pressure-rated "
     "bottles, open one daily, and refrigerate once fizzy, as they can burst."),
    (r"\bhow (?:do|can|should|would) (?:i|we|you) smoke (?:a |the |my )?brisket\b(?![^?]*\b(?:temp\w*|done|internal|to)\b)",
     "Smoking a brisket: a whole packer (12 to 14 lb), fat trimmed to about 1/4 inch, rubbed with salt and coarse "
     "pepper. Smoker at 225 to 250 F, about 1 to 1 1/2 hours a pound. It stalls around 150 to 170 F inside for hours; "
     "wrap it in butcher paper or foil to push through. It's safe well before then, but it's tender at 195 to 205 F, "
     "when a probe slides in like butter. Rest it wrapped 1 to 2 hours (a dry cooler), then slice across the grain. "
     "Keep the smoker at 225 F or more so the meat clears the danger zone (40 to 140 F)."),
    (r"\bsharpen\w*\b[^?]*\b(?:knife|knives)\b(?![^?]*\b(?:pocket|hunting|axe|mower|chisel|scissors)\b)|"
     r"^(?![^?]*\b(?:pocket|hunting|skinning|fillet|axe|mower|chisel|scissors|saw)\b)[^?]*\b(?:knife is|knives are) (?:dull|blunt|not sharp)\b",  # dull: sweep 497
     "Sharpening a kitchen knife on a whetstone: soak it if it's a water stone, start on the coarse side (about 1000 "
     "grit), and hold the blade at 15 to 20 degrees (about two stacked coins under the spine). Sweep the edge across "
     "the stone, heel to tip, until you can feel a small burr along the whole length on the other side; do the other "
     "side the same, then finish on the fine side (3000 to 6000) with lighter strokes. Hone it on a steel between "
     "sharpenings. Keep your fingers flat on the blade's face, test on paper, never your thumb. Serrated knives need a "
     "tapered rod."),
)


# Butchering and meat, checked before RULES (a sweep, 2026-12-12: 24 of 40 meat questions went to the model). The
# curing salt dose is the one the bacon row gives (curing salt #1, 1 level teaspoon per 5 lb, about 0.25%).
# Cooking over fire, wood, coals and smoke, checked first (a fire cooking sweep, 2026-12-12: 31 of 40 went to the model).
# Charcoal and smoke make carbon monoxide: never indoors, in a garage, a tent or a closed shed.
_CO = "Charcoal and smoldering fires make carbon monoxide: only outdoors, never in a garage, tent or closed building."
# brewing and fermenting's troubles and times (a brewing sweep, 2026-12-12: 15 of 40 went to the model, "when do I
# harvest hops?" got "which crop?" and a starter that won't rise got dense bread), checked first; the safety in each
_BOTTLE_BURST = (" Bottles under pressure can burst and throw glass: use bottles made for it (swing-top or a soda "
                 "bottle), fill one plastic soda bottle as a gauge (rock hard means ready), put them in the fridge then, "
                 "and open them over a sink pointed away from faces.")
BREW = (
    # a fifty-eighth mixed sweep, 2026-12-15: fermenting, curing, smoking and drying troubles said as they are
    (r"\b(?:hard cider|cider|wine|mead|beer|brew|ferment\w*)\b[^?]*\b(?:stopped|stuck|stalled|quit) (?:fermenting|bubbling|working)\b|\bstuck ferment\w*\b",
     "Cider or wine that stopped fermenting: first take a gravity reading with a hydrometer; at about 1.000 or "
     "below it's done, and the bubbling stopping is normal. Still high, it's stuck: move it somewhere warmer "
     "(cider and wine yeast like about 60 to 75 F), swirl to lift the yeast, and give it yeast nutrient. If it "
     "doesn't restart in a few days, pitch a fresh packet of a hardy yeast (like EC-1118) after making a "
     "starter. An airlock that doesn't bubble can just be a leaky lid."),
    (r"\b(?:beer|cider|mead|kombucha|soda|ginger beer)\b[^?]*\b(?:is |came out |are )?(?:flat|not carbonated|no fizz|not fizzy)\b",
     "Flat homebrew in bottles: give it time first, 2 to 3 weeks at room temperature (about 70 F) before "
     "chilling; cold yeast doesn't carbonate. Then check the priming sugar went in (about 3/4 cup corn sugar "
     "per 5 gallons, mixed in well), the caps sealed, and there was live yeast left (a very long or very cold "
     "ferment can leave too little; a pinch of fresh yeast at bottling fixes it)."),
    (r"\bmead\b[^?]*\b(?:stop\w*|stuck|not bubbl\w*|quit\w*|no bubbles)\b|\b(?:stopped|stuck)\b[^?]*\bmead\b",
     "Mead stopped bubbling: first take a hydrometer reading; at 1.000 or below it's simply done. If it's still "
     "sweet and high (a stuck ferment), honey is short of nutrients: stir in yeast nutrient (staggered, a little "
     "each day in the first week is best), keep it at 60 to 70 F, and swirl it to rouse the yeast; if nothing in "
     "a week, pitch fresh wine yeast started in a little warm water and must. A quiet airlock alone doesn't mean "
     "stuck: the gas can leak past a loose lid."),
    (r"\bmead\b[^?]*\b(?:how long|weeks|months|time|take)\b|\bhow long\b[^?]*\bmead\b",
     "Mead's time: the main ferment takes 2 to 6 weeks (faster with yeast nutrient and at 60 to 70 F), until the "
     "hydrometer reads steady for a few days. Then rack it off the sediment and age it: drinkable at 3 to 6 months, "
     "much better at 6 to 12, and strong sweet meads keep improving for years. Bottle only when it's clear and the "
     "reading hasn't moved for 2 weeks, or bottles can burst."),
    (r"\bscoby\b[^?]*\b(?:black|mold\w*|fuzzy|fuzz|green|blue|spots?)\b|"
     r"\bkombucha\b[^?]*\b(?:has |got )?(?:white|black|green|blue|fuzzy) (?:spots?|fuzz|patches)\b|"
     r"\bkombucha\b[^?]*\b(?:has|got|is|went) (?:mou?ld|mou?ldy)\b|\bmou?ld (?:on|in) (?:the |my )?kombucha\b",
     "A black or fuzzy kombucha scoby: dry, fuzzy spots of blue, green, black or white on top are mold: throw out "
     "the scoby and the whole batch, clean the jar, and start again. A scoby that's dark brown, stringy, has brown "
     "threads hanging below or is lumpy is normal yeast. A scoby that's black all over is old and worn out: "
     "compost it and use a fresh one. Prevent mold with enough starter tea (about 2 cups a gallon, so it's acid "
     "from the start), a warm spot (70 to 80 F) and a cloth cover."),
    (r"\b(?:make|grow|start)\w*\b[^?]*\bscoby\b|\bscoby\b[^?]*\bfrom scratch\b",
     "Growing a kombucha scoby: pour a bottle of raw, unflavored store kombucha into a jar with about 2 cups of "
     "cooled sweet black tea (1 tea bag, 2 tablespoons sugar), cover with a cloth and leave it at 70 to 80 F, "
     "undisturbed. A thin skin forms in 1 to 2 weeks and thickens to about 1/4 in in 3 to 4: then it can brew a "
     "gallon. Keep the liquid as your starter tea. Throw it out if fuzzy mold appears."),
    (r"\bkombucha\b[^?]*\b(?:fizz\w*|carbonat\w*|bubbl\w*|second ferment\w*)\b",
     "Fizzy kombucha: a second ferment. When the first batch tastes right, bottle it in swing-top bottles with "
     "about a teaspoon of sugar, or a little juice or fruit, per 16 oz, filled to an inch from the top, and leave "
     "it 2 to 4 days at room temperature, then chill it." + _BOTTLE_BURST),
    (r"\bvinegar mother\b|\bmother of vinegar\b|\bmother\b[^?]*\bvinegar\b|\bvinegar\b[^?]*\b(?:has|grew|got) a mother\b|"
     r"\bvinegar\b[^?]*\b(?:slimy|jelly|jellyfish|gooey) (?:blob|thing|disk|disc|layer|mass)\b",
     "A vinegar mother is the slimy, jelly-like mat of acetic acid bacteria that turns alcohol into vinegar. It "
     "grows on its own in raw, unpasteurized vinegar (the strands in raw cider vinegar) or on wine or cider left "
     "open to air. Add a piece, or a cup of raw vinegar, to hard cider or wine to start a batch; keep it covered "
     "with cloth, at 70 to 80 F. It's harmless; fuzzy, dry mold on top is not: throw that out."),
    (r"\b(?:soda|ginger ale|ginger beer|kombucha|kefir|bottles?)\b[^?]*\b(?:explod\w*|burst\w*|blow up)\b",
     "Yes, homemade soda bottles can explode: the yeast keeps making gas as long as there's sugar." + _BOTTLE_BURST
     + " Never use thin decorative glass or screw-top wine bottles."),
    (r"\bhops?\b[^?]*\b(?:harvest\w*|pick\w*|ready)\b|\b(?:harvest|pick)\w*\b[^?]*\bhops\b",
     "Harvesting hops: in late summer, when the cones feel papery and dry, spring back when squeezed, smell "
     "strongly, and the yellow powder (lupulin) inside is easy to see; the tips may start to brown. Pick a cone "
     "and pull it apart to check. Dry them on screens in a dark, airy room or a dehydrator at 95 F or less until "
     "the center stem snaps, then store them sealed in the freezer. Wear gloves and long sleeves: the bines scratch. "
     "Hops are poisonous to dogs: keep cones and spent hops away from them."),
    (r"\bhops\b",
     "Growing hops: plant rhizomes in spring in full sun and rich, well-drained soil, 3 ft apart (5 ft for "
     "different kinds). They climb 15 to 20 ft: give them strong twine to a high wire. In spring keep 2 to 3 strong "
     "shoots per twine, winding them clockwise, and cut the rest. Water deeply. The first year's crop is small; "
     "full crops from year 2 or 3. Hops are poisonous to dogs: keep cones and spent hops away from them."),
    (r"\bwild (?:berry|berries|fruit)\b[^?]*\bwine\b|\bwine\b[^?]*\bwild (?:berry|berries|fruit)\b",
     "Wine from wild berries: be sure of every berry: blackberries, raspberries, elderberries (cooked first, stems "
     "off: raw they make people sick) and wild grapes are common choices. About 3 to 4 lb of fruit and 2 to 2 1/2 lb "
     "of sugar per gallon: crush the fruit in a sanitized bucket, pour on boiling water with the sugar dissolved, "
     "cool it, add a Campden tablet and pectic enzyme, wait a day, then add wine yeast and yeast nutrient. "
     "Stir daily for a week, strain into a jug under an airlock, and rack and age it as any wine."),
    (r"\bdandelion wine\b",
     "Dandelion wine: pick about 2 quarts of fully open flowers on a sunny morning, from unsprayed ground away from "
     "roads, and pull off the yellow petals: the green base makes it bitter. Pour a gallon of boiling water over "
     "them, steep 1 to 2 days, strain, then boil with about 3 lb of sugar and the zest and juice of 2 lemons and "
     "an orange; cool, add wine yeast and nutrient, and ferment under an airlock. It needs 6 months or more to age."),
    (r"\bwhat\b[^?]*\bairlocks?\b(?![^?]*\b(?:bubbl\w*|stopp?\w*)\b)|\bairlocks?\b[^?]*\bfor\b\s*[?.!]*\s*$",
     "An airlock lets the carbon dioxide from fermenting out while keeping air, fruit flies and germs out. Fill it "
     "to the line with sanitizer or cheap vodka (water works but can grow things), fit it to a bung in the jug or "
     "bucket lid, and watch it bubble. It isn't a hydrometer: slow bubbling doesn't prove it's done, and a leaky "
     "lid can make it go quiet."),
    (r"\bwine\b[^?]*\b(?:age|aged|aging|ageing|mature|how long before)\b|\bhow long\b[^?]*\bage\b[^?]*\bwine\b",
     "Aging homemade wine: most fruit and country wines are drinkable at 6 months and best at 1 year; light whites "
     "and rosés at 3 to 6 months; reds and strong wines 1 to 2 years or more. Age it in a full jug under an airlock "
     "(little air space) at a steady 55 to 65 F in the dark, racking off the sediment every few months, then in "
     "bottles. Taste as you go: when it stops getting better, drink it."),
    (r"\bwine\b[^?]*\b(?:vinegar|sour|acetic)\b",
     "Wine that tastes like vinegar has turned: acetic acid bacteria got in with air, usually from too much head "
     "space, a jug left unsealed, a dry airlock or fruit flies. It can't be reversed; use it as vinegar if it smells "
     "clean. Next time: fill jugs to the neck, keep the airlock topped up, sanitize everything, add a Campden "
     "tablet per gallon at the start and at racking, and keep fruit flies away."),
    (r"\byogh?urt\b[^?]*\b(?:runny|thin|watery|not set\w*|didn'?t set|won'?t set)\b",
     "Runny yogurt, the usual causes: the milk wasn't heated to 180 F and held there a few minutes (that's what "
     "thickens it); it was too hot (over 120 F) when the starter went in and killed it, or too cool while it sat "
     "(keep it at 105 to 115 F); the starter was old or a sweetened kind; or it was stirred or moved while setting. "
     "Give it longer: 8 to 12 hours sets firmer. Ultra-pasteurized milk often sets thin. Strain it through cloth for "
     "thick, Greek-style yogurt."),
    (r"\bstarter\b[^?]*\b(?:not rising|won'?t rise|isn'?t rising|doesn'?t rise|no bubbles|not bubbl\w*|isn'?t bubbl\w*|stopped bubbl\w*|flat|dead|sluggish)\b",
     "A sourdough starter that won't rise: in the first week, a burst of bubbles on day 2 to 3 then nothing is "
     "normal (that's other bacteria dying back): keep feeding. Then: keep it warmer (75 to 80 F, an oven with the "
     "light on); feed it equal weights of flour and water once or twice a day, throwing out all but a few spoonfuls "
     "first; add some whole wheat or rye; use chlorine-free water (left out overnight, or filtered). Grey liquid "
     "on top (hooch) means it's hungry: pour it off and feed it. Pink or orange streaks mean throw it out."),
)


# grains, beans and nuts from the field to the pantry by hand (a grain sweep, 2026-12-12: 28 of 40 went to the
# model), after `BREW`; the safety in each answer
_LIME = (" Cal (pickling or slaked lime) is caustic: measure it with a dry spoon, keep it off skin and out of eyes "
         "(gloves help), and keep it away from children; use food-grade lime only.")
GRAIN = (
    (r"\bhull\w*\b[^?]*\boats?\b|\boats?\b[^?]*\bhull\w*\b",
     "Hulling oats at home is the hard part of growing them: ordinary oats hold their hulls tight. Grow hulless "
     "(naked) oats instead, which thresh out clean like wheat. For hulled oats, toast the grain lightly in the oven "
     "(about 180 F for an hour) to make the hulls brittle, then rub them in a burlap sack or run them through a mill "
     "set wide open, and winnow the chaff off in a breeze or in front of a fan."),
    (r"\brolled oats?\b|\boat(?:meal)? flakes?\b|\b(?:roll|flake)\w*\b[^?]*\boats\b",
     "Rolled oats at home: steam hulled oat groats 10 to 15 minutes until slightly soft (or soak them a few hours), "
     "then flatten them in a hand flaker or oat roller (or a pasta machine or a rolling pin, for a little), and dry "
     "the flakes in a low oven or dehydrator. Without a roller, cut oats (steel cut) are just groats chopped in a "
     "blender or mill set coarse."),
    (r"\brice\b[^?]*\b(?:grow\w*|plant\w*|backyard|garden)\b|\bgrow\w*\b[^?]*\brice\b",
     "Rice in a backyard: it needs about 4 months of warm weather (above 70 F) and steady water, but not a flooded "
     "paddy. Soak seed (a short or medium grain, or an upland kind) and start it indoors 4 to 6 weeks before the "
     "last frost, then plant it in a lined bed, a kiddie pool or 5-gallon buckets of heavy soil, kept wet or under "
     "an inch or two of water. Drain it when the grain heads droop golden, cut and dry the stalks, then thresh, and "
     "hull it in a mill or by pounding: brown rice needs the hull off, white needs the bran rubbed off too."),
    (r"\bnixtamal\w*\b|\bmasa\b",
     "Nixtamal (for masa and tortillas): rinse 2 lb of dried field corn (dent or flint, not sweet corn), bring it to "
     "a simmer in about 3 quarts of water with 1 tablespoon of food-grade pickling lime (cal), simmer 20 to 30 "
     "minutes until the skins slip, then cover and soak overnight. Rinse and rub it well in several changes of "
     "water until the skins are gone, then grind it wet (a hand mill or a metate) into masa, with a little water "
     "until it holds together. It frees the corn's niacin: people living on corn without it got pellagra." + _LIME),
    (r"\bhominy\b",
     "Hominy is nixtamalized corn cooked whole: simmer dried field corn with pickling lime (1 tablespoon per 2 lb "
     "of corn in 3 quarts of water) 30 to 60 minutes until the skins slip, soak overnight, rinse and rub off the "
     "skins in several waters, pick off the dark tips, then simmer in fresh water 2 to 3 hours until tender and "
     "puffed. It freezes well; canning it needs a pressure canner." + _LIME),
    (r"\bdr(?:y|ying)\b[^?]*\bcorn\b[^?]*\bcob\b|\bcorn\b[^?]*\bcob\b[^?]*\bdr(?:y|ying)\b|\bdr(?:y|ying)\b[^?]*\b(?:flint|dent|field|indian) corn\b",
     "Drying corn on the cob: leave field corn (flint, dent, popcorn) on the stalk until the husks are brown and the "
     "kernels hard and dented, then pick it, pull the husks back, and hang it braided or in mesh bags in a dry, "
     "airy place out of rain and mice for 2 to 4 weeks, until the kernels shell off easily and won't dent with a "
     "fingernail. Sweet corn is dried cut off the cob in a dehydrator instead."),
    (r"\bshell\w*\b[^?]*\bbeans\b|\bthresh\w*\b[^?]*\b(?:dry|dried|soup|field) beans\b|\bbeans\b[^?]*\bshell\w*\b",
     "Shelling dry beans: pull the plants when most pods are dry and rattle, and hang them in a dry place to finish. "
     "For a few, shell them by hand. For more, put the dry pods in a feed sack or pillowcase and walk on it or beat "
     "it with a stick, or flail them on a tarp; then pour the beans from one bucket to another in a breeze or in "
     "front of a fan to blow off the chaff. Let them dry another week or two before storing."),
    (r"^(?![^?]*\b(?:coffee|cocoa|cacao|vanilla|jelly) beans?\b)(?:[^?]*\bstor\w*\b[^?]*\b(?:dry|dried)? ?beans\b|[^?]*\bbeans\b[^?]*\bstor\w*\b|[^?]*\bbeans\b[^?]*\blong[- ]term\b)",
     "Storing dry beans: dry them until a bean shatters when hit with a hammer, then freeze them for 3 to 4 days (or "
     "a week in a cold winter) to kill weevil eggs. Keep them in glass jars or food-grade buckets with tight lids, "
     "or Mylar bags with oxygen absorbers, cool, dark and dry. They're safe for many years but get harder to cook "
     "after 1 to 2: use the oldest first."),
    (r"\bbeans?\b[^?]*\b(?:won'?t|wont|not|never|don'?t)\b[^?]*\b(?:soften|cook|get soft|tender)\b|\b(?:old|hard)\b[^?]*\bbeans?\b[^?]*\b(?:soft|cook)\w*\b",
     "Old beans that won't soften: beans dry out with age, and hard water and acid (tomatoes, vinegar, molasses) keep "
     "them hard. Soak them overnight in plenty of water with about 1/2 teaspoon of baking soda per pound, rinse, then "
     "cook in fresh, soft or filtered water, adding acid and salt only once they're tender; a pressure cooker (about "
     "15 to 25 minutes at pressure) softens most. Very old beans may never soften: grind them for bean flour or soup."),
    (r"\b(?:which|what|best)\b[^?]*\bacorns?\b",
     "The best acorns to eat: white oaks (white, bur, swamp white, chestnut, Oregon and valley oaks) have less tannin "
     "and need less leaching; their leaves have rounded lobes and their acorns sprout in fall. Red and black oaks "
     "(pointed, bristle-tipped leaves) are more bitter but leach out fine. Pick sound, heavy acorns without holes and "
     "float them: the floaters have worms. Every acorn is leached before eating: raw tannin upsets the stomach."),
    (r"\bnuts?\b[^?]*\b(?:rancid|stor\w*|keep\w*)\b|\b(?:stor\w*|keep\w*)\b[^?]*\bnuts\b",
     "Storing nuts so they don't go rancid: their oils go bad with warmth, light and air. Dry them well first, keep "
     "them in the shell when you can (it keeps 2 to 3 times longer), and store them in sealed jars or bags in a "
     "cool, dark place for a few months, the fridge for about a year, or the freezer for 2 years. Rancid nuts smell "
     "like paint or old oil and taste bitter: throw them out."),
    (r"\bsaponins?\b|\bquinoa\b[^?]*\b(?:wash|rins|bitter|soap)\w*\b",
     "Washing saponins off quinoa: the seed coat is soapy and bitter. Soak home-grown quinoa 30 minutes, then rub it "
     "between your hands or agitate it in a bowl or a blender on low with water, rinsing several times until the "
     "water no longer foams. Store-bought quinoa is usually pre-washed but still benefits from a rinse in a fine "
     "sieve. Dry it thoroughly before storing."),
    (r"^(?![^?]*\b(?:cook\w*|make|boil\w*|rinse)\b)[^?]*\bquinoa\b",
     "Growing quinoa: it likes cool summers (it won't set seed much above 90 F), so sow it in early spring, 1/4 in "
     "deep, 10 to 18 in apart, in full sun and well-drained soil. It looks like its weed cousin lambsquarters, so "
     "mark the rows. Harvest when the leaves drop and the seeds rub off easily (about 90 to 120 days), cut the "
     "heads, dry them, rub them through a screen, winnow, and wash off the saponins before cooking."),
    (r"\bamaranth\b",
     "Growing amaranth for grain: sow it after the last frost when the soil is warm, barely covered, thinned to 12 to "
     "18 in apart, in full sun; it's drought-tolerant and grows 4 to 8 ft. Harvest when the seeds fall when you "
     "shake the head (often before the leaves die): bend the heads into a bucket and rub, or cut and dry them on a "
     "tarp, then screen and winnow. The young leaves are good cooked greens."),
    (r"\broast\w*\b[^?]*\bsunflower seeds?\b|\bsunflower seeds?\b[^?]*\broast\w*\b",
     "Roasting sunflower seeds: soak them in the shell overnight in salted water (1/4 cup of salt to 2 quarts), "
     "drain and pat dry, spread them one layer deep on a baking sheet and roast at 300 to 325 F for 25 to 40 minutes, "
     "stirring now and then, until crisp and lightly browned. Shelled seeds roast in about 10 to 15 minutes. Cool them "
     "and store them sealed."),
    (r"\bsprout\w*\b[^?]*\b(?:grain|wheat|flour)\b",
     "Sprouted grain flour: soak wheat berries (or another grain) 8 to 12 hours, drain, and rinse twice a day for 1 "
     "to 2 days until tiny white tails just show (no longer, or it tastes grassy). Dry them completely in a "
     "dehydrator or oven at 110 to 150 F (12 to 24 hours), until hard, then grind as usual. Store the flour in the "
     "fridge or freezer. Sprouted grain is milder and easier for some to digest."),
    (r"\bmalt\w*\b",
     "Malting barley (or wheat): soak clean grain 8 to 12 hours, draining and airing it every few hours, then spread "
     "it 2 to 3 in deep and keep it damp and cool (50 to 65 F), turning it twice a day, until the rootlets are 1 to "
     "1.5 times the grain's length (3 to 5 days). Then dry it at 90 to 120 F until crisp, and higher (up to 200 F or "
     "more) for darker malts. Rub off the rootlets and store it dry for brewing. Grain that smells moldy goes."),
    (r"\bflour\b[^?]*\bwithout (?:a )?(?:grain )?mill\b|\b(?:grind|make)\w*\b[^?]*\bwithout (?:a |any )?(?:mill|electricity|power)\b",
     "Grinding without a mill or power: a blender or coffee grinder makes coarse flour in small batches (sift and "
     "regrind the coarse part); a mortar and pestle or two stones (a quern or a flat stone and a hand stone) work "
     "slowly. Toast corn and beans lightly first so they grind easier. A hand-cranked grain mill is the lasting "
     "answer: a few minutes' cranking a cup. Freshly ground flour keeps a few days at room temperature: grind what "
     "you'll use."),
    (r"\bweevils?\b|\b(?:bugs|beetles|moths)\b[^?]*\b(?:flour|grain|rice|pantry)\b",
     "Weevils in flour: throw out flour that's badly infested, and freeze what's lightly touched or still clean for 4 "
     "to 7 days at 0 F to kill eggs and larvae, then sift it. Clean the cupboard, check every grain, pasta and "
     "cereal for them, and keep dry goods in airtight glass, metal or heavy plastic. Freezing new flour and grain for "
     "4 days when you bring it home stops the next ones. A few eaten by mistake are harmless."),
)


FIRE = (
    # sticky cast iron (a seventh mixed sweep, 2026-12-14); oil smoking, an oven smoking, a small burn on the hand (a
    # thirteenth)
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    (r"\b(?:frozen|still frozen|half frozen|partly frozen)\b[^?]*\b(?:turkey|bird|chicken)\b[^?]*\b(?:fryer|hot oil)\b",
     "A frozen turkey in hot oil can boil over and catch fire. If it's foaming or spilling: turn the burner off at "
     "the tank, step well back and keep everyone away; don't lift it out or move the pot, and never use water. If the "
     "oil catches, get away and call your emergency number. Next time: fully thawed (a day for every 4 to 5 pounds in "
     "the fridge), patted dry, and the burner off while you lower it in."),
    (r"\b(?:oil|grease|butter)\b[^?]*\b(?:is |'s )?smoking\b(?![^?]*\b(?:fire|flames?)\b)",
     "Oil smoking in the pan: turn the heat off and slide the pan off the burner; don't move it far or add water. "
     "Smoking oil is close to catching fire. If it does catch: a lid on it and the heat off, never water. Wipe it "
     "out and start again with oil for high heat (avocado, peanut, canola, lard), and heat it until it shimmers."),
    (r"\boven\b[^?]*\b(?:is |'s )?smoking\b|\bsmoke (?:is )?coming (?:from|out of) the oven\b",
     "An oven smoking: keep the door shut and turn it off. Food or grease burned on the bottom is the usual cause; "
     "smoke with flames inside: keep the door shut, it starves the fire. Once cool, scrape the bottom and wipe it, "
     "and use a sheet pan under anything that drips. A new oven smokes once burning off its factory coating."),
    (r"\b(?:burned|burnt|scalded)\b[^?]*\b(?:hand|finger|fingers|arm|wrist|thumb)\b[^?]*\b(?:a little|a bit|slightly|small|"
     r"minor|on the (?:stove|pan|oven|grill|kettle))\b",
     "A small burn: hold it under cool running water for 20 minutes, not ice. Take off rings and anything tight "
     "first, before it swells. Then cover it loosely with clean plastic wrap or a non-stick dressing; no butter, oil "
     "or toothpaste. Don't pop blisters. A burn bigger than your palm, on the face, hands' joints or groin, or white, "
     "leathery or numb needs a doctor."),
    (r"\bcast ?iron\b[^?]*\b(?:sticky|tacky|gummy)\b|\b(?:sticky|tacky|gummy)\b[^?]*\bcast ?iron\b",
     "Sticky cast iron is too much oil that didn't fully cure. Bake it upside down at 450 to 500 F for an hour (foil "
     "on the rack below) and let it cool in the oven: that usually sets it hard. Still gummy: scrub it with hot "
     "water and a stiff brush or steel wool, dry it on the burner, and re-season with a very thin coat, wiped off "
     "until it looks dry, then baked again. Use less oil each time."),
    # seasoning cast iron (a fourth mixed sweep, 2026-12-14), before the rust and soap rows, which keep their questions
    (r"^(?![^?]*\b(?:rust\w*|soap\w*|grill|grates?)\b)[^?]*(?:\bseason\w*\b[^?]*\bcast iron\b|\bcast iron\b[^?]*\bseason\w*\b)",
     "Seasoning cast iron: wash and dry it fully (a minute on the burner drives the last water out), then rub a very "
     "thin coat of oil over every surface, inside and out (flaxseed, vegetable shortening or any cooking oil), and "
     "wipe it off again as if you'd made a mistake: too much oil goes sticky. Bake it upside down at 450 to 500 F for "
     "an hour, foil on the rack below, and let it cool in the oven. Three or four coats builds a good start. To keep "
     "it: cook with fat, clean it while warm (hot water and a brush or a little soap), dry it on the heat and wipe in "
     "a drop of oil. Long simmering of tomatoes or vinegar wears it; re-season if it goes dull or grey."),
    # sweep 517: food sticking to cast iron (the model's)
    (r"\b(?:food |eggs? |everything |it )?(?:sticks?|sticking|stuck)\b[^?]*\bcast iron\b|\bcast iron\b[^?]*\b(?:sticks?|sticking|sticky)\b",
     "Food sticking to cast iron: heat the pan longer before anything goes in (a few minutes on medium, until a drop "
     "of water skitters), then add the fat and let it shimmer; put the food in and don't move it until it releases "
     "on its own. Eggs want more fat and lower heat. Sticky or gummy patches mean too much oil baked on: scrub them "
     "and bake a very thin coat at 450 to 500 F for an hour. Patchy or worn seasoning comes back with use: cook fatty "
     "things (bacon, cornbread, frying) in it for a few weeks."),
    (r"\brust\w*\b[^?]*\bcast iron\b|\bcast iron\b[^?]*\brust\w*\b",
     "Rusty cast iron: scrub the rust off with steel wool or a wire brush (soak it in half vinegar, half water for "
     "an hour or two first if it's heavy, no longer), rinse, dry it on the stove until it's bone dry, then wipe a thin "
     "coat of oil all over, wipe off the excess, and bake it upside down at 450 to 500 F for an hour. Repeat 2 or 3 "
     "times. Badly pitted pans still cook fine."),
    (r"\bsoap\b[^?]*\bcast iron\b|\bcast iron\b[^?]*\bsoap\b",
     "Soap on cast iron: yes, a little modern dish soap is fine. It won't strip polymerized seasoning (old lye soaps "
     "did). Never soak it or put it in the dishwasher; dry it right away on the stove and wipe on a thin coat of oil."),
    (r"\bdutch oven\b[^?]*\b(?:fire|coals?|campfire|briquettes?)\b|\b(?:coals?|briquettes?)\b[^?]*\bdutch oven\b",
     "A Dutch oven over coals: for baking at about 350 F, take the oven's diameter in inches, put that many briquettes "
     "plus 3 on the lid and that number minus 3 underneath (a 12 inch oven: 15 on top, 9 below). Stews and boiling "
     "want more heat below; bread and biscuits more on top. Turn the oven a quarter turn one way and the lid a quarter "
     "the other every 15 minutes so it doesn't scorch. Wood coals run hotter: shovel a few at a time. Bread bakes in "
     "about 30 to 40 minutes, on a trivet or parchment. " + _CO),
    (r"\bcook\w*\b[^?]*\b(?:over|on) (?:a )?(?:camp ?fire|open fire|fire)\b|\bcampfire cook\w*\b",
     "Cooking over a campfire: let it burn down to a bed of glowing coals (30 to 45 minutes of hardwood); flames burn "
     "the outside raw-inside. Rake coals to one side for high heat and leave the other side lower, like a stovetop. "
     "A grate on rocks, a tripod with a pot, or foil packets in the coals. Keep water and a shovel near, and a clear "
     "10 ft circle."),
    (r"\b(?:build|make|start)\w*\b[^?]*\bcooking fire\b|\bcooking fire\b|\bfire pit\b[^?]*\bcook\w*\b|\b(?:build|make)\w*\b[^?]*\bfire pit\b",
     "A cooking fire: on bare ground or a ring of rocks (never river rocks: they can burst), in a pit 6 to 12 inches "
     "deep, a long keyhole shape works best: the fire in the round end, and coals raked into the narrow end to cook "
     "over, with a grate across it. Hardwood, built small and fed often. Away from overhanging branches, with water "
     "and a shovel ready, and check for burn bans."),
    (r"\b(?:best|what)\b[^?]*\bwoods?\b[^?]*\bcook\w*\b|\bwood\b[^?]*\bfor cooking\b",
     "Wood for cooking: dry hardwoods: oak, hickory, maple, ash, beech and fruitwoods (apple, cherry) burn hot and "
     "make lasting coals. Never resinous softwoods (pine, spruce: sooty, bitter), treated or painted wood, pallets "
     "of unknown origin, or poison ivy vines."),
    (r"\bwood (?:cook ?stove|cookstove|range)\b|\bcook ?stove\b",
     "Cooking on a wood cookstove: small, split dry wood (kindling and wrist-thick pieces), fed often for an even "
     "heat. The firebox side of the top is hottest, the far side simmers, so move pans rather than changing the "
     "fire. The oven: open the oven damper (it routes heat around the oven) once the fire's going, and watch the "
     "thermometer; about 350 F takes 30 to 45 minutes. Turn pans halfway, since the firebox side bakes faster. A "
     "smaller, hotter fire for baking, a bigger bed of coals for long cooking. Close the damper before opening the "
     "firebox door, and a CO alarm in the kitchen."),
    (r"\b(?:earth|pit) oven\b|\bcook\w*\b[^?]*\bin a pit\b|\bpig\b[^?]*\bin the ground\b|\b(?:hangi|imu|kalua)\b",
     "A pit or earth oven (a pig in the ground): dig a pit about 3 ft deep and big enough for the meat with a foot "
     "round it, line it with rocks (not river rock), and burn hardwood in it for 3 to 4 hours until the rocks are "
     "very hot. Rake out most coals, add a layer of wet leaves (banana, corn husks, or wet burlap), the meat wrapped "
     "in foil and burlap, more leaves, then cover with a tarp and a foot of dirt so no steam escapes. A whole pig "
     "takes 8 to 12 hours. Check it reaches 145 F (pork, rested) with a thermometer."),
    (r"\breflector oven\b",
     "A reflector oven: a box of shiny metal open on one side, with a shelf in the middle and slanted top and bottom "
     "panels that reflect the fire's heat onto the food from both sides. Set it a foot or so from a high, steady fire "
     "with flames (not coals), turning the pan halfway. Biscuits, bread and fish bake well. A foil-covered frame "
     "works."),
    (r"\b(?:hay ?box|retained[- ]heat|thermal|fireless) cook\w*\b|\bwonder ?bag\b",
     "A haybox (retained-heat) cooker: bring a stew, beans, rice or grains to a full boil in a lidded pot for a few "
     "minutes (10 to 15 for beans and meat), then nest it quickly in a box or cooler packed tight with hay, blankets "
     "or foam all round, and leave it 2 to 8 hours to finish cooking in its own heat. It saves a lot of fuel. Keep "
     "food above 140 F: reheat to a boil before serving if it has cooled."),
    (r"\bbannock\b",
     "Bannock: 2 cups flour, 1 tablespoon baking powder, 1/2 teaspoon salt and 2 tablespoons fat or oil, mixed with "
     "about 3/4 cup water to a soft dough. Pat it 1/2 inch thick in a greased skillet over coals, 10 to 15 minutes a "
     "side until it sounds hollow; or wrap it round a green stick and twist it over coals. Add berries or raisins."),
    (r"\bhard ?tack\b",
     "Hardtack: 2 cups flour, 1/2 to 3/4 cup water and a teaspoon of salt, kneaded stiff, rolled 1/2 inch thick, cut "
     "into 3 inch squares, poked with holes, baked at 375 F for 30 minutes a side, then dried in a cooling oven. Kept "
     "bone dry and airtight, it lasts years; soak it in coffee or soup to eat."),
    (r"\bjohnny ?cakes?\b|\bhoe ?cakes?\b|\bash ?cakes?\b",
     "Johnnycakes: 1 cup cornmeal, 1/2 teaspoon salt, a teaspoon of sugar, and about 1 1/4 cups boiling water (or milk) "
     "stirred in to a thick batter that rests 10 minutes. Spoon onto a hot greased skillet, 1/4 inch thick, and fry "
     "about 5 minutes a side until crisp and brown."),
    (r"\bplank\b[^?]*\b(?:fish|salmon|trout)\b|\b(?:fish|salmon|trout)\b[^?]*\bplank\b",
     "Plank-cooking fish: soak an untreated cedar, alder or oak plank an hour or more, nail or tie the fillet to it "
     "skin side to the wood (or lay it on top for a grill), and prop it upright facing a hot fire, or set it on the "
     "grill with the lid down, until the fish flakes at 145 F: about 15 to 25 minutes."),
    (r"\bspit\b[^?]*\b(?:roast\w*|make|build|fire)\b|\b(?:rotisserie)\b[^?]*\bfire\b|\bspit[- ]roast\w*\b",
     "A spit for roasting: two forked green hardwood posts (or metal stakes) driven either side of a bed of coals, a "
     "straight green stick or steel rod through the meat, tied tight so it turns with the spit, set a foot or two "
     "above the coals. Turn it every few minutes, keep the coals under the thick parts, and a drip pan below. Cook to "
     "a safe internal temperature with a thermometer."),
    (r"\bcoffee\b[^?]*\b(?:fire|campfire)\b|\bcowboy coffee\b",
     "Cowboy coffee: bring water to a boil in a pot over the fire, take it off the heat, stir in about 2 tablespoons "
     "of coarse grounds per cup, let it steep 4 minutes, then splash in a little cold water to settle the grounds and "
     "pour slowly. A percolator or a pour-over cone on a mug works too."),
    (r"\bfoil (?:packet|pack|dinner)s?\b|\bhobo (?:packet|dinner)s?\b",
     "Foil packets: heavy-duty foil (or two layers), sliced vegetables and meat cut small and even, a little fat, salt "
     "and herbs, sealed tight with a folded seam on top. Set on coals (not in flames) 15 to 25 minutes, turning once; "
     "chicken until it reaches 165 F. Open them carefully: the steam burns."),
    (r"\bsmokehouse\b",
     "A smokehouse: a small wooden building (about 4 by 4 by 6 ft) with racks or hooks inside, fed by smoke from a "
     "firebox set 10 ft or more away and downhill through a buried pipe or trench, so the smoke arrives cool. Cold "
     "smoking (under about 90 F) is for cured meats and fish only: salt-cured first. Hot smoking cooks the meat. "
     "Vents at the top, and keep the fire small and smoldering, never unattended. " + _CO),
    (r"\bcold smok\w*\b|\bhot smok\w*\b",
     "Cold smoking is smoke at under about 90 F for hours or days: it flavors but doesn't cook, so only for meat and "
     "fish that are salt-cured first (bacon, ham, lox), cheese and nuts. Hot smoking is 165 to 275 F, cooking the food "
     "as it smokes (brisket, ribs, chicken, fish), checked by a thermometer for a safe internal temperature."),
    (r"\b(?:what|best|which)\b[^?]*\bwood(?: chips| chunks)?\b[^?]*\bsmok\w*\b|\bsmok\w*\b[^?]*\b(?:wood chips|chunks)\b",
     "Woods for smoking: hickory and oak for beef and pork (strong), mesquite strongest (short smokes), apple and "
     "cherry mild and sweet for poultry, pork and fish, pecan between, alder for salmon. Chunks for long smokes, chips "
     "for short ones, dry and seasoned. Never softwoods, treated or painted wood."),
    (r"\b(?:keep|hold|control)\w*\b[^?]*\bsmoker\b[^?]*\btemp\w*\b|\bsmoker\b[^?]*\btemp\w*\b[^?]*\b(?:steady|stable|control)\b|\bsmoker\b[^?]*\bwon'?t (?:hold|keep|stay at) (?:a |its |the )?(?:temp\w*|heat)\b",
     "Keeping a smoker steady: control it with the bottom (intake) vent and leave the top vent mostly open; small "
     "changes, then wait 15 minutes. Start with a full basket of unlit charcoal and a few lit coals on top (the minion "
     "method) so it burns slowly for hours. A water pan steadies it, keep the lid shut, shelter it from wind, and "
     "trust a probe thermometer at grate level, not the lid's. " + _CO),
    (r"\bcharcoal chimney\b|\bchimney starter\b",
     "A charcoal chimney starter: fill the top with charcoal, stuff two sheets of crumpled newspaper (or a fire "
     "starter cube) under it, set it on the grill's grate and light the paper. In 15 to 20 minutes the top coals are "
     "grey-ashed: pour them out carefully with a heat glove. No lighter fluid needed. " + _CO),
)

# Baking's troubles and techniques, a second round (a baking sweep, 2026-12-13: 31 of 40 went to the model; whole
# recipes stay the model's, as the first baking sweep decided): flat, hard and chewy cookies, a dry cake, a cake
# sticking, runny frosting, a soggy crust, fluffy pancakes, dense muffins, fudgy brownies, softening butter, measuring
# flour, baking soda against powder, a cracked cheesecake, whipped cream, melting chocolate, caramel and how long
# cookies keep. Checked first.
BAKING = (
    # an eighty-sixth mixed day (2026-12-15): bread, sourdough and baking said as they are, each went to the model
    (r"^(?!.*\b(?:car|truck|motor|solenoid|wires?|engine|battery|tractor|mower|fire|seed|relay)\b).*\bstarter\b[^?]*\b(?:pink|orange|red)\b",
     "Pink, orange or red streaks in a sourdough starter are bacteria that don't belong: throw the whole starter out "
     "and wash the jar in hot soapy water. Grey liquid on top (hooch) is just hunger; colored streaks or fuzzy mold "
     "aren't safe to save. Start a new one, or ask a friend or bakery for some of theirs."),
    (r"^(?!.*\b(?:car|truck|motor|solenoid|wires?|engine|battery|tractor|mower|fire|seed|relay)\b).*\bstarter\b[^?]*\b(?:liquid|hooch|water)\b[^?]*\b(?:on top|layer)\b|\b(?:liquid|hooch)\b[^?]*\bon (?:top of )?(?:the |my )?starter\b",
     "Liquid on top of a starter is hooch: it's hungry. Pour it off (or stir it in for a tangier loaf), then feed it: "
     "equal weights of starter, flour and water, and again in 12 hours. If it gathers hooch often, feed it more often "
     "or keep it in the fridge between bakes."),
    (r"\bsourdough\b[^?]*\b(?:gummy|doughy|wet|raw)\b",
     "Gummy sourdough: usually cut too soon, since the inside finishes setting as it cools: wait at least 1 to 2 hours. "
     "Otherwise underbaked (bake until it's 205 to 210 F inside, crust deep brown), or underproofed (a weak starter or "
     "a cold kitchen), which leaves dense, gummy streaks."),
    (r"\b(?:loaf|loaves|dough|bread|sourdough)\b[^?]*\b(?:spread\w* (?:flat|out)|went flat|pancaked|came out flat|flat as a pancake)\b",
     "A loaf that spread flat: overproofed (it rose too long and the gluten gave out), shaped too loosely, or the dough "
     "was too wet for a free-form loaf. Shape it tighter with good surface tension, proof it in a basket or loaf pan, "
     "and bake when a floured fingertip leaves a dent that springs back slowly."),
    (r"\bcrust\b[^?]*\btoo (?:hard|thick|tough|crunchy)\b|^(?![^?]*\b(?:pie|pizza|tart)\b)[^?]*\bcrust\b[^?]*\bso (?:hard|thick|tough|crunchy)\b",  # "so hard": sweep 417
     "A crust too hard: baked too long or too hot, or a lean dough with no fat. Brush the loaf with butter when it "
     "comes out, or cool it under a towel to soften the crust; for soft bread, add a little milk, butter or oil to the "
     "dough and bake at a lower temperature."),
    (r"\bcrust\b[^?]*\btoo (?:pale|light|white)\b|\bpale crust\b",
     "A pale crust: the oven's too cool (an oven thermometer tells), it came out too early, or there's no sugar or milk "
     "to brown. Bake hotter or longer, brush with egg wash, and for sourdough take the lid off the Dutch oven for the "
     "last 15 to 20 minutes."),
    (r"\b(?:big |large )?holes? under the crust\b|\bflying crust\b|\bcrust\b[^?]*\bseparat\w*\b",
     "A big hole under the crust (a flying crust): the top dried out while it proofed, or it was underproofed and the "
     "dough tore under the crust in the oven. Cover the dough while it rises, shape without trapping air under the top, "
     "and let it proof a little longer."),
    # sweep 514: yeast's life and proofing it (the model's)
    (r"^(?![^?]*\b(?:infections?|nutritional|vaginal|thrush|skin|ears?|dogs?|cats?)\b)[^?]*?(?:\bhow long\b[^?]*\byeast\b[^?]*\b(?:last|keep|good)\b|\bproof\w*\b[^?]*\byeast\b|\byeast\b[^?]*\b(?:still good|dead|expired|alive)\b|"
     r"\b(?:test|check)\w*\b[^?]*\byeast\b)",
     "Yeast keeps until the date on the packet unopened (about 2 years); opened, 4 months in the fridge or 6 in the "
     "freezer, sealed. To proof (test) it: 1/4 cup of warm water, 105 to 110 F (warm on your wrist, not hot), a "
     "pinch of sugar, the yeast stirred in; in 5 to 10 minutes it should be foamy and smell of bread. Flat and still "
     "means dead: start again with fresh. Instant yeast can go straight into the flour, but proofing still tells you "
     "an old jar is alive."),
    (r"\bdough\b[^?]*\b(?:won'?t|didn'?t|isn'?t|not|never) (?:rise|rising|rose|double)\w*\b",
     "Dough that won't rise: the yeast is dead (old, or killed by water over about 120 F), the kitchen's cold, or the "
     "dough's too stiff or salty. Proof yeast in warm water with a pinch of sugar first: no foam in 10 minutes, it's "
     "dead. Put the dough somewhere warm (an oven with just the light on) and give it time: cold dough rises, slowly."),
    (r"\bbread\b[^?]*\b(?:tastes?|smells?) (?:yeasty|like yeast|like beer|boozy|of alcohol)\b",
     "A yeasty or beery taste: too much yeast or a rise that went too long in the warm. Use less yeast and a cooler, "
     "longer rise, which also gives more flavor. A teaspoon of salt in each 3 cups of flour holds the yeast back too."),
    (r"\bbottoms?\b[^?]*\b(?:bread|loaf|loaves|rolls?|biscuits?|cookies?|pizza)\b[^?]*\b(?:burn\w*|black|too dark)\b|"
     r"\b(?:bread|loaf|rolls?|biscuits?|cookies?)\b[^?]*\bbottoms?\b[^?]*\b(?:burn\w*|black|too dark)\b",
     "Burned bottoms: the pan's too close to the bottom element or dark metal. Bake on the middle rack, use a light "
     "pan or stack a second sheet under it, and for a Dutch oven put a baking sheet on the rack below. Scrape off a "
     "light burn with a serrated knife or a grater."),
    (r"\b(?:bread|loaf)\b[^?]*\b(?:cracked|split|burst|tore|blew out)\b[^?]*\bside\b",
     "A loaf that cracked on the side: it was underproofed, or the score was too shallow, so the oven spring burst out "
     "where it could. Proof a bit longer and score deeper (about a half inch), at a shallow angle, with a sharp blade."),
    (r"\b(?:rolls|biscuits|buns|bread)\b[^?]*\b(?:hard as (?:rocks?|a rock)|rock hard)\b",
     "Rolls hard as rocks: overbaked, too much flour, or dried out after baking. Take them out at golden (190 F "
     "inside), brush with butter, and store them airtight once cool. To save these: wrap in a damp towel and warm them "
     "a few minutes in the oven."),
    (r"\b(?:pizza )?dough\b[^?]*\b(?:shrink\w*|shrank|snap\w* back|springs? back|pulls? back)\b",
     "Dough that keeps shrinking back: the gluten's tight. Cover it and let it rest 15 to 20 minutes, then stretch "
     "again; it relaxes. Dough straight from the fridge needs an hour at room temperature first."),
    (r"\btortillas?\b[^?]*\b(?:crack\w*|break\w*|brittle|stiff|dry)\b",
     "Cracking tortillas: for corn, the masa's too dry (add water until it feels like soft play dough and doesn't "
     "crack at the edges when pressed); for flour, rest the dough 20 minutes. Store-bought: warm them first, on a "
     "hot pan or wrapped in a damp towel in the microwave, and keep them covered."),
    (r"\bbagels?\b[^?]*\b(?:wrinkl\w*|deflat\w*|flat)\b",
     "Wrinkly bagels: they were overproofed or boiled too long, so they collapsed as they cooled. Proof until a bagel "
     "floats in water within a few seconds, not longer, and boil about a minute a side."),
    (r"\bcinnamon rolls?\b[^?]*\b(?:dry|hard|tough)\b",
     "Dry cinnamon rolls: overbaked or too much flour. Take them out when they're 190 F in the middle, and pour a "
     "little warm heavy cream over them before the last rise for soft ones. To save a batch, a spoon of milk and a few "
     "seconds in the microwave each."),
    (r"\bcookies?\b[^?]*\bflat\b",
     "Flat cookies: butter too soft or melted (use it cool, just soft enough to dent), too little flour (spoon and "
     "level it, or weigh it), a hot or greased pan (cool pans, parchment), or old baking soda. Chill the dough 30 "
     "minutes to an hour before baking: the biggest fix."),
    (r"\bcookies?\b[^?]*\b(?:hard|dry|crunchy|tough)\b",
     "Hard cookies: overbaked (take them out when the edges set and the middle still looks soft: they firm up on the "
     "pan), too much flour, or too much mixing after the flour went in. More brown sugar than white keeps them soft. "
     "Stored with a slice of bread in the tin, they soften again."),
    (r"\bchewy cookies?\b|\bcookies?\b[^?]*\bchewy\b",
     "Chewy cookies: more brown sugar than white, melted butter, an extra egg yolk, bread flour for part of the "
     "flour, the dough chilled, and taken out while the middles still look slightly underdone. Cool them on the pan "
     "5 minutes."),
    (r"\bcakes?\b[^?]*\bdry\b",
     "A dry cake: overbaked (start checking 5 to 10 minutes early; done when a toothpick has a few moist crumbs), "
     "too much flour (spoon and level, or weigh it), or an oven running hot (an oven thermometer tells). Brush the "
     "layers with a simple syrup to rescue one, and wrap them while still a little warm."),
    (r"\bcakes?\b[^?]*\bstick\w*\b|\bstick\w*\b[^?]*\bcake pan\b",
     "Keeping a cake from sticking: grease the pan with butter or shortening, line the bottom with a circle of "
     "parchment, grease that too, and dust with flour (cocoa for chocolate cakes), tapping out the extra. Cool it in "
     "the pan 10 to 15 minutes, run a knife round the edge, then turn it out. Bundt pans: grease every crease."),
    (r"\b(?:frosting|icing|buttercream)\b[^?]*\b(?:runny|thin|too soft|melting|soupy)\b",
     "Runny frosting: too much liquid or warm butter. Chill it 15 to 30 minutes and beat again; then add powdered "
     "sugar a few spoonfuls at a time until it holds. Cream cheese frosting: beat the butter and cheese cold and "
     "briefly, since overbeating thins it. Frost only a fully cooled cake."),
    (r"\bsoggy\b[^?]*\b(?:pie )?crust\b|\bcrust\b[^?]*\bsoggy\b|\bsoggy bottom\b",
     "A soggy pie crust: blind bake it partly first for wet fillings (custard, pumpkin, quiche), bake on the lowest "
     "rack or on a preheated baking sheet or stone, use a glass or metal pan (not ceramic), brush the bottom with egg "
     "white before filling, and thicken fruit fillings well (cornstarch or tapioca), letting them sit to drain."),
    (r"\bpancakes?\b[^?]*\b(?:fluffy|light|thick|flat)\b",
     "Fluffy pancakes: fresh baking powder, the batter mixed only until the flour disappears (lumps are fine: "
     "overmixing makes them flat and tough), rested 10 minutes, buttermilk with a little baking soda, and a medium "
     "griddle (flip when bubbles pop and stay open). Whipping the egg whites separately makes them lighter still."),
    (r"\bmuffins?\b[^?]*\b(?:dense|heavy|tough|flat|tunnels?)\b",
     "Dense muffins: overmixed batter (stir the wet into the dry only until just combined, lumps and all), old "
     "baking powder or soda, or too much flour. Fill the cups three-quarters, start at 425 F for 5 minutes for a tall "
     "dome, then drop to 350 to finish."),
    (r"\bbrownies?\b[^?]*\b(?:fudgy|gooey|chewy|cakey)\b",
     "Fudgy brownies: more fat and chocolate, less flour, no or little leavening, melted butter rather than creamed, "
     "and taken out when a toothpick has moist crumbs (not clean). Cool completely before cutting. Cakey ones are the "
     "reverse: creamed butter, more flour and an egg more."),
    (r"\bsoft\w*\b[^?]*\bbutter\b[^?]*\b(?:quick\w*|fast)\b|\b(?:quick\w*|fast)\b[^?]*\bsoft\w*\b[^?]*\bbutter\b",
     "Softening butter fast: cut it into small cubes (15 to 20 minutes), grate it cold, or put a warm glass over it "
     "(a glass heated with hot water, dried, and set upside down over the stick). The microwave melts the middle: "
     "only in 5 second bursts on low if you must. Soft means it dents with a finger but holds its shape."),
    (r"\bmeasur\w*\b[^?]*\bflour\b",
     "Measuring flour: weigh it (all-purpose is about 120 to 125 g a cup). Without a scale, stir it to loosen, "
     "spoon it into the cup without packing, and level with a knife. Scooping with the cup packs in up to a quarter "
     "more: the usual cause of dry, tough baking."),
    (r"\b(?:difference|vs|versus)\b[^?]*\bbaking (?:soda|powder)\b|\bbaking soda\b[^?]*\b(?:and|or|vs)\b[^?]*\bbaking powder\b",
     "Baking soda and baking powder: soda is pure bicarbonate: it needs an acid in the recipe (buttermilk, yogurt, "
     "brown sugar, lemon, cocoa) to rise, and about 3 to 4 times stronger. Powder is soda with its own acid built in, "
     "so it rises with any liquid. Some recipes use both. To check either is fresh: soda fizzes in vinegar, powder in "
     "hot water."),
    (r"\bcheesecakes?\b[^?]*\bcrack\w*\b|\bcrack\w*\b[^?]*\bcheesecakes?\b",
     "A cracked cheesecake: overbaked, overbeaten (air bubbles rise and burst: mix on low), or cooled too fast. Bake "
     "in a water bath at a low heat (325 F), take it out while the middle still wobbles, cool it in the oven with the "
     "door ajar for an hour, and run a knife round the edge so it can shrink freely. A crack hides under topping."),
    (r"\b(?:make|whip)\w*\b[^?]*\bwhipped cream\b|\bwhip\w*\b[^?]*\bcream\b",
     "Whipped cream: cold heavy cream (36 percent fat or more) in a cold bowl, whisked or beaten on medium-high "
     "until it thickens, then a tablespoon or two of powdered sugar and a little vanilla per cup, beaten to soft or "
     "stiff peaks. Stop there: past that it turns grainy and then to butter (a splash of cold cream rescues it)."),
    (r"\bmelt\w*\b[^?]*\bchocolate\b",
     "Melting chocolate: chopped small, in a bowl over a pan of barely simmering water (the bowl not touching the "
     "water), stirred until smooth; or the microwave at half power in 20 to 30 second bursts, stirred between. Keep "
     "every drop of water out: one drop makes it seize into a paste (a spoonful of hot cream or oil can save it)."),
    (r"\b(?:make|making)\b[^?]*\bcaramel\b|\bcaramel\b[^?]*\b(?:burn\w*|crystal\w*|grainy)\b",
     "Caramel: sugar and a little water in a heavy pan over medium heat, swirled (not stirred) until it turns amber; "
     "brush the sides with a wet pastry brush to stop crystals. Off the heat, whisk in warm cream (it spits and "
     "boils up: long sleeves, stand back), then butter and salt. Molten sugar burns badly: keep children away and a "
     "bowl of cold water near for your hand."),
    (r"\bhow long\b[^?]*\bcookies?\b[^?]*\b(?:last|keep|good|stay fresh)\b",
     "How long cookies keep: most, in an airtight tin at room temperature, about a week (soft ones 3 to 5 days); "
     "frozen, baked or as dough balls, 3 months. Cream cheese or custard-filled ones in the fridge."),
)

# The grill (a grilling sweep, 2026-12-13: 34 of 40 went to the model): lighting charcoal and how long it burns, two
# zones and a kettle's temperature, cleaning and seasoning grates, propane (how full, hooking up, a burner that won't
# light), steak, burgers, chicken, pork chops, fish, vegetables, corn, grill marks, flipping, resting, the reverse
# sear, smoke on a gas grill, pizza, kebabs, sticking, flare-ups, ribs, a sauce and a rub, marinating, storing
# charcoal, and never grilling in a garage. Checked first.
GRILL = (
    (r"\blight\w*\b[^?]*\bcharcoal\b|\bcharcoal grill\b[^?]*\blight\w*\b|\bstart\w*\b[^?]*\bcharcoal\b",
     "Lighting a charcoal grill: a chimney starter is best: fill it with charcoal, two sheets of crumpled newspaper "
     "or a fire starter cube under it, light it, and in 15 to 20 minutes the top coals are ashed over: pour them in. "
     "No lighter fluid needed (if you use it, let it burn off completely before cooking, and never add it to lit "
     "coals). Vents open for air."),
    (r"\bhow long\b[^?]*\bcharcoal\b[^?]*\b(?:burn|heat|before)\b|\bcharcoal\b[^?]*\bready\b",
     "Charcoal is ready when the coals are covered in gray-white ash, about 15 to 20 minutes in a chimney (25 to 30 "
     "in a pile). Spread them, put the grate on, and let it heat 5 to 10 minutes more. The hand test: hold your palm "
     "5 in above the grate: 2 seconds is high heat, 5 medium, 8 low."),
    (r"\btwo[- ]zone\b|\b(?:direct|indirect) (?:heat|grilling|cooking)\b",
     "Two-zone grilling: coals banked on one side (or the burners on under only half a gas grill), nothing under the "
     "other side. Sear over the hot side, then move the food to the cool side with the lid on to finish through. It "
     "saves thick meat, chicken pieces and sausages from burning outside before they're done, and gives a safe spot "
     "during flare-ups."),
    (r"\b(?:control|adjust|regulat|lower|raise)\w*\b[^?]*\btemperature\b[^?]*\b(?:charcoal|kettle|weber)\b|\bcharcoal (?:grill )?vents?\b",
     "Controlling a charcoal grill: the vents. The bottom vent feeds air (more open, hotter); the top vent lets it "
     "out (keep it at least half open, over the food on the cool side to draw smoke across it). Close them down a "
     "little at a time and wait 10 minutes to see. More coals or fewer, and the lid on, do the rest."),
    (r"^(?![^?]*\b(?:truck|car|vehicle|jeep|radiator)\b)[^?]*(?:\bclean\w*\b[^?]*\bgrill(?: grates?|s)?\b|\bgrill grates?\b[^?]*\bclean\w*\b)",
     "Cleaning a grill grate: heat it up for 10 to 15 minutes, then scrub with a grill brush, a scraper, or a ball of "
     "foil held in tongs. Check the grate after using a wire brush: loose bristles can end up in food (a coil or "
     "scraper brush avoids it). Oil it lightly with a paper towel in tongs. Empty the ash and grease tray regularly: "
     "built-up grease starts fires."),
    (r"\bseason\w*\b[^?]*\b(?:new )?grill\b",
     "Seasoning a new grill: wash the grates with warm soapy water, rinse and dry, coat them thinly with a high "
     "smoke point oil (canola, vegetable, peanut), then run the grill on high for 15 to 20 minutes (lid closed) until "
     "the oil stops smoking. Burns off the factory coatings and starts a non-stick layer."),
    (r"\bpropane tank\b[^?]*\b(?:empty|full|left|how much)\b|\bhow much propane\b",
     "How much propane is left: pour a cup of hot water down the side of the tank, then run your hand down it: the "
     "tank turns cool where the propane level is. Or weigh it: the tare weight (TW) is stamped on the collar; a "
     "standard 20 lb tank weighs about 17 lb empty, 37 full. An inline gauge or scale saves guessing."),
    (r"\b(?:hook|connect|attach)\w*\b[^?]*\bpropane tank\b|\bpropane tank\b[^?]*\b(?:hook|connect)\b",
     "Hooking up a propane tank: all grill knobs off, tank valve shut. Set the tank in its holder, screw the "
     "regulator's coupling on clockwise by hand (no wrench), then open the tank valve slowly. Check for leaks: brush "
     "soapy water on the connection: growing bubbles mean a leak: shut it, reconnect, test again. Then light it with "
     "the lid open."),
    (r"\bgas grill\b[^?]*\b(?:won'?t|not|doesn'?t)\b[^?]*\blight\w*\b|\b(?:won'?t|not|doesn'?t)\b[^?]*\bgas grill\b[^?]*\blight\b",
     "A gas grill that won't light: lid open, knobs off, then: is there propane (weigh it)? Close the tank, unhook it, "
     "and reset the regulator (turn the knobs on for a minute, off, reconnect, open the tank slowly: a tripped safety "
     "valve gives only a tiny flame). Check the igniter's battery and that it sparks; light it with a long match "
     "through the match hole meanwhile. A strong gas smell: tank off, wait, and don't light it."),
    (r"\bgrill\w*\b[^?]*\bsteaks?\b|\bsteaks?\b[^?]*\bon the grill\b",
     "Grilling a steak: out of the fridge 30 minutes, patted dry, salted generously (an hour ahead is better). A very "
     "hot grate, oiled. Sear 3 to 5 minutes a side for a 1 in steak, turning once, then move it to the cool side if "
     "it's thick. Take it off 5 F below your target: 125 F rare, 130 to 135 medium-rare, 140 medium (the USDA's safe "
     "line is 145 with a 3 minute rest). Rest 5 minutes and slice across the grain."),
    (r"\b(?:grill\w*|how long)\b[^?]*\b(?:burgers?|hamburgers?|patt(?:y|ies))\b",
     "Grilling burgers: 80/20 beef, patties 3/4 in thick and a little wider than the bun, with a thumbprint dent in "
     "the middle so they don't puff. Salt just before. Medium-high heat, 4 to 5 minutes a side, flipped once, no "
     "pressing (the juice goes). Cooked to 160 F in the middle for ground meat, by thermometer."),
    (r"\bgrill\w*\b[^?]*\bchicken\b",
     "Grilling chicken without drying it out: brine or marinate it, pound breasts to an even thickness, and use two "
     "zones: sear over the heat, then finish on the cool side with the lid on. Pull it at 160 F (thighs can go to "
     "175 for tenderness), and rest 5 minutes: it rises to 165. Thighs on the bone are the most forgiving. Sauce only "
     "at the end: sugar burns."),
    (r"\bgrill\w*\b[^?]*\bpork chops?\b",
     "Grilling pork chops: 1 to 1.5 in thick, bone-in if you can, brined or seasoned ahead. Sear over medium-high "
     "about 4 minutes a side, then the cool side until 140 F inside; off the grill, rest 3 to 5 minutes to 145 "
     "(a hint of pink is safe at 145)."),
    (r"\bgrill\w*\b[^?]*\b(?:fish|salmon|trout|tuna|cod|halibut|swordfish|tilapia|catfish)\b",
     "Grilling fish without sticking: a clean, very hot, well-oiled grate, and the fish patted dry and oiled too. "
     "Firm fish (salmon, tuna, swordfish, halibut) straight on, skin side down first; leave it alone until it "
     "releases on its own (3 to 4 minutes), then turn once. Delicate fish in a grill basket, on a cedar plank, or in "
     "foil. Done at 145 F or when it flakes."),
    (r"\bgrill\w*\b[^?]*\b(?:vegetables|veggies|zucchini|peppers|onions|asparagus|mushrooms|eggplant|potatoes)\b",
     "Grilling vegetables: cut into thick slices or planks (not small pieces that fall through), toss with oil and "
     "salt, and grill over medium-high: zucchini and peppers 3 to 5 minutes a side, onions and eggplant a little "
     "longer, potatoes par-boiled first. Small things on skewers or in a grill basket. A splash of vinegar or lemon "
     "and herbs after."),
    (r"\bgrill\w*\b[^?]*\bcorn\b|\bcorn\b[^?]*\bon the grill\b",
     "Grilling corn on the cob: husked, brushed with oil or butter and salted, over medium-high for 10 to 12 minutes, "
     "turned every couple of minutes until spotted brown. Or in its husk (soaked 15 minutes, silk pulled), 15 to 20 "
     "minutes, for steamed sweet corn with a little smoke."),
    (r"\bgrill marks?\b",
     "Grill marks: a very hot, clean, oiled grate, the food patted dry, and left untouched for 2 to 3 minutes; then "
     "rotate it 45 degrees for crosshatching, and flip. Moving it early smears the marks and tears the meat."),
    (r"\b(?:when|how (?:often|many times))\b[^?]*\bflip\w*\b[^?]*\b(?:burgers?|patt(?:y|ies)|steaks?|meat|chicken|fish|chops?|food)\b",
     "When to flip: when the food releases from the grate on its own (forced, it tears) and the underside is "
     "browned: on a burger, when juices bead on top, about 4 to 5 minutes. Flip once for marks; flipping more often "
     "cooks thick meat more evenly, if you're not after marks."),
    (r"\b(?:how long|should)\b[^?]*\brest\w*\b[^?]*\b(?:meat|steak|chicken|roast|pork|brisket|turkey)\b|\brest\w*\b[^?]*\bmeat\b[^?]*\bafter\b",
     "Resting meat: steaks, chops and chicken pieces 5 minutes, a roast or whole chicken 10 to 20, a turkey or "
     "brisket 30 to an hour, loosely tented with foil. The juices settle back so they stay in when you slice, and the "
     "inside rises another 3 to 10 F: take it off a little early."),
    (r"\breverse sear\w*\b",
     "Reverse searing a thick steak (1.5 in or more): salt it, cook it slowly on the grill's cool side (or a 250 F "
     "oven) until 10 to 15 F below your target (about 115 F for medium-rare), then sear it over the hottest heat "
     "about a minute a side. Even pink edge to edge, a dark crust, and little resting needed."),
    (r"\bwood chips?\b[^?]*\bgas grill\b|\bsmok\w*\b[^?]*\bon a gas grill\b",
     "Wood chips on a gas grill: a smoker box, or a foil pouch with holes poked in the top, of dry chips (soaking only "
     "delays the smoke), set over a burner on high until it smokes, then that burner low and the food on the unlit "
     "side, lid shut. Hickory and mesquite for beef and pork, apple and cherry for chicken and fish. Add more every "
     "30 to 45 minutes."),
    (r"\bgrill\w*\b[^?]*\bpizza\b|\bpizza\b[^?]*\bon the grill\b",
     "Grilling pizza: a thin, stretched dough brushed with oil, laid on a hot oiled grate (or a pizza stone preheated "
     "on the grill for 20 minutes). Grill 2 to 3 minutes until it firms and marks, flip it, add light toppings fast "
     "on the cooked side, close the lid, and cook 3 to 5 minutes until the cheese melts. Toppings precooked."),
    (r"\bkebabs?\b|\bkabobs?\b|\bskewers?\b",
     "Kebabs: meat in even 1 to 1.5 in cubes, marinated a few hours; vegetables on their own skewers (they cook at "
     "different speeds). Wooden skewers soaked 30 minutes, or flat metal ones so food doesn't spin. Leave a little "
     "space between pieces. Medium-high heat, turned every few minutes: 8 to 12 minutes for chicken and beef."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\bstick\w*\b[^?]*\bgrill\b|\bstick\w*\b[^?]*\bto the grill\b",
     "Keeping food from sticking: a clean grate, preheated hot for 10 to 15 minutes, then oiled with a paper towel in "
     "tongs; the food patted dry and oiled itself; and left alone until it releases on its own. Fish and delicate food "
     "on a plank, in a basket or foil."),
    (r"\bflare[- ]?ups?\b",
     "Grill flare-ups: move the food to the cool side or a spot without flames until they die down; close the lid "
     "and vents to starve them of air. Trim excess fat, don't drip oil from a marinade, and keep the grease tray "
     "clean. Never water on a grease fire in a grill: a lid, baking soda or an extinguisher. A fire that keeps "
     "growing: burners and tank off, and step back."),
    (r"\bribs?\b[^?]*\b(?:gas grill|grill)\b",
     "Ribs on a gas grill: pull off the membrane, rub them, then indirect heat: burners on at one side, ribs on the "
     "other, lid shut at 250 to 275 F, a smoker box of wood if you like. About 4 to 5 hours for spare ribs, 3 to 4 for "
     "baby backs, until they bend and crack on the surface when lifted (about 195 to 203 F). Sauce in the last 20 "
     "minutes."),
    (r"\b(?:make|making)\b[^?]*\b(?:barbecue|bbq) sauce\b",
     "Barbecue sauce: simmer 1 cup ketchup, 1/4 cup cider vinegar, 1/4 cup brown sugar, 2 tablespoons molasses or "
     "honey, 1 tablespoon Worcestershire, 1 teaspoon each mustard, garlic and onion powder, smoked paprika and black "
     "pepper, for 10 to 15 minutes. Kept in the fridge about 2 weeks. Brush on only at the end: the sugar burns."),
    (r"\bdry rub\b|\b(?:make|making)\b[^?]*\brub\b[^?]*\b(?:meat|ribs|brisket|pork|chicken|bbq|barbecue|steaks?|beef|smok\w*|grill\w*)\b",
     "A dry rub: 2 parts brown sugar, 2 parts paprika (smoked for depth), 1 part each salt and black pepper, and a "
     "half part each garlic powder, onion powder and chili powder; cayenne to taste. Pat it on the meat an hour (or "
     "overnight) before cooking. Less sugar for hot grilling, where it burns. Keeps months in a jar."),
    (r"\bhow long\b[^?]*\bmarinat\w*\b|\bmarinat\w*\b[^?]*\bhow long\b",
     "How long to marinate: chicken 2 to 12 hours (no more than 2 with lots of citrus or vinegar, or it goes "
     "mushy); beef and pork 2 to 24 hours; fish and shrimp 15 to 30 minutes. Always in the fridge, never on the "
     "counter, and never reuse a raw meat marinade as sauce unless it's boiled first."),
    (r"\bstor\w*\b[^?]*\bcharcoal\b",
     "Storing charcoal: dry, in its bag inside a lidded metal or plastic bin, off a concrete floor, away from heat "
     "and from lighter fluid. Damp charcoal is hard to light. Ashes: cold for 48 hours, in a metal can with a lid, "
     "never in a paper bag or plastic bin."),
    (r"\bgrill\w*\b[^?]*\b(?:garage|indoors|inside|carport|porch|tent)\b|\b(?:garage|indoors)\b[^?]*\bgrill\w*\b",
     "Never grill in a garage, a tent, a carport or indoors, even with the door open: charcoal and gas grills give off "
     "carbon monoxide, which kills without a smell. Grill outside, at least 10 ft from the house and under nothing "
     "that burns (eaves, branches)."),
)


MEAT = (
    # a butchering sweep (2026-12-13): plucking, grinding venison and its fat, and the meat kept cold
    # a forty-sixth mixed sweep, 2026-12-15: game meat troubles said as they are
    # a fifty-eighth mixed sweep, 2026-12-15: fermenting, curing, smoking and drying troubles said as they are
    # an eighty-first mixed day (2026-12-15): butchering and processing meat, said as it is
    (r"\bfeathers?\b[^?]*\b(?:won'?t|don'?t|aren'?t|not|wouldn'?t) (?:come off|come out|pull out|pluck\w*|release)\b|\bhard to pluck\b",
     "Feathers that won't pull out mean the scald wasn't enough: water too cool or not long enough. Scald "
     "chickens at 145 to 150 F, ducks and geese hotter (about 155 F, with a squirt of dish soap to wet the "
     "feathers), dunking and swishing the bird 30 to 60 seconds. Test by pulling a wing or tail feather: when "
     "it slides out easily, it's ready. Too hot cooks and tears the skin, so re-dunk a few seconds at a time "
     "until they come."),
    (r"\bskin\b[^?]*\b(?:tore|tearing|tears|ripping|ripped|torn)\b[^?]*\b(?:pluck\w*|scald\w*)\b|\bplucker\b[^?]*\b(?:rip\w*|tear\w*|tore)\b",
     "Skin tearing at plucking means the scald was too hot or too long, which half-cooks the skin. Keep the "
     "water at 145 to 150 F and test the feathers every 10 seconds instead of leaving the bird in; in a drum "
     "plucker, run it only 15 to 30 seconds with water spraying. Torn skin is fine to eat; it just looks less "
     "neat and dries more in the freezer."),
    (r"\bpin ?feathers?\b",
     "Pin feathers are new feathers still in their sheaths; a bird growing new feathers has lots of them, which"
     " is why Cornish Cross are usually done at 8 weeks and older birds out of a molt. Squeeze them out with a "
     "dull knife blade or tweezers, or rub them off with a damp rough cloth; a quick dunk back in the scald "
     "helps. Singe off leftover hairs with a quick pass of a flame."),
    (r"\bgizzards?\b[^?]*\b(?:clean\w*|peel\w*|hard|tough|lining)\b",
     "Cleaning a gizzard: cut around its rounded edge down to the yellow lining but not through it, open the "
     "two halves like a book, and peel the tough yellow lining, with the grit inside it, away in one piece. "
     "Soaking it in cold water first, or peeling it under running water, makes it easier. What's left is the "
     "meat."),
    (r"^(?![^?]*\b(?:my|his|her|i|i'?m|surgery|pain)\b)[^?]*?\bgall ?bladder\b[^?]*\b(?:broke|burst|popped|ruptured|cut|nicked|leaked|spilled)\b",
     "A broken gall bladder: the green bile is bitter, not dangerous. Cut away the meat or liver it touched (a "
     "stained liver goes to the dogs or the compost) and rinse the rest well in cold water. Next time lift the "
     "liver out gently and cut the gall bladder, the green sac on it, away with a little liver around it, held "
     "up away from the meat."),
    (r"\bcrop\b[^?]*\b(?:full|burst|spilled)\b[^?]*\b(?:butcher\w*|process\w*|slaughter\w*|cleaning)\b|\b(?:butcher\w*|process\w*)\b[^?]*\bcrop\b[^?]*\bfull\b",
     "A full crop at butchering is just messier: work the crop loose from the neck skin and pull it out with "
     "the windpipe, gently so it doesn't tear, and if it spills, rinse the neck and cavity well in cold water. "
     "Next time take the feed away 12 hours before (water stays), so the crop and gut are empty."),
    (r"\b(?:birds?|chickens?|turkeys?|ducks?|carcass\w*)\b[^?]*\b(?:stiff|rigor|rigid)\b",
     "Stiff birds after butchering are in rigor mortis, which is normal: it sets in within hours and passes in "
     "about 24 to 48 hours. Rest them in the fridge (or in ice water kept under 40 F) for a day or two before "
     "cooking or freezing, or they'll be tough. Then freeze them."),
    (r"\bkni(?:fe|ves)\b[^?]*\b(?:too )?dull\b[^?]*\b(?:butcher\w*|process\w*|skin\w*|bon\w*|meat)\b",
     "A dull knife makes butchering slower and more dangerous, because you push harder and it slips. Sharpen "
     "before you start, hone it on a steel every few birds or every few minutes of cutting, and set out two "
     "knives to swap. A boning knife with a 5 to 6 in flexible blade does most of the work; wear a cut-"
     "resistant glove on the hand holding the meat."),
    (r"\b(?:hogs?|pigs?)\b[^?]*\btoo big\b[^?]*\b(?:scald\w*|scalder|tank|pot|barrel)\b",
     "A hog too big for your scalding tank: skin it instead. Skinned pork is fine for every cut except skin-on "
     "roasts and cracklings, and it's faster at home. Or scald it in halves, dipping the back end then the "
     "front, or lay burlap sacks over it, pour 145 to 150 F water over them, and scrape each patch as it "
     "loosens."),
    (r"\b(?:turkeys?|geese|goose|ducks?)\b[^?]*\btoo big\b[^?]*\b(?:scald\w*|scalder|pot|tank|barrel)\b",
     "A turkey too big for the scalder: use a bigger vessel (a big stock pot on a propane burner, a clean drum "
     "or a stock tank) at 140 to 150 F, or scald it in halves, holding it by the feet and then the neck, "
     "swishing to get water into the feathers; a big tom takes a minute or more. Or skin it instead of "
     "plucking."),
    (r"\bhair\b[^?]*\b(?:won'?t|doesn'?t|not)\b[^?]*\b(?:scrape|come off|slip)\b[^?]*\b(?:hogs?|pigs?)\b|\b(?:hogs?|pigs?)\b[^?]*\bhair\b[^?]*\b(?:won'?t|not)\b",
     "Hog hair that won't scrape off: the water's too cool (it needs about 145 to 150 F) or the hog wasn't in "
     "long enough. Test a few hairs on the back: when they pull out easily, it's ready; too hot sets the hair "
     "instead. Scrape against the grain with a bell scraper, and a little wood ash or lime in the water helps. "
     "Shave or singe what's left."),
    (r"\b(?:meat|venison|lamb|goat|mutton|duck|goose|rabbit|deer)\b[^?]*\b(?:gamey|gamy|tastes? (?:wild|strong|livery))\b|\bgamey\b",
     "Gamey taste comes mostly from fat, blood and handling: trim off all the fat, silver skin and bloodshot "
     "meat from venison, lamb or goat (their fat carries the strong taste), chill the carcass fast and keep it "
     "clean, and soak cuts overnight in the fridge in cold salt water or buttermilk. Cook lean game to medium "
     "rare, or slow and moist; overcooked, it tastes stronger. An old buck in the rut, or an animal that ran "
     "far after the shot, tastes strongest."),
    (r"\bbone dust\b",
     "Bone dust from a band saw spoils fast and tastes off: scrape each cut with the back of a knife, or wipe "
     "it with a damp clean cloth, before wrapping. Keep the meat very cold, nearly frozen, while sawing so it "
     "cuts clean, and clean the blade and wheels often."),
    (r"\bground (?:meat|beef|pork|venison|sausage)\b[^?]*\b(?:mushy|pasty|smeared|mush)\b|\b(?:grinder|grinding)\b[^?]*\b(?:smear\w*|mush\w*)\b",
     "Mushy ground meat got too warm, or the blade was dull, so the fat smeared. Freeze the meat cubes and the "
     "grinder's head, blade and plate for 30 to 60 minutes, until they're crunchy at the edges; keep the blade "
     "sharp and flat against the plate; and grind into a bowl set on ice. Grind coarse first, then fine. Too "
     "much fat, over about 30%, makes it soft too."),
    (r"\blard\b[^?]*\b(?:smells?|tastes?|stinks?|porky)\b",
     "Lard that smells of pork came from back fat or trimmings, or was rendered too hot. For mild white lard, "
     "use leaf fat (the soft fat around the kidneys), cut small or ground, rendered slowly over low heat or in "
     "a slow cooker with a little water in the pot to start, and stop before the bits brown much. Strain it "
     "through cheesecloth. Rendering it again with water, then chilling it and lifting the lard off, takes more"
     " of the smell out."),
    (r"\b(?:tallow|lard)\b[^?]*\b(?:grainy|gritty|crumbly|crystals?)\b",
     "Grainy tallow cooled too slowly and formed crystals: melt it gently and cool it fast, in the fridge or "
     "freezer, and it sets smooth. Washing it while rendering (simmer it with water and a little salt, chill, "
     "lift off the cake and scrape the bottom) gives whiter, milder tallow. Grainy tallow is still fine for "
     "cooking, soap and candles."),
    (r"\b(?:chickens?|birds|broilers|turkeys|ducks)\b[^?]*\b(?:have to be|need to be|are getting|getting|will be) (?:processed|butchered)\b|\b(?:process\w*|butcher\w*)\b[^?]*\b(?:the |our |my )?(?:chickens|birds|broilers)\b[^?]*\b(?:this|next) (?:weekend|week|saturday|sunday)\b",
     "Processing chickens, the plan: take feed away 12 hours before, but not water. Set up in the shade with a "
     "killing cone and a sharp knife, a scalder at 145 to 150 F with a thermometer, a plucker or a table to "
     "pluck at, an evisceration table with clean running water, and coolers of ice water to chill the birds "
     "fast to under 40 F. Have gloves, a hose, buckets for feathers and innards, and freezer bags. Rest the "
     "birds in the fridge 1 to 2 days so rigor passes, then freeze them. A first-timer with a helper does maybe"
     " 4 to 6 birds an hour."),
    (r"\bvacuum seal\w*\b[^?]*\b(?:won'?t|doesn'?t|not|isn'?t|stopped|quit)\b|\bvac(?:uum)? seal\w*\b[^?]*\b(?:leak\w*|losing)\b",
     "A vacuum sealer that won't seal: moisture or meat juice in the seal (freeze wet meat on a tray first, or "
     "fold a paper towel inside the bag mouth), a wrinkle in the bag where it seals, the bag not reaching the "
     "vacuum channel, a worn foam gasket, or a heat strip that needs a minute to cool between bags. Wipe the "
     "bag mouth dry, lay it flat, check the gaskets, and give it a pause between seals."),
    (r"\b(?:cooler|barn|garage|shed|weather)\b[^?]*\btoo warm\b[^?]*\b(?:hang\w*|age|aging|meat|deer|carcass)\b|\btoo warm to hang\b",
     "Meat hangs safely only at 34 to 40 F; above that it spoils. If the cooler, barn or weather is warmer: "
     "skin it, quarter it, and lay the quarters in coolers on ice, draining the water off daily and keeping the"
     " meat out of it (bagged, or on a rack), for up to about a week; or cut and freeze it within a day. A "
     "spare fridge holds a quartered deer."),
    (r"\bjerky\b[^?]*\b(?:came out |is |still |was )?(?:wet|moist|soft|greasy|squishy)\b",
     "Jerky that came out wet: it isn't done, and wet jerky spoils. Meat jerky has to reach 160 F inside (165 "
     "for poultry) first, then dry: heat the strips in a 275 F oven until they hit it if your dehydrator can't "
     "get there, then dry at 145 to 155 F until a piece bends and cracks but doesn't snap. Trim the fat (it "
     "never dries and goes rancid), slice thinner, pat the marinade off, and leave space between strips. Keep "
     "it in the fridge until it's right."),
    (r"\bsmoked (?:meat|brisket|ribs|pork|chicken|fish|turkey|sausage|cheese)\b[^?]*\b(?:bitter|acrid|sooty|tastes like (?:an )?ashtray)\b|\bsmok\w*\b[^?]*\btastes? bitter\b",
     "Smoked meat tasting bitter: dirty smoke, thick and white, from a smoldering fire or too little air, coats"
     " it with creosote. Aim for thin blue smoke: a small, hot, clean-burning fire, the vents open (the top one"
     " always), well-seasoned hardwood (never softwood or green wood), and chunks on hot coals, not soaked "
     "chips smoldering. Let the fire burn clean before the meat goes on, and don't over-smoke: most of the "
     "flavor goes in the first few hours."),
    (r"\b(?:ham|bacon|pork|meat|brisket|corned beef)\b[^?]*\b(?:cure|cured|curing)\b[^?]*\b(?:gray|grey|brown)\b|\b(?:cured|curing) (?:ham|meat|pork)\b[^?]*\b(?:gray|grey|brown)\b",
     "Cured meat turning gray instead of pink: the pink comes from curing salt (pink salt, sodium nitrite), so "
     "without it, or with too little, ham and corned beef cook up gray. That's safe if it was kept cold and "
     "cooked through, but not cured for keeping. With cure in it, gray inside means the cure didn't reach the "
     "middle: a thick ham needs injecting or weeks in the brine. Weigh the cure exactly (Cure #1 at the rate on"
     " its label): too much is toxic."),
    (r"\b(?:sausages?|casings?|links?)\b[^?]*\b(?:burst\w*|split\w*|break\w*|tear\w*|blow\w* out)\b",
     "Sausage casings bursting: stuffed too tight, so leave them a little loose and twist the links after. "
     "Prick any air bubbles with a pin. Soak natural casings in warm water first so they stretch. When cooking,"
     " poach them gently (about 160 to 170 F water, never boiling) or grill over medium heat, not high: casings"
     " split when the inside boils."),
    (r"\bjerky\b[^?]*\b(?:too dry|brittle|hard as a rock|too hard|too tough|crumbl\w*|breaks)\b",
     "Jerky too dry: it went too long or too hot. Pull it when a piece bends and cracks but doesn't snap, checking "
     "from about 3 hours at 160 F. Slice a little thicker (1/4 inch), with the grain for chewy or against for tender, "
     "and keep the heat steady. Too-dry jerky is still safe: eat it, or store it sealed so it doesn't get harder."),
    (r"\bfish\b[^?]*\b(?:smells?|tastes?) (?:fishy|bad|off|strong)\b",
     "Fish that smells fishy: fresh fish smells like clean water. A strong fishy or ammonia smell means it's old or "
     "was kept warm: if it's sour or ammonia-like, or slimy, throw it out. For fish that's fine but strong, rinse it, "
     "soak it 20 minutes in milk, and cook it with lemon. Next time bleed and ice fish right away and eat them within "
     "two days."),
    (r"\b(?:meat|venison|deer|fish|game|birds?)\b[^?]*\b(?:went bad|spoiled|turned|smells?)\b[^?]*\bcooler\b|\bcooler\b[^?]*\bmeat\b[^?]*\b(?:bad|spoiled|smells?)\b",
     "Meat that went bad in a cooler: sour or rotten smell, slime, or a green or gray color: throw it out, don't trim "
     "it. Meat sitting above 40 F more than 2 hours (1 hour in hot weather) isn't safe. Next time cool it fast: "
     "quarters in game bags, ice in sealed bags or frozen jugs on top and underneath, the drain open so meat never "
     "sits in meltwater, and the cooler in the shade."),
    (r"\bsausages?\b[^?]*\b(?:too dry|dry|crumbly|mealy)\b",
     "Dry, crumbly sausage: too little fat (aim for 25 to 30 percent; add pork fat to venison), the meat and fat got "
     "warm while grinding so the fat smeared, or it was overcooked. Keep everything near freezing, mix until sticky "
     "with a little ice water, and cook to 160 F (165 F with poultry), not past."),
    (r"\bbacon\b[^?]*\b(?:too salty|so salty|salty)\b",
     "Too-salty homemade bacon: slice a piece, fry it, and taste before you smoke the rest. If it's salty, soak the "
     "slab in cold water for an hour or two (change the water) and dry it overnight in the fridge before smoking. "
     "Already sliced: blanch the slices in simmering water a minute before frying. Next time equilibrium cure by "
     "weight (about 2 to 2.5 percent salt)."),
    (r"\bground (?:venison|deer|elk|moose)\b[^?]*\b(?:too lean|dry|falls apart|crumbl\w*)\b",
     "Ground venison too lean: it's 5 percent fat or less, so it's dry and falls apart. Grind it with 10 to 20 percent"
     " pork fat or beef fat (or fatty pork shoulder), or add an egg and breadcrumbs to burgers. Cook it to 160 F and "
     "not past; a little oil in the pan helps."),
    (r"\b(?:duck|goose|waterfowl|diver)\b[^?]*\b(?:tastes? (?:muddy|fishy|livery|gamey|strong)|muddy taste)\b",
     "Duck that tastes muddy: diving ducks that eat snails and fish taste stronger than dabblers that eat grain. Trim "
     "off all the fat and skin, where the taste lives, soak the breasts overnight in salted water or buttermilk, and "
     "cook them medium-rare. Strong ducks also make good sausage, jerky or gumbo."),
    (r"^(?![^?]*\bscald\w*\b)[^?]*?(?:\bpluck\w*\b[^?]*\b(?:chickens?|birds?|ducks?|turkeys?|poultry|hens?|roosters?)\b|"
     r"\b(?:chickens?|ducks?|turkeys?)\b[^?]*\bpluck\w*\b)",  # scalding one for plucking keeps the scalding row
     "Plucking a chicken: scald it first (water at 145 to 150 F for 30 to 60 seconds, until a wing feather pulls out "
     "easily: ask \"what temperature to scald a chicken?\"), then pluck right away while it's warm. Pull the feathers "
     "the way they grow, a few at a time, with a rolling, rubbing push of the thumb on the body; the big wing and tail "
     "feathers one at a time, firmly. Pinfeathers come out with a dull knife's edge against the thumb, and the fine "
     "hairs singe off over a flame. A drum plucker does a bird in under a minute if you raise many. Ducks need hotter, "
     "longer water and often paraffin wax for their down."),
    (r"\b(?:fat|tallow|pork|suet|bacon)\b[^?]*\b(?:venison|deer)\b[^?]*\b(?:burger|ground|grind\w*|sausage)\b|"
     r"\b(?:venison|deer)\b[^?]*\b(?:burger|ground|grind\w*)\b[^?]*\b(?:fat|tallow|pork|suet)\b",
     "Fat for venison burger: deer fat tastes waxy, so trim it all off and add another: pork fat (fatback or "
     "shoulder trimmings) for the mildest, juiciest burger, or beef fat (suet or trimmings) for a beefier one. Most "
     "go 10 to 20% added fat by weight (1 lb of fat to 4 to 9 lb of venison); 20% holds together on a grill, 10% suits "
     "chili and sauces. Bacon ends work too, at about 10% (they bring salt and smoke)."),
    (r"\b(?:make|grind\w*)\b[^?]*\b(?:ground venison|venison burger|deer burger|ground deer)\b",  # "grind venison" keeps the grinding row
     "Grinding venison: trim off all the deer fat, silver skin, tendons and any bloodshot meat (they make it gamey and "
     "gristly), and cut it into 1 to 2 in cubes. Get the meat, and the grinder's head, auger and plate, nearly frozen: "
     "it grinds clean instead of smearing. Mix in any added fat (ask \"what fat do I add to venison burger?\"), grind "
     "once through a coarse plate, then again through a fine one. Pack it in 1 lb portions, vacuum-sealed or wrapped "
     "tight, labeled and dated, and freeze at 0 F. Cook it to 160 F."),
    (r"\b(?:keep|stay|cold|chill\w*|cool)\b[^?]*\bmeat\b[^?]*\b(?:process\w*|butcher\w*|cutting|cut up|grind\w*)\b|"
     r"\b(?:process\w*|butcher\w*)\b[^?]*\bmeat\b[^?]*\b(?:cold|chill\w*)\b",
     "Keeping meat cold while you process it: under 40 F the whole time. Work in batches: keep the rest in the "
     "fridge, a chest freezer turned to fridge or a cooler with ice (meat in sealed bags, never sitting in the "
     "meltwater). Cut in a cold room or garage if the weather's under 40 F, set the tray on ice, and keep grinder parts "
     "in the freezer. Two hours at room temperature is the limit, one over 90 F. Wash your hands and the boards between "
     "kinds of meat."),
    # a smoking and curing sweep (2026-12-13: 16 of 40 went to the model): the stall, a pork shoulder's heat, a sausage's
    # fat, brining a turkey and dry brining a chicken, curing a belly, bacon's keeping, salami, prosciutto and wrapping
    # meat for the freezer
    (r"\bthe stall\b|\bstall\w*\b[^?]*\b(?:smok\w*|brisket|pork|butt|shoulder)\b",
     "The stall: a big cut's inside temperature stops rising for hours around 150 to 170 F, because moisture evaporating "
     "off the surface cools it as fast as the smoker heats it. Wait it out, or wrap it in butcher paper or foil (the "
     "Texas crutch) once the bark is set to push through faster. Keep the smoker steady; don't turn the heat way up."),
    (r"\btemperature\b[^?]*\bsmoke\b[^?]*\b(?:pork shoulder|pork butt|boston butt)\b|\b(?:pork shoulder|pork butt)\b[^?]*\bsmoke\w*\b[^?]*\btemperature\b",
     "Smoking a pork shoulder: the smoker at 225 to 250 F, about 1.5 to 2 hours a pound, until the inside reads about "
     "195 to 205 F and a probe slides in like butter (for pulling). Rest it wrapped an hour, then pull. Safe from 145 F, "
     "but it only turns tender past 190."),
    (r"\bfat (?:ratio|content|percent\w*)\b[^?]*\bsausage\b|\bsausage\b[^?]*\bfat (?:ratio|content|percent\w*)\b|\bhow much fat\b[^?]*\bsausage\b",
     "Fat for sausage: about 25 to 30% fat by weight (a 70:30 or 75:25 lean to fat); pork shoulder alone is close. Lean "
     "venison or beef needs pork fat (back fat is best) added: about 3 lb venison to 1 lb pork fat. Under about 20% "
     "it's dry and crumbly. Keep the meat and fat near freezing while grinding so the fat doesn't smear."),
    (r"\bbrin\w*\b[^?]*\bturkey\b|\bturkey\b[^?]*\bbrin\w*\b",
     "Brining a turkey (wet): 1 cup kosher salt (about 3/4 cup table salt) per gallon of water, sugar and herbs if you "
     "like, enough to cover the bird, cold: under 40 F the whole time (a cooler with ice, or the fridge), about 1 hour "
     "a pound, no more than 24 hours. Rinse, pat dry, and air-dry in the fridge for crisp skin. Never brine a "
     "pre-salted (kosher or self-basting) turkey."),
    (r"\bdry[- ]brin\w*\b",
     "Dry brining a chicken: about 1/2 to 3/4 teaspoon of kosher salt a pound (2 to 3 teaspoons for a 4 lb bird), "
     "rubbed all over and under the skin, then the bird uncovered in the fridge on a rack for 12 to 48 hours. The salt draws "
     "juice out then back in; the dry skin crisps. No rinsing: cook it as is, to 165 F in the thigh."),
    (r"\bcur\w*\b[^?]*\bpork belly\b|\bpork belly\b[^?]*\bcur\w*\b",
     "Curing a pork belly (for bacon): skin off, weighed, then an equilibrium dry cure: 2.5% of its weight in kosher "
     "salt, 0.25% curing salt #1 (pink salt), about 1% sugar, rubbed on all over, in a zip bag in the fridge (36 to 40 F) "
     "for about 7 days, turned daily. Rinse, dry uncovered a day, then smoke or roast to 150 F inside. Weigh the curing "
     "salt: too much nitrite is poisonous."),
    (r"\bhow long\b[^?]*\b(?:homemade )?bacon\b[^?]*\b(?:last|keep|good)\b",
     "Homemade bacon keeps about 1 to 2 weeks in the fridge, wrapped, once cured and smoked; slice and freeze what you "
     "won't use in that time (vacuum-sealed, 3 to 6 months at 0 F). Bacon cured without curing salt keeps like fresh "
     "pork: a few days. Throw out any that smells sour or turns slimy."),
    (r"\bsalami\b|\bdry[- ]cur\w*\b[^?]*\bsausage\b|\bfermented sausage\b",
     "Salami is a fermented, dry-cured sausage, and it needs care: curing salt #2 (sodium nitrite and nitrate) by exact "
     "weight, a starter culture to sour it fast (that's what keeps botulism and other germs back), then drying in a "
     "chamber at about 55 F and 75 to 80% humidity until it loses 30 to 35% of its weight. Follow a tested recipe "
     "(Marianski, Ruhlman) and a scale to the gram; don't improvise this one."),
    (r"\bprosciutto\b|\bdry[- ]cur\w*\b[^?]*\bham\b",
     "Prosciutto at home is possible but slow and exacting: a fresh ham leg salted for about 1 day per kilo under cold "
     "(34 to 40 F), then hung to dry and age at about 55 to 60 F and 70 to 80% humidity for 9 to 18 months, the cut face "
     "sealed with lard. It needs steady cold weather or a curing chamber and a tested recipe. Start with something "
     "smaller (a coppa or bresaola) to learn."),
    (r"\b(?:package|wrap|pack)\w*\b[^?]*\bmeat\b[^?]*\bfreez\w*\b|\bfreezer (?:paper|wrap)\b",
     "Wrapping meat for the freezer: vacuum-sealed is best (no air, no freezer burn, about a year or more); otherwise "
     "plastic wrap tight against the meat then freezer paper (shiny side in), taped, or a freezer bag with the air "
     "pressed out. Flat, meal-sized packs freeze and thaw fast. Label with the cut and date, and freeze at 0 F or below."),
    (r"\b(?:what|which) (?:temp\w*|heat)\b[^?]*\bscald\w*\b[^?]*\b(?:chickens?|birds?|poultry|turkeys?)\b|\bscald\w*\b"
     r"[^?]*\b(?:chickens?|birds?|poultry)\b[^?]*\b(?:temp\w*|how hot|for plucking)\b|\bhow (?:do|should|can) (?:i|we|you) "
     r"scald (?:a |my |the )?(?:chickens?|birds?)\b",
     "Scalding a chicken: water at 145 to 150 F (a thermometer in the pot), the bird dunked and swished for 30 to 60 "
     "seconds, until a wing or tail feather pulls out easily. Too cool and the feathers hold; too hot or too long and "
     "the skin tears. A drop of dish soap helps the water get through the feathers. Pluck right away, while it's warm."),
    (r"\b(?:rest|age|sit)\b[^?]*\b(?:chickens?|birds?|turkeys?|poultry)\b[^?]*\bbefore (?:freezing|cooking|eating)\b|"
     r"\bhow long\b[^?]*\b(?:chickens?|birds?|turkeys?|poultry)\b[^?]*\b(?:rest|sit|age)\b",
     "Resting a home-butchered bird: once it's chilled under 40 F, keep it in the fridge 24 hours (up to 2 to 3 days) "
     "before cooking or freezing, so the stiffness after death (rigor) passes and it's tender. Cooked or frozen in "
     "rigor it stays tough; if you freeze it right away, rest it a day in the fridge after it thaws instead."),
    (r"\bhow (?:do|can|should) (?:i|we|you) scrape (?:a |the )?(?:pig|hog)\b|\bscrap(?:e|ing) (?:a |the )?(?:pig|hog)\b|\b"
     r"scald\w*\b[^?]*\b(?:pig|hog)\b",
     "Scraping a hog: scald it in water at 145 to 150 F (a barrel or trough, with a thermometer), rolling it 3 to 6 "
     "minutes and testing often: when the hair slips out with a light pull, it's ready. Too hot (over about 160 F) "
     "\"sets\" the hair and it won't come. Lift it out and scrape fast with a bell scraper or a knife's back, head and "
     "legs first, re-dunking or pouring hot water on stubborn spots; singe what's left. Skinning instead needs no "
     "scald, but you lose the skin for cracklings and the ham's rind."),
    (r"\b(?:butcher|slaughter|process|kill)(?:ing)?\b (?:a |my |the |our )?(?:pig|hog)\b(?: at home)?",
     "Butchering a hog at home: wait for weather under 40 F (or have a cooler), no feed for 12 to 24 hours before. A "
     "humane stun (a .22 or a captive bolt aimed where a line from each ear to the opposite eye cross, a little above "
     "the eyes), then stick it right away: the knife in front of the breastbone toward the tail to cut the big vessels, "
     "so it bleeds out. Scald and scrape it (ask \"how do I scrape a pig?\") or skin it, hang it from a gambrel by "
     "the hind legs, open it without cutting the guts or bladder, take out the insides, split it down the backbone, and "
     "chill it under 40 F within a day. Then cut (ask \"what cuts do I get from a pig?\"). Cook pork to 145 F with a 3 "
     "minute rest, ground pork to 160 F. Have someone who has done it with you the first time."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\bhanging weight\b|\bhanging weight\b[^?]*\bmean\b",
     "Hanging weight is the carcass's weight after the head, hide (or hair), feet and insides are off, before it's cut "
     "up. It's about 60% of the live weight for beef, about 72% for a hog, and about 50% for a lamb or goat. Butchers "
     "and farms selling halves and quarters charge by it; the meat you take home is about 60 to 75% of it, less with "
     "more boneless cuts. Ask \"how much meat from a 250 pound hog?\" for the sums."),
    (r"\b(?:ratio|percent\w*|how much)\b[^?]*\bfat\b[^?]*\bsausages?\b|\bfat\b[^?]*\b(?:to|and) lean\b[^?]*\bsausages?\b|\b"
     r"sausages?\b[^?]*\bfat\b[^?]*\b(?:ratio|percent\w*)\b",
     "Fat in sausage: about 25 to 30% fat by weight (70/30 to 75/25 lean to fat). Pork shoulder (butt) is near that "
     "on its own; lean meat like venison or chicken gets pork fat or fatback added to make it up. Under about 20% it's "
     "dry and crumbly; over 35% greasy. Keep the fat ice cold so it grinds clean instead of smearing."),
    (r"\bstuff\w*\b[^?]*\b(?:sausages?|casings?)\b|\bcasings?\b[^?]*\b(?:use|soak|prepare)\b",
     "Stuffing sausage: rinse the salt off natural hog casings and soak them 30 minutes or more in warm water, then run "
     "water through each. Slide a length onto the stuffer's horn (a stuffer, not the grinder: it smears the fat), "
     "leaving a tail. Crank steadily, holding the casing to fill it firm but not tight, so links won't burst. Twist "
     "links in alternating directions, prick air pockets with a clean pin, and rest them uncovered in the fridge "
     "overnight to set. Keep the meat ice cold throughout."),
    (r"\bcur(?:e|ing)\b (?:a |my |the |our )?(?:ham|country ham|fresh ham)\b|\b(?:make|making) (?:a )?(?:country |cured )?ham\b",
     "Curing a ham: two ways. A wet-cured (city) ham sits in a brine of salt, sugar and curing salt #1 at the tested "
     "recipe's dose, injected near the bone, about a day per pound in the fridge at 34 to 40 F, then rinsed and smoked "
     "or cooked to 145 F. A dry-cured (country) ham is packed in salt with curing salt #2 at its exact dose, kept "
     "under 40 F for about a day and a half per pound, then washed and aged months in a cool, airy place: only by a "
     "tested recipe (a state extension service publishes them), because the cold and the salt are what keep it safe."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\b(?:pink (?:curing )?salt|curing salt|prague powder|instacure|cure #?[12]|nitrite)\b",
     "Pink curing salt is ordinary salt with sodium nitrite, dyed pink so it's never mistaken for table salt (it isn't "
     "Himalayan pink salt). Curing salt #1 (Prague Powder #1, 6.25% nitrite) is for anything cured a short time and "
     "then cooked or smoked: bacon, ham, corned beef, smoked sausage, jerky. Curing salt #2 adds nitrate, which breaks "
     "down slowly, for long dry cures like salami and country ham. It keeps botulism from growing and gives the pink "
     "color. Measure it exactly: too much is poisonous. Store it away from the kitchen salt and out of children's reach."),
    (r"\bhow much\b[^?]*\b(?:pink (?:curing )?salt|curing salt|prague powder|instacure|cure #?[12])\b|\b(?:pink (?:curing )?"
     r"salt|curing salt|prague powder|cure #?[12])\b[^?]*\b(?:per|a) (?:pound|lb|kilo|kg)\b",
     "Curing salt for a dry cure: curing salt #1 at 1 level teaspoon per 5 lb of meat (about 0.25% of the meat's "
     "weight, about 1.1 g a pound), and curing salt #2 the same for long dry cures. Weigh the meat and measure the cure "
     "level, never heaped, and mix it evenly with the other salt so every part gets its share. For a brine, use the "
     "tested recipe's amount per gallon, because the meat takes up only part of it. Never more: it's poisonous in excess."),
    (r"\bvacuum[- ]?seal\w*\b[^?]*\bmeat\b|\bmeat\b[^?]*\bvacuum[- ]?seal\w*\b",
     "Vacuum sealing meat: freeze the cuts on a tray for 1 to 2 hours first so juice isn't pulled into the seal (or "
     "fold a paper towel at the bag's top), leave 2 to 3 inches of bag above the meat, wipe the sealing strip clean, "
     "and seal twice. Label it with the cut and date. Sealed, it keeps its quality in the freezer about 2 to 3 years "
     "instead of under a year. Raw sealed meat still needs the fridge or freezer: without air, botulism can grow at "
     "room temperature. Thaw it in the fridge."),
    (r"\bgrind\w*\b[^?]*\b(?:my own |own |our own )?(?:meat|beef|hamburger|burger|pork|venison)\b(?! grinder)",
     "Grinding meat: cube it about an inch, trim sinew and gristle, and chill it in the freezer 30 to 60 minutes with "
     "the grinder's head, auger, blade and plate, until it's firm but not frozen. Grind once through a coarse plate, "
     "then again through a fine one for burger. About 15 to 20% fat for burger (more for sausage). If the fat smears, "
     "stop and chill it again. Cook ground meat to 160 F (165 F for poultry), and use it within 1 to 2 days or freeze it."),
    (r"\b(?:what|which)\b[^?]*\bcuts?\b[^?]*\b(?:beef|steer|cow)\b|\b(?:beef|steer) cuts\b|\bcuts? of beef\b",
     "Beef's main (primal) cuts: chuck (the shoulder: roasts, stew, ground), rib (ribeye, prime rib), short loin and "
     "sirloin (T-bone, strip, tenderloin, sirloin steaks), round (the back leg: roasts, round steak, jerky), brisket, "
     "plate (short ribs, skirt), flank, and shanks. The loin and rib are tender for quick cooking; the chuck, round, "
     "brisket and shanks are tough and best slow-cooked or ground. Tell the butcher how thick, how many to a package, "
     "and what to grind."),
    (r"\b(?:what|which)\b[^?]*\bcuts?\b[^?]*\b(?:pigs?|hogs?|pork)\b|\bcuts? of pork\b|\bpork cuts\b",
     "A hog's cuts: the shoulder (the Boston butt for pulled pork or sausage, and the picnic below it), the loin "
     "(chops, roasts, tenderloin, back ribs), the belly (bacon, and spare ribs from above it), the hams (the back legs: "
     "cured, smoked or fresh roasts), plus the jowls, hocks, trotters (feet), and fatback and leaf fat for lard. Most "
     "of the trim goes to sausage."),
    (r"\bhead cheese\b|\bsouse\b",
     "Head cheese (souse): a cleaned hog's head (scraped or skinned, ears cleaned, eyes and brain out), with a couple "
     "of trotters for gelatin, simmered covered in salted water with onion and spices for 3 to 4 hours, until the meat "
     "falls off the bone. Pick the meat and skin off, chop it, season it (vinegar, pepper, herbs), pack it into a loaf "
     "pan, and pour over enough of the reduced broth to cover; chill it until set, then slice. Keep it in the fridge "
     "and eat it within a week, or freeze it."),
    (r"\b(?:butcher|process|dress|slaughter|pluck)(?:ing)?\b (?:a |my |the |our )?(?:turkeys?)\b",
     "Processing a turkey: like a chicken, bigger. No feed for 12 hours, a large killing cone, a sharp knife across "
     "the neck's arteries. Scald at 140 to 150 F for 30 to 90 seconds (a big pot or a turkey fryer, with a "
     "thermometer), pluck, take off the feet and the oil gland, and draw it whole. Chill it under 40 F within 4 to 6 "
     "hours (a cooler of ice water), rest it 1 to 2 days in the fridge, then cook or freeze. Cook it to 165 F."),
    (r"\b(?:butcher|process|dress|slaughter|pluck)(?:ing)?\b (?:a |my |the |our )?(?:ducks?|geese|goose)\b",
     "Processing a duck or goose: best at about 7 to 8 weeks (or after the next full molt), when pin feathers are few. "
     "Scald hotter and longer than a chicken, 150 to 160 F for 1 to 3 minutes with a squirt of dish soap, because the "
     "feathers shed water. Pluck the big feathers, then dip it in melted paraffin wax (kept under its flash point, "
     "never over a flame), let it set and peel it off with the down; or skin it. Draw it, chill it under 40 F, rest it "
     "a day, and cook it to 165 F."),
    (r"\b(?:butcher|process|dress|slaughter)(?:ing)?\b (?:a |my |the |our )?(?:goats?|sheep|lambs?)\b",
     "Processing a goat or lamb: no feed for 12 to 24 hours. A humane stun (a captive bolt or a .22; with horns, from "
     "behind the poll toward the throat, as an experienced butcher shows you), then bleed it out by the neck. Hang it "
     "from the hind legs, skin it (it isn't scalded), keeping the hair off the meat (it gives it a strong taste), and "
     "take out the insides without cutting the guts or bladder. Chill it at 34 to 40 F for 1 to 3 days, then cut: "
     "legs, loin, rack, shoulders, shanks and ground. A goat dresses out about half its live weight."),
    (r"\bcorned (?:beef|brisket)\b|\bcorn(?:ing)? (?:a |my |the )?(?:beef|brisket)\b",
     "Corned beef: a brisket (or round) in a brine of water, kosher salt, a little sugar, pickling spices and curing "
     "salt #1 at the tested recipe's dose, kept in the fridge 5 to 7 days (about a day per 2 lb, up to 10) and turned "
     "daily. Rinse it, then simmer it covered with fresh water and spices for about 3 hours, until a fork slides in "
     "(it's safe at 145 F with a 3 minute rest; tender closer to 195 F). Without the cure it's still good, just gray, "
     "not pink."),
    (r"\bpemmican\b",
     "Pemmican: lean meat (venison, beef or bison) cut thin and heated to 160 F, then dried hard until it snaps, "
     "pounded or ground to a powder, and mixed with about the same weight of rendered fat (tallow), plus dried "
     "berries if you like. Press it into bars or a pan and cut it. Kept dry, cool and sealed it lasts months to years; "
     "throw it out if it smells rancid. It's dense food: about 150 calories an ounce."),
    (r"\b(?:salt[- ]?cur\w*|cur(?:e|ing)|preserv\w*|keep)\b[^?]*\bmeat\b[^?]*\b(?:without|no) (?:a )?(?:fridge|refrigerat\w*|"
     r"power|electricity|freezer)\b|\bsalt[- ]?cur\w* meat\b",
     "Salt-curing meat without a fridge is what people did in winter: the meat has to stay between about 34 and 40 F "
     "the whole time it cures, or it spoils before the salt gets through. So butcher and cure in cold weather, packed "
     "in salt (with curing salt at its exact dose against botulism), a day and a half to two days per pound, then hang "
     "it to dry and smoke it, and keep it cool and dry. In warm weather, can it in a pressure canner, dry it as jerky "
     "or pemmican, or smoke and eat it within days instead."),
    (r"\bpastrami\b",
     "Pastrami: corned beef first (ask \"how do I make corned beef?\"), usually from the brisket's fatty point or the "
     "navel. Soak it a few hours in fresh water to draw out salt, coat it thickly with coarse black pepper and ground "
     "coriander, and smoke it at 225 to 250 F to about 165 F inside. Then steam it until a probe slides in (about 200 "
     "F), so it's tender. Slice it thin across the grain."),
)


# Milk and cheese, checked after MEAT (a dairy sweep, 2026-12-12: 27 of 40 dairy questions went to the model).
DAIRY = (
    # a fifty-eighth mixed sweep, 2026-12-15: fermenting, curing, smoking and drying troubles said as they are
    # a seventy-ninth mixed day (2026-12-15): home dairy, said as it is
    (r"\bcurds?\b[^?]*\b(?:too soft|is soft|are soft|mushy|won'?t firm|not firm|weak)\b|\bno clean break\b",
     "A curd too soft for a clean break: give it more time first, since another 10 to 20 minutes often firms "
     "it. The usual causes: weak or old rennet (it fades; keep it in the fridge), rennet diluted in chlorinated"
     " tap water, milk too cold when the rennet went in (most cheeses want 86 to 90 F), or store milk short of "
     "calcium; for store milk, stir in calcium chloride (about 1/4 tsp a gallon, diluted in cool water) before "
     "the rennet. Ultra-pasteurized milk won't set at all."),
    (r"^(?![^?]*\bsauce\b)[^?]*?\b(?:cheese|cheddar|gouda|curds)\b[^?]*\b(?:too dry|dried out|is dry|hard as a rock)\b",
     "A dry, hard cheese lost too much whey: the curds were cut too small, cooked too hot or too long, stirred "
     "too long, or pressed too hard; or it aged in air that was too dry. Next time follow the recipe's curd "
     "size and temperatures closely, press lighter, and age it at 80 to 85% humidity, or wax or vacuum-seal it "
     "once the rind is dry. A dry one still grates well for cooking."),
    (r"\bcheese\b[^?]*\b(?:cracked|cracking|cracks|split open)\b",
     "Cracks in an aging cheese: it dried too fast (humidity under about 80%), or the curds didn't knit when "
     "pressed (pressed too cold or too lightly, or the curds cooled first). Rub small surface cracks closed "
     "with a little butter or oil, or wax the cheese once the rind is dry, and keep it at 80 to 85% humidity, "
     "turning it. Mold growing into the cracks: cut it out well. A cheese that has puffed up or smells bad from"
     " inside is spoiled."),
    (r"\bwhey\b[^?]*\b(?:cloudy|milky|white)\b",
     "Cloudy, milky whey means fat and curd are washing out with it: the curd was cut before it set firmly, cut"
     " or stirred roughly, or heated too fast. Wait for a clean break (a knife lifted through the curd leaves a"
     " clean split with clear yellow-green whey), cut gently into even pieces, let them rest 5 minutes, and "
     "stir and heat slowly. A little cloudiness is normal; the whey still makes ricotta or feeds pigs and "
     "chickens."),
    (r"\b(?:cheese )?press\b[^?]*\b(?:leak\w*|dripping|draining)\b[^?]*\bwhey\b|\bwhey\b[^?]*\b(?:leak\w*|dripping|pouring)\b[^?]*\bpress\b",
     "Whey dripping from the cheese press is what pressing is for: it pushes the last whey out, heaviest at "
     "first and then slowing. Start light and raise the weight in steps as the recipe says; too heavy too soon "
     "seals the outside and traps whey inside. Set the press where it drains into a pan or sink, and unwrap, "
     "flip and redress the cheese when the recipe says."),
    (r"\byog(?:h)?urt\b[^?]*\b(?:too sour|too tart|too tangy|sour)\b",
     "Yogurt too sour incubated too long or too warm: most sets in 4 to 8 hours at 108 to 112 F, so check it at"
     " 4 hours and chill it as soon as it's set. Use a little less starter, and fresh starter (a few "
     "tablespoons of plain yogurt with live cultures, or a new packet every few batches). Sour yogurt is still "
     "good for baking, dressings and smoothies."),
    (r"\bkefir grains?\b[^?]*\b(?:stopped|not|isn'?t|aren'?t|won'?t|quit|dead|died|slow)\b|\bkefir\b[^?]*\b(?:won'?t|isn'?t|not) (?:thicken\w*|ferment\w*|work\w*)\b",
     "Kefir grains that seem to have stopped: after shipping, drying, the fridge or a change of milk they can "
     "take several batches to wake up, so keep moving them into fresh whole milk every 24 hours at room "
     "temperature (68 to 78 F), pouring off the thin batches. Use about a tablespoon of grains to 1 or 2 cups "
     "of milk, plain pasteurized rather than ultra-pasteurized if you can, and don't rinse them in chlorinated "
     "water. Grains that are slimy, pink or smell rotten are dead: start with new ones."),
    (r"\bmilk\b[^?]*\b(?:soured|sours|went sour|turned sour|goes sour|spoils|spoiled|went bad|goes bad)\b[^?]*\b(?:fast|quick\w*|soon|early|in a day|in two days)\b",
     "Milk souring in a day or two wasn't chilled fast enough or isn't kept cold enough. Fresh milk needs to be"
     " under 40 F within an hour of milking: set the jar in ice water and stir it, rather than just putting it "
     "in the fridge. Check the fridge with a thermometer (34 to 38 F) and keep milk at the back, not in the "
     "door. Wash and sanitize every pail, strainer and jar so no milk film is left, and keep teats clean at "
     "milking; mastitis shortens milk's life too."),
    (r"\b(?:milk(?:ing)? (?:pails?|buckets?|jars?|equipment|gear)|milk strainers?)\b[^?]*\b(?:dirty|clean\w*|film|filmy|smells?|cloudy)\b|\bmilkstone\b",
     "Cleaning milking gear: rinse pails, strainers and jars in lukewarm water right after milking (hot water "
     "cooks the milk onto them), then wash with hot water, a dairy or unscented dish detergent and a brush, "
     "rinse, and let them air-dry upside down. Once a week, or when a white film (milkstone) shows, use an acid"
     " rinse: a dairy acid cleaner or vinegar. Stainless steel cleans best; plastic scratches and hides "
     "bacteria. Sanitize again just before the next milking."),
    (r"^(?![^?]*\b(?:peanut|nut|almond|apple|cocoa|shea|cashew)\b)[^?]*?\bbutter\b[^?]*\b(?:tastes? (?:sour|off|bad|cheesy)|went (?:sour|rancid|bad)|is sour|rancid)\b",
     "Butter that tastes sour or goes off fast still has buttermilk in it: after churning, wash it in ice-cold "
     "water, pressing and kneading it with a paddle and changing the water until it runs clear, then salt it if"
     " you like. Cream that sat too long and soured makes sour butter too (cultured butter is soured on purpose"
     " and tastes tangy, not off). Butter that smells like old crayons or paint is rancid: throw it out. "
     "Washed, wrapped and cold, it keeps weeks in the fridge and months frozen."),
    (r"\bbuttermilk\b[^?]*\b(?:thin|watery|runny|not thick)\b",
     "Thin buttermilk is normal when it's the liquid left from churning butter: real buttermilk is thin, like "
     "skim milk. The thick, tangy kind in stores is cultured: to make it, stir a quarter cup of store cultured "
     "buttermilk into a quart of milk and leave it at room temperature 12 to 24 hours, until it thickens. Both "
     "work in baking."),
    (r"\bmozzarella\b[^?]*\b(?:won'?t|doesn'?t|didn'?t|not|isn'?t) (?:stretch\w*|melt\w*)\b|\bmozzarella\b[^?]*\b(?:tears|is rubbery|crumbles)\b",
     "Mozzarella that won't stretch: ultra-pasteurized milk never will; otherwise the curd wasn't acidic enough"
     " (too little citric acid, measured carefully) so it tears instead of stretching, or it wasn't hot enough:"
     " the curd needs to reach about 135 F. Use plain pasteurized milk, heat the curd in 170 to 180 F water or "
     "in the microwave in short bursts, and knead until it's shiny and stretches like taffy. Worked too long, "
     "it turns rubbery."),
    (r"\bricotta\b[^?]*\b(?:grainy|gritty|rubbery|tough|dry|hard)\b",
     "Grainy or rubbery ricotta: the milk got too hot or boiled, or it was stirred hard after the acid went in,"
     " which makes small, tough curds. Heat the milk gently to 185 to 195 F, stir the lemon juice or vinegar in"
     " gently once, then leave it alone 10 to 20 minutes. Drain it for less time for softer ricotta, and fold "
     "in a little cream to smooth one that came out dry."),
    (r"\bcream cheese\b[^?]*\b(?:too wet|runny|thin|watery|won'?t thicken|soupy)\b",
     "Cream cheese too wet hasn't drained long enough: hang it in butter muslin or a doubled fine cloth in the "
     "fridge another 6 to 12 hours, until it's as thick as you like, and stir in a little salt, which draws out"
     " a bit more whey. Loose-weave cheesecloth lets the curd through; butter muslin works better."),
    (r"\b(?:ghee|clarified butter)\b[^?]*\b(?:burn\w*|burnt|scorch\w*|too dark|bitter)\b",
     "Ghee that burned (dark brown, smelling bitter) can't be saved: the bitter taste goes all through it. Next"
     " time melt the butter over low heat and keep it low: it foams, then the milk solids sink and turn light "
     "golden in about 15 to 25 minutes. Take it off as soon as they're golden and it smells nutty, and strain "
     "it through cheesecloth right away. Lightly browned ghee is fine, and tastier."),
    (r"\b(?:milk|cream)\b[^?]*\b(?:froze|frozen|freezing)\b[^?]*\b(?:fridge|refrigerator)\b",
     "Milk freezing in the fridge means the fridge is set too cold, or the milk sits against the back wall by "
     "the cold air vent. Set it to about 37 F (34 to 38 is right; check with a thermometer) and keep milk off "
     "the back wall. Frozen milk is safe: thaw it in the fridge and shake it well. It may separate a little and"
     " is best used for cooking."),
    (r"\bkefir\b[^?]*\b(?:too sour|too tart|too strong|separat\w*|fizzy|yeasty)\b",
     "Kefir too sour: it fermented too long or too warm. Strain it sooner (12 to 24 hours at room temperature, "
     "less in summer), use more milk for the same grains, or let it ferment in a cooler spot. Kefir that "
     "separates into curds and clear whey is over-fermented: shake it and use it, or start the next batch with "
     "less time. A second ferment in the fridge mellows it."),
    (r"\b(?:is|are)\b[^?]*\braw milk\b[^?]*\b(?:safe|dangerous|ok|okay)\b|\braw milk\b[^?]*\b(?:safe|risks?|dangers?)\b",
     "Raw milk can carry listeria, E. coli, salmonella and campylobacter even from a clean, healthy animal, so health "
     "agencies advise pasteurizing it; it matters most for pregnant women, babies and small children, older people "
     "and anyone with weak immunity, who shouldn't drink it raw. If you drink it raw: healthy, tested animals (TB, "
     "brucellosis, CAE or Johne's for goats), a clean udder and pail, straining, chilling under 40 F within an hour, "
     "and drinking it within a few days. Selling raw milk is regulated by state; check yours. Ask \"how do I "
     "pasteurize milk?\" for doing it at home."),
    (r"\bhow long\b[^?]*\b(?:raw |fresh |goats?'? |cows?'? )milk\b[^?]*\b(?:last|keep|good)\b",
     "Fresh raw milk, chilled under 40 F within an hour of milking, keeps about 5 to 7 days in the fridge (pasteurized "
     "at home, 1 to 2 weeks). The faster it's cooled and the cleaner the milking, the longer it lasts. Sour smell or "
     "taste, or lumps, and it's past drinking (sour raw milk can still go to the pigs or chickens, not to people)."),
    (r"\bstrain\w*\b[^?]*\bmilk\b|\bmilk (?:strainer|filters?)\b",
     "Straining milk: right after milking, pour it through a stainless milk strainer with a single-use filter disc "
     "(or several layers of clean, fine cloth boiled between uses) into a clean glass or stainless jar. A new disc "
     "each milking; reused cloth carries bacteria. Then chill it straight away."),
    (r"\b(?:cool|chill)\w*\b[^?]*\bmilk\b[^?]*\b(?:fast|quick\w*)\b|\bhow (?:do|can|should) (?:i|we|you) (?:cool|chill) "
     r"(?:the |my |fresh |raw )?milk\b",
     "Chilling milk fast: strain it into jars, cap them, and set them in a sink or pail of ice water up to their "
     "necks, stirring the water now and then, then into the fridge: aim for under 40 F within an hour (glass quart "
     "jars, not one big gallon, cool much faster). Slow cooling is what makes milk taste goaty or off and spoil early."),
    (r"\bgoaty\b|\bgoat (?:milk|'s milk)\b[^?]*\b(?:taste|tastes|tasting|flavor)\b",
     "Goat milk tastes goaty from slow cooling (chill it in ice water to under 40 F within an hour), a buck kept near "
     "the does (his scent gets into the milk), dirty or plastic equipment, shaking or pumping that breaks the fat, "
     "late lactation, mastitis, or some weeds and browse. Some breeds (Nubian, Nigerian Dwarf, LaMancha) run milder "
     "than others, and each doe differs."),
    (r"\bsepar\w*\b[^?]*\bcream\b|\bcream\b[^?]*\bsepar\w*\b|\bskim\w*\b[^?]*\bcream\b",
     "Separating cream: cow's milk, chilled in a wide jar or pan 12 to 24 hours, lets the cream rise; skim it off "
     "with a ladle or skimmer, or draw the milk off below with a spigot jar. Goat milk is naturally homogenized, so its "
     "cream barely rises: it needs a cream separator (hand-crank or electric), used on warm milk straight from the "
     "doe, taken apart and washed after every use."),
    (r"\b(?:make|making)\b (?:my own |homemade |some )?cottage cheese\b",
     "Cottage cheese: warm a gallon of skim milk to 86 F, stir in a mesophilic culture (or 1/4 cup cultured "
     "buttermilk) and, if you like, a few drops of rennet; leave it covered 12 to 18 hours until it sets with a clean "
     "break. Cut the curd in 1/2 inch cubes, heat slowly to about 115 F over an hour, stirring gently, until the curds "
     "are firm, then drain, rinse in cold water, salt, and stir in a little cream. Keep it in the fridge about a week."),
    (r"\bchevre\b|\bch[eè]vre\b|\bsoft goat cheese\b",
     "Chevre: warm a gallon of goat milk to 86 F, stir in a chevre culture (with its rennet, or 1 to 2 drops of rennet "
     "in a little cool water), cover and leave it at room temperature 12 to 24 hours until it sets like yogurt with "
     "whey on top. Ladle it into cheesecloth or molds and hang it 6 to 12 hours, until thick. Salt it (about 1 tsp a "
     "pound), add herbs if you like, and keep it in the fridge about a week, or freeze it."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\brennet\b|\brennet\b[^?]*\b(?:made|from|vegetarian|substitute)\b",
     "Rennet is the enzyme that sets milk into a solid curd for most cheeses (traditionally from a calf's stomach). "
     "Animal, vegetable (microbial) and liquid or tablet rennet all work; measure it carefully, diluted in cool "
     "unchlorinated water, because too much makes cheese bitter. Cheeses set by acid instead (ricotta, paneer, queso "
     "blanco, cream cheese with a culture) need none. Keep liquid rennet in the fridge."),
    (r"\bpaneer\b",
     "Paneer: bring a gallon of whole milk to a boil, stirring, take it off the heat and stir in about 1/4 cup of lemon "
     "juice or vinegar a little at a time until the curds separate from clear, greenish whey. Pour it through "
     "cheesecloth, rinse with cool water, twist it tight, and press it under a weight 1 to 2 hours into a firm block. "
     "Cut it in cubes; it keeps about 4 days in the fridge, or frozen."),
    (r"\b(?:make|making)\b (?:my own |homemade |some )?sour cream\b",
     "Sour cream: stir 2 tablespoons of cultured buttermilk (or a sour cream culture) into 2 cups of heavy cream "
     "(pasteurized, or raw if you're comfortable with it), cover loosely and leave it at 70 to 75 F for 12 to 24 hours "
     "until thick, then chill it, where it thickens more. Keeps about 2 weeks in the fridge."),
    (r"\bice cream\b[^?]*\b(?:fresh|raw|goat|our|my) (?:own )?milk\b|\b(?:make|making)\b[^?]*\bice cream\b[^?]*\bmilk\b",
     "Ice cream from your own milk: a custard base keeps it safe and smooth. Heat 2 cups of milk and 2 cups of cream "
     "with 3/4 cup of sugar, temper 4 to 6 egg yolks with some of it, and cook it, stirring, to 160 F (it coats a "
     "spoon). Strain, add vanilla, chill it overnight, then churn it in an ice cream maker and freeze it to firm. "
     "Goat milk works the same; its cream makes it softer."),
    (r"\b(?:make|making)\b (?:my own |homemade |some )?cheddar\b",
     "Cheddar: 2 gallons of milk warmed to 86 F, a mesophilic culture, rest 45 minutes, rennet, a clean break in about "
     "45 minutes; cut the curd in 1/4 inch cubes, heat slowly to 100 F over 30 to 45 minutes, stirring, then drain. "
     "\"Cheddaring\": the curd slabs stacked and turned at 100 F for about 2 hours, milled into pieces, salted, and "
     "pressed (10 lb, then 40 to 50 lb over a day). Air dry it 2 to 5 days, wax or bandage it, and age it at 50 to 55 "
     "F for 2 months at least, up to a year. Follow a tested recipe for the times; it's a full day's work."),
    (r"\b(?:age|aging|ageing)\b[^?]*\bcheese\b|\bcheese\b[^?]*\b(?:age|aging|ageing|cave)\b",
     "Aging cheese: a hard cheese ages at 50 to 55 F and 80 to 85% humidity, which a basement rarely holds: a wine "
     "fridge or an old fridge on an outside thermostat, with a dish of water or a humidity box, works. Turn it daily "
     "the first week, then weekly; rub off mold with a cloth dipped in salt water, or wax it. Hard cheeses need 60 "
     "days at least; most are best at 3 to 12 months."),
    (r"\bwax\w*\b[^?]*\bcheese\b|\bcheese wax\b",
     "Waxing cheese: let the pressed cheese air dry 2 to 5 days until the rind is dry and firm, and wipe it with a "
     "little vinegar. Melt cheese wax (not paraffin, which cracks) in a double boiler to about 210 F, never over a bare "
     "flame (it catches fire), and dip half the cheese for a few seconds, let it set, then the other half; two or three "
     "coats. Label it with the date. Peel the wax off when you eat it and save it to melt again."),
    (r"\bwhey\b",
     "Using whey: sweet whey (from rennet cheeses) makes ricotta (heated to 185 to 190 F with a little vinegar), "
     "replaces water in bread, soups and cooking rice, and feeds pigs and chickens well. Acid whey (from yogurt, "
     "chevre and lemon cheeses) is good in smoothies and bread and as a starter for lacto-fermenting, and diluted "
     "half with water it can go on acid-loving plants. Keep it in the fridge a week, or freeze it."),
    (r"\b(?:clean|wash|sanitiz)\w*\b[^?]*\bmilk(?:ing)? (?:pail|bucket|equipment|jars?|machine|strainer)\b",
     "Cleaning milking equipment, every milking: rinse it in lukewarm water first (hot water sets the milk proteins), "
     "then wash it in hot water with a dairy or unscented detergent and a brush, rinse, and once a week or so rinse in "
     "a dairy acid rinse or vinegar to stop milkstone. Air dry it upside down. Stainless steel or glass, never plastic "
     "for milk: it scratches and holds bacteria. Sanitize just before the next use."),
    (r"\bfreez\w*\b[^?]*\b(?:goats?'? |cows?'? |raw |fresh )?milk\b",
     "Freezing milk: goat milk freezes well (it barely separates); cow's milk separates a little and is best shaken "
     "after thawing. Leave 1 to 2 inches of room in the jar or bag for it to expand, freeze it as soon as it's "
     "chilled, and use it within 3 to 6 months. Thaw it in the fridge and shake it. It's fine for drinking, cooking "
     "and soap; cheese made from frozen milk sets softer."),
    (r"\bgoat(?:'?s)? milk soap\b|\bsoap\b[^?]*\bgoat(?:'?s)? milk\b|\bmilk soap\b",
     "Goat milk soap is cold-process soap with goat milk in place of the water, frozen first: lye heats milk enough to "
     "scorch it orange. Run the recipe through a lye calculator (ask \"how much lye for my soap?\"), freeze the milk "
     "in cubes, and add the lye slowly to the slushy milk in an ice bath, stirring, under 90 F. Mix with the oils at "
     "about 90 to 100 F to trace, mold it, and keep it cool (don't insulate it); cure 4 to 6 weeks. Lye burns: "
     "goggles, gloves, long sleeves, no children or pets near, vinegar is no cure for lye in the eye (rinse with water "
     "15 minutes and get help)."),
)


# Everyday cooking, a third round (a cooking sweep, 2026-12-13: 28 of 40 went to the model, and cooking quinoa got
# growing it): eggs soft-boiled, poached, scrambled and as an omelet, rice water, quinoa, pasta, a baked potato,
# mashed potatoes, steamed broccoli, oven bacon, salty soup, deglazing, onions and garlic, a vinaigrette, frozen
# vegetables, rice and leftovers kept safe, thawing chicken fast, salmon, chicken stock and avocados. Checked last,
# so the older rows keep what they answered.
COOKING = (
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a twentieth mixed sweep (2026-12-14): kitchen mishaps said as they are, each went to the model
    # a thirty-third mixed sweep (2026-12-14): everyday cooking troubles said as they are, each went to the model
    # a seventy-third mixed sweep, 2026-12-15: kitchen mishaps said as they are
    (r"\bcream\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|will not|didn'?t) (?:whip\w*|thicken\w*|get stiff|form peaks)\b",
     "Cream that won't whip: it's too warm or too thin. It needs heavy cream or whipping cream (over about 30% "
     "fat; half-and-half and milk won't whip), very cold, in a bowl and beaters chilled 10 minutes in the "
     "freezer. Beat on medium-high. Ultra-pasteurized cream takes longer, so keep going. In a warm kitchen, set"
     " the bowl in a bowl of ice."),
    (r"\brice\b[^?]*\b(?:burned|burnt|scorched|stuck) (?:on |to )?(?:the )?bottom\b",
     "Rice burned on the bottom: don't scrape it. Take the pot off the heat, scoop the good rice off the top "
     "without disturbing the bottom, and the burnt smell mostly stays below. A piece of bread or an onion half "
     "set on top for 10 minutes draws out some of the smell. Next time: the lowest heat once it boils, a tight "
     "lid, the right water (about 1 1/2 to 2 to 1 for white rice) and no peeking, then 10 minutes off the heat "
     "to finish. Soak the pot with baking soda and water to lift the crust."),
    (r"\b(?:fried (?:food|chicken|fish)|the fry|batter|breading)\b[^?]*\b(?:is |was |came out |too )?(?:greasy|oily|soggy)\b",
     "Greasy fried food: the oil was too cold, so food soaked it up instead of sealing. Use a thermometer and "
     "keep the oil at 350 to 375 F, fry in small batches so it doesn't cool, let it come back up to temperature"
     " between batches, and drain on a rack (not paper towels, which steam the bottom). Pat food dry before "
     "battering. A fresh oil fries cleaner than old, dark oil."),
    (r"^(?![^?]*\b(?:fridge|refrigerator|crisper|storage|stored|cellar|garden|freezer)\b)[^?]*?\b(?:vegetables|veggies|broccoli|green beans|zucchini|squash|carrots)\b[^?]*\b(?:are |came out |turned |too )?(?:soggy|mushy|limp and gray|overcooked)\b",
     "Soggy vegetables: overcooked or crowded. Steam or boil them only until bright and crisp-tender (broccoli "
     "and green beans 3 to 5 minutes), then drain right away; for roasting, a hot oven (425 F), a light coat of"
     " oil and room between the pieces so they brown instead of steam. Salt after roasting, and dry washed "
     "vegetables before cooking."),
    (r"\brice\b[^?]*\b(?:crunchy|hard|undercooked|still raw|not (?:done|cooked)|uncooked)\b",
     "Crunchy rice: the water ran out before it softened. Add 2 to 4 tablespoons of hot water (or broth), cover "
     "tightly, and cook on the lowest heat 5 to 10 minutes, then off the heat, still covered, another 10. Wet on "
     "top but hard is the lid left off or lifted. Next time rinse it, measure (white long grain about 1 1/2 cups "
     "water to 1 cup rice, brown about 2), and don't lift the lid while it simmers."),
    (r"\b(?:chicken|turkey|pork|pork chops?|chicken breasts?)\b[^?]*\b(?:is |are |turned out |came out )?(?:dry|tough and dry|"
     r"stringy)\b(?![^?]*\b(?:rub|brine)\b)",
     "Dry chicken or pork: it was cooked past done. Use a thermometer and take it off at the safe temperature (165 F "
     "for chicken and turkey, 145 F for pork chops, then a 3 minute rest), since it climbs a few degrees resting. "
     "Breasts dry before thighs: pound them even, brine them (1/4 cup salt in 4 cups water, 30 minutes to 2 hours), "
     "or cook thighs instead. To rescue it now: slice it thin into a warm sauce or broth, or shred it for soup, "
     "tacos or chicken salad."),
    (r"\b(?:scrambled )?eggs?\b[^?]*\b(?:rubbery|tough|dry|watery)\b(?![^?]*\b(?:freez\w*|frozen)\b)",
     "Rubbery eggs: too much heat for too long. Scramble on medium-low, stirring, and take them off while still "
     "glossy and a little loose, since they set on the plate; a spoon of butter or cream at the end. Watery "
     "scrambled eggs are overcooked too (the proteins squeeze out water), or salted with wet vegetables in them: "
     "cook those first. Hard-boiled: off the boil, covered, 10 to 12 minutes, then into ice water."),
    (r"\b(?:sauce|hollandaise|mayo|mayonnaise|vinaigrette|aioli|butter sauce|emulsion)\b[^?]*\b(?:broke|broken|split|"
     r"separated|curdled|greasy)\b",
     "A broken sauce: start over in a clean bowl with a fresh yolk (hollandaise, mayonnaise) or a spoon of warm water "
     "or mustard, and whisk the broken sauce into it a few drops at a time, then faster as it thickens. A butter "
     "sauce that split from heat: off the burner, whisk in a splash of cold cream or a cube of cold butter. Keep "
     "hollandaise warm, not hot, and add fat slowly next time."),
    (r"\b(?:fries|french fries|chips|potato wedges|hash browns)\b[^?]*\b(?:soggy|limp|not crispy|aren'?t crispy|greasy)\b",
     "Soggy fries: soak cut potatoes in cold water 30 minutes, then dry them completely. Fry twice: first at about "
     "325 F until soft but pale, rest them, then at 375 F until golden. Not too many at once, so the oil stays "
     "hot, and drain on a rack, not paper, salted straight away. Oven fries: toss with oil, spread far apart on a "
     "hot pan at 425 to 450 F, turned once. Reheat leftovers in a hot oven or air fryer, never the microwave."),
    (r"\b(?:roast|turkey|chicken|pork|ham|meatloaf|burgers?|meat)\b[^?]*\b(?:undercooked|underdone|raw|pink) (?:in the "
     r"middle|inside|in the center)\b|\b(?:roast|turkey|chicken|pork|meatloaf|meat)\b[^?]*\b(?:is |was )?(?:undercooked|underdone)\b",
     "Undercooked meat: put it back in, covered loosely with foil, and check with a thermometer in the thickest part "
     "(not touching bone): 165 F for poultry and anything stuffed, 160 F for ground meat, 145 F plus a 3 minute rest "
     "for whole cuts of beef, pork and lamb. Slicing it and finishing the slices in a hot pan is fastest. Already "
     "carved, or juices from raw poultry on the board: wash the board, knife and hands in hot soapy water."),
    (r"\b(?:mashed )?potatoes\b[^?]*\b(?:gluey|gummy|pasty|gooey|like glue)\b",
     "Gluey mashed potatoes: overworked, usually in a blender, food processor or mixer, which bursts the starch. "
     "There's no undoing it: spread them in a dish, top with cheese and breadcrumbs, and bake as a potato casserole, "
     "or make potato cakes. Next time: starchy russets or Yukon Golds, mashed by hand or through a ricer, warm milk "
     "and butter folded in, and stop as soon as they're smooth."),
    (r"\b(?:stew|soup|chili|sauce|dish|beans|curry|food)\b[^?]*\b(?:is |tastes? )?(?:bland|flat|boring|tasteless|"
     r"missing something)\b",
     "A bland stew: salt first, a pinch at a time, tasting between. Then acid, a splash of vinegar or lemon juice, "
     "which wakes up flavor more than anything. Then depth: a spoon of tomato paste, soy or Worcestershire sauce, "
     "a little fish sauce, or a bouillon cube. Fresh herbs or black pepper at the end. Next time, brown the meat "
     "and onions well first: that browning is most of the flavor."),
    (r"\b(?:custard|pudding|creme anglaise|flan|lemon curd|curd)\b[^?]*\b(?:curdled|lumpy|scrambled|grainy|split)\b",
     "A curdled custard: get it off the heat and into a cold bowl at once, then blend it with an immersion blender "
     "or whisk hard, and strain it: a slightly curdled one comes back smooth. Next time, temper the eggs (whisk a "
     "little hot milk into them first), cook it low, stirring, and stop at 170 to 180 F (it coats a spoon and a "
     "finger drawn through leaves a line). Baked custard: a water bath and out while the center still wobbles."),
    (r"\bgravy\b[^?]*\blump\w*\b|\blump\w*\b[^?]*\bgravy\b",
     "Lumpy gravy: whisk it hard off the heat, then pour it through a fine strainer, pressing the lumps; or blend it "
     "smooth with a stick blender. Next time: whisk the flour into the fat to a paste and cook it a minute before the "
     "liquid goes in, a little at a time, or shake the flour with cold water in a jar first."),
    (r"\brice\b[^?]*\b(?:mushy|gummy|soggy|sticky|wet)\b",
     "Mushy rice: too much water or cooked too long. Spread it on a sheet pan to steam off and cool, and use it for "
     "fried rice or rice pudding. A little wet only: lid off, lowest heat, a few minutes, or a towel under the lid. "
     "Next time: rinse it, measure the water (about 1 1/2 cups per cup of long-grain white), and let it rest 10 "
     "minutes off the heat before lifting the lid."),
    (r"\beggs?\b[^?]*\b(?:stuck|stick\w*) to the (?:pan|skillet)\b",
     "Eggs sticking: the pan too hot or too cold, or not enough fat. Heat the pan on medium, add butter or oil until it "
     "shimmers or the butter foams, then the eggs; leave them a few seconds before moving them. Nonstick or a well "
     "seasoned cast iron pan helps. For the stuck pan, soak it in hot water a few minutes and it lifts off."),
    (r"\bcheese sauce\b[^?]*\b(?:grainy|gritty|lumpy|broke|split|curdled|oily)\b",
     "A grainy cheese sauce: the heat was too high, or a dry aged cheese was used. Take it off the heat, add a splash "
     "of warm milk and a squeeze of lemon, and whisk hard (or a stick blender). Next time: shred the cheese yourself "
     "(pre-shredded has starch that clumps), add it off the heat a handful at a time, and a slice of American or a "
     "pinch of sodium citrate keeps it smooth."),
    (r"\bchocolate\b[^?]*\b(?:seized|seizing|grainy|clumped|clumpy|went hard)\b",
     "Seized chocolate (thick and grainy after a drop of water touched it): stir in boiling water a teaspoon at a time, "
     "or warm cream or oil, until it's smooth again. It's fine for sauces, ganache, frosting or baking, not for "
     "dipping or tempering. Next time: a dry bowl and spoon, and melt it gently over barely simmering water."),
    (r"\b(?:soup|chili|stew|curry|sauce)\b[^?]*\btoo (?:spicy|hot)\b",
     "Too spicy: add more of everything else (broth, tomatoes, beans, potatoes) to dilute it, or stir in something "
     "rich and cooling: sour cream, yogurt, cream, coconut milk or a little peanut butter. A squeeze of lime or a "
     "pinch of sugar takes the edge off. Serve it over rice or with bread, and sour cream on top."),
    (r"\b(?:dried )?beans\b[^?]*\b(?:still hard|won'?t soften|not softening|still crunchy)\b",
     "Beans still hard after cooking: old beans (over a year) may never soften, and hard water, salt or acid early on "
     "(tomatoes, vinegar) slow them down. Keep simmering, covered by water, and add a pinch of baking soda (1/4 tsp per "
     "pound); a pressure cooker finishes them. Next time: fresh beans, soak overnight, and add tomatoes at the end."),
    (r"\bmeringue\b[^?]*\b(?:weep\w*|beads?|beading|watery|syrup)\b",
     "A weeping meringue: beads of syrup on top are overcooked meringue or undissolved sugar; a puddle under it is "
     "undercooked, or it went onto a cool filling. Next time: add the sugar slowly once soft peaks form and beat until "
     "it feels smooth between your fingers, spread it onto the hot filling all the way to the crust, and add a little "
     "cornstarch."),
    (r"\b(?:roast|pork loin|turkey|chicken breast|brisket)\b[^?]*\b(?:dry|dried out|tough and dry)\b",
     "A dry roast: slice it thin across the grain, and serve it with pan juices or a gravy, or reheat the slices "
     "gently in a little broth. Next time: pull it 5 to 10 degrees before its target with a thermometer (it keeps "
     "cooking while it rests), rest it 15 minutes under foil, and a brine or salt the night before keeps it juicy."),
    (r"\bdough\b[^?]*\btoo (?:sticky|wet)\b|\bdough\b[^?]*\b(?:sticks? to everything|sticking to my hands)\b",
     "Dough too sticky: knead a few minutes before adding flour, it often firms up; then add flour a spoonful at a "
     "time. Oil or wet your hands instead of flouring them, and use a bench scraper. A rest of 20 minutes covered lets "
     "the flour soak it up. Some doughs (ciabatta, focaccia) are meant to be sticky."),
    (r"\bchicken\b[^?]*\bskin\b[^?]*\b(?:isn'?t|not|never|won'?t) (?:get )?crisp\w*\b|\bchicken\b[^?]*\bskin\b[^?]*\b(?:soggy|rubbery|flabby)\b",
     "Chicken skin that won't crisp: dry it well with paper towels (or uncovered in the fridge overnight), salt it, "
     "and roast hot, 425 F, on a rack so air gets under it. A thin rub of baking powder mixed with the salt helps. For "
     "now: a few minutes under the broiler, watched closely."),
    (r"\bmuffins?\b[^?]*\b(?:dry|crumbly|tough)\b",
     "Dry muffins: overbaked or overmixed, or too much flour. Pull them when a toothpick comes out with a few moist "
     "crumbs, stir the batter only until the flour disappears (lumps are fine), and spoon the flour into the cup and "
     "level it, don't scoop. Sour cream or yogurt in the batter keeps them moist. Dry ones: split, butter and toast "
     "them."),
    (r"\bbutter\b[^?]*\b(?:won'?t|isn'?t|not) (?:cream|creaming|fluff\w*)\b",
     "Butter that won't cream: it's too cold or too warm. It should be about 65 F, cool but leaving a dent when you "
     "press it. Too cold: cut it into small pieces and wait 15 minutes, or warm the bowl a little; too soft or melted: "
     "chill it 10 minutes. Beat with the sugar 3 to 5 minutes until it's pale and fluffy."),
    (r"\btoo much yeast\b",
     "Too much yeast: the dough rises fast and can taste yeasty or collapse. Slow it with cool water or the fridge, "
     "shape it when it's doubled rather than waiting longer, and bake as soon as it's ready. Or double the flour, "
     "water and salt to bring it back in proportion and make two loaves. Up to twice the yeast mostly just rises "
     "quicker."),
    (r"\bpressure canner\b[^?]*\b(?:scared|afraid|nervous|frightened)\b|\b(?:scared|afraid|nervous)\b[^?]*\bpressure "
     r"canner\b",
     "A modern pressure canner used by the book is safe: a lid lock keeps it shut under pressure, and an "
     "overpressure plug is the backup. Read its manual, check the gasket and the vent pipe are clear, and do a first "
     "run with water in the jars to learn the heat and the gauge. Never open it until the pressure drops to zero on "
     "its own. Have a dial gauge tested once a year (extension offices often do it free). Start with a tested recipe "
     "(the USDA guide or a Ball book), like green beans."),
    (r"\bsoft[- ]boil\w*\b[^?]*\beggs?\b|\beggs?\b[^?]*\bsoft[- ]boil\w*\b",
     "Soft-boiled eggs: lower cold eggs into gently boiling water and cook 6 minutes for a runny yolk and set white "
     "(6 1/2 to 7 for jammy), then straight into ice water for 2 minutes. Tap the top and scoop, or peel."),
    (r"\bpoach\w*\b[^?]*\beggs?\b",
     "Poaching an egg: a pan of water at a bare simmer (small bubbles, not boiling), a splash of vinegar. Crack the "
     "egg into a small cup (a fine sieve first drains the loose white), stir a gentle whirlpool, slide it in, and cook "
     "3 to 4 minutes until the white is set. Lift out with a slotted spoon."),
    (r"\bhow much water\b[^?]*\brice\b|\brice\b[^?]*\b(?:water ratio|ratio of water)\b",
     "Water for rice on the stove: long-grain white, 1 1/2 to 1 3/4 cups water per cup of rice; jasmine 1 1/4 to "
     "1 1/2; basmati 1 1/2; brown 2 to 2 1/4; short-grain or sushi about 1 1/4. Rinsed rice, a tight lid, the "
     "lowest simmer. A rice cooker: follow its lines."),
    (r"\b(?:cook|make|boil)\w*\b[^?]*\bquinoa\b",
     "Cooking quinoa: rinse 1 cup well in a fine sieve (it washes off the bitter coating), then simmer in 2 cups of "
     "water or broth with a pinch of salt, covered, for about 15 minutes until the water's gone and the little tails "
     "show. Off the heat, lid on 5 minutes, then fluff. Makes about 3 cups."),
    (r"\bhow long\b[^?]*\b(?:cook|boil)\b[^?]*\bpasta\b|\bpasta\b[^?]*\bhow long\b",
     "Cooking pasta: about 4 to 6 quarts of water per pound, salted well (a tablespoon or two), at a rolling boil. "
     "Thin pasta 8 to 10 minutes, shapes like penne 10 to 12, fresh pasta 2 to 4; start tasting 2 minutes before the "
     "box's time, and pull it al dente (tender with a little bite). Save a cup of the water for the sauce."),
    (r"\bpasta\b[^?]*\b(?:sticking|stick together|stuck together|sticky)\b|\b(?:keep|stop)\w*\b[^?]*\bpasta\b[^?]*\bstick",
     "Keeping pasta from sticking: plenty of water at a full boil before it goes in, a good stir in the first 2 minutes "
     "(that's when it sticks), and no lid. Skip oil in the water; it makes sauce slide off. Sauce it right after "
     "draining, or toss with a little oil only if it has to wait."),
    (r"\bbak\w*\b[^?]*\bpotato(?:es)?\b|\bbaked potato\b",
     "A baked potato: a russet, scrubbed and dried, pricked a few times with a fork, rubbed with oil and coarse salt, "
     "straight on the oven rack at 400 to 425 F for 45 to 60 minutes, until a knife slides in easily (205 to 210 F "
     "inside). Split it right away so it doesn't steam."),
    (r"\bmash\w* potato(?:es)?\b",
     "Mashed potatoes: peel and cut 2 lb russet or Yukon Gold potatoes in even chunks, start them in cold salted water, "
     "and simmer 15 to 20 minutes until a fork slides in. Drain well and let them steam dry a minute, then mash with "
     "4 tablespoons of butter and about 3/4 cup of warm milk or cream, salt and pepper. Never a blender (they go gluey)."),
    (r"\bsteam\w*\b[^?]*\b(?:broccoli|vegetables|veggies|green beans|carrots|cauliflower)\b",
     "Steaming vegetables: an inch of water at a boil under a steamer basket, vegetables in, lid on. Broccoli and "
     "cauliflower florets about 5 to 6 minutes, green beans 5 to 7, sliced carrots 6 to 8, until bright and just "
     "tender. No basket: a lid and 1/4 cup of water in a skillet works."),
    (r"\bbacon\b[^?]*\boven\b|\boven\b[^?]*\bbacon\b",
     "Bacon in the oven: lay it in one layer on a foil- or parchment-lined rimmed sheet pan (on a rack for crisper), "
     "into a cold oven set to 400 F, and bake 15 to 25 minutes until it's as crisp as you like, no flipping. Drain on "
     "paper towels; let the grease cool before pouring it off (never down the drain)."),
    (r"\b(?:too salty|oversalted|over-salted)\b|\bfix\w*\b[^?]*\bsalty\b|\b(?:soup|stew|chili|sauce|broth|gravy) less salty\b|\btoo much salt in (?:the|my|a) (?:soup|stew|"
     r"chili|sauce|broth|beans|gravy)\b",  # said like a thing done (a fifteenth mixed sweep, 2026-12-14)
     "Too much salt: add more of everything else: more unsalted liquid (water or low-sodium broth), more vegetables, "
     "beans or a cooked grain, or make a second unsalted batch and combine them. A squeeze of lemon, a little vinegar "
     "or a pinch of sugar makes it taste less salty. A potato soaks up only a little."),
    (r"\bdeglaz\w*\b",
     "Deglazing a pan: after searing meat, pour off most of the fat, set the pan back on medium-high, and pour in "
     "about 1/2 cup of liquid (wine, broth, cider or water). Scrape up the browned bits with a wooden spoon as it "
     "bubbles, and let it reduce by half; then a knob of butter for a quick pan sauce."),
    (r"\b(?:onions?)\b[^?]*\b(?:without crying|cry\w*|tears?)\b|\b(?:cry\w*|tears)\b[^?]*\bonions?\b",
     "Cutting an onion without tears: a very sharp knife (crushing releases more of the irritant), the onion chilled "
     "for 30 minutes first, the root end cut last (it holds the most), and a fan or a vent hood drawing the air away. "
     "Goggles work too."),
    (r"\bminc\w*\b[^?]*\bgarlic\b",
     "Mincing garlic: crush a clove under the flat of the knife to loosen the skin and peel it, slice it thin, then "
     "rock the knife over the pile until fine, scraping it together as you go. A pinch of salt helps it break down "
     "into a paste. Or a garlic press, or a microplane grater."),
    (r"\bvinaigrette\b|\bsalad dressing\b",
     "A vinaigrette: 3 parts oil to 1 part vinegar or lemon juice, plus a teaspoon of mustard (it holds it together), "
     "a pinch of salt and pepper, a little honey if you like, and a minced shallot or garlic. Shake in a jar or whisk "
     "the oil in slowly. Keeps a week or two in the fridge; shake again before using."),
    (r"\bcook\w*\b[^?]*\bfrozen (?:vegetables|veggies|peas|corn|broccoli|green beans)\b",
     "Cooking frozen vegetables: straight from frozen, no thawing. Roast them at 425 to 450 F on a hot sheet pan with "
     "oil and salt, in one layer, 20 to 25 minutes (the best way); sauté over medium-high in a little oil 5 to 7 "
     "minutes; or steam or microwave with a splash of water, covered, 3 to 5 minutes. Season well after."),
    (r"\breheat\w*\b[^?]*\brice\b|\brice\b[^?]*\breheat\w*\b|\bleftover rice\b",
     "Rice kept safe: cooked rice can carry spores (Bacillus cereus) that survive cooking and grow at room temperature, "
     "so cool it within an hour, keep it in the fridge, and eat it within a day or so. Reheat it once only, until "
     "steaming hot all through (165 F), with a splash of water and a cover. Rice left out overnight: throw it out."),
    # a cooked dish kept or frozen (sweep 215: "how long does chili last in the fridge" and "can I freeze cooked rice"
    # went to the model); USDA's leftovers and freezing guidance. Cooked chicken, meat and rice in the fridge keep
    # their own rows.
    (r"\b(?:can|should|do) (?:i|we|you) freeze\b[^?]*\b(?:cooked|leftover|chili|soup|stew|casserole|lasagna|spaghetti|"
     r"sauce|pizza|rice|pasta|mashed potatoes|cooked chicken|turkey|ham|meatloaf|pulled pork|beans)\b",  # how long in the freezer is freezer_life's
     "Freezing cooked food: almost any cooked dish freezes (chili, soups, stews, sauces, casseroles, cooked meat, cooked "
     "rice and beans). Cool it fast in shallow containers and freeze within 3 to 4 days of cooking (rice within a day). "
     "Leave room in the container for it to expand, label it with the date, and use it within 2 to 3 months for the "
     "best taste (it stays safe frozen, only drier). Thaw it in the fridge and reheat to steaming, 165 F, once only. "
     "Cream sauces, mayonnaise dishes, raw salad greens and cooked potatoes in soups go grainy or watery."),
    (r"^(?![^?]*\bcooked\b)[^?]*\bhow long\b[^?]*\b(?:chili|soup|stew|casserole|lasagna|spaghetti|sauce|meatloaf|pulled "
     r"pork|pot roast|pizza)\b[^?]*\b(?:last|keep|good)\b|\bhow long\b[^?]*\b(?:last|keep|good)\b[^?]*\b(?:chili|soup|"
     r"stew|casserole|lasagna)\b",
     "A cooked dish in the fridge (chili, soup, stew, a casserole, cooked meat): 3 to 4 days, cooled within 2 hours in "
     "shallow containers (USDA). Reheat it to steaming, 165 F. To keep it longer, freeze it within those days: 2 to 3 "
     "months for the best taste. Throw it out if it smells sour or grows mold, never tasting to check."),
    (r"^(?![^?]*\bpie\b)(?:[^?]*\bhow long\b[^?]*\bleftovers?\b|[^?]*\bleftovers?\b[^?]*\bhow long\b)",  # pie: sweep 425's
     "Leftovers in the fridge: 3 to 4 days for most cooked food (soups, meats, casseroles, pizza, cooked rice a day or "
     "two), in shallow covered containers, in the fridge within 2 hours of cooking (1 hour if it's over 90 F). Freeze "
     "what you won't eat in time. When in doubt, throw it out; smell isn't a test."),
    (r"\bthaw\w*\b[^?]*\b(?:quick\w*|fast)\b|\b(?:quick\w*|fast)\b[^?]*\bthaw\w*\b|\bdefrost\w*\b[^?]*\b(?:quick\w*|fast)\b",
     "Thawing fast: sealed in a leak-proof bag, in a bowl of cold water (never warm), the water changed every 30 "
     "minutes: about an hour per pound (chicken breasts, 1 to 2 hours). Or the microwave's defrost, then cook it right "
     "away. Never on the counter. Small cuts can also go straight from frozen into the oven or pot, about half again "
     "as long."),
    (r"\bscrambled eggs?\b",
     "Fluffy scrambled eggs: whisk the eggs well with a pinch of salt (a splash of milk or water if you like), into a "
     "pan with butter over medium-low, and push them slowly from the edges with a spatula to make big soft curds. "
     "Take them off while still a little wet; they finish on the plate."),
    (r"\bomelet\w*\b|\bomelette\b",
     "An omelet: 2 to 3 eggs whisked with a pinch of salt, into a nonstick pan with butter over medium. Stir quickly "
     "for a few seconds, then let it set, lifting the edges so the raw egg runs under. When the top is just set, add "
     "fillings (cheese, cooked vegetables, ham) to one half, fold, and slide it out."),
    (r"\bcook\w*\b[^?]*\bsalmon\b|\bsalmon\b[^?]*\b(?:oven|bake|pan)\b",
     "Cooking salmon: pat it dry, oil and salt it. Oven: 400 F for 12 to 15 minutes for a 1-inch fillet. Pan: skin "
     "side down in a hot oiled pan for 4 to 5 minutes until the skin is crisp, then flip for 1 to 3. Done at 145 F "
     "(USDA), or about 125 F if you like it moist and the fish is very fresh; it should just flake."),
    (r"\b(?:make|making)\b[^?]*\b(?:chicken|turkey) (?:stock|broth)\b",
     "Making chicken stock: a carcass or 3 lb of bones and wings, an onion, 2 carrots, 2 celery ribs, a bay leaf and "
     "peppercorns, covered with cold water. Bring it just to a simmer (never a hard boil, which clouds it), skim the "
     "foam, and simmer gently 3 to 4 hours. Strain, cool quickly, and refrigerate; lift off the fat. Keeps 4 days, or "
     "months frozen."),
    (r"\b(?:avocado\w*|guacamole|guac)\b[^?]*\b(?:brown\w*|turning)\b",  # guacamole too (sweep 175, 2026-12-18)
     "Keeping a cut avocado green: leave the pit in, brush the cut side with lemon or lime juice, wrap it tightly in "
     "plastic touching the flesh, and refrigerate. Guacamole: press plastic wrap onto its surface, or a thin layer of "
     "water on top, poured off before serving. Any brown layer can be scraped off."),
    (r"\bripen\w*\b[^?]*\bavocados?\b|\bavocados?\b[^?]*\bripen\w*\b",
     "Ripening an avocado fast: put it in a paper bag with a banana or apple (their ethylene speeds it up) at room "
     "temperature: 1 to 3 days. Ripe yields to gentle pressure and the little stem cap comes off green. Once ripe, the "
     "fridge holds it a few more days. The oven trick softens it but doesn't ripen it."),
)


# Keeping food, the fridge and the pantry (a food storage sweep, 2026-12-13: 28 of 40 went to the model, "how do I
# store onions?" got a course lesson on drying herbs, and store-bought cans got only home-canned jars): eggs, herbs,
# lettuce, bananas, tomatoes, onions and garlic (and with potatoes), milk, butter, freezing bread, cooked chicken,
# condiments and ketchup, cheese, wine, berries, avocados, cans and dented ones, date labels, the fridge's
# and freezer's temperatures, organizing it, deli meat, spices and coffee. Checked last.
STORAGE = (
    # a fifty-first mixed sweep, 2026-12-15: harvest kept in the kitchen
    # a fifty-eighth mixed sweep, 2026-12-15: fermenting, curing, smoking and drying troubles said as they are
    # a seventieth mixed sweep, 2026-12-15: the harvest in storage said as it is
    (r"\bpotato(?:es)?\b[^?]*\b(?:rotting|rotten|going bad|getting soft|mushy)\b[^?]*\b(?:storage|stored|cellar|basement|bin)\b|\bpotato(?:es)?\b[^?]*\bin storage\b[^?]*\b(?:rot\w*|soft)\b",
     "Potatoes rotting in storage: pull out every soft or smelly one now, since rot spreads fast. Store them "
     "dark (light turns them green), cool (about 40 to 50 F), humid and with air moving, never in plastic. Cure"
     " them first: 1 to 2 weeks at 50 to 60 F in the dark after digging. Only store sound ones without cuts or "
     "bruises, and never next to apples or onions."),
    (r"\bsweet potato(?:es)?\b[^?]*\b(?:moldy|molding|getting moldy|rotting|rotten|soft)\b",
     "Sweet potatoes getting moldy: sort them, toss the moldy or soft ones and use the rest soon. They need "
     "warmth: cure them 7 to 10 days at 80 to 85 F and high humidity, then store at 55 to 60 F, never in the "
     "fridge or a cold cellar (under 50 F they rot). Handle them gently, since bruises are where rot starts, "
     "and keep them in paper or a basket with air around them."),
    (r"\bpumpkins?\b[^?]*\b(?:rotting|rotten|going bad|getting soft|moldy)\b",
     "Pumpkins rotting: on a porch, frost and rain start it, and a soft spot means rot inside. Compost them "
     "(break them up so they don't sprout), or feed the sound parts to chickens and pigs. Eating pumpkins keep "
     "for months if cured: 10 days in warm sun, then stored at 50 to 55 F, dry, off the floor and not touching "
     "each other."),
    (r"\b(?:dried|dehydrated|sun[- ]dried) (?:tomatoes|fruit|apples?|peppers|herbs|vegetables|food|mushrooms)\b[^?]*\b(?:mold\w*|fuzz\w*|spoiled)\b",
     "Dried tomatoes or other dried food getting moldy: it wasn't dry enough, or it took on moisture. Throw out"
     " anything with mold, the whole jar. Next time dry tomatoes until leathery with no moisture when squeezed "
     "(other vegetables brittle), then condition them loosely in a jar for a week, shaking daily: drops on the "
     "glass mean back in the dryer. Store airtight in the dark, and keep tomatoes in oil only in the fridge or "
     "freezer (garlic or tomatoes in oil at room temperature risk botulism)."),
    (r"\bgreen tomato(?:es)?\b[^?]*\b(?:rott\w*|mold\w*|spoil\w*|going bad)\b",
     "Green tomatoes rotting while they ripen: sort them first, only clean, unbruised ones that had started to turn "
     "pale (fully green, hard ones often rot instead). Ripen them in a single layer, not touching, at 60 to 70 F, out "
     "of the sun; a box with newspaper between layers works. Check every few days and take out any soft spot. A ripe "
     "banana or apple in the box speeds them. Green ones that won't turn make good fried tomatoes, relish or salsa."),
    (r"\bdried herbs?\b[^?]*\b(?:lost|lose|losing|no) (?:their |its )?(?:smell|flavor|flavour|scent|aroma|taste)\b|\bdried herbs?\b[^?]*\b(?:stale|old|tasteless)\b",
     "Dried herbs that lost their smell are past their best: rub a pinch between your fingers, and no scent means no "
     "flavor. Dried leafy herbs last about a year, whole seeds and spices two or more. Store them whole, not crushed, "
     "in airtight glass jars in a dark, cool cupboard away from the stove, and crush them as you use them. Old ones "
     "are safe, just weak: use more, or add them to compost."),
    (r"\beggs?\b[^?]*\b(?:need to be|have to be|should)\b[^?]*\brefrigerat\w*\b|\brefrigerat\w*\b[^?]*\beggs\b",
     "Refrigerating eggs: store-bought eggs in the US, yes: they're washed, which removes the natural coating, so "
     "keep them at 40 F or below (and once cold, keep them cold: sweating eggs let bacteria in). Unwashed eggs from "
     "your own hens keep a couple of weeks on a cool counter, or 3 months or more in the fridge."),
    (r"\bstor\w*\b[^?]*\b(?:fresh )?herbs\b|\bkeep\w*\b[^?]*\bfresh herbs\b",
     "Storing fresh herbs: soft ones (parsley, cilantro, mint, dill) like flowers: trim the stems and stand them in a "
     "jar of water, a bag loosely over the top, in the fridge (basil on the counter, never cold). Woody ones "
     "(rosemary, thyme, sage, oregano) wrapped in a barely damp paper towel in a bag in the fridge. 1 to 2 weeks."),
    (r"\blettuce\b[^?]*\b(?:fresh|last|longer|wilt\w*)\b|\b(?:keep|store)\w*\b[^?]*\b(?:lettuce|salad greens)\b",
     "Keeping lettuce fresh: wash and dry it well (a salad spinner), then store it in a container or bag lined with "
     "paper towels to soak up moisture, in the crisper drawer, away from apples and bananas (their ethylene browns it). "
     "Whole heads keep longer than cut leaves; wilted lettuce crisps up in ice water for 15 minutes."),
    (r"\b(?:stor\w*|keep\w*)\b[^?]*\bbananas?\b",
     "Storing bananas: at room temperature, away from other fruit (they ripen it), hung on a hook or with the stems "
     "wrapped in plastic to slow them down. Once ripe, the fridge keeps the inside good for days more (the peel goes "
     "black). Too ripe: peel and freeze for smoothies and banana bread."),
    (r"\btomato(?:es)?\b[^?]*\b(?:fridge|refrigerat\w*)\b|\b(?:fridge|refrigerat\w*)\b[^?]*\btomato(?:es)?\b",
     "Tomatoes and the fridge: keep whole tomatoes on the counter, stem side down, out of the sun, until ripe; cold "
     "dulls their flavor and makes them mealy. Once fully ripe, the fridge holds them a few days more (let them warm "
     "up before eating). Cut tomatoes go in the fridge."),
    (r"\bpotato(?:es)?\b[^?]*\bonions?\b[^?]*\btogether\b|\bonions?\b[^?]*\bpotato(?:es)?\b[^?]*\btogether\b",
     "Potatoes and onions together: no. Onions give off gas and moisture that make potatoes sprout and spoil sooner, "
     "and damp potatoes rot onions. Keep potatoes cool, dark and humid; onions cool, dry and airy, a few feet apart "
     "or in different rooms."),
    (r"\bstor\w*\b[^?]*\bonions?\b",
     "Storing onions: whole dry onions somewhere cool, dark, dry and airy (a mesh bag, basket or old pantyhose with a "
     "knot between each), not in plastic or the fridge, and away from potatoes: 1 to 3 months, longer for good keepers "
     "cured from the garden. Sweet onions spoil sooner, so the fridge for those, each wrapped in paper. Cut onions in "
     "a sealed container in the fridge, a week."),
    (r"\bstor\w*\b[^?]*\bgarlic\b",
     "Storing garlic: whole heads in a cool, dark, dry, airy spot (a mesh bag or a basket), not the fridge (it sprouts) "
     "and not plastic: 3 to 6 months. Once a head is broken, use the cloves within about 10 days. Peeled cloves in "
     "the fridge, sealed, a week; garlic in oil only in the fridge and for 4 days (botulism)."),
    (r"\bhow long\b[^?]*\bmilk\b|\bmilk\b[^?]*\bhow long\b",
     "Milk after opening: about 5 to 7 days in the fridge, often a few days past the date on the carton if it's kept "
     "at 40 F or below and back in the fridge right after pouring (not on the door, the warmest spot). Ultra-"
     "pasteurized milk lasts longer unopened. Sour smell or lumps: out."),
    (r"\bbutter\b[^?]*\b(?:counter|room temperature|out)\b",
     "Butter on the counter: salted butter keeps 1 to 2 weeks at room temperature (under about 70 F) in a covered "
     "dish or a butter bell, out of the light; unsalted only a few days. The rest in the fridge for months or the "
     "freezer for up to a year."),
    (r"\bfreez\w*\b[^?]*\bbread\b|\bbread\b[^?]*\bfreez\w*\b",
     "Freezing bread: yes, and it's the best way to keep it more than a few days. Slice it first, wrap it tightly in "
     "plastic and then a freezer bag, and freeze up to 3 months. Toast slices straight from frozen, or thaw a loaf on "
     "the counter in its wrap, then a few minutes in a hot oven to crisp. Never the fridge: it goes stale fastest."),
    (r"\bhow long\b[^?]*\bcooked (?:chicken|meat|turkey|beef|pork)\b|\bcooked (?:chicken|meat|turkey)\b[^?]*\bhow long\b",
     "Cooked chicken or meat in the fridge: 3 to 4 days, in a shallow covered container, put away within 2 hours of "
     "cooking (1 hour on a hot day). Freeze it for 2 to 6 months. Reheat to 165 F, steaming all through."),
    (r"\bcondiments?\b|\bketchup\b|\bmustard\b[^?]*\b(?:fridge|refrigerat\w*|last)\b|\bmayo(?:nnaise)?\b[^?]*\b(?:fridge|refrigerat\w*|last|out)\b",
     "Opened condiments, in the fridge: ketchup about 6 months (it's acidic, so a few weeks out is fine, but it keeps "
     "its quality cold), mustard a year, mayonnaise 2 months (always cold: never left out over 2 hours), salad dressing "
     "1 to 3 months, salsa 1 to 2 weeks, jam 6 months to a year, soy and hot sauce don't need it. Mold or an off smell: out."),
    (r"\bstor\w*\b[^?]*\bcheese\b|\bcheese\b[^?]*\b(?:keep|last|fresh)\b",
     "Storing cheese: wrap it in wax or parchment paper (or cheese paper), then loosely in a bag, so it breathes but "
     "doesn't dry out, in the crisper or cheese drawer. Hard cheeses keep 3 to 4 weeks opened (cut away mold an inch "
     "around and below); soft ones 1 to 2 weeks (moldy soft cheese goes out). Plastic wrap only for a day or two."),
    (r"\bhow long\b[^?]*\bopened wine\b|\bopened wine\b|\bwine\b[^?]*\bafter opening\b",
     "Opened wine: re-cork or cap it and keep it in the fridge (reds too): light whites and rosé 3 to 5 days, reds 3 to "
     "5, full-bodied reds and fortified like port longer, sparkling 1 to 3 days with a stopper. It isn't unsafe after; "
     "it turns flat or vinegary. Leftover wine freezes well in an ice cube tray for cooking."),
    (r"\bstor\w*\b[^?]*\bberries\b|\b(?:strawberries|berries)\b[^?]*\b(?:mold\w*|fresh|last)\b",
     "Storing berries: don't wash them until you eat them. Pick out any soft or moldy ones, then store them in a "
     "paper-towel-lined container, loosely covered, in the fridge. To keep them longer, a quick bath in 1 part vinegar "
     "to 3 parts water, rinsed and dried completely, slows mold by days. Strawberries keep 3 to 7 days."),
    (r"\bstor\w*\b[^?]*\bavocados?\b",
     "Storing avocados: hard ones on the counter until they give to gentle pressure (a paper bag with a banana speeds "
     "it), then the fridge holds them ripe for 3 to 5 more days. A cut half: keep the pit in, lemon juice on the face, "
     "wrapped tight, in the fridge."),
    (r"\bhow long\b[^?]*\bcanned (?:goods|food|foods)\b|\bcanned (?:goods|food)\b[^?]*\b(?:last|expire|good)\b",
     "Canned goods: store-bought cans keep their best quality 1 to 2 years for acidic foods (tomatoes, fruit, pickles) "
     "and 2 to 5 years for low-acid ones (vegetables, meat, soup, beans), and are safe well past the date if the can is "
     "sound and kept cool and dry. Home-canned jars: best within a year. Any bulging, leaking, rusted-through or "
     "spurting can or jar: throw it out unopened."),
    (r"\bdented cans?\b|\bcans?\b[^?]*\bdent\w*\b|\bcanned (?:food|goods|beans|soup|vegetables) (?:is|are) dented\b",
     "Dented cans: a small dent on the side is fine. Throw out any can with a sharp dent or a dent on the seam or rim "
     "(top or bottom edge), or one that's bulging, leaking, rusted through or spurts when opened: those can let in "
     "bacteria, including botulism. Don't taste it to check."),
    (r"\bbest (?:by|before)\b|\buse[- ]by\b|\bsell[- ]by\b|\bexpiration dates?\b",
     "Date labels: \"best by\" or \"best before\" is about quality: food is usually still safe after, if stored well. "
     "\"Sell by\" is for the store. \"Use by\" is the last day for best quality, and the one to follow for infant formula. "
     "Go by smell, look and how it was kept; deli meat, raw meat and leftovers go by days in the fridge, not the label."),
    (r"\bhow cold\b[^?]*\bfridge\b|\bfridge\b[^?]*\btemperature\b|\btemperature\b[^?]*\b(?:fridge|refrigerator)\b|\bhow cold\b[^?]*\brefrigerator\b",
     "The fridge: 40 F (4 C) or below; 37 F (3 C) is a good setting. A cheap fridge thermometer on a middle shelf tells "
     "you, since the dial's numbers aren't degrees. The freezer at 0 F (-18 C)."),
    (r"\bhow cold\b[^?]*\bfreezer\b|\bfreezer\b[^?]*\btemperature\b|\btemperature\b[^?]*\bfreezer\b",
     "The freezer: 0 F (-18 C) or below, which stops bacteria and keeps food's quality; a thermometer inside tells you. "
     "A full freezer holds its cold better (jugs of water fill gaps). The fridge at 40 F or below."),
    (r"\borganiz\w*\b[^?]*\b(?:fridge|refrigerator)\b",
     "Organizing a fridge, by temperature: ready-to-eat food and leftovers on the top shelves; dairy and eggs in the "
     "middle (not the door, the warmest spot, which is for condiments and juice); raw meat on the bottom shelf in a "
     "tray so it can't drip on anything; vegetables in the humid crisper, fruit in the low-humidity one. Oldest in front."),
    (r"\bdeli meats?\b|\blunch ?meats?\b|\bcold cuts\b|\b(?:sliced |deli |spiral |cooked )?ham\b[^?]*\b(?:after (?:opening|it'?s opened)|opened|once opened)\b|"
     r"\bhow long\b[^?]*\b(?:opened|sliced) ham\b",  # an opened ham: sweep 481
     "Deli meat: sliced at the counter, 3 to 5 days in the fridge; a sealed package, up to 2 weeks unopened (by its "
     "date), then 3 to 5 days once opened; an opened or sliced cooked ham (spiral or whole) the same 3 to 5 days, or "
     "freeze it for 1 to 2 months. Slimy, sour or off-color: out. Pregnant people and older adults heat it "
     "until steaming (listeria)."),
    (r"\bspices?\b[^?]*\b(?:last|go bad|expire|old)\b|\bhow long\b[^?]*\bspices?\b",
     "Spices: they don't spoil but lose flavor. Ground spices are best within 1 to 2 years, whole spices 3 to 4, dried "
     "herbs 1 to 3. Check by rubbing a pinch: faint color and little smell mean replace it. Keep them away from the "
     "stove's heat and the light, tightly closed."),
    (r"\bstor\w*\b[^?]*\bcoffee\b|\bcoffee (?:beans|grounds)\b[^?]*\b(?:fresh|keep|last)\b",
     "Storing coffee: whole beans in an airtight, opaque container at room temperature, away from heat, light and "
     "moisture; best within 2 to 4 weeks of roasting, ground coffee within a week or two. Not the fridge (it soaks up "
     "smells and damp). The freezer only for a big batch, in small sealed portions, never thawed and refrozen."),
)


# Canning, a second round (a canning sweep, 2026-12-13: 12 of 30 went to the model, and green beans in a pressure
# canner, soup, chicken and crunchy pickles got a lesson's step that didn't answer them): times from the USDA's
# tested tables, matching core/canning_times. Checked first.
CANNING = (
    # a twenty-seventh mixed sweep (2026-12-14): canning, baking and making troubles said as they are
    # a hundred-and-third mixed day (2026-12-16): canning and preserving said as they are
    (r"^(?!.*\b(?:vegan|chia|pepper)\b).*\b(?:jam|jelly|preserves|marmalade)\b[^?]*\b(?:is |came out |turned out |set up )?(?:too )?(?:stiff|hard|rubbery|like rubber|too thick|solid)\b",
     "Jam too stiff: it cooked too long or got too much pectin, so the sugar went past the gel point. It's safe. Warm "
     "it in a pan with a little juice or water to loosen it for spreading, or use it as a filling or glaze. Next "
     "time, test for set early with a spoonful on a cold plate and stop as soon as it wrinkles."),
    (r"\bcanned (?:peaches|pears|fruit|cherries|apricots|plums)\b[^?]*\b(?:floating|float)\b|\b(?:peaches|pears|fruit)\b[^?]*\bfloat\w*\b[^?]*\bjars?\b",
     "Fruit floating in the jars: it's safe, just air in the fruit and a syrup heavier than the fruit. Raw pack, "
     "overripe fruit and heavy syrup make it worse. Next time hot pack (heat the fruit in the syrup a few minutes), "
     "use a light or medium syrup, pack the fruit snugly, and run a spatula down the sides to free bubbles before "
     "you put the lids on."),
    (r"\bapple ?sauce\b[^?]*\b(?:turned |turning |is |went |going )?(?:brown|dark\w*|gr[ae]y)\b",
     "Brown applesauce: the cut apples met the air (it's safe). Drop cut apples into water with lemon juice or "
     "ascorbic acid while you work, and cook them quickly. Darkening only at the top of stored jars is air in too "
     "much headspace: if the jar sealed and was processed for the full time, it's fine to eat."),
    (r"\b(?:pressure )?canner\b[^?]*\bgauge\b[^?]*\b(?:off|wrong|inaccurate|not (?:right|accurate)|reading (?:wrong|high|low))\b",
     "A pressure canner gauge that reads wrong: a dial gauge should be tested every year, and many county extension "
     "offices test them free. If it's off by 2 psi or less, adjust (read it high by that much); off by more, replace "
     "the gauge before canning again. A weighted gauge (the rocking weight) doesn't go out of true. Until it's "
     "checked, don't trust that batch's pressure for low-acid food."),
    (r"^(?!.*\b(?:trash|garbage|paint|bin|toilet|cooler|popped off)\b).*\blids?\b[^?]*\b(?:popped|came unsealed|came loose|unsealed|bulg\w*)\b[^?]*\b(?:after|in) (?:a |one |two |the )?(?:week|weeks|month|months|storage|days)\b"
     r"|\bseal\b[^?]*\b(?:broke|failed|let go)\b[^?]*\b(?:after|in) (?:a |the )?(?:week|weeks|month|months|storage)\b",
     "A lid that came unsealed in storage: treat that jar as spoiled and don't taste it. For low-acid food "
     "(vegetables, beans, meat, soup), don't open it: put the whole jar in a sealed heavy bag in the trash, out of "
     "reach of people and animals, then wash your hands and anything it touched with hot soapy water and a bleach "
     "solution. A seal that fails later usually means the food spoiled inside, from short processing or a bad seal."),
    (r"\bgarlic\b[^?]*\b(?:turned|turning|is|went) (?:blue|green|blue-green|turquoise)\b",
     "Blue or green garlic in pickles is harmless: compounds in the garlic react with the acid (and a trace of "
     "copper or iron in the water), more often with young garlic. It's safe to eat. Fresh, mature garlic and soft "
     "or distilled water make it less likely."),
    (r"\bfrozen (?:corn|beans|green beans|peas|vegetables|veggies|broccoli|carrots|peppers|spinach|greens)\b[^?]*\b(?:tastes?|tasting) (?:like cardboard|stale|off|bland|of the freezer)\b|\bfreezer burn\w*\b[^?]*\b(?:corn|beans|vegetables|peas)\b",
     "Frozen vegetables tasting like cardboard: freezer burn (air reached them) or they weren't blanched, so their "
     "enzymes kept working. They're safe, just flat. Blanch first (corn on the cob 7 to 11 minutes by size, cut "
     "corn about 4, beans 3), chill in ice water, drain, pack with the air pressed out, freeze fast at 0 F and use "
     "within 8 to 12 months."),
    (r"^(?!.*\b(?:dip|cheese|verde|chips)\b).*\bsalsa\b[^?]*\b(?:is |came out |turned out )?(?:too )?(?:watery|runny|thin)\b",
     "Watery salsa: slicing tomatoes are mostly juice. Use paste tomatoes (Roma and the like), and chop and drain "
     "them before measuring. For canned salsa, keep to a tested recipe: don't add flour or cornstarch and never cut "
     "the vinegar or lime, which keep it safe. Drain off the liquid when you open a jar, or stir in tomato paste "
     "then."),
    (r"\bcanning (?:rings?|bands?)\b[^?]*\b(?:rust\w*|corrod\w*)\b|\b(?:rings?|bands?)\b[^?]*\b(?:rust\w*)\b[^?]*\bjars?\b",
     "Rusty canning rings: the rings only hold the lid while it's processed. Take them off once the jars have "
     "sealed and cooled, wash and dry them, and store them dry; a ring left on traps water and rusts, and can hide a "
     "failed seal. A little rust on a ring that still turns smoothly is fine; toss badly rusted ones. Rust on the "
     "lid itself: check the seal and the food carefully before using."),
    (r"\bcanned (?:chicken|meat|beef|pork|venison|turkey|broth|stock)\b[^?]*\b(?:fat|grease)\b",
     "Fat on top of canned chicken or meat is normal: it rises and hardens as the jars cool, and it's safe if the "
     "jar sealed and was pressure canned for the full time. Next time trim the fat before packing: fat on the jar "
     "rim can stop a lid sealing."),
    (r"\bpickles?\b[^?]*\b(?:hollow|holes? in the (?:middle|center))\b",
     "Hollow pickles: the cucumbers sat too long between picking and pickling (pickle within 24 hours), grew unevenly "
     "in dry weather, or were too big. They're safe to eat. Pick them small, keep them cold, and a hollow one floats "
     "in water, so sort those out for relish."),
    (r"\b(?:canned |home[- ]canned )?tomatoes?\b[^?]*\b(?:separated|separating|floating|float)\b",
     "Canned tomatoes separating (the fruit floats, the juice sits at the bottom): it's the enzymes in raw-packed or "
     "overripe tomatoes, not spoilage, and they're safe if they sealed. Heating them before packing (a hot pack) or "
     "using paste tomatoes keeps them together; just stir the jar when you open it."),
    (r"\b(?:canning )?lids?\b[^?]*\b(?:buckled|buckling|bent|warped)\b",
     "Buckled canning lids: the bands were screwed on too tight, so air couldn't vent while processing. Turn bands only "
     "fingertip tight. A buckled lid often hasn't really sealed: check it, and refrigerate and eat any jar that "
     "didn't, or reprocess within 24 hours with a new lid."),
    (r"\b(?:liquid|juice|brine|syrup)\b[^?]*\b(?:missing|lost|low|siphon\w*)\b[^?]*\bjars?\b|\bjars?\b[^?]*\b(?:lost|losing) (?:liquid|juice|brine)\b",
     "Jars losing liquid (siphoning): usually from a sudden pressure or temperature change at the end, too little "
     "headspace, or air left in. Sealed jars are safe even half full, though the food above the liquid may darken: eat "
     "those first. Next time let the canner cool down on its own and wait 5 to 10 minutes before lifting jars out."),
    (r"\bjelly\b[^?]*\b(?:cloudy|murky|hazy)\b",
     "Cloudy jelly: the juice was squeezed through the bag (let it drip on its own), the fruit was underripe, or it "
     "set too fast while being poured. Skim foam off before ladling and pour quickly. It's safe, just not clear."),
    (r"\bjars?\b[^?]*\bwhite (?:film|residue|haze|stuff) on the outside\b|\bwhite (?:film|residue)\b[^?]*\bon (?:the )?(?:outside of )?(?:the |my )?jars?\b",
     "White film on the outside of jars: minerals from hard water in the canner. It's harmless: wipe them with a cloth "
     "dipped in vinegar. A splash of vinegar in the canner water next time stops it. A white film inside a jar of "
     "food that wasn't there before is a different thing: check the seal and the smell, and toss it if in doubt."),
    (r"\bbread\b[^?]*\b(?:gummy|doughy|raw|wet) (?:in the |inside|in the center|in the middle)\b|\bbread\b[^?]*\b(?:gummy|doughy)\b",
     "Gummy bread in the middle: underbaked, or cut while hot. Bake until it's 190 to 200 F inside (an instant-read "
     "thermometer; it sounds hollow when tapped on the bottom), and let it cool at least an hour before slicing, "
     "since it keeps cooking as it cools. Too much water or too little rise does it too."),
    (r"\bbread\b[^?]*\bcrust\b[^?]*\b(?:too )?(?:hard|thick|tough)\b|\b(?:softer|soft) (?:bread )?crust\b",
     "A bread crust too hard: brush the top with melted butter or milk as it comes out, cool it under a towel, or "
     "store it in a bag once cool. Bake at a slightly lower heat, and leave out the steam pan (steam makes a crisp, "
     "thick crust). Milk or a spoon of butter in the dough softens it."),
    (r"\bcheese\b[^?]*\b(?:didn'?t|won'?t|wouldn'?t|did not|not) (?:curdle|set|form a curd|make a curd)\b|\b(?:milk|curd)\b[^?]*\bwon'?t (?:curdle|set)\b",
     "Cheese milk that won't curdle: ultra-pasteurized milk (UHT, often store organic) won't make a curd, so use plain "
     "pasteurized or raw milk; add calcium chloride to store milk (about 1/4 tsp per gallon, diluted); check the milk "
     "was at the recipe's temperature and the rennet is fresh and wasn't mixed with chlorinated water. Wait the full "
     "set time before you stir."),
    (r"\b(?:need|have to use|require)\b[^?]*\bpressure canner\b[^?]*\b(?:green |snap |string )?beans\b|\b(?:green |snap |string )?beans\b[^?]*\bneed\b[^?]*\bpressure canner\b",
     "Green beans: yes, a pressure canner only. They're low-acid, and a water bath never gets hot enough to "
     "kill the botulism spores. Pints 20 minutes, quarts 25, at 10 lb on a weighted gauge (11 on a dial) up to "
     "1,000 ft, more above (USDA). Tell me your elevation for yours."),
    (r"\bwhat(?:'s| is) headspace\b|\bheadspace\b[^?]*\bmean\w*\b",
     "Headspace is the gap left between the top of the food (or its liquid) and the jar's rim. Too little and "
     "food boils out under the lid and it won't seal; too much and the air left darkens the food and it may not"
     " seal either. The usual: jams and jellies 1/4 in, fruit, tomatoes and pickles 1/2 in, pressure-canned "
     "vegetables and meat 1 in, as the tested recipe says."),
    (r"\bwhy\b[^?]*\bjars?\b[^?]*\b(?:break|broke|crack\w*|shatter\w*)\b|\bjars?\b[^?]*\b(?:broke|cracked|shattered)\b[^?]*\bcanner\b",
     "Jars breaking in the canner: usually a sudden temperature change (a hot jar into cold water, or a cold "
     "jar into boiling water: keep jars hot and the water near their temperature), no rack under them, a nick "
     "or crack in the jar, old commercial jars (mayonnaise jars) that aren't made for it, or lids screwed down "
     "too tight. Check each jar's rim and body before filling."),
    (r"\b(?:lemon juice|citric acid|acid)\b[^?]*\b(?:canned |canning )?tomato\w*\b|\btomato\w*\b[^?]*\b(?:lemon juice|citric acid)\b",
     "Lemon juice in canned tomatoes: yes, always, even in a pressure canner: tomatoes can sit right at the "
     "edge of safe acidity. 1 tablespoon of bottled lemon juice per pint, 2 per quart (or 1/4 and 1/2 teaspoon "
     "of citric acid), in the jar before the tomatoes. Bottled, not fresh, because its acidity is reliable "
     "(USDA)."),
    (r"\bdoubl\w*\b[^?]*\b(?:jam|jelly|preserves)\b|\b(?:jam|jelly)\b[^?]*\bdoubl\w*\b",
     "Doubling a jam recipe: no, not with a cooked pectin jam or jelly: a bigger batch heats unevenly and often"
     " won't set. Make two batches one after the other. Long-cooked jams without added pectin are a little more"
     " forgiving, but single batches still set best."),
    (r"\bwhat(?:'s| is) pectin\b|\bpectin\b[^?]*\b(?:what|how)\b",
     "Pectin is a natural fiber in fruit that sets into a gel when cooked with the right amounts of sugar and "
     "acid: that's what makes jam set. Apples, citrus, cranberries and currants have plenty; strawberries, "
     "peaches and cherries little, so recipes add it, powdered or liquid (not interchangeable). Low- or no-"
     "sugar pectin is made for jams with less sugar."),
    (r"\btable salt\b[^?]*\b(?:pickl\w*|can\w*)\b|\b(?:pickl\w*)\b[^?]*\btable salt\b",
     "Table salt for pickling: no: its iodine can darken pickles and its anti-caking agents cloud the brine. "
     "Use canning and pickling salt (pure salt). Kosher salt works only if it has no additives, and since its "
     "grains are bigger, measure it by weight, not by the spoon."),
    (r"\bwhat\b[^?]*\bvinegar\b[^?]*\bpickl\w*\b|\bvinegar\b[^?]*\bfor pickl\w*\b|\bpickl\w*\b[^?]*\bwhich vinegar\b",
     "Vinegar for pickling: any with 5% acidity (it says on the label): white distilled for a clear, sharp "
     "pickle, cider vinegar for a milder one that darkens light foods. Never cut the vinegar or use homemade "
     "vinegar of unknown strength in a tested recipe: the acid is what keeps it safe."),
    (r"\b(?:how|do|should|have to|need to)\b[^?]*\bsteriliz\w*\b[^?]*\bjars?\b|\bjars?\b[^?]*\bsteriliz\w*\b",
     "Sterilizing jars: only needed when the jars are processed for less than 10 minutes (jams and jellies at "
     "low altitude): boil them 10 minutes, plus a minute for every 1,000 ft. For anything processed 10 minutes "
     "or more, or pressure canned, wash them in hot soapy water and keep them hot until filling: the processing"
     " sterilizes them. Lids just get washed."),
    (r"\bstack\w*\b[^?]*\bjars?\b[^?]*\bcanner\b|\btwo layers\b[^?]*\b(?:jars?|canner)\b",
     "Stacking jars: in a pressure canner, yes, two layers if it's tall enough and the recipe allows, with a "
     "rack between the layers and the jars staggered so steam moves around them. In a water bath canner, only "
     "if the top layer will still be covered by 1 in of water, so usually one layer."),
    (r"\bhow long\b[^?]*\b(?:jars?|canned)\b[^?]*\b(?:sit|cool|rest|before moving)\b|\bwhen\b[^?]*\bmove\b[^?]*\bjars?\b",
     "After canning, leave the jars undisturbed for 12 to 24 hours on a towel, out of drafts, a little space "
     "between them. Don't press the lids or tighten the rings while they cool. Then check every seal, take off "
     "the rings, wipe the jars, label and date them, and store them cool and dark."),
    (r"\b(?:liquid|water|juice|brine)\b[^?]*\b(?:leak\w*|lost|out of|siphon\w*)\b[^?]*\bjars?\b|\bsiphon\w*\b|\bjars?\b[^?]*\blos[et]\w* "
     r"(?:(?:their|the|its|some|all) )?(?:liquid|water|juice|brine)\b",  # jars losing liquid: sweep 409
     "Liquid lost from jars (siphoning): from fast temperature or pressure changes: letting a pressure canner's"
     " pressure drop too fast, opening it early, or pulling jars straight out of a water bath (turn off the "
     "heat and wait 5 minutes first). Air bubbles left in and too little headspace add to it. A jar that still "
     "sealed is safe; food above the liquid may darken, so use those first."),
    (r"^(?![^?]*\bfreez\w*\b)[^?]*(?:\bcan (?:i|we|you) can\b[^?]*\bsoups?\b|\bcan\w*\b[^?]*\b(?:homemade |vegetable |chicken )?soups?\b|"
     r"\bsoups?\b[^?]*\bcan\w*\b)",  # freezing is its own row: sweep 459
     "Canning soup: yes, in a pressure canner only. Vegetables, dried beans or peas, meat and broth can go in; "
     "no flour, cream, milk, rice, pasta, noodles or other thickeners (add them when you heat it to eat). Fill "
     "jars halfway with the solids, top with broth to 1 in headspace. Pints 60 minutes, quarts 75 (100 with "
     "seafood), at your altitude's pressure (USDA)."),
    (r"\bhow\b[^?]*\bcan\b(?! (?:i|you|we|it|they|cooked|raw|leftovers?|they) (?:stay|last|keep|be)\b)(?! (?:stay|last|keep|"
     r"be|sit)\b)[^?]*\b(?:chicken|poultry|turkey)\b(?![^?]*\b(?:stay|last|keep|sit)\b)|\bcanning (?:chicken|poultry|turkey)\b",
     "Canning chicken: in a pressure canner only. Raw or hot pack, with or without bones, no water needed for "
     "raw pack (it makes its own juice), salt optional, 1 1/4 in headspace. Boneless: pints 75 minutes, quarts "
     "90; bone-in: pints 65, quarts 75, at 10 lb on a weighted gauge (11 on a dial) up to 1,000 ft, more above "
     "(USDA). Tell me your elevation for yours."),
    (r"\b(?:make|keep|get)\b[^?]*\bpickles?\b[^?]*\b(?:crunchy|crisp\w*)\b|\b(?:crunchy|crisp) pickles?\b",
     "Crunchy pickles: small, fresh cucumbers picked within a day; cut 1/16 in off the blossom end (it holds a "
     "softening enzyme); soak them in ice water 4 to 5 hours first; add calcium chloride (Pickle Crisp) or a "
     "few grape, oak or horseradish leaves; and don't overprocess. The tested low-temperature method (a water "
     "bath held at 180 to 185 F for 30 minutes) keeps them crisper."),
)


FOOD_SAFE = (  # a food safety sweep (2026-12-14): what's still safe to eat, checked before everything (USDA and FDA);
    # bread kept from going stale (a mixed sweep, 2026-12-14); honey kept (a third mixed sweep); a canner's lid that won't
    # open, sourdough too sour (a sixth); crumbly cheese, butter that won't come (a seventh); tough meat (an eighth);
    # food going bad said as it is (a thirteenth, 2026-12-14), botulism's signs first
    # a thirty-eighth mixed sweep (2026-12-14): food kept and stored, its troubles said as they are (USDA guidance)
    # a seventy-ninth mixed day (2026-12-15): home dairy, said as it is
    # an eighty-first mixed day (2026-12-15): butchering and processing meat, said as it is
    (r"^(?![^?]*\b(?:steak|roast|beef|pork|brisket|venison)\b)[^?]*?\b(?:chicken|rooster|hen|turkey|duck)(?: meat)?\b[^?]*\b(?:is |was |are |came out )tough\b",
     "Tough chicken: a home-processed bird cooked before rigor passed (rest it 1 to 2 days in the fridge "
     "first), an older bird (a laying hen or a rooster past about 5 months wants slow, moist cooking: braise, "
     "stew or pressure-cook it), or overcooked white meat (take it off the heat at 165 F). Heritage breeds are "
     "firmer than Cornish Cross even young."),
    (r"^(?![^?]*\b(?:my|his|her|i|i'?m)\b)[^?]*?(?:\blivers?\b[^?]*\b(?:green|white|spots?|spotted|mottled|pale|lumps?|bumps?)\b|\b(?:green|white) (?:spots?|patch\w*)\b[^?]*\b(?:on|in) the liver\b)",
     "A green spot on a liver is usually bile from the gall bladder: cut that part off. White spots, a pale, "
     "mottled or swollen liver, or lumps on the organs are signs of disease (in chickens, often Marek's): don't"
     " eat that bird's organs, look the whole carcass over, and if anything else looks wrong, don't eat it. A "
     "healthy liver is deep red-brown and smooth."),
    (r"\b(?:cheese|wheel)\b[^?]*\bmold\w*\b[^?]*\b(?:rind|aging|ageing|cave)\b|\b(?:rind|aging cheese|cheese cave)\b[^?]*\bmold\w*\b",
     "Mold on the rind of a cheese you're aging is normal on a natural rind: wipe it off every few days with a "
     "cloth dipped in brine (a tablespoon of salt in a cup of water) or vinegar, and keep turning the cheese. "
     "Blue-green or white fuzz on a hard cheese is the usual kind. Mold that's black, pink, red or slimy, or "
     "that has gone into cracks inside the cheese, means cutting well away (an inch), and on a soft cheese, "
     "throwing it out. Waxing or vacuum-sealing a hard cheese once its rind is dry keeps mold off."),
    (r"\b(?:jars?|lids?)\b[^?]*\b(?:lost (?:its|their|the) seals?|came unsealed|unsealed on the shelf)\b",  # bulging and
     # popped lids stay the thirteenth and twenty-seventh sweeps' rows
     "A jar that lost its seal on the shelf: don't taste it or open it near food. A lid that's come loose or "
     "bulges after storing means something grew inside, and home-canned low-acid food (vegetables, meat, beans) can "
     "carry botulism, which you can't see or smell. Bag it, throw it out in the trash, and wash anything it leaked "
     "on with bleach solution (1/4 cup bleach to 2 cups water). A jar that didn't seal within a day of canning is "
     "different: reprocess it or refrigerate it."),
    (r"\b(?:freezer|fridge|refrigerator)\b[^?]*\b(?:lost power|went off|was off|stopped working|died|unplugged|"
     r"is (?:off|warm|thawing))\b|\bpower (?:went|was|is) out\b[^?]*\b(?:freezer|fridge|food)\b",
     "A freezer without power: keep the door shut. A full freezer holds about 48 hours, a half-full one about 24. "
     "Food that still has ice crystals or is at 40 F or below can be refrozen (some texture lost). Meat, fish, "
     "milk, cooked food and anything that's been above 40 F for over 2 hours goes. A fridge keeps food about 4 hours "
     "shut. Use a thermometer, never taste to check. When in doubt, throw it out."),
    (r"\beggs?\b[^?]*\b(?:float\w*|stands? up)\b(?![^?]*\b(?:canned|tomatoes)\b)",
     "An egg that floats: it's older, since the air cell grows as it ages, not necessarily bad. Sinks and lies "
     "flat: fresh. Stands up: older, best hard-boiled or baked. Floats: crack it into a separate bowl and smell it. "
     "Any sulfur smell or odd color, throw it out. Cracked or slimy shells go too. Store eggs in the fridge, pointy "
     "end down."),
    (r"\b(?:oil|olive oil|nuts?|walnuts?|pecans?|crackers?|chips?|flour|whole wheat|cornmeal)\b[^?]*\b(?:smells? "
     r"(?:off|rancid|bad|funny|like paint|stale)|tastes? (?:rancid|off|bitter|stale)|(?:is|are|went|gone) rancid)\b",
     "Rancid oil, nuts or flour: a smell like paint, crayons or old nuts, and a bitter taste. It won't make you sick "
     "quickly but tastes bad and isn't good for you: throw it out. Keep oils cool and dark, sealed, and buy what you "
     "use in a few months. Whole grain flour, nuts and cornmeal keep months longer in the fridge or freezer; white "
     "flour keeps about a year in the pantry."),
    (r"\b(?:onions?|shallots?)\b[^?]*\bsprout\w*\b(?![^?]*\b(?:garden|bed|planted|ground)\b)",
     "Sprouting onions: still fine to eat, though softer and milder, the green shoot is edible like a scallion. "
     "Cut away any soft or moldy part. They sprout from warmth, light and moisture: keep them cool, dark, dry and "
     "airy (a mesh bag, never plastic), away from potatoes, which make each other spoil. Or plant a sprouted one for "
     "green onions."),
    (r"^(?![^?]*\b(?:yet|enough|boil\w*|cook\w*|bak\w*|done|fork|mash\w*|roast\w*)\b)[^?]*\bpotato(?:es)?\b[^?]*\b(?:soft|squishy|wrinkl\w*|shrivel\w*|rubbery)\b",
     "Soft potatoes: a little soft and wrinkled from losing water is still fine to cook. Throw them out if mushy, "
     "wet, smelly or moldy, and cut away green parts and sprouts (they hold solanine; very green ones go). Store in "
     "the dark at 45 to 50 F with some humidity, in a paper or burlap bag, never in the fridge (it turns their "
     "starch to sugar) or next to onions."),
    (r"^(?![^?]*\b(?:yet|enough|boil\w*|cook\w*|bak\w*|done|fork|mash\w*|roast\w*)\b)[^?]*\b(?:apples?|pears?)\b[^?]*\b(?:going soft|soft|mealy|wrinkl\w*|shrivel\w*)\b",
     "Apples going soft: they keep best cold, about 32 to 40 F, in the fridge's crisper or a cold cellar, in a "
     "perforated bag. Keep them away from other produce, since the ethylene they give off ripens it, and sort out "
     "any bruised one: one bad apple really does spoil the rest. Soft ones: applesauce, apple butter, pie or "
     "baking."),
    (r"^(?![^?]*\b(?:garden|plants?|growing|in the ground|bed|seedlings?)\b)[^?]*\b(?:carrots?|celery|lettuce|herbs?|parsley|cilantro|basil|greens|kale|radishes?|asparagus|broccoli)\b[^?]*\b"
     r"(?:limp|wilt\w*|floppy|rubbery|bendy)\b(?![^?]*\b(?:garden|plants?|growing|in the ground|bed)\b)",
     "Limp vegetables: they've lost water, not gone bad. Trim the ends and stand them in ice water 20 to 30 minutes "
     "(carrots and celery an hour or two) and they crisp back up. Keep greens wrapped in a damp towel in a bag, "
     "carrots and celery in water in the fridge. Herbs like parsley and cilantro go stem-down in a glass of water "
     "with a bag over them in the fridge; basil the same, on the counter."),
    (r"\b(?:winter )?squash\b[^?]*\b(?:rott\w*|soft spots?|moldy|mold)\b[^?]*\b(?:storage|stored|basement|cellar|pantry)\b|"
     r"\b(?:stored|storage) (?:squash|pumpkins?)\b[^?]*\b(?:rott\w*|soft)\b|"
     r"\b(?:pumpkins?|winter squash)\b[^?]*\b(?:getting soft|going soft|gone soft|has (?:soft )?spots|have (?:soft )?spots)\b",
     "Squash rotting in storage: cure it first (10 days at 80 to 85 F after picking, acorn squash excepted), keep "
     "about an inch of stem on, and store at 50 to 55 F, dry, not touching, never on concrete. Wipe the skins with "
     "dilute bleach (1 part to 10) before storing. Check weekly: use any with a soft spot right away, cutting it out "
     "well past the spot, and throw out moldy or leaking ones."),
    (r"\b(?:dried |dry )?beans\b[^?]*\b(?:old|years? old|ancient|expired|won'?t cook|never soften)\b",
     "Old dried beans: they don't spoil, but after about 1 to 2 years they lose moisture and may never soften. "
     "Soak them overnight with a teaspoon of baking soda per quart (helps them soften), then simmer longer, or "
     "pressure cook them. Still hard after hours: grind them into bean flour, or use them as pie weights. Store "
     "beans airtight, cool and dark."),
    (r"\bbananas?\b[^?]*\b(?:ripening too fast|ripen too fast|going brown|turning brown|overripe|spotty)\b",
     "Bananas ripening too fast: separate them from the bunch, wrap the stems in plastic wrap, keep them away from "
     "other fruit, and once ripe put them in the fridge (the skin goes dark, the inside stays good for days). "
     "Overripe ones: peel and freeze them for smoothies or banana bread, which is better with brown bananas."),
    (r"\b(?:dehydrated|dried) (?:food|fruit|apples?|jerky|vegetables?)\b[^?]*\b(?:chewy|leathery|sticky|soft|moist|bendy)\b",
     "Chewy dehydrated food: it isn't dry enough to keep. Fruit should be leathery with no moisture squeezed from "
     "it, vegetables brittle, jerky bendy but cracking. Put it back in at 125 to 135 F until it is. Then condition "
     "it: loosely in a jar for a week, shaken daily; any moisture on the glass means more drying. Store airtight, "
     "cool and dark."),
    (r"\b(?:coffee|coffee beans)\b[^?]*\b(?:stale|tastes? flat|lost (?:its )?flavor|old)\b",
     "Stale coffee: whole beans stay fresh about 2 to 4 weeks after roasting, ground coffee about 1 to 2 weeks once "
     "opened. Keep it airtight, dark and at room temperature (the fridge adds moisture and odors); freeze only "
     "extra sealed bags. Grind just before brewing. Stale coffee is safe: use it for cold brew or in baking."),
    (r"\b(?:canned|canning|home ?canned|jar|jars|can|lid|lids)\b[^?]*\b(?:bulg\w*|swollen|swelling|popped up|domed|"
     r"spurt\w*|leaking|foamy|fizz\w*|spoiled|cloudy|smells? (?:off|bad|funny|sour|wrong))\b|\b(?:bulging|swollen) "
     r"(?:can|cans|jar|jars|lid|lids)\b",
     "A bulging lid, a seal that popped up, spurting liquid, foam or an off smell in a home-canned jar can be "
     "botulism, which you can't always see or smell. Don't taste it, not even a little. Put the jar, lid and all, "
     "in a heavy garbage bag, sealed, in the trash out of reach of people and animals. If it leaked or opened, "
     "wear gloves, wipe it up with a bleach solution (1 part bleach to 5 parts water) left on 30 minutes, and wash "
     "your hands. If anyone ate from it: double vision, drooping eyelids or trouble swallowing is an emergency."),
    (r"\b(?:venison|deer meat|deer|elk|moose)\b[^?]*\b(?:gamey|gamy|tastes? (?:wild|strong|livery)|smells? (?:gamey|strong))\b",
     "Gamey venison is mostly the fat and the silver skin: trim every bit off, since deer fat tastes strong. Soak the "
     "meat overnight in the fridge in buttermilk or salted water, cook steaks only to medium-rare, and braise the "
     "tough cuts low and slow. Gamey from the start often means it wasn't cooled fast in the field: next deer, gut "
     "it quickly and get the hide off and the carcass cold within hours."),
    (r"\bhoney\b[^?]*\b(?:crystalli[sz]\w*|hard|grainy|solid|sugared|set up)\b",
     "Crystallized honey is still good: it's natural, and raw honey does it fastest. Set the jar in a pot of warm "
     "water (not over about 110 F, to keep it raw) and stir now and then until it's clear; a glass jar, never the "
     "microwave in plastic. Or spread it as creamed honey."),
    (r"\b(?:meat|chicken|pork|beef|steak|fish|turkey|ground beef|hamburger|deli meat)\b[^?]*\b(?:slimy|sticky|tacky|smells? "
     r"(?:off|bad|sour|funny)|turned (?:gray|grey|green))\b",
     "Slimy, sticky or sour-smelling meat has spoiled: throw it out, even before its date, and don't rinse or cook "
     "it to save it (cooking doesn't undo the toxins). Gray on the inside of ground beef is only air missing it and "
     "is fine; slime or a sour smell is not."),
    (r"\b(?:chicken|turkey|poultry|pork)\b[^?]*\b(?:is |was |looks? |still )?pink (?:inside|in the middle|near the bone)\b",
     "Pink chicken isn't the test, the thermometer is: 165 F in the thickest part, not touching bone, and it's done "
     "even if a little pink near the bone (young birds do that). Under 165 F, back in until it gets there. Pork is "
     "done at 145 F with a 3 minute rest, and pink is normal then."),
    (r"\bmilk\b[^?]*\b(?:smells? (?:sour|off|bad|funny)|tastes? (?:sour|off)|curdled|chunky|lumpy)\b",
     "Milk that smells sour or has lumps has gone off: pour it out. Pasteurized milk that's only just turned is "
     "safe to bake with (pancakes, biscuits) if it smells sour but not rotten. Raw milk that's soured is clabber, "
     "not spoiled, if it was kept clean and cold. Keep milk at the back of the fridge, not in the door."),
    (r"\b(?:jam|jelly|jams|jellies|preserves|syrup)\b[^?]*\bmold\w*\b|\bmold\w*\b[^?]*\b(?:jam|jelly|preserves)\b",
     "Mold on jam or jelly: throw out the whole jar. Scooping the mold off isn't safe anymore: molds can make toxins "
     "that spread through soft, wet food (USDA). Next time, process jars in a water bath, and keep an open jar in "
     "the fridge and use a clean spoon each time."),
    (r"\bsourdough\b[^?]*\b(?:pink|orange|red)\b",
     "Pink, orange or red streaks in a sourdough starter are bacteria, not yeast: throw it all out, jar too or wash "
     "the jar well, and start fresh (or from a dried backup). Gray liquid on top (hooch) is only hunger: stir it in "
     "or pour it off and feed it. Fuzzy mold also means start over."),
    (r"\b(?:sauerkraut|kraut|kimchi)\b[^?]*\b(?:white film|film|scum|kahm|fuzz\w*|mold\w*)\b",
     "On a ferment: a flat white film on top is kahm yeast, harmless: skim it off, and keep the vegetables under the "
     "brine. Fuzzy mold (raised, blue, green, black or pink) means throw the batch out. Slimy or mushy, or a rotten "
     "smell, too: it got too warm or too little salt (about 2 percent of the weight). Sour and crunchy is right."),
    (r"\bpressure canner\b[^?]*\b(?:gauge (?:isn'?t|not|won'?t) (?:moving|rising|going up)|hissing|steam (?:leaking|"
     r"coming) (?:from|out of|around) the lid|leak\w*|won'?t (?:build|come up to) pressure)\b"
     r"|\bcanner\b[^?]*\b(?:won'?t|will not|isn'?t|doesn'?t) (?:build|come up to|reach|get up to|coming up to) pressure\b",
     "A pressure canner not coming up to pressure or hissing from the lid: turn off the heat, let it come down on "
     "its own, and don't open it with pressure in it. Then check the gasket (dry, cracked or stretched: replace it), "
     "that the lid is locked the right way, and the vent pipe is clear. Vent steam 10 minutes before putting the "
     "weight on. Jars that lost pressure in the middle of the time get reprocessed within 24 hours, or put in the fridge."),
    (r"^(?![^?]*\b(?:venison|deer|elk|pie|crust)\b)[^?]*?(?:\b(?:meat|steak|roast|beef|pork|chicken)\b[^?]*\b(?:is |was |came out |turned out )?(?:tough|chewy)\b"
     r"|\b(?:tender\w*|make)\b[^?]*\btough (?:meat|cuts?|steaks?)\b)",
     "Tough meat, by the cut: tender cuts (steaks, chops, breasts) go tough when overcooked, so pull them at the "
     "safe temperature with a thermometer and rest them 5 to 10 minutes. Working cuts (chuck, shoulder, brisket, "
     "shanks, an old hen) need the opposite: low and slow, braised or stewed covered with liquid at a bare simmer "
     "for hours until it pulls apart; in between they're tough. Slice across the grain, thin. A marinade with some "
     "acid, salting a day ahead, or a pressure cooker helps a tough cut; letting meat age a few days does too."),
    (r"\b(?:cheese|cheddar|curds?)\b[^?]*\b(?:too )?(?:crumbly|crumbles|dry and crumbly)\b",
     "Crumbly homemade cheese, the usual causes: too much acid before pressing (the culture left too long or too "
     "warm, so the curd dries and breaks), curds cut too small or cooked too hot or too long, too much salt, or too "
     "little pressing weight. Next time: shorten the ripening, cut the curd to the size the recipe says, heat slowly "
     "(about 2 degrees every 5 minutes), and press at the full weight. A crumbly one is still good to eat: crumble it "
     "on salads or melt it."),
    (r"\bbutter\b[^?]*\b(?:won'?t|doesn'?t|will not|isn'?t|not) (?:come|come together|form|separate|turn)\b"
     r"|\bcream\b[^?]*\bwon'?t (?:turn (?:in)?to|become) butter\b",
     "Butter that won't come: the cream's temperature is the usual cause. About 55 to 60 F is right; too cold and it "
     "only whips, too warm and it turns greasy and won't gather (set the jar in cool water for a while). Fill the jar "
     "or churn no more than half full so it can slosh, and keep going: it often stays whipped cream for a long time, "
     "then breaks into grains all at once. Cream from a cow late in her milking, or very fresh cream, can take much "
     "longer; letting it ripen a day at cool room temperature helps."),
    (r"\b(?:pressure )?canner'?s?\b[^?]*\blid\b[^?]*\b(?:won'?t|doesn'?t|will not|can'?t)\b[^?]*\b(?:open|come off|budge|turn)\b"
     r"|\b(?:stuck|jammed)\b[^?]*\bcanner\b[^?]*\blid\b|\bcanner\b[^?]*\blid\b[^?]*\bstuck\b",
     "A pressure canner lid that won't open: never force it, there may still be pressure inside. Turn the heat off "
     "and let it cool on its own until the gauge reads zero and the air vent or lock has dropped, then wait 10 more "
     "minutes, take the weight off, and try again. Still stuck: a vacuum has formed as it cooled, so lift the weight "
     "or open the petcock to let air in and it'll turn. Never cool it with water or a cold cloth (it spoils the jars "
     "and can warp the canner), and if a lid often sticks, a thin film of cooking oil on its gasket helps."),
    (r"\bsourdough\b[^?]*\b(?:too (?:sour|tangy|acidic)|less sour|sourer)\b|\b(?:less|more) sour\b[^?]*\bsourdough\b",
     "Sourdough too sour: use the starter at its peak (doubled and domed, 4 to 8 hours after feeding), not after it "
     "falls; feed it more often and at a bigger ratio (1 part starter to 5 of flour and water); keep it and the dough "
     "warmer (75 to 80 F favors the yeast, cooler favors the acid), use less starter in the dough, and skip the long "
     "cold rise in the fridge, which is what builds the tang. Whole wheat and rye make it sourer, so lean on white "
     "flour. For more sour, do the opposite."),
    (r"\b(?:stor\w*|keep\w*)\b[^?]*\bhoney\b(?![^?]*\b(?:bees?|hives?|supers?)\b)|\bhoney\b[^?]*\b(?:go bad|expire|crystalli\w*|shelf life)\b",
     "Storing honey: tightly closed, at room temperature, out of the sun; never the fridge, which crystallizes it "
     "faster. Sealed, it keeps for years. Crystallized honey isn't spoiled: set the jar in warm water (under about "
     "110 F) and stir until it clears; never the microwave. Keep water out, since damp honey can ferment. Never give "
     "honey to a baby under 1 year old (botulism)."),
    (r"\bbread\b[^?]*\b(?:stale|fresh(?:er)?|going hard|dry(?:ing)? out)\b",
     "Keeping bread from going stale: at room temperature in a bread box, a paper bag or a cloth bag, cut side down "
     "on the board; plastic keeps it soft but softens the crust and molds sooner. Never the fridge: it goes stale "
     "fastest there. What you won't eat in 2 or 3 days, slice and freeze, and toast it from frozen. Gone a little "
     "stale: a few minutes in a hot oven with a splash of water brings it back, or make croutons or crumbs."),
    (r"\bdanger zone\b",
     "The danger zone for food is 40 to 140 F, where bacteria double in as little as 20 minutes. Keep cold food at 40 "
     "F or below and hot food at 140 F or above; perishable food shouldn't sit in between more than 2 hours, or 1 "
     "hour above 90 F (a hot car, a summer picnic). Past that, throw it out: reheating doesn't undo the toxins some "
     "bacteria leave."),
    (r"\b(?:milk|mayo\w*|mayonnaise|cream|yogurt)\b[^?]*\b(?:sit|sat|left|stay|be) out\b|\b(?:left|sat|sitting) out\b[^?]*\b(?:milk|mayo\w*)\b",
     "Milk, mayonnaise and other perishables out of the fridge: 2 hours at room temperature, 1 hour above 90 F, then "
     "throw them out. A jar of store-bought mayonnaise is acidic and not the usual culprit, but salads and sandwiches "
     "made with it are, so they go by the same 2 hours."),
    (r"\bmold\w*\b[^?]*\bcheese\b|\bcheese\b[^?]*\bmold\w*\b",
     "Mold on cheese: hard and semi-hard cheese (cheddar, Swiss, Parmesan) is fine with the mold cut away, at least 1 "
     "inch around and below it, keeping the knife out of the mold. Soft cheese (cottage, cream, ricotta, brie) and "
     "shredded or sliced cheese go in the trash, since mold spreads through them unseen. Cheese made with mold (blue, "
     "brie's rind) is meant to have its own."),
    (r"^(?![^?]*\b(?:stor\w*|keep\w*|prevent\w*|stop\w*|doesn'?t|won'?t|from)\b)[^?]*?(?:\bmold\w*\b[^?]*\b(?:bread|loaf|buns?|rolls?)\b|\b(?:bread|loaf)\b[^?]*\bmold\w*\b)",
     "Moldy bread: throw out the whole loaf, not just the spot. Bread is soft and porous, so the mold's roots reach "
     "well past what you can see, and some molds make toxins. Don't sniff it, either (the spores bother the lungs). "
     "Kept in the freezer, bread doesn't mold."),
    (r"\b(?:raw|uncooked)\b[^?]*\b(?:cookie )?dough\b|\b(?:cookie|cake|brownie) (?:dough|batter)\b[^?]*\b(?:safe|eat|raw)\b",
     "Raw cookie dough isn't safe to eat: raw flour can carry E. coli (it's never cooked before it reaches you) and "
     "raw eggs can carry salmonella. Dough meant for eating raw uses heat-treated flour (bake it on a sheet to 160 F, "
     "or buy it) and pasteurized eggs or none."),
    (r"\b(?:meat|beef|pork|chicken|steak|hamburger|ground beef)\b[^?]*\b(?:gone bad|go(?:ne)? off|spoiled|is bad|still good)\b"
     r"|\bhow (?:do|can) (?:i|you) (?:tell|know)\b[^?]*\b(?:meat|chicken|beef|pork)\b[^?]*\b(?:bad|spoiled|off)\b",
     "Meat gone bad: a sour or rotten smell, a slimy or sticky feel, and dull gray, green or brown patches on the "
     "outside. Ground beef going gray inside is only no air and is fine; the outside turning is what counts. Go by "
     "how long and how cold it's been kept too: raw ground meat and poultry 1 to 2 days in the fridge, steaks and "
     "roasts 3 to 5. Some bacteria that make you sick don't smell, so when in doubt, throw it out."),
    (r"\b(?:cool|chill)\w*\b[^?]*\b(?:big|large|huge|whole) (?:pot|batch|pan)\b|\b(?:pot|batch) of (?:soup|stew|chili|stock|beans)\b[^?]*\b(?:cool|chill)\w*\b",
     "Cooling a big pot quickly: split it into shallow containers (2 inches deep or less), or set the pot in a sink "
     "of ice water and stir it, then into the fridge uncovered until cold. The rule is from 140 F to 70 F within 2 "
     "hours and on to 40 F within 4 more; a big hot pot straight in the fridge stays warm in the middle for hours, "
     "and leaving it out overnight to cool is how soup grows bacteria."),
    (r"\bpotato\w*\b[^?]*\b(?:green|sprout\w*)\b|^(?![^?]*\b(?:chickens?|hens?|pigs?|goats?|dogs?|feed)\b)[^?]*\bgreen potato(?:es)?\b",
     # "can I eat green potatoes": sweep 426
     "Green potatoes: the green comes with solanine, which is bitter and can upset your stomach. Peel and cut away "
     "all the green and any sprouts or eyes generously, and the rest is fine. A potato green all through or that "
     "tastes bitter goes out. Store them dark to keep them from greening."),
    (r"\bsprout\w*\b[^?]*\bgarlic\b|\bgarlic\b[^?]*\bsprout\w*\b",
     "Sprouted garlic is safe to eat. The green shoot tastes bitter, so cut the clove in half and pull it out; the "
     "clove itself is fine as long as it's firm. Soft, shriveled or moldy cloves go out. Or plant them: each sprouted "
     "clove grows a head."),
    (r"\bwash\w*\b[^?]*\b(?:vegetables|veggies|produce|fruits?)\b",
     "Washing produce: under cool running water, rubbing it with your hands, and a clean brush for firm skins "
     "(potatoes, melons, carrots), even ones you'll peel, since the knife carries dirt in. No soap or bleach (the "
     "skin soaks it up), and produce washes aren't needed. Pull off the outer leaves of lettuce and cabbage, wash "
     "just before eating rather than before storing, and dry with a clean towel."),
    (r"\bwash\w*\b[^?]*\braw (?:chicken|poultry|turkey|meat)\b|\braw (?:chicken|poultry|turkey|meat)\b[^?]*\bwash\w*\b",
     "Don't wash raw chicken or other meat: the splashing spreads its bacteria around the sink and counter, and "
     "cooking it to 165 F is what kills them. Pat it dry with a paper towel if you want a crisp skin, then wash your "
     "hands, and clean the sink and anything it touched."),
    (r"\b(?:rare|pink|medium[- ]rare)\b[^?]*\b(?:venison|deer|elk|moose|game)\b|\b(?:venison|deer|elk)\b[^?]*\b(?:rare|pink|medium[- ]rare)\b",
     "Rare venison: the USDA's safe temperature for whole cuts of venison is 145 F with a 3-minute rest (medium), and "
     "160 F for ground venison; rare, about 125 to 130 F, is below it. Many hunters eat it rare, and the risk comes "
     "from the field dressing and from parasites like toxoplasma, which freezing first lowers but doesn't remove. "
     "Where chronic wasting disease is found, have the deer tested and never eat one that tests positive: cooking "
     "doesn't destroy it."),
    (r"\bhome ?made bread\b[^?]*\b(?:last|keep|good)\b|\bhow long\b[^?]*\bhome ?made bread\b",
     "Homemade bread keeps 2 to 3 days at room temperature, wrapped in a cloth or paper bag (plastic softens the "
     "crust and molds it sooner). The fridge makes it stale faster. For longer, slice it once it's cool and freeze it "
     "in a bag, up to about 3 months; toast slices straight from frozen."),
    (r"\beggs?\b[^?]*\b(?:past|after) (?:the )?(?:expiration|expiry|sell[- ]by|best[- ]by|date)\b",
     "Eggs past the date on the carton: kept in the fridge, they're good about 3 to 5 weeks from when you bought them "
     "(USDA); the carton's date is for quality. Crack each into a bowl first: an off smell or a strange color means "
     "out. The float test (old eggs float) shows age, not safety."),
)

EGGS = (  # an egg sweep (2026-12-13): eggs in the kitchen, checked first
    (r"\beggs?\b[^?]*\b(?:hot weather|heat|summer|warm weather)\b",
     "Eggs in hot weather: collect them at least twice a day, since a hot nest box ages them fast. Unwashed farm eggs "
     "keep a few weeks on the counter in a cool room, but over about 75 F put them in the fridge, and once washed or "
     "chilled they stay refrigerated (a cold egg left out sweats, which helps bacteria through the shell). Store "
     "them pointy end down, away from strong smells, and use the oldest first."),
    (r"\b(?:hard[- ]?boil\w*|boil\w*)\b[^?]*\beggs?\b[^?]*\bpeel\w*\b|\bpeel\w*\b[^?]*\b(?:hard[- ]?boiled |boiled |fresh )?eggs?\b",
     "Fresh eggs peel hard because the white sticks to the shell's membrane. Steam them instead of boiling: an inch "
     "of water at a full boil, eggs straight from the fridge in a steamer basket, lid on, 12 to 13 minutes for hard, "
     "then straight into ice water for 15 minutes. Or lower them into already-boiling water (never a cold start). Crack "
     "them all over and peel under running water, from the fat end. Week-old eggs peel easier still."),
    (r"\bhow (?:do|can|should) (?:i|we|you) freeze (?:fresh |raw |extra )?eggs\b",
     "Freezing eggs: out of the shell, never in it. Beat whole eggs just to blend with a pinch of salt (for savory) or "
     "1/2 tsp sugar a cup (for baking) so the yolks don't turn gummy, and freeze in muffin tins or ice cube trays (one "
     "egg is about 3 tbsp), then bag them, labeled. Whites freeze plain; yolks need the salt or sugar. Best within a "
     "year; thaw in the fridge and cook them thoroughly."),
    (r"\b(?:dehydrat\w*|dry|drying|powder\w*)\b[^?]*\beggs?\b|\begg powder\b|\bpowdered eggs\b",
     "Drying eggs at home: the USDA doesn't recommend drying raw eggs at home (it can't get them hot enough to kill "
     "salmonella). The safer home way is to cook them first: scramble them plain with no fat, dry the crumbles at 145 "
     "F until hard and brittle, grind, and keep in an airtight jar in the fridge or freezer, using within a few months. "
     "For long storage, store-bought powdered eggs keep years. Freezing (ask \"how do I freeze eggs?\") keeps far "
     "better."),
    (r"^(?![^?]*\b(?:lay\w*|hens?|chickens?|coop|nest\w*|freezing in)\b)[^?]*?\b(?:store|keep|preserv\w*)\b[^?]*\beggs?\b"
     r"[^?]*\b(?:long|long time|months|year|winter|long-term|long term)\b",  # laying, and eggs in the coop, are the hens'
     "Keeping eggs a long time: unwashed eggs in the fridge keep 3 months or more; washed ones about 5 weeks. "
     "Freezing, out of the shell, keeps them a year (ask \"how do I freeze eggs?\"). Water glassing in pickling lime "
     "is an old method many use for 8 to 12 months, but it isn't tested by the USDA: only clean, unwashed, uncracked "
     "eggs, and float-test before use. Oiling or mineral-oil coating and pickling are shorter-term, and pickled eggs "
     "stay in the fridge."),
    (r"\bduck eggs?\b",
     "Duck eggs: bigger (about 70 g against a large chicken egg's 50 g), with more yolk and a firmer white, and "
     "richer. Wonderful for baking (cakes rise higher, custards set richer): use 2 duck eggs for 3 chicken eggs, or "
     "weigh them. Great fried, scrambled and in pasta. The whites whip but take longer. Cook them firm like chicken "
     "eggs, and peel boiled ones after a long ice bath (they stick)."),
)


PRESERVING_TWO = (  # a hundred-and-twelfth mixed day (2026-12-16): preserving troubles said as they are; moldy
    # kombucha widened the scoby row in BREW instead
    (r"\bjerky\b[^?]*\b(?:is|got|has|went|turned) (?:a little |some )?(?:mou?ldy|mou?ld)\b|\bmou?ld (?:on|in) (?:the |my )?jerky\b",
     "Moldy jerky: throw out everything in that bag or jar; don't cut the mold off. It wasn't dry enough or sat "
     "in a humid spot. Next time heat the meat to 160 F (poultry 165 F), dry it until a piece bends and cracks but "
     "doesn't snap, let it cool, and store it airtight (an oxygen absorber helps) or in the fridge or freezer."),
    (r"\b(?:sauer)?kraut\b[^?]*\b(?:smells?|stinks?) (?:bad|awful|terrible|weird|funny|rotten|off)\b",
     "Sauerkraut always smells strong and sour while it ferments, even a little sulfurous the first week: that's "
     "normal. Throw it out if it's pink or dark, slimy, soft and mushy, smells rotten, or has fuzzy mold under the "
     "brine. Keep the cabbage under the brine, at 65 to 75 F."),
    (r"\bmilk\b[^?]*\b(?:soured|went sour|turned sour|is sour|has soured|curdled)\b(?! (?:too )?(?:fast|quick|soon|early))",
     "Raw milk that soured by itself (clabbered) still has its good bacteria: use it in place of buttermilk for "
     "biscuits, pancakes and cornbread, or make a soft cheese. Pasteurized milk that's gone sour spoils instead: if "
     "it smells bad or is lumpy, throw it out; only a little tangy, it's fine for baking."),
)


COOKING_TWO = (  # a hundred-and-twenty-fifth mixed day (2026-12-17): everyday cooking troubles said as they are
    (r"\b(?:burn\w*|scorch\w*)\b[^?]*\b(?:beans|soup|stew|chili|rice|sauce|pot|oatmeal|milk|gravy)\b|"
     r"\b(?:beans|soup|stew|chili|rice|sauce|oatmeal|milk|gravy)\b[^?]*\b(?:burn\w*|scorch\w*|stuck to the bottom)\b",
     "A scorched pot: don't stir it and don't scrape the bottom. Pour or ladle the part that isn't burned into a clean "
     "pot at once and taste it: if it tastes smoky, a little acid (vinegar or lemon) or a peeled raw potato simmered "
     "in it for 10 minutes takes some of the edge off; if the burned taste is all through, it's lost. For the pot: "
     "cover the bottom with water and a few spoons of baking soda, bring it to a boil, let it sit, then scrub. Next "
     "time: a heavy pot, lower heat, and stir from the bottom, beans especially once they thicken."),
    (r"^\s*(?:my|the|our) (?:meat|steak|beef|venison|brisket|burgers?|hamburgers?|meatloaf|lamb|pork|ham)\b[^?]{0,30}"
     r"\b(?:dry|dried out|tough as leather)\b",
     "Dry meat: slice it thin across the grain and serve it in its juices, a gravy, a sauce or broth, or turn it into "
     "a stew, chili, hash or sandwiches, where moisture comes back with it. Next time: a meat thermometer and take it "
     "off a few degrees early (it keeps rising as it rests), rest it 5 to 10 minutes before cutting, salt lean meat "
     "ahead or brine it, and cook lean cuts (venison, loin) hot and fast or low in liquid, never long and dry."),
    (r"\bhow long (?:do|does|should|to)\b[^?]*\b(?:hard[- ]?boil\w*|soft[- ]?boil\w*|boil\w*) (?:an? )?eggs?\b|"
     r"\b(?:hard|soft)[- ]?boiled eggs?\b[^?]*\bhow long\b|\bhow long (?:do|does) (?:hard|soft)[- ]?boiled eggs? take\b",
     "Boiled eggs: put them in a pot, cover with cold water by an inch, bring it to a boil, then turn off the heat and "
     "cover: 10 to 12 minutes for hard-boiled, 6 to 7 for jammy, 4 for soft and runny. Then into ice water for a few "
     "minutes; that stops the green ring and helps them peel. Very fresh eggs peel badly: steam them 13 minutes "
     "instead, or use eggs a week or two old."),
    (r"^\s*(?:my|the|our) (?:pasta|noodles|spaghetti|macaroni)\b[^?]{0,25}\b(?:mushy|soggy|gummy|sticky|stuck together)\b",
     "Mushy pasta: it cooked too long or sat in the water. Save it by tossing it in a hot pan with a little oil or "
     "butter to firm the outside, or bake it into a casserole. Next time: plenty of well-salted boiling water, stir in "
     "the first minute so it doesn't stick, start tasting 2 minutes before the box says, drain it while it still has a "
     "little bite, and sauce it right away rather than rinsing it (rinse only for a cold salad)."),
    (r"^\s*(?:my|the|our) (?:burgers?|hamburgers?|patties|meatballs|meatloaf|salmon cakes|crab cakes)\b[^?]{0,25}"
     r"\b(?:fall\w* apart|fell apart|crumbl\w*|break\w* apart|won't hold)\b",
     "Patties that fall apart: too lean, too wet, or turned too soon. Use meat with some fat (80/20 for beef; mix "
     "ground venison with pork or beef fat), chill the patties 30 minutes before cooking, press a dimple in the middle, "
     "and don't flip until they release from the pan or grate on their own. For meatballs, meatloaf and fish cakes: an "
     "egg and a handful of breadcrumbs per pound holds them."),
)


PRESERVING_THREE = (  # a hundred-and-thirty-seventh mixed day (2026-12-17): preserving said as it is; last of all
    (r"\b(?:gauge|dial)\b[^?]*\b(?:canner|pressure canner)\b|\bcanner'?s? (?:gauge|dial)\b",
     "A dial gauge on a pressure canner should be tested every year before canning season: an off gauge can mean "
     "under-processed low-acid food and a risk of botulism. Your county's extension office often tests them free, or "
     "the canner's maker can. Off by more than 2 pounds: replace it. A weighted-gauge canner (the jiggler) never "
     "needs testing, only a clean vent. Check the rubber gasket and the safety plug each year too."),
    (r"\b(?:white|cloudy) (?:film|scum|layer)\b[^?]*\b(?:on|over|top)\b|\b(?:kahm|film on (?:the )?top)\b|"
     r"\b(?:ferment\w*|pickles|kraut|sauerkraut|kimchi)\b[^?]*\b(?:white film|film on top|scum)\b",
     "A white film on top of a ferment: a flat, wrinkly white film is usually kahm yeast, harmless though it can "
     "taste off: skim it off and keep the vegetables under the brine. Fuzzy, raised spots in blue, green, black or "
     "pink are mold: in a small spot on top, some skim it and the layer beneath, but if it's spread, the smell is "
     "rotten, or the vegetables are slimy or soft, throw the batch out. Keep everything under the brine with a "
     "weight and a lid that lets gas out, and ferment cooler (60 to 70 F)."),
    (r"\b(?:frozen|freezer)\b[^?]*\b(?:tastes?|smells?) (?:like|of) (?:the )?(?:freezer|fridge|cardboard|stale)\b|\btastes? like the "
     r"freezer\b",
     "Frozen food tasting of the freezer: it's picking up odors and drying out from air in the package. Pack it in "
     "freezer-grade bags or containers with the air pressed or sucked out, double-bag strong-smelling things, and "
     "keep the freezer at 0 F. Vegetables like corn keep best blanched first, and taste best within 8 to 12 months. "
     "A box of baking soda in the freezer, changed every few months, helps the smell."),
    (r"\b(?:canned|jarred|bottled) (?:peaches|pears|fruit|cherries|apricots|plums)\b[^?]*\b(?:float\w*|rose to the top)\b|"
     r"\b(?:peaches|pears|fruit|cherries|apricots|plums)\b[^?]*\b(?:float\w*|rose)\b[^?]*\b(?:in|to the top of) (?:the |my )?jars?\b",
     # only canned: never "the peaches are floating in the pond" (tests/test_mixed_day_sweep_one_hundred_and_three.py)
     "Fruit floating in the jars: it's safe to eat. It happens with ripe fruit packed raw, in heavy syrup, or loosely "
     "packed: air in the fruit makes it lighter than the syrup. Next time, use a hot pack (heat the fruit in the syrup "
     "a few minutes first), a lighter syrup, firm-ripe fruit, and pack it snugly without crushing."),
    (r"\b(?:applesauce|apple butter|sauce)\b[^?]*\b(?:too )?(?:thin|watery|runny)\b",
     "Thin applesauce: cook it down longer, uncovered and stirred often, until it mounds on a spoon. Next time, use "
     "fewer juicy varieties (McIntosh and Gala get watery; mix in firmer ones), add only enough water to keep the "
     "pot from scorching, and drain off some juice before mashing (it makes good jelly). Thin sauce is still safe "
     "to can at the usual times."),
    (r"\b(?:jar )?lids?\b[^?]*\b(?:rusty|rusted|rust)\b|\brust on (?:the )?(?:jar )?lids?\b",
     "Rusty lids on canned jars: rust on the outside of a lid or band isn't a safety problem by itself if the seal "
     "is still tight (press the center: it shouldn't flex). Rust that's eaten through, a lid that's bulging or "
     "leaking, or rust inside touching the food: throw the jar out without tasting. Take the bands off once jars "
     "are sealed, wipe and dry the jars, and store them somewhere dry so lids don't rust."),
    (r"\b(?:winter )?squash\b[^?]*\b(?:getting|got|has) (?:a )?soft spots?\s*[?.!]*$|"  # with no place said: sweep 426
     r"\b(?:squash|pumpkins?|butternut|acorn squash)\b[^?]*\b(?:going soft|got soft|soft spots?|rotting|rot\w*|mushy)\b[^?]*"
     r"\b(?:in storage|stored|in the (?:basement|cellar|root cellar|pantry|garage|closet)|on the shelf)\b|\bstored (?:winter )?"
     r"(?:squash|pumpkins?)\b[^?]*\b(?:soft|rot\w*|mushy)\b",  # only in storage; in the garden it's the garden's
     "Winter squash going soft in storage: use any with a soft spot now (cut the spot away), and pull it from the "
     "rest. They keep months when cured first (10 days or so at 80 to 85 F, in the sun or near the stove), stored "
     "at 50 to 55 F and dryish, not touching, with an inch of stem left on. Too cold (under 50 F) and they spoil "
     "fast; acorn squash keeps the shortest, butternut and hubbard the longest."),
)



def _preserving(start: str) -> str:
    """Pure logic. The answer (from `CANNING`, `STORAGE` or `PRESERVING_THREE`) that begins with `start`, so a later row
    says the same thing without a copy."""
    return next(answer for _, answer in CANNING + STORAGE + PRESERVING_THREE if answer.startswith(start))


PRESERVING_FOUR = (  # a hundred-and-fifty-third mixed day (2026-12-17): preserving and keeping food said as it is; last
    (r"\bkombucha\b[^?]*\b(?:white|film|skin|layer|scoby|scum|fuzz\w*|mold\w*)\b",
     "A kombucha's top: a new, pale, rubbery layer forming across the top (smooth or lumpy, with brown strings "
     "hanging under it) is the new SCOBY, which is what you want. Mold is dry, fuzzy and raised, in round spots of "
     "white, green, blue or black: throw the whole batch and the SCOBY out, wash everything, and start again with "
     "more starter tea (at least 10% of the batch) so it's sour enough from the start."),
    (r"\b(?:frozen|freezer)\b[^?]*\b(?:corn|beans|peas|broccoli|vegetables|veggies)\b[^?]*\b(?:mushy|soggy|limp|soft)\b",
     "Mushy frozen vegetables: they weren't blanched long enough, or blanched too long, or froze slowly. Blanch by the "
     "chart (corn on the cob 7 to 11 minutes by size, cut corn 4, green beans 3), chill in ice water just as long, "
     "dry them, and freeze spread on a tray before bagging. Cook them from frozen, briefly; a mushy batch is still "
     "fine in soups and casseroles."),
    (r"\b(?:squash|pumpkins?|butternut|acorn squash)\b[^?]*\b(?:in storage|stored|in the (?:basement|cellar|root cellar|"
     r"pantry|garage))\b[^?]*\b(?:soft|soft spots?|rot\w*|mushy)\b",
     _preserving("Winter squash going soft in storage")),
    (r"\b(?:fermented |sour |crock )?pickles\b[^?]*\b(?:slimy|slippery|soft and slimy)\b|\bslimy (?:fermented )?pickles\b",
     "Slimy fermented pickles: throw them out. Slime means the wrong bacteria took over: too little salt, too warm, "
     "or pickles poking above the brine. Next batch: about 5% brine (3 tbsp pickling salt to a quart of water), "
     "every cucumber held under with a weight, the blossom ends cut off, and a cool spot, 60 to 75 F. A scum on top "
     "you skim off is normal; slime on the pickles themselves isn't."),
    (r"\b(?:jam|jelly|preserves)\b[^?]*\b(?:crystals?|crystallized|grainy|gritty|sugary)\b|\bcrystals? in (?:the |my )?"
     r"(?:jam|jelly)\b",
     "Crystals in jam or jelly: too much sugar, sugar left undissolved on the sides of the pot, or cooked too long or "
     "too slowly. In grape jelly they're often tartrate crystals: let grape juice stand overnight in the fridge and "
     "strain it before making jelly. It's safe; warm a jar in hot water to melt them. Next time stir the sugar in "
     "until it's fully dissolved and wipe the pot's sides."),
    (r"\b(?:beans|corn|jars?|tomatoes|vegetables)\b[^?]*\blost (?:liquid|water|juice|brine|syrup)\b",
     _preserving("Liquid lost from jars")),
)


def _baking(start: str) -> str:
    """The `BAKING` answer that starts with `start`: one answer said two ways stays one answer (sweep 148)."""
    return next(answer for _, answer in BAKING if isinstance(answer, str) and answer.startswith(start))

BAKING_THREE = (  # a hundred-and-forty-eighth mixed day (2026-12-17): baking troubles said as they are, last
    (r"\b(?:bread|loaf|loaves|rolls|biscuits|cookies|pizza|crust)\b[^?]*\b(?:burnt|burned|burning|too dark|black) on the bottom\b|\bbottoms? (?:of (?:the|my) (?:bread|loaf|rolls|cookies|biscuits) )?(?:are |is )?(?:burnt|burned|too dark)\b",
     "Burnt on the bottom: the pan too close to the bottom element, a dark or thin pan, or the oven running hot. Bake on the middle rack, use a light-colored pan or slide a second sheet pan under it (double-panning), and check the oven with an oven thermometer. Cookies: parchment helps. Bread in a Dutch oven: set a baking sheet on the rack below for the last half."),
    (r"\bdough\b[^?]*\b(?:too dry|dry and crumbly|crumbly|won'?t come together|stiff|cracking)\b",
     "Dough too dry: add water a tablespoon at a time and knead it in, or wet your hands and keep kneading; it takes a few minutes to absorb. Flour varies and dries out in winter, so hold some flour back and add it only as needed next time. Weighing flour (about 120 to 130 g a cup) stops most dry doughs. Pie or biscuit dough: a little ice water, pressed together, not kneaded."),
    (r"\b(?:cake|bread|loaf|muffins?|brownies|cornbread)\b[^?]*\b(?:stuck|sticking|won'?t come out) (?:to|in|of) (?:the )?(?:pan|tin|dish|mold)\b",
     "A cake stuck in the pan: let it cool 10 minutes, run a thin knife around the edge, set the pan on a warm damp towel a few minutes, then turn it out onto a rack. Bits left behind can be patched with frosting. Next time grease the pan, line the bottom with a parchment circle and flour or cocoa the sides, or use a baking spray with flour; bundt pans need every crevice greased."),
    (r"\bdough\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:stretch|hold its shape|hold together)\b|\bdough\b[^?]*\b(?:keeps tearing|tears|snaps back|shrinks back)\b",
     "Dough that won't stretch or snaps back: the gluten is tight, so cover it and let it rest 15 to 30 minutes, then try again. Dough that tears instead is under-kneaded or too dry: knead longer until a small piece stretches thin enough to see light through (the windowpane test). Pizza dough stretches best at room temperature."),
    (r"\b(?:bread|sourdough|loaf)\b[^?]*\b(?:too sour|really sour|so sour|tastes sour)\b",
     "Sourdough too sour: the starter or dough fermented long and cool, which builds acid. For milder bread: feed the starter more often and use it at its peak, use a bigger share of starter for a faster rise, keep the dough warmer (75 to 80 F), and shorten or skip the overnight cold proof. For more sour, do the opposite."),
    (r"\byeast\b[^?]*\b(?:didn'?t|did not|won'?t|isn'?t|doesn'?t|not) (?:foam\w*|bubbl\w*|proof\w*|activat\w*|work\w*)\b",
     "Yeast that didn't foam: the water was too hot (over about 120 F kills it; warm to the wrist, 105 to 110 F, is right) or too cold, or the yeast is old or was stored warm. Try fresh yeast with a pinch of sugar; it should foam in 5 to 10 minutes. Instant yeast doesn't need proofing at all: mix it into the flour."),
    (r"\b(?:bottom of (?:the|my) pie|pie'?s bottom|pie crust|bottom crust)\b[^?]*\bsoggy\b|\bsoggy\b[^?]*\bbottom\b[^?]*\bpie\b",
     _baking("A soggy pie crust")),
    (r"\bcornbread\b[^?]*\b(?:crumbly|falls apart|falling apart|dry)\b",
     "Crumbly cornbread: too much cornmeal to flour, too little fat or egg, or baked too long. Use about half flour and half cornmeal, add an extra egg or a few tablespoons more butter or oil, and let the batter rest 10 minutes before baking so the meal soaks up liquid. Pull it when a toothpick comes out clean and let it cool a little before cutting."),
    (r"\b(?:rolls|bread|loaf|biscuits|top|tops)\b[^?]*\b(?:too (?:brown|dark)|browning too fast|getting too dark)\b(?:[^?]*\bon top\b)?",
     "Too brown on top before the inside is done: tent foil loosely over it for the rest of the bake, move it down a rack, or lower the oven 25 F and bake a little longer. Sugar, milk and egg washes brown fast; skip the egg wash or use just milk. Done is about 190 F inside for soft rolls."),
)


COOKING_THREE = (  # a hundred-and-forty-ninth mixed day (2026-12-17): cooking troubles said as they are; watery
    # scrambled eggs ahead of the older rubbery eggs row, the rest last
    (r"\bscrambled eggs?\b[^?]*\b(?:watery|wet|weeping|runny liquid|puddle)\b",
     "Watery scrambled eggs: overcooked eggs squeeze their water out, and so do wet add-ins. Cook them low and slow and take them off while still a little glossy (they finish on the plate). Cook vegetables like tomatoes, spinach or mushrooms first and drain them before the eggs go in. Salt them just before cooking or right at the end."),
    (r"\bonions?\b[^?]*\b(?:burn\w*|scorch\w*|black)\b",
     "Onions burning: the heat's too high or the pan's too dry. For soft or caramelized onions, cook on medium-low with enough fat to coat, stir often, and add a splash of water when the bottom starts to brown too fast; caramelizing takes 30 to 45 minutes. Burnt bits taste bitter, so pick them out or start over for a sauce."),
    (r"\bgarlic\b[^?]*\b(?:bitter|burn\w*|brown\w*|acrid)\b",
     "Bitter garlic is burnt garlic: it scorches in seconds. Add it to the pan after the onions or other vegetables, on medium heat, and cook only 30 to 60 seconds until it smells good, before any liquid goes in. Once it's browned dark, start that step over, since the bitterness spreads through the whole dish."),
    (r"\bfish\b[^?]*\b(?:fell apart|falls apart|falling apart|breaks? up|flaking apart|stuck to the (?:pan|grill))\b",
     "Fish falling apart: it was turned too soon or too often, or it's overcooked. Pat it dry, get the pan or grill hot and oiled, lay it skin side down and leave it until it releases on its own (a few minutes); turn it once with a thin, wide spatula. Delicate fish (cod, tilapia) holds together better baked, or in a grill basket or on foil."),
    # a roast's time by the pound (a hundred-and-seventy-fifth mixed sweep, 2026-12-18: it went to the model)
    (r"\b(?:how long|minutes?|hours?|time)\b[^?]*\b(?:per|a|each) (?:pound|lb)\b[^?]*\b(?:roast|turkey|chicken|ham|"
     r"pork|beef|prime rib|leg of lamb)\b|\b(?:roast|turkey|chicken|ham|pork loin|prime rib|leg of lamb)\b[^?]*\b(?:per|a|"
     r"each) (?:pound|lb)\b",
     "Roasting time by the pound, a guide only (a thermometer in the thickest part decides): a beef roast at 325 F, "
     "about 20 minutes a pound for medium-rare (pull at 130 to 135 F), 25 for medium; a pork loin at 350 F, about 20 "
     "to 25 minutes a pound to 145 F; a whole chicken at 375 F, about 20 minutes a pound to 165 F in the thigh; a "
     "turkey at 325 F, about 13 to 15 minutes a pound unstuffed to 165 F; a fully cooked ham at 325 F, about 10 to 15 "
     "minutes a pound to 140 F. Rest it 10 to 20 minutes before carving. A pot roast is the other way: low and long "
     "until it pulls apart."),
)


JERKY_SALTY = (  # a hundred-and-sixty-second mixed day (2026-12-18): salty jerky got "add more of everything else", first
    (r"\bjerky\b[^?]*\b(?:too )?salty\b",
     "Jerky too salty: it can't be fixed once dried, but it's good chopped into beans, soup or eggs, or soaked in "
     "water a few minutes and pan-fried. Next batch: less soy, Worcestershire or salt in the marinade (low-sodium soy "
     "helps), marinate 6 to 12 hours rather than overnight for thin strips, and taste a strip after the first hour of "
     "drying."),
)


_HOW_MAKE = re.compile(r"\b(?:how (?:do|should|can) (?:i|we|you) (?:make|cook|bake|fix)|how to (?:make|cook|bake)|"
                       r"(?:what'?s|what is|read me|give me|show me) (?:the |my )?recipe for)\s+(?:the |my |our |a |an |"
                       r"some )?(?P<what>[a-z][a-z' -]{1,50}?)\s*[?.!]*\s*$", re.I)


def his_recipe(context, words: str = "") -> Optional[str]:
    """"How do I make the garden omelette?" when that's one of his saved recipes (sweep 243: the general omelet
    answer came back instead): its ingredients and instructions, read from the Kitchen (core/kitchen_manager).
    Only a whole recipe name said counts, so "how do I make an omelette" keeps the general answer. None otherwise."""
    found = _HOW_MAKE.search(str(words or "").replace("’", "'"))
    kitchen = getattr(context, "kitchen", None)
    if not found or kitchen is None:
        return None
    what = found.group("what").strip().lower()
    recipe = next((r for r in kitchen.all_recipes()
                   if not getattr(r, "locked", False) and r.name.strip().lower() in (what, re.sub(r"s$", "", what))),
                  None)
    if recipe is None:
        return None
    parts = []
    for item in recipe.ingredients or []:
        amount = " ".join(str(x) for x in (item.get("quantity") or "", item.get("unit") or "") if str(x).strip())
        amount = re.sub(r"\.0\b", "", amount)
        parts.append(f"{amount} {item.get('name', '')}".strip())
    steps = (recipe.instructions or "").strip()
    if not parts and not steps:
        return f"Your {recipe.name} recipe has no ingredients or steps saved yet: add them in the Kitchen."
    reply = f"{recipe.name}: " + (", ".join(parts) + "." if parts else "no ingredients saved.")
    return reply + (f" {steps}" if steps else " No steps saved with it yet: add them in the Kitchen.")


HOLIDAY_TABLE = (
    # sweep 425: Christmas leftovers (freezing mash got the recipe; pie went to the model)
    (r"\bfreez\w*\b[^?]*\bmash\w* potato(?:es)?\b|\bmash\w* potato(?:es)?\b[^?]*\bfreez\w*\b",
     "Freezing mashed potatoes: yes, if they're made with plenty of butter and milk or cream (the fat keeps them smooth; "
     "lean ones go grainy). Cool them, then freeze in bags pressed flat or in scoops on a tray, up to about 2 months. "
     "Reheat from frozen, covered, in a 350 F oven or slowly on the stove with a splash of milk, stirring, until 165 F."),
    (r"\bpies?\b[^?]*\b(?:how long|last|keep|good for|fridge|counter|sit out)\b|\bhow long\b[^?]*\bpies?\b",
     "How long pie keeps: pumpkin, pecan, sweet potato, custard and cream pies go in the fridge within 2 hours and keep "
     "3 to 4 days. Fruit pies (apple, cherry, berry) are fine on the counter, covered, for 2 days, then 2 to 3 more in "
     "the fridge. Most freeze for 2 to 3 months, except cream and meringue pies."),
    # sweep 504: skimming the fat (the model's; plain soup and stew recipes stay the model's: kitchen sweep three)
    (r"\bskim\w*\b[^?]*\bfat\b[^?]*\b(?:soup|stew|chili|gravy|sauce)\b|\b(?:soup|stew|chili) (?:is )?(?:too )?(?:greasy|fatty|oily)\b",
     "Skimming fat off soup: the easiest way is to chill it; the fat sets on top and lifts off in a sheet. Hot, tilt "
     "the pot and spoon it off the low side, or lay a paper towel on the surface for a second and lift it away; a few "
     "ice cubes in a ladle, skimmed across the top, gather the fat on them. A fat separator cup does gravy."),
    (r"\bham bones?\b",
     "A ham bone: the start of a pot of soup. Simmer it 2 to 3 hours covered in water with an onion, carrot, celery "
     "and a bay leaf, then add split peas, navy beans or lentils (soaked beans, or peas straight in) and cook until "
     "soft, pulling the meat off the bone into the pot. Taste before you salt: the ham brings plenty. It also makes "
     "greens or beans. Frozen, a bone keeps 2 to 3 months."),
    (r"\b(?:how long|keep\w*|last\w*|good)\b[^?]*\beggnog\b|\beggnog\b[^?]*\b(?:how long|keep\w*|last\w*|good|go bad|spoil\w*|expire\w*)\b",
     "Eggnog in the fridge: store-bought keeps 5 to 7 days once opened (by its date unopened); cooked homemade, 2 "
     "to 4 days. Keep it at 40 F or colder, and never leave it out over 2 hours. Spiked homemade nog keeps a little "
     "longer, but alcohol doesn't make raw eggs safe. Sour smell, lumps or a tangy taste: pour it out. It freezes for "
     "up to 6 months, though it separates: blend it after thawing."),
    # sweep 396: Christmas Day in the kitchen (each went to the model; cookie dough got the bread dough answer, keeping
    # mashed potatoes warm got the recipe, a frozen turkey a thawed one's time)
    (r"\bhow long\b[^?]*\b(?:cook|roast|bake)\b[^?]*\bprime rib\b|\bprime rib\b[^?]*\bhow long\b|\bhow (?:do|should) (?:i|you) (?:cook|roast) (?:a )?prime rib\b",
     "Prime rib: let it sit out 1 to 2 hours, salt it well (the day before is best), then roast at 450 F for 15 "
     "minutes and turn down to 325 F, about 13 to 15 minutes a pound for medium-rare. Go by a thermometer in the "
     "center: pull it at 120 to 125 F for medium-rare (it rises 5 to 10 while resting), 130 to 135 for medium. Rest it "
     "20 to 30 minutes, tented loosely, before slicing against the grain."),
    (r"\bau jus\b",
     "Au jus: pour the fat off the roasting pan, leaving the browned bits, set it over medium heat, add 2 cups beef "
     "broth (and a splash of red wine if you like), and scrape the bottom as it simmers. Add the roast's resting "
     "juices, a sprig of thyme or a little Worcestershire, simmer 5 to 10 minutes to reduce a bit, strain, and salt "
     "to taste. It stays thin; for gravy, thicken it."),
    (r"\b(?:cook|roast|bake)\w*\b[^?]*\bfrozen turkey\b|\bturkey\b[^?]*\b(?:still )?frozen\b[^?]*\b(?:cook|roast)\b",
     "Cooking a frozen turkey: yes, it's safe (USDA), in the oven only, never deep-fried. It takes about 50% longer "
     "than a thawed bird, at 325 F. Pull the giblet bag out with tongs once it's loose, about halfway, and season "
     "then. Done when the thickest part of the thigh and breast read 165 F."),
    (r"\bkeep\w*\b[^?]*\bmashed potatoes\b[^?]*\bwarm\b|\bmashed potatoes\b[^?]*\bwarm\b",
     "Keeping mashed potatoes warm: in a slow cooker on warm with a little extra butter or milk stirred in and the lid "
     "on (up to about 4 hours), or in a covered bowl set over a pot of barely simmering water. In the oven, covered, "
     "at 200 F for up to an hour. Stir in a splash of warm milk just before serving if they've stiffened."),
    (r"\bhow (?:do|can|should) (?:i|you) make (?:homemade )?egg ?nog\b|\begg ?nog (?:recipe|from scratch)\b",
     "Eggnog, cooked so it's safe: whisk 6 egg yolks with 1/2 cup sugar, then slowly whisk in 2 cups hot milk. Cook it "
     "over low heat, stirring, until it reaches 160 F and coats a spoon. Take it off the heat, stir in 1 cup cream, a "
     "teaspoon vanilla and fresh nutmeg, and chill it. Add rum, bourbon or brandy to taste when serving, if you like."),
    (r"\b(?:raw|homemade)\b[^?]*\begg ?nog\b[^?]*\bsafe\b|\begg ?nog\b[^?]*\b(?:raw eggs?|safe)\b",
     "Raw eggnog carries a salmonella risk from the raw eggs, and alcohol doesn't reliably kill it. Make it safe by "
     "cooking the egg and milk base to 160 F, or using pasteurized eggs. Store-bought eggnog is pasteurized. Keep it "
     "cold, and skip raw-egg eggnog for anyone pregnant, very young, old or ill."),
    (r"\bgingerbread house\b[^?]*\b(?:stick|glue|hold|together|icing|fall\w*)\b|\broyal icing\b",
     "Gluing a gingerbread house: royal icing, 2 egg whites (or 3 tablespoons meringue powder with 6 of water) "
     "beaten with about 3 cups powdered sugar until stiff and glossy. Keep it covered, since it dries fast. Pipe it "
     "thick along each edge, hold the walls with cans for 15 to 20 minutes, and let the walls set an hour before "
     "adding the roof. Stale or extra-crisp gingerbread holds better than soft."),
    (r"\breheat\w*\b[^?]*\bprime rib\b|\bprime rib\b[^?]*\breheat\w*\b|\bleftover prime rib\b",
     "Reheating prime rib without cooking it more: slices in a covered pan with a splash of au jus or broth at 250 F "
     "for 10 to 15 minutes, until just warm; or slices dropped into simmering jus for a minute. A larger piece goes in "
     "at 250 F, covered, until the center hits about 120 F. The microwave turns it gray and tough."),
    (r"\bfreez\w*\b[^?]*\bcookie dough\b|\bcookie dough\b[^?]*\bfreez\w*\b",
     "Freezing cookie dough: yes. Scoop it into balls on a lined sheet, freeze them solid (an hour or two), then bag "
     "them; good for about 3 months. Bake from frozen, adding 1 to 2 minutes. Roll-out and slice-and-bake dough "
     "freezes as a wrapped disk or log; thaw it in the fridge before rolling."),  # sweep 378: the holiday meal itself, checked just after JERKY_SALTY (each went to the model; gravy
    # without drippings got the drippings recipe)
    (r"\bgravy\b[^?]*\b(?:without|no) (?:any )?(?:pan )?drippings\b|\b(?:no|without) drippings\b[^?]*\bgravy\b",
     "Gravy without drippings: melt 3 tablespoons of butter, whisk in 3 of flour and cook it a couple of minutes until "
     "it smells toasty, then slowly whisk in 2 cups of turkey or chicken broth (the neck and giblets simmered make the "
     "best). Simmer until it thickens, 5 to 10 minutes, and season with salt, pepper, a pinch of sage or thyme, and a "
     "splash of soy sauce or a little browning for color."),
    (r"\bcarv\w*\b[^?]*\b(?:turkey|chicken|ham|roast|prime rib|bird)\b|\b(?:turkey|ham|bird)\b[^?]*\bcarv\w*\b",
     "Carving a turkey: let it rest 20 to 30 minutes first, on a board with a groove. Cut the skin between leg and body, "
     "pull the leg out and cut through the hip joint; split each into drumstick and thigh at the knee. Pull off the "
     "wings the same way. For the breast, cut down along one side of the breastbone, take the whole half off in one "
     "piece, and slice it across the grain. A ham: slice down to the bone, then cut along the bone to free the slices."),
    (r"\b(?:how long|should)\b[^?]*\b(?:ham|turkey|roast|prime rib|brisket|meat)\b[^?]*\brest\w*\b|\brest\w*\b[^?]*\b(?:the )?(?:ham|"
     r"turkey|roast)\b",
     "Resting: a ham about 15 to 20 minutes, a whole turkey 20 to 40, a big roast or prime rib 15 to 20, loosely tented "
     "with foil, never wrapped tight (the skin goes soft). The juices settle so they stay in when you carve, and the "
     "inside climbs another 5 F or so, so pull it a little early."),
    (r"\bkeep\w*\b[^?]*\b(?:food|dishes|everything|sides?|turkey|ham|dinner|it)\b[^?]*\b(?:warm|hot)\b[^?]*\b(?:until|till|before|"
     r"while)\b",
     "Keeping food warm until dinner: the oven at 170 to 200 F with dishes covered in foil, a slow cooker on warm for "
     "mashed potatoes, stuffing or gravy, and a cooler lined with towels holds a rested turkey or a casserole hot for "
     "an hour or two. Hot food should stay at 140 F or above; anything out under that more than 2 hours goes in the "
     "fridge."),
    (r"\b(?:what (?:do|can|should) i (?:do|make|cook)|ideas?|recipes?|use up)\b[^?]*\bleftover (?:ham|turkey|prime rib|roast)\b|\bleftover "
     r"(?:ham|turkey)\b[^?]*\b(?:ideas?|recipes?|what to (?:do|make))\b",
     "Leftovers from the big meal: ham in scrambled eggs, a quiche, fried rice, mac and cheese or ham salad, and the "
     "bone in a pot of bean or split pea soup; turkey in soup with the carcass for stock, a pot pie, sandwiches, "
     "turkey salad, enchiladas or a casserole with the stuffing on top. Eat them within 3 to 4 days, or freeze them "
     "in meal-size bags for 2 to 3 months."),
    # sweep 502: hoppin' John (the model's)
    (r"\bhoppin'?g?\b[^?]*\bjohn\b",
     "Hoppin' John: cook 1 lb of black-eyed peas (from dried, about an hour; canned, just warm them) with a diced "
     "onion, a little celery and garlic, and a ham hock or diced bacon or ham. Season with salt, pepper and a pinch "
     "of red pepper, and spoon it over rice. Collards or other greens beside it, and cornbread, make the New Year's "
     "plate."),
    # sweep 380: New Year's foods (the model's; a ham and bean soup got curing a ham)
    (r"\bblack.?eyed peas?\b",
     "Black-eyed peas: dried ones need no soaking (an hour's soak cuts the time). Rinse, cover by 2 in with water or "
     "broth, add a ham hock, salt pork or bacon, an onion, garlic and a bay leaf, and simmer 45 minutes to an hour, "
     "until tender. Salt near the end. Canned: heat them with the onion and a little bacon for 15 minutes."),
    (r"\b(?:collard|collards|turnip greens|mustard greens|greens)\b[^?]*\b(?:cook\w*|how long|make)\b|\b(?:cook\w*|how long|make)\b[^?]*"
     r"\b(?:collard greens|collards|turnip greens|mustard greens)\b",
     "Collard greens: strip out the tough stems, wash well (grit hides in them), and slice into strips. Brown a smoked "
     "ham hock, turkey wing or bacon with an onion and garlic, add 4 cups of broth and simmer 30 minutes, then add the "
     "greens and simmer 45 minutes to an hour, until tender. A splash of vinegar and a pinch of red pepper flakes at "
     "the end; keep the pot liquor for dunking cornbread."),
    (r"\b(?:ham and bean|ham.?bone|bean and ham|navy bean|white bean|ham) soup\b|\bsoup\b[^?]*\bham ?bone\b",
     "Ham and bean soup: a pound of dried navy or great northern beans soaked overnight (or brought to a boil and left "
     "an hour), the ham bone or a ham hock, an onion, 2 carrots and 2 celery ribs chopped, garlic and a bay leaf, "
     "covered with 8 to 10 cups of water or broth. Simmer 1 1/2 to 2 hours, until the beans are soft, then pull the "
     "meat off the bone, mash a cup of beans to thicken it, and salt at the end."),
    (r"\bpork\b[^?]*\bsauerkraut\b|\bsauerkraut\b[^?]*\bpork\b",
     "Pork and sauerkraut: brown a 3 to 4 lb pork shoulder or loin, set it on a bed of sauerkraut (drained, or rinsed "
     "for a milder taste) with a sliced onion, an apple and a spoon of brown sugar, pour over a cup of broth or beer, "
     "and cover. Bake at 325 F for 3 to 4 hours, or slow cook 8 hours on low, until it pulls apart. Pork is safe at "
     "145 F, but a shoulder is tender at 195 to 205 F."),
)


BAKING_DAY = (  # sweep 387: a baking day, checked just after HOLIDAY_TABLE (each went to the model; freezing dough got
    # freezing baked bread); a whole recipe (biscuits, a pie crust, cinnamon rolls) stays the model's, as sweeps decided
    # sweep 443: bread in a cold kitchen (each went to the model, or dense bread's answer for a cold rise)
    # sweep 459: broth and soup (each went to the model; freezing soup in jars got the canning answer)
    (r"\bfreez\w*\b[^?]*\b(?:soup|broth|stock|stew|chili)\b[^?]*\b(?:mason |glass |canning )?jars?\b|\b(?:mason|glass|canning) jars?\b[^?]*\bfreez\w*\b",
     "Freezing soup in mason jars: yes, in wide-mouth jars or straight-sided ones (the narrow shoulders of regular "
     "jars crack as it expands). Cool it in the fridge first, leave 1 in of headspace in pints and 1 1/2 in quarts, "
     "lids on loosely until frozen, then tighten. Thaw in the fridge, never from frozen into hot water. It keeps 2 to "
     "3 months at its best."),
    (r"\b(?:broth|stock)\b[^?]*\b(?:didn't|did not|won't|doesn't|not) (?:gel|set|jell)\w*\b|\b(?:broth|stock)\b[^?]*\bgel\w*\b",
     "Broth that didn't gel: it's still good to eat, just less rich. Gel comes from collagen: next time use more "
     "joints, feet, wings, necks or knuckle bones, less water (just covering them), and a bare simmer rather than a "
     "boil, long enough (chicken 12+ hours, beef 24+). A broth too thin now can be simmered down by a third."),
    (r"\b(?:vegetable|veggie) (?:stock|broth)\b",
     "Vegetable stock: onions (skins add color), carrots, celery, garlic, mushrooms or their stems, leek tops, "
     "parsley stems, a bay leaf and peppercorns, covered with cold water and simmered 45 minutes to an hour (longer "
     "turns it bitter), then strained. Save scraps in a bag in the freezer until you have enough. Leave out cabbage, "
     "broccoli and cauliflower (they turn it sulfury), and beets unless you want it red. Salt it when you use it."),
    (r"\b(?:dough|bread)\b[^?]*\b(?:won'?t|isn'?t|not|doesn'?t|slow to) ris\w*\b[^?]*\b(?:cold|winter|chilly)\b|"
     r"\bwhere\b[^?]*\b(?:dough|bread)\b[^?]*\bris\w*\b[^?]*\b(?:winter|cold)\b|\bwarm (?:place|spot)\b[^?]*\b(?:dough|bread|ris\w*|proof\w*)\b|"
     r"\bproof\w*\b[^?]*\b(?:dough|bread)\b[^?]*\b(?:in|inside) (?:the |an |my )?oven\b",
     "A warm place to rise dough in a cold kitchen: the oven turned off with just its light on (about 80 F), or a pan "
     "of boiling water on the rack below the dough; on top of the fridge; near, not on, the wood stove; or in a cooler "
     "with a jar of hot water. About 75 to 80 F is ideal. In a cold room dough still rises, just slower: give it "
     "twice the time, or let it rise overnight in the fridge for more flavor. Warm water (about 105 F) when mixing "
     "helps too."),
    (r"\b(?:sourdough )?starter\b[^?]*\b(?:winter|cold|chilly)\b|\b(?:winter|cold)\b[^?]*\bsourdough starter\b",
     "A sourdough starter in winter: it slows in a cold kitchen, which is fine. Keep it somewhere about 75 F (the "
     "oven with the light on, on top of the fridge, near the stove), feed it with warm water (about 80 F), or keep it "
     "in the fridge and feed it once a week, taking it out and feeding it twice before you bake. A starter that rises "
     "and falls on time is ready."),
    # sweep 417: bread in winter (each went to the model)
    (r"\bwhat (?:temp\w*|heat)\b[^?]*\bbake\b[^?]*\bbread\b|\bwhat (?:temp\w*|heat)\b[^?]*\bbread\b[^?]*\bbake\w*\b|\bhow hot\b[^?]*\boven\b[^?]*\bbread\b",
     "Baking bread, by the loaf: a plain sandwich loaf in a pan at 375 F for 30 to 35 minutes; a lean crusty loaf or "
     "sourdough at 450 to 475 F, in a preheated Dutch oven, 20 minutes lid on and 20 to 25 off; enriched breads "
     "(milk, butter, eggs, sweet rolls) at 350 F so they brown without burning. Preheat the oven 30 to 45 minutes, "
     "and it's done at 190 to 200 F inside (enriched ones about 185 to 190 F)."),
    (r"\b(?:sourdough )?starter\b[^?]*\b(?:fridge|refrigerator)\b|\b(?:fridge|refrigerator)\b[^?]*\bstarter\b",
     "A sourdough starter in the fridge: feed it, let it sit an hour or two, then put it in the fridge in a jar with "
     "a loose lid. Feed it once a week there (discard, feed, an hour out, back in). A grey liquid on top is hooch, "
     "just hunger. To bake, take it out the day before and feed it once or twice at room temperature until it "
     "doubles within 4 to 8 hours, then use it. It keeps weeks ignored, and usually comes back after two or three feedings."),
    (r"^(?![^?]*\bcookie)(?:[^?]*\bfreez\w*\b[^?]*\b(?:bread |pizza |roll |biscuit )?dough\b|[^?]*\bdough\b[^?]*\bfreez\w*\b)",  # never cookie dough: sweep 396
     "Freezing bread dough: let it rise once, punch it down and shape it (loaves, rolls or a pizza ball), then wrap it "
     "tight in oiled plastic and a freezer bag: good for about a month. Thaw it overnight in the fridge, then let it "
     "rise at room temperature until doubled (2 to 4 hours) and bake as usual. Add a little extra yeast (about 25% "
     "more) to dough you plan to freeze."),
    (r"\bflaky\b[^?]*\b(?:pie )?crust\b|\b(?:pie )?crust\b[^?]*\bflaky\b",
     "A flaky pie crust: everything cold, the butter, the water and your hands. Cut the butter in only until you "
     "still see pea-size pieces (those melt into steam pockets: the flakes), add ice water a tablespoon at a time just "
     "until it holds when squeezed, and don't knead it. Chill the dough an hour before rolling and the lined pan again "
     "before baking. A spoon of vinegar in the water keeps it tender."),
    (r"^(?![^?]*\bmake\b)(?:[^?]*\bbread flour\b[^?]*\b(?:all.?purpose|ap flour|regular flour|plain flour)\b|\b(?:all.?purpose|ap|plain) flour\b[^?]*\bbread flour\b)",
     "Bread flour has more protein (about 12 to 14%) than all-purpose (10 to 12%), so it builds more gluten: chewier "
     "bread and a higher rise. All-purpose works for bread too, a little softer; use it for biscuits, pie crust, "
     "cakes and cookies, where you want tender. To swap all-purpose for bread flour, add a teaspoon of vital wheat "
     "gluten per cup, or just accept a softer loaf."),
)


STORE_UP = (  # sweep 392: stocking up (each went to the model), checked just after BAKING_DAY
    # sweep 409: the canning shelf (each went to the model)
    (r"\b(?:store|storing|keep|keeping)\b[^?]*\b(?:home[- ]?)?canned (?:goods|food|jars)\b|\b(?:home[- ]?)?canned (?:goods|food)\b[^?]*\bstor\w*\b",
     "Storing home-canned food: take the bands off (so a failed seal shows, and they don't rust on), wipe and label "
     "each jar with what and when, and keep them in a cool, dark, dry place, 50 to 70 F, never above 95 F, out of "
     "the sun and off a damp floor. Don't stack jars directly on each other; a sheet of cardboard between layers is "
     "fine. Eat within a year for quality, oldest first. Freezing can crack jars, so keep them off outside walls."),
    (r"\baltitude\b[^?]*\bcanning\b|\bcanning\b[^?]*\baltitude\b|\bcan(?:ning)? (?:at|above) (?:high )?(?:altitude|elevation|\d[\d,]* (?:ft|feet))\b",
     "Canning above 1,000 ft (USDA): water bath, add 5 minutes at 1,001 to 3,000 ft, 10 at 3,001 to 6,000, 15 at "
     "6,001 to 8,000, 20 at 8,001 to 10,000. Pressure canning, a weighted gauge goes to 15 lb above 1,000 ft; a dial "
     "gauge to 11 lb up to 2,000 ft, 12 lb to 4,000, 13 lb to 6,000, 14 lb to 8,000, 15 lb to 10,000. The times stay "
     "the same; only the pressure goes up."),
    (r"\b(?:store|storing|keep|save)\b[^?]*\bwater\b[^?]*\bmilk jugs?\b|\bmilk jugs?\b[^?]*\bwater\b",
     "Water in milk jugs: better not. The thin plastic breaks down and leaks within months, and milk proteins left "
     "in it can't be fully washed out, so bacteria grow. Use 2-liter soda bottles or food-grade water containers "
     "(blue drums or jugs marked HDPE #2), cleaned, filled with tap water, capped tight and stored cool and dark off "
     "concrete; change it every 6 to 12 months. Plan on 1 gallon a person a day for at least two weeks."),
    (r"\bmylar\b",
     "Mylar bags: yes for long storage of dry foods (rice, beans, wheat, oats, pasta, sugar): they block light and "
     "oxygen, which plastic doesn't. Fill a 5-gallon bag, drop in a 2,000 cc oxygen absorber (300 cc for a 1-gallon "
     "bag), squeeze the air out and seal with a hot iron or hair straightener, then put the bags in buckets so mice "
     "can't chew in. Never for anything moist or oily (brown rice, nuts, flour with germ): botulism or rancid. Sealed "
     "this way, rice and beans keep 25 to 30 years."),
    (r"\bfreez\w*\b[^?]*\bflour\b|\bflour\b[^?]*\bfreez\w*\b",
     "Freezing flour: yes. A few days in the freezer kills any weevil eggs (48 hours at 0 F), and whole wheat or nut "
     "flours keep 6 months to a year frozen instead of going rancid in a month or two. Use an airtight bag or "
     "container so it doesn't pick up smells or moisture, and let it warm to room temperature before baking."),
)


def making_food(context, words: str = "") -> Optional[str]:
    """The preserving or making step his words ask about (one of his saved recipes named, `his_recipe`, first of
    all, and when it has no steps saved, it followed by the general answer: sweep 243; salty jerky, `JERKY_SALTY`, before anything:
    sweep 162; then the holiday meal, `HOLIDAY_TABLE` (gravy without drippings, carving, resting, keeping it warm, the
    leftovers: sweep 378; black-eyed peas, collards, ham and bean soup, pork and sauerkraut: sweep 380), then a baking day, `BAKING_DAY`
    (freezing dough, a flaky crust, bread flour against all-purpose: sweep 387; whole recipes stay the model's), then stocking up, `STORE_UP` (water in milk jugs,
    Mylar bags, freezing flour: sweep 392); what's still safe to eat, `FOOD_SAFE`, first,
    a home-canned jar's botulism signs leading it;
    eggs in the kitchen, `EGGS`, next; `PRESERVING_TWO` (moldy jerky, a strong-smelling kraut, soured milk) next; canning's
    second round, `CANNING`, next;
    baking's troubles, `BAKING`, next, then the
    grill, `GRILL`; then brewing and fermenting's troubles and times in
    `BREW` first, grains, beans and nuts by hand in `GRAIN`, cooking over fire, coals and smoke in `FIRE` next, then butchering and meat in `MEAT` (led by
    smoking, curing and brining rows from a 2026-12-13 sweep), then milk
    and cheese in `DAIRY`, then `RULES`, then everyday cooking's gaps in `COOKING` (a cooked dish frozen or kept in the
    fridge among them: sweep 215), then keeping food in `STORAGE`,
    then everyday troubles said as they are in `COOKING_TWO` (a scorched pot, dry meat, boiled eggs' time, mushy
    pasta, patties that fall apart: sweep 125), then preserving said as it is in `PRESERVING_THREE` (a canner's gauge, a
    white film on a ferment, frozen food tasting of the freezer, fruit floating, thin applesauce, rusty lids, squash
    going soft: sweep 137), then `BAKING_THREE`, baking troubles said as they are (a burnt bottom, dry dough, a
    stuck cake, dough that won't stretch, sour bread, dead yeast, a soggy pie bottom, crumbly cornbread, tops too
    brown: sweep 148), then `COOKING_THREE[1:]`, cooking troubles (burnt onions, bitter garlic, fish falling
    apart (bacon curling stays the model's, sweep 78): sweep 149; its watery scrambled eggs row ahead of `COOKING`'s rubbery eggs), then
    `PRESERVING_FOUR`, keeping food said as it is (kombucha's top, mushy frozen vegetables, squash soft in storage,
    slimy fermented pickles, jam crystals, beans that lost liquid: sweep 153), last), or None."""
    said = str(words or "")
    mine = his_recipe(context, said)
    if mine and "add them in the Kitchen" not in mine:  # one of his saved recipes by name, first (sweep 243)
        return mine
    for pattern, answer in JERKY_SALTY + HOLIDAY_TABLE + BAKING_DAY + STORE_UP + FOOD_SAFE + EGGS + PRESERVING_TWO + CANNING + BAKING + GRILL + BREW + GRAIN + FIRE + MEAT + DAIRY + RULES + COOKING_THREE[:1] + COOKING + STORAGE + COOKING_TWO + PRESERVING_THREE + BAKING_THREE + COOKING_THREE[1:] + PRESERVING_FOUR:  # the grill first (2026-12-13), then  # brewing's troubles first (2026-12-12)
        if re.search(pattern, said, re.I):
            # his recipe with nothing saved to cook from: it, then the usual way (sweep 243)
            return f"{mine} The usual way: {answer}" if mine and answer else answer or mine
            # a row with no answer (meat dried) leaves it to its own tool or the model
    return mine


def register_kitchen_making_actions(registry) -> None:
    """Registers making_food (the Kitchen's): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="making_food", domain="kitchen",
        description="Putting food by and making it: canning lids, unsealed jars, how long pickles sit, curing bacon, "
                    "smoking a ham, smoker temperature, processing a chicken or a deer, aging beef, sausage and its "
                    "salt, yogurt, butter, cheese, vinegar, dehydrating.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: making_food(c, str(a.get("question") or "")) or (
            "Which one? I know canning lids and seals, pickles' time, bacon, ham, smokers, chickens and deer, aging "
            "beef, sausage, yogurt, butter, cheese, vinegar and dehydrating."),
        prompt_arg="question", trigger_phrases=("cure bacon", "make sausage", "canning lids")))
