"""
core.garden_trouble
=====================

The garden's common pests and problems, each named and answered the least harmful way first, as the Gardening course
teaches it (core/gardening_path's "Pests and disease" lesson: know the pest, pick, block and encourage the insects
that eat it, and only then the least-toxic treatment that names it, used as its label says). A garden sweep, 2026-12-02:
"how do I get rid of aphids?", "why are my tomato leaves turning yellow?", "what causes blossom end rot?" and the like
went to the model.

A pest sweep (2026-12-11) added the first rows: squash vine borers, cucumber and potato beetles, spider mites,
whiteflies, cutworms, grasshoppers, moles, voles, raccoons in the corn, tomato leaf curl, squash not setting fruit,
bitter lettuce, damping off, neem, diatomaceous earth, BT, companion planting, beneficial insects, bindweed and weeds
without chemicals. A garden sweep two (same day): a trouble asked by its name ("what is blossom end rot?"), lettuce
bolting and peppers that won't turn red. A thirty-fifth mixed sweep (2026-12-14):
"the tomatoes" heard like "my tomatoes", and small onions, unfilled corn, radishes all leaves, flowering broccoli,
cabbage worms, yellowing peas, small pumpkins and strawberries, a bland melon, bolting spinach, woody beets, black
spots on tomatoes, slimy compost and a dry raised bed. A hundred-and-eleventh (2026-12-16): beans not producing, worms in the corn, a garden too wet,
pumpkin vines dying and tall tomatoes with no fruit. A garden pest sweep (2026-12-13): early blight, insecticidal soap,
grubs, holes in beans, crop rotation, ants, earwigs and whether neem is safe, with the question words widened (what's
making holes, should I use, what are good bugs, what's wrong with).

`trouble(words)` finds the one his words name (`TROUBLES`, checked in order, the most exact first, each needing its
own subject in the garden; a squash family vine wilting and what's eating the cabbage family were added by a garden
sweep, 2026-12-10), or None so the model or the course answers anything else. Usual extension guidance, said as such. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words name, the answer), checked in order; each needs its own subject in the garden, so a pet rabbit not
# eating, tomato sauce splitting, yellow jackets, aquarium snails or slugs for the hens are never these (the review,
# 2026-12-02)
_PLANTS = r"(?:garden|beds?|plants?|crops?|seedlings?|lettuce|beans|peas|carrots|kale|cabbage|vegetables|veggies|hostas?|apple trees?|fruit trees?|orchard|strawberr\w*|corn|squash|tomato\w*)"
TROUBLES = (
    # a pest sweep (2026-12-11: each went to the model), first; least harmful first, as the course teaches
    # garden troubles said as they are (a sixteenth mixed sweep, 2026-12-14), each went to the model
    # a thirty-fifth mixed sweep (2026-12-14): crop troubles said as they are, each went to the model
    # a fifty-first mixed sweep, 2026-12-15: harvest troubles said as they are
    (r"\btomato(?:es)?\b[^?]*\b(?:won'?t|aren'?t|are not|not|never) (?:ripen\w*|turn\w* red|turning|getting red)\b|\btomato(?:es)?\b[^?]*\bstay\w* green\b",
     "Tomatoes that won't ripen: heat above about 85 to 90 F stops the red color forming, so they sit green in a hot "
     "spell and turn once nights cool. Too much nitrogen gives leaves, not fruit. Late in the season, pinch off new "
     "flowers and small fruit so the plant puts its energy into the big ones. Any that have started to blush (a hint "
     "of pink) ripen fine indoors at room temperature, no sun needed. Before a frost, pick the mature green ones."),
    (r"\bzucchini\b[^?]*\b(?:huge|giant|too big|enormous|baseball bats?|overgrown)\b|\b(?:huge|giant|overgrown) zucchini\b",
     "A zucchini that got huge: it's still edible, just seedier and tougher. Scoop out the seeds and grate it for "
     "bread, muffins or fritters, stuff and bake it, or freeze it grated. Pick them at 6 to 8 inches, checking every "
     "day or two in summer: they double in size overnight, and leaving big ones on slows the plant down."),
    (r"\b(?:green |snap |pole |bush |string )?beans\b[^?]*\b(?:got |are |getting )?(?:tough|stringy|woody|leathery|lumpy)\b",
     "Tough, stringy beans were left too long: once the seeds bulge in the pod it turns fibrous. Pick snap beans when "
     "they're about pencil-thick and snap cleanly, every two or three days; picking keeps the plant making more. The "
     "tough ones can be left to dry for shelling or saving seed, or shelled and cooked like fresh shell beans. Heat "
     "and dry spells make them tough sooner."),
    (r"\bcorn\b[^?]*\b(?:isn'?t|is not|not|wasn'?t) (?:sweet|very sweet)\b|\bcorn\b[^?]*\b(?:starchy|bland|tasteless|tough)\b",
     "Corn that isn't sweet: the sugar turns to starch fast once the ear is ripe or picked. Pick at the milk stage "
     "(the silk brown and dry, the ear full, and a kernel squirts milky juice when pressed), cook or chill it within "
     "hours, and grow a sugary-enhanced (se) or supersweet (sh2) variety. Planted near field corn or popcorn, cross-"
     "pollination makes the kernels starchy: keep 250 ft or two weeks' planting apart."),
    (r"\bsweet potato(?:es)?\b[^?]*\b(?:stringy|fibrous|woody|tough)\b",
     "Stringy sweet potatoes: often the variety (older types are more fibrous; Beauregard and Covington are smooth), "
     "dry soil while they grew, or not curing them. Cure them after digging, about a week at 80 to 85 F and humid, "
     "then store at 55 to 60 F, never in the fridge. Curing turns starch to sugar and smooths the texture; they taste "
     "best a few weeks after harvest."),
    (r"\bcabbages?\b[^?]*\b(?:split|splitting|cracked|burst)\b|\b(?:split|cracked) cabbages?\b",
     "A split cabbage took up a lot of water at once after a dry spell, once the head was mature. Harvest it now and "
     "use it soon (the split part dries and lets in rot). For the rest, water evenly, and once heads are firm, "
     "harvest, or give each a quarter twist or cut the roots on one side with a spade to slow the uptake."),
    (r"\b(?:herbs?|basil|cilantro|parsley|dill|mint|oregano)\b[^?]*\b(?:went|going|gone|bolted|bolting) to seed\b|\b(?:herbs?|basil|parsley|dill)\b[^?]*\b(?:bolt\w*|flowering)\b",
     "Herbs going to seed: pinch off flower buds as soon as they form on basil, mint and oregano, and keep picking "
     "from the tips, which keeps them bushy. Cilantro and dill bolt in heat no matter what: sow a little every 2 to 3 "
     "weeks, in some afternoon shade. Parsley flowers in its second year: plant new. Let some flower anyway: bees love"
     " them, and dill and cilantro (coriander) seed is worth saving."),
    (r"\bbasil\b[^?]*\b(?:turned|turning|went|going|got) (?:black|brown|dark)\b|\bbasil\b[^?]*\bblack (?:spots|leaves)\b",
     "Basil turning black is cold damage: below about 50 F it blackens, in the garden on a cold night or in the "
     "fridge. Keep cut basil stem-down in a glass of water on the counter, not in the fridge, and cover plants or "
     "bring pots in when nights get cool. Black spots in wet weather can be downy mildew (gray fuzz under the leaves):"
     " pull those plants and grow a resistant variety next year."),
    (r"\bonions?\b[^?]*\b(?:small|tiny|didn'?t (?:get big|bulb)|won'?t bulb|not bulbing)\b",
     "Small onions: usually the wrong day-length type for your latitude (short-day onions in the south, long-day in "
     "the north, intermediate between), planted late, or crowded. Bulbs size up from the number of leaves grown "
     "before the days trigger bulbing, so plant early, 4 in apart, in loose, rich soil with steady water and some "
     "nitrogen until bulbing starts. Weeds starve them: keep the row clean."),
    (r"\bcorn\b[^?]*\b(?:ears?|cobs?)\b[^?]*\b(?:aren'?t|not|isn'?t|half|partly|poorly)\b[^?]*\b(?:filled|full|kernels?)\b|"
     r"\b(?:missing|gaps? in the) kernels\b",
     "Corn ears not filled out: poor pollination. Each kernel needs pollen from the tassels to land on its own silk, "
     "and wind does it, so plant corn in a block at least 4 rows deep, never one long row. Heat over about 95 F or "
     "drought at silking, or rain washing the pollen off, leave gaps too. In a small patch, shake the tassels over "
     "the silks in the morning for a few days. Steady water as the silks show."),
    (r"\bradish(?:es)?\b[^?]*\b(?:all (?:leaves|tops|greens)|no (?:roots?|bulbs?)|won'?t (?:bulb|form)|not forming)\b",
     "Radishes all leaves: too crowded (thin to 2 in apart), too much nitrogen, too little sun, or too warm: they "
     "bulb best in cool spring and fall weather and bolt in heat. Sow thinly in loose soil in full sun, keep them "
     "evenly moist, and pull them at 3 to 4 weeks, before they go woody or split."),
    (r"\bbroccoli\b[^?]*\b(?:flower\w*|yellow flowers|bolt\w*|going to seed|buttoning)\b",
     "Broccoli flowering: it was left a little long or got hot. Cut the main head now while the buds are still tight "
     "(even small), and side shoots will keep coming for weeks. Next time, plant so it heads in cool weather (early "
     "spring or for fall), and check it every couple of days once it starts. The yellow flowers are edible, and bees "
     "love them."),
    (r"\b(?:cabbage|broccoli|kale|collards?|cauliflower|brussels sprouts)\b[^?]*\b(?:has|have|got|full of) "
     r"(?:green )?(?:worms|caterpillars)\b|\bcabbage ?worms?\b",
     "Cabbage worms (green caterpillars of the white butterflies): hand-pick them and their yellow eggs under the "
     "leaves, then spray Bt (Bacillus thuringiensis), which only harms caterpillars, every week or after rain. Floating "
     "row cover over the crop from planting keeps the butterflies off. Soak harvested heads in salty water for 20 "
     "minutes to float out hidden ones."),
    (r"\bpeas?\b[^?]*\b(?:yellow\w*|turning yellow|dying)\b",
     "Peas yellowing: at the bottom in summer heat, they're finishing, normal once it's hot. Yellow all over early: "
     "waterlogged soil or root rot (better drainage), or the roots didn't get their nitrogen-fixing bacteria (an "
     "inoculant at sowing next time). Yellow with wilting in warm weather can be fusarium wilt: pull them and plant "
     "peas elsewhere for a few years, wilt-resistant kinds."),
    (r"\b(?:pumpkins?|squash|melons?|watermelons?)\b[^?]*\b(?:aren'?t|not|isn'?t|won'?t|stopped) (?:growing|getting bigger|sizing up)\b",
     "Pumpkins not growing: little fruits that shrivel weren't pollinated (wait for female flowers, or hand-pollinate "
     "in the morning). Ones that set but stay small want water, an inch or more a week at the roots, and food: "
     "compost or a balanced fertilizer when vines run. Too many on a vine stay small: leave 2 or 3 per plant for "
     "big ones. Vines wilting at the base: look for squash vine borers."),
    (r"\b(?:watermelons?|melons?|cantaloupes?)\b[^?]*\b(?:isn'?t|aren'?t|not) sweet\b|\bbland (?:water)?melons?\b",
     "A watermelon that isn't sweet: picked too early (the tendril by the stem dried brown, the ground spot creamy "
     "yellow, a hollow thump), too much water in the last week or two before picking, or too little sun and heat. "
     "Cut back watering as they ripen, and keep the leaves healthy: sugar comes from the leaves, so a vine that lost "
     "its leaves to disease gives bland fruit."),
    (r"\bstrawberr(?:y|ies)\b[^?]*\b(?:small|tiny|little|getting smaller)\b",
     "Small strawberries: old plants (beds bear best in their first 2 or 3 years, so renew with runners), crowding "
     "(thin to about 6 in apart after harvest), dry soil as the berries swell, or poor pollination (lumpy, misshapen "
     "berries). An inch of water a week, compost, and pinch off runners so the plant puts its energy into fruit."),
    (r"\b(?:spinach|cilantro|arugula)\b[^?]*\b(?:bolt\w*|going to seed|flowering)\b",
     "Spinach bolting (sending up a flower stalk): long days and warmth set it off, from late spring. Grow it in "
     "early spring and fall, in a little shade as it warms, with steady water; slow-bolting kinds help. Once it "
     "bolts the leaves turn bitter: pick them all now. For summer greens, try New Zealand or Malabar spinach, or "
     "chard, which don't bolt in heat."),
    (r"\bbeets?\b[^?]*\b(?:woody|tough|hard|stringy)\b",
     "Woody beets: left too long, or grown in heat or dry spells. Pull them at 1 1/2 to 3 in across (about 50 to 60 "
     "days), keep the soil evenly moist, and thin seedlings to 3 to 4 in apart, since each seed gives several. A "
     "spring and a fall sowing do better than one long summer."),
    (r"\btomato(?:es)?\b[^?]*\b(?:black|brown) spots?\b|\b(?:black|brown) spots? on (?:my |the )?tomato(?:es)?\b",
     "Black spots on tomatoes: on the bottom of the fruit, sunken, it's blossom end rot (steady water). Small dark "
     "spots on the leaves, lower ones first, with rings or yellow around them: early blight or septoria leaf spot; "
     "pull those leaves, mulch, water at the base, and space plants for air. Dark greasy patches on fruit and "
     "leaves in cool wet weather: late blight, which spreads fast: pull and bag those plants."),
    (r"\bcompost\b[^?]*\b(?:slimy|soggy|too wet|mushy|wet and smelly)\b",
     "Slimy compost: too wet and too much green stuff (grass clippings, kitchen scraps). Mix in dry browns, about "
     "2 to 3 parts shredded leaves, straw, cardboard or sawdust to 1 part greens, turn it to get air in, and cover "
     "it from rain. It should feel like a wrung-out sponge."),
    (r"\braised beds?\b[^?]*\b(?:dry(?:ing)? out|dries out|too dry|drying fast)\b",
     "A raised bed drying out: they drain fast, so mulch the soil 2 to 3 in deep (straw, shredded leaves), mix in more "
     "compost (it holds water), and water deeply less often instead of a little daily. A soaker hose or drip line on "
     "a timer under the mulch is the easy fix. Tall beds in sun and wind dry quickest: in a hot summer, shade cloth."),
    (r"\b(?:tiny|little|small) (?:white|grey|gray|green|black) bugs\b[^?]*\b(?:under|on|all over)\b",
     "Tiny bugs under the leaves: touch the plant. A cloud of white specks flying up is whiteflies; ones that stay "
     "put in clusters (grey-white and waxy on kale and cabbage, green or black on others) are aphids. Both: spray the "
     "undersides hard with water every few days, pinch off the worst leaves, and leave the ladybugs and lacewings be. "
     "Still bad after a week: insecticidal soap on the undersides, in the evening, as its label says. Yellow sticky "
     "cards catch whiteflies."),
    (r"\bsomething(?:'s| is)? eating (?:my |the |our )?(?:lettuce|greens|spinach|chard|salad)\b",
     "Something eating the lettuce, by the damage: ragged holes and slime trails are slugs (look at night with a "
     "light; boards or beer traps, then pick them off); leaves cut clean and whole plants gone low to the ground are "
     "rabbits (a 2 ft fence of chicken wire, its bottom buried 6 in); plants mowed down to stubs in a day are a "
     "woodchuck (a fence 3 ft high with a floppy top, buried a foot). Tiny round holes are flea beetles: a row "
     "cover."),
    (r"\bsomething\b[^?]*\b(?:dug|digging|dig\w*) (?:up|in)\b|\b(?:holes?|digging) (?:all )?(?:in|over) (?:my|the|our) "
     r"(?:garden|beds?|lawn)\b",
     "Something digging in the garden, by the holes: small cone-shaped holes overnight in a lawn or bed are a skunk "
     "or raccoon after grubs; bulbs and seeds dug up and scattered is squirrels; a soft fresh bed scratched out is a "
     "cat or chickens. Cover seeded beds with chicken wire or row cover until plants are up, lay sharp sticks or "
     "netting on the soil, and for skunks and raccoons deal with the grubs (milky spore or beneficial nematodes)."),
    (r"\bonions?\b[^?]*\b(?:bolt\w*|flower\w*|seed ?stalks?|going to seed)\b",
     "Onions bolting (a thick seed stalk): it's usually a cold snap after they were planted, or sets that were too "
     "big. Snap the stalk off, and use those onions first: they won't store, the stalk leaves a hollow core. Next "
     "year: smaller sets (marble-sized) or transplants, and the right day length for where you are."),
    (r"\bgarlic\b[^?]*\byellow\w*\b",
     "Yellow garlic leaves: in late spring the lowest ones yellowing is normal. All of it yellow early is usually "
     "hunger (a side dressing of nitrogen, like blood meal or fish emulsion, in early spring), too wet a bed, or cold. "
     "Yellow tips with bulbs rotting or a white fluff at the base is a rot: pull those and don't plant garlic there "
     "for a few years. Harvest when about half the leaves are brown."),
    (r"\bworms?\b[^?]*\b(?:corn|ears?)\b|\bcorn ?earworms?\b",
     "Worms in the corn ears are corn earworms: they come in at the silk tip and eat the tip only. Cut that end off "
     "and the rest is fine to eat. To prevent: a few drops of mineral oil on the silk once it's wilted at the tips, "
     "or BT on the silks, every few days while the silks are fresh; varieties with tight husks help."),
    (r"\bstrawberr\w*\b[^?]*\b(?:eaten|getting eaten|holes?|chewed|bites?|half eaten)\b|\bsomething(?:'s| is)? eating "
     r"(?:my |the |our )?strawberr\w*",
     "Strawberries getting eaten, by the damage: shallow holes with slime are slugs (straw under the berries, beer "
     "traps); pecked holes are birds (netting over hoops, once the fruit sets); whole berries gone are squirrels or "
     "chipmunks (netting, or a cage of hardware cloth). Pick them as soon as they're red."),
    (r"\bpeas?\b[^?]*\b(?:turning|going|are) (?:brown|yellow)\b|\bpea (?:vines|plants)\b[^?]*\bbrown\b",
     "Pea vines turning brown: in summer heat that's peas finishing, they're a cool crop. Pick what's left, and pull "
     "or cut the vines (leave the roots for the nitrogen). Browning from the base up in cool weather is a root rot "
     "from wet soil: plant in a well-drained spot next year. A white powder first is powdery mildew."),
    (r"\bsoil\b[^?]*\b(?:hard|compacted|like concrete|like a brick|crusty|crusted|crusting(?: over)?)\b",
     "Hard, compacted soil: don't work it wet. Loosen it with a garden fork, rocking it in and back, not turning it "
     "over, then add 2 to 3 in of compost on top and keep it mulched. Stay off the beds (paths to walk on), and over "
     "time the worms and roots keep it loose. A cover crop over winter helps too."),
    (r"\b(?:full of|overrun with|covered (?:in|with)|taken over by) weeds\b|\bweeds?\b[^?]*\b(?:taking over|everywhere)\b",
     "A garden overrun with weeds: one bed at a time, not all of it at once. Pull or hoe after a rain, roots and all, "
     "before they go to seed, then cover the cleared soil right away with 3 to 4 in of mulch (straw or leaves on "
     "beds, wood chips on paths), cardboard under it where it's worst, so new ones can't sprout. Hoe the little ones "
     "weekly on a dry day. A bed you can't get to this year: smother it under cardboard or a tarp for a few weeks."),
    (r"\b(?:planted|plants?|seedlings?|transplants?|garden|tomatoes|peppers)\b[^?]*\b(?:froze|frozen|got frosted|frost "
     r"(?:got|killed|hit))\b",
     "Plants caught by a frost: wait a few days before deciding. Black, mushy leaves are dead, but a stem still firm "
     "and green can grow back from the base or side shoots. Cut away the dead parts once new growth shows. Tomatoes, "
     "peppers, squash and beans killed outright need replanting; there's usually still time. Next time: an old "
     "sheet or a bucket over them on a cold night, and plant them out after your last frost date."),
    (r"\bsquash vine borers?\b|\bvine borers?\b|\b(?:squash|pumpkin|zucchini|melon) (?:vines?|plants?)\b[^?]*\b(?:dying|"
     r"wilting|rotting|mushy) (?:from|at) the (?:base|bottom)\b",
     "Squash vine borers: a moth lays eggs at the base of squash and pumpkin stems in early summer, and the grub "
     "tunnels in (sawdust-like frass, then the vine wilts). Cover young plants with row cover until they flower; wrap "
     "the lower stem in foil or nylon; plant a second crop in midsummer after the moths are done; and grow butternut, "
     "which resists them. Caught early: slit the stem lengthwise, pull out the grub, and mound soil over the cut so it "
     "roots."),
    (r"\bcucumber beetles?\b",
     "Cucumber beetles (yellow with black stripes or spots) chew leaves and spread bacterial wilt. Row cover from "
     "planting until the flowers open (then off for the bees), yellow sticky traps, handpicking into soapy water early "
     "in the morning, and a thick straw mulch. Pull and remove any plant with bacterial wilt (a cut stem strings out "
     "sticky threads)."),
    (r"\b(?:colorado )?potato beetles?\b|\bpotato bugs?\b",
     "Colorado potato beetles: handpick the striped adults and the red-orange larvae into soapy water, and crush the "
     "yellow egg clusters under the leaves, every few days. Straw mulch and row cover help; rotate where potatoes go "
     "each year. A spinosad spray or the BT strain for beetles (BT tenebrionis) works on young larvae, by the label."),
    (r"\bspider mites?\b",
     "Spider mites (stippled, dusty-looking leaves, fine webbing, worst in hot, dry weather): blast the undersides of "
     "the leaves with water every few days, and keep plants watered (stress invites them). Insecticidal soap or "
     "horticultural oil, under the leaves, in the cool of the day, by the label. Broad insecticides kill the predators "
     "that keep them down."),
    (r"\bwhite ?fl(?:y|ies)\b",
     "Whiteflies (tiny white moths that fly up when you brush a plant): yellow sticky traps, a hard spray of water under "
     "the leaves, and insecticidal soap or neem, under the leaves, every few days for a couple of weeks. Check new "
     "transplants before they go in; they ride in on them."),
    (r"\bcut ?worms?\b",
     "Cutworms (seedlings cut off at the soil line overnight): a collar around each transplant, a toilet paper tube or "
     "a cup with the bottom cut out, pushed an inch into the soil and standing 2 in above. Dig around a cut plant at "
     "dawn to find the curled gray grub. Till in fall to expose them to birds."),
    (r"\bgrasshoppers?\b",
     "Grasshoppers: hard to stop in a dry year. Row cover over the crops they love, chickens or guinea fowl ranging the "
     "garden edges, and tall grass left uncut at a distance as a decoy. Nosema locustae bait (a natural disease) works "
     "on the young ones in spring across a wide area."),
    (r"\bmoles?\b(?![^?]*\b(?:on (?:my )?(?:skin|face|back|arm|body)|skin)\b)",
     "Moles eat grubs and worms, not plants; their tunnels are the trouble. A harpoon or scissor trap set in an active "
     "main run (step down a tunnel: the one raised again in a day is active) is the one sure way, where your state "
     "allows it. Castor oil repellents work for a while. Poison baits and gas rarely do. If plants are being eaten, "
     "it's voles using the mole runs."),
    (r"\bvoles?\b",
     "Voles (small mice with short tails, eating roots, bulbs and bark, with runways in the grass): keep the grass mown "
     "and mulch pulled back from trees, hardware cloth around trunks and under bulb beds, and snap traps baited with "
     "peanut butter and apple set across the runways under a cover. Cats and owls help."),
    (r"\braccoons?\b[^?]*\b(?:corn|garden|melons?|sweet corn)\b|\b(?:corn|garden)\b[^?]*\braccoons?\b",
     "Raccoons in the corn: they come the night before you'd pick. An electric fence is what works: two strands at 6 "
     "and 12 in off the ground, on as the silks brown. Otherwise, tape each ear to its stalk or slip a paper bag over "
     "it, or a dog in the garden at night. Live-trapping and moving them is illegal in some states."),
    (r"\b(?:tomato\w*)\b[^?]*\bleaf curl\w*\b|\bleaf curl\w*\b[^?]*\btomato\w*\b|\btomato leaves\b[^?]*\bcurl\w*\b",
     "Tomato leaves curling: upward and leathery is usually stress (heat, wind, uneven water, heavy pruning) and does no "
     "harm: keep watering steady and mulch. Downward and twisted, with new growth deformed, can be herbicide drift "
     "(from a lawn spray or manure from treated hay). Curled, yellow and stunted with mottling is a virus: pull the "
     "plant and control whiteflies or aphids."),
    (r"\b(?:squash|zucchini|pumpkins?|cucumbers?|melons?)\b[^?]*\b(?:won'?t|not|no|isn'?t) (?:set\w*|making|growing|producing) (?:any )?fruit\b|"
     r"\b(?:squash|zucchini|pumpkins?|cucumbers?)\b[^?]*\bfruit\b[^?]*\b(?:shrivel\w*|rot\w*|fall\w* off|drop\w*)\b|"
     r"\bwhy are my cucumbers not growing\b|\b(?:won'?t|not)\b[^?]*\b(?:squash|zucchini|pumpkins?|cucumbers?|melons?)\b[^?]*\b"
     r"(?:set|make|grow)\w* (?:any )?fruit\b",
     "Squash or cucumbers not setting fruit: usually pollination. The first flowers are all male, so wait a week or two; "
     "the females have a tiny fruit behind the bloom. If those shrivel, bees aren't visiting: hand-pollinate in the "
     "morning, dabbing pollen from a male flower into a female with a small brush. Heat over about 90 F, too much "
     "nitrogen or dry soil slow them too."),
    (r"\blettuce\b[^?]*\b(?:bitter|bolt\w*|going to seed)\b|\bbitter\b[^?]*\blettuce\b",
     "Bitter lettuce: heat and long days make it bolt (send up a stalk), and it turns bitter as it does. Grow it in "
     "spring and fall, in part shade in summer, with steady water, and pick it young. Soaking leaves in cold water an "
     "hour takes some bitterness out."),
    (r"\bseedlings?\b[^?]*\b(?:dying|dy(?:e|ing)|falling over|fell over|flopp?\w*|keel\w* over|collaps\w*|wilt\w*)\b|\bdamping[- ]off\b",
     "Seedlings falling over at the soil line (pinched, dark stems) is damping off, a fungus. Prevent it: clean pots and "
     "fresh seed-starting mix (never garden soil), water from below and let the top dry between, a fan for air, and "
     "thin crowded ones. A dusting of cinnamon or a layer of sand or vermiculite on top helps. Once a seedling's down, "
     "it won't recover: start fresh."),
    (r"\bis neem(?: oil)?\b[^?]*\bsafe\b",
     "Neem oil is one of the gentler sprays: low in toxicity to people, pets and birds, and gone in days. But it can "
     "harm bees and fish: spray in the evening, never on open flowers, and keep it out of ponds and streams. Rinse "
     "the produce before eating, test one leaf first, and follow the label of a store product."),
    (r"\bneem\b",
     "A neem oil spray: about 1 to 2 teaspoons of cold-pressed neem oil and 1/2 teaspoon of mild liquid soap per quart "
     "of warm water, shaken well and used the same day. Spray all leaf surfaces, especially underneath, in the evening "
     "(sun burns oiled leaves and bees are out by day), every 7 to 14 days. Test one leaf first. A store product follows "
     "its own label."),
    (r"\bdiatomaceous earth\b|\b(?:food grade )?\bde\b[^?]*\b(?:safe|bugs|garden)\b",
     "Diatomaceous earth: food-grade DE is safe for people and pets to touch, but don't breathe the dust (wear a mask "
     "applying it). It works on crawling insects only while dry, so dust it after rain, and keep it off flowers: it "
     "kills bees too. Never use pool-grade DE in the garden."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:bt|bacillus thuringiensis)\b|\bbt\b[^?]*\b(?:spray|caterpillar|worms?|use)\b|\bbacillus thuringiensis\b",
     "BT (Bacillus thuringiensis kurstaki) is a natural bacterium that kills only caterpillars that eat it: cabbage "
     "worms, hornworms, loopers. Spray leaves top and bottom in the evening, when the caterpillars are small, and again "
     "after rain or every 7 to 10 days. Harmless to people, pets, birds and bees. It doesn't keep; mix only what you'll "
     "use."),
    (r"\bcompanion plant\w*\b[^?]*\b(?:pests?|bugs?|insects?)\b|\b(?:pests?|bugs?)\b[^?]*\bcompanion plant\w*\b",
     "Companion planting against pests, the ones with some evidence behind them: flowers (alyssum, dill, cilantro, "
     "yarrow, buckwheat) that feed the insects eating pests; nasturtiums as a trap crop for aphids; mixing crops so "
     "pests don't find a whole row; and onions or garlic among carrots against carrot fly. Marigolds help with some "
     "soil nematodes only when grown densely. It cuts pests; it doesn't stop them."),
    (r"\b(?:attract\w*|bring|encourag\w*)\b[^?]*\b(?:beneficial|good) (?:insects|bugs)\b|\bwhat are (?:good|beneficial) (?:bugs|insects)\b|\b(?:ladybugs|lacewings|pollinators)\b[^?]*\b(?:attract|bring|garden)\w*\b",
     "Attracting beneficial insects: small flowers blooming spring to fall (alyssum, dill, fennel, yarrow, cilantro "
     "gone to flower, buckwheat, asters), a shallow water dish with stones, some bare ground and leaf litter left for "
     "them to overwinter, and no broad insecticides. Buying ladybugs mostly fly away; growing their food keeps them."),
    (r"\bbindweed\b|\bmorning glory\b[^?]*\b(?:kill|get rid|weed)\w*\b",
     "Bindweed: its roots go down 10 ft or more, so it's beaten by starving it. Cut or pull it every week or two, all "
     "season, for a couple of years, never letting it leaf out long or set seed; each pull drains the roots. Smother a "
     "bad patch with cardboard and thick mulch, or a tarp, for a season. Don't till it: every root bit grows."),
    (r"\b(?:weeds?)\b[^?]*\bwithout (?:chemicals|herbicides?|spray\w*|roundup|poison)\b|\b(?:natural|organic)\w*\b[^?]*\bweed (?:control|killer)\b",
     "Weeds without chemicals: mulch thick (3 to 4 in of straw, wood chips or leaves) over cardboard on bad ground; hoe "
     "while they're tiny, on a dry, sunny day, slicing just under the soil; pull after rain when roots come out whole; "
     "never let them seed (\"one year's seeding, seven years' weeding\"). Boiling water or vinegar kills top growth in "
     "cracks and paths only."),
    (r"\bblossom[- ]end rot\b|\b(?:black|rot\w*|brown|sunken)\b[^?]*\b(?:bottoms?|ends?)\b[^?]*\b(?:tomato\w*|peppers?|"
     r"squash|zucchini)\b|\b(?:tomato\w*|peppers?|squash|zucchini)\b[^?]*\b(?:black|rot\w*|brown|sunken)\b[^?]*\b(?:bottoms?|"
     r"ends?)\b|\b(?:bottoms?|ends?)\b[^?]*\b(?:tomato\w*|peppers?|squash|zucchini)\b[^?]*\b(?:black|rot\w*|brown|sunken)\b|"
     r"\bpeppers?\b[^?]*\brott\w* on the (?:plants?|vines?)\b",
     "Blossom end rot (a dark, sunken patch on the bottom of tomatoes, peppers or squash) is the fruit not getting "
     "enough calcium as it grows, nearly always from uneven watering rather than soil short of it: water deeply and "
     "evenly (an inch a week, more in heat), mulch to hold it, and go easy on nitrogen. The first fruits get it most and "
     "later ones usually don't. Get a soil test before adding lime or calcium."),
    (r"(?![^?]*\b(?:sauce|soup|juice|cages?|stems?|plants?|vines?|stakes?)\b)(?:\btomato(?:es)? (?:are |keep )?(?:splitting|"
     r"cracking|split|cracked)\b|\b(?:split|cracked|splitting|cracking) tomato(?:es)?\b)",
     "Tomatoes split when a lot of water comes after a dry spell: the inside swells faster than the skin. Water "
     "evenly, mulch to keep the soil moist, and pick ones that are starting to blush before a heavy rain to ripen "
     "indoors. Split fruit is fine to eat if you get to it before it molds."),
    (r"(?![^?]*\b(?:jackets?|pear|inside|cherry|varieties|variety|sungold)\b)(?:\btomato(?:es)? (?:leaves|plants?)\b[^?]*"
     r"\byellow\w*\b|\byellow\w* (?:leaves|plants?)\b[^?]*\btomato|\byellow\w*\b[^?]*\btomato (?:leaves|plants?)\b"
     r"|\btomato(?:es| plants)? (?:have|has|got|are getting) yellow\w* leaves\b)",
     "Yellowing tomato leaves, by where it starts: the lowest leaves yellowing with brown spots or rings is usually "
     "early blight or septoria leaf spot, so pull those leaves, mulch so soil doesn't splash up, water at the base in "
     "the morning and give them room. The whole plant pale is hungry for nitrogen. Yellow and wilting in wet ground is "
     "too much water. A few old bottom leaves going yellow late in the season is just age."),
    # a whole-turn sweep, 2026-12-03: "what's eating my tomatoes?" (the fruit) went to the model
    (r"\bwhat(?:'s| is) (?:eating|biting|chewing|getting (?:to|into)) (?:my |the |our )?(?:ripe |green )?tomatoes\b|"
     r"\b(?:holes|bites|chunks)\b[^?]*\bin (?:my |the |our )?tomatoes\b",
     "Bites out of the tomatoes themselves, by the marks: a big ragged chunk out of a ripening fruit, often with the "
     "rest left on the vine, is a squirrel, chipmunk, rat or raccoon (netting or a wire cage, and pick at first blush "
     "to ripen indoors); small round holes going deep, often near the stem, are tomato fruitworms (the corn earworm: "
     "Bt spray while they're small, pick off the damaged ones); shallow pecks are birds, which also want the water "
     "(a bird bath nearby helps); slimy shallow holes on the low fruit are slugs (beer traps, fruit up off the "
     "ground). Leaves stripped overnight with big droppings below: hornworms."),
    (r"\bwhat(?:'s| is) eating (?:my |the )?tomato (?:leaves|plants?)\b|\b(?:tomato )?horn ?worms?\b"
     r"|\bwhat (?:eats|ate|is eating|keeps eating) (?:my |the )?tomato (?:leaves|plants?)\b",  # "what eats": sweep 571
     "Big bites gone from tomato leaves overnight, with dark droppings below, is usually tomato hornworms: big green "
     "caterpillars, hard to see. Look at dusk or with a UV flashlight and pick them off. Leave any carrying white "
     "cocoons: those are parasitic wasps that will take care of the rest. Bt (Bacillus thuringiensis) works on young "
     "ones if there are many."),
    (r"(?![^?]*\b(?:inside|indoors|houseplants?|house plants?)\b)\baphids?\b",
     "Aphids: knock them off with a hard spray of water every few days, and let ladybugs, lacewings and hoverflies "
     "(and flowers that draw them) do the rest; ants farm aphids, so ants on the plant mean more of them. For a bad "
     "patch, insecticidal soap on the undersides of the leaves, in the cool of the day, repeated in a week. Lots of "
     "nitrogen makes the soft growth they love."),
    # a garden sweep two (2026-12-11: it went to the model)
    (r"\bpeppers?\b[^?]*\b(?:not|won'?t|aren'?t|isn'?t|never)\b[^?]*\b(?:turn\w*|ripen\w*|chang\w*)\b|\bpeppers?\b[^?]*\bstay\w* green\b|"
     r"\b(?:not|aren'?t|won'?t|don'?t)\b[^?]*\bpeppers?\b[^?]*\b(?:turn\w*|ripen\w*|chang\w*)\b",
     "Peppers that won't turn red: patience first: a green pepper is just unripe, and a red one takes another 2 to 4 "
     "weeks or more on the plant after it reaches full size. They ripen slowly in cool weather (under about 60 F at "
     "night) and stall in heat over 90 F. Some varieties ripen yellow, orange or stay green: check the seed packet. "
     "Pick the first few green to push the plant to ripen the rest, and at season's end, a pepper that's started to "
     "color finishes indoors on a counter."),
    (r"\bsquash bugs?\b",
     "Squash bugs: every few days check the undersides of the leaves for clusters of bronze eggs and scrape them off; "
     "lay a board by the plants and squash the bugs hiding under it each morning; cover young plants with row cover "
     "until they bloom (then uncover for the bees). Clear the old vines and boards in fall so they don't overwinter."),
    (r"\bjapanese beetles?\b",
     "Japanese beetles: knock them into a bucket of soapy water in the cool morning when they're slow, every day while "
     "they're out. Skip the bag traps near the garden: they draw in more than they catch. Their grubs live in lawns, "
     "so milky spore or beneficial nematodes in the grass cut next year's."),
    (r"\bholes?\b[^?]*\b(?:cabbages?|broccoli|kale|collards?|cauliflower|brussels sprouts)\b|\b(?:cabbages?|broccoli|kale|collards?|cauliflower|brussels sprouts)\b[^?]*\b(?:has|have|is full of|are full of) (?:big )?holes\b|\b(?:cabbage ?worms?|cabbage loopers?|white butterfl\w*)\b|\b(?:what|something)(?:'s| is)? eating (?:my |the |our )?(?:cabbages?|"
     r"broccoli|kale|collards?|cauliflower|brussels sprouts)\b",
     "Cabbage worms (green caterpillars from the little white butterflies): row cover from planting keeps the "
     "butterflies off; otherwise pick them off and look for their tiny yellow eggs under the leaves. Bt kills only "
     "caterpillars (so keep it off plants that feed butterflies you want) and is harmless to people, pets and bees."),
    # a squash family vine wilting (a garden sweep, 2026-12-10)
    (r"\b(?:squash|zucchini|pumpkins?|cucumbers?|melons?)\b[^?]*\bwilt\w*\b",
     "A squash or cucumber wilting, by what you find: a sawdust-like mush at the base of the stem and a hole is the "
     "squash vine borer: slit the stem lengthwise, take the grub out, and bury the cut stem in soil so it roots again; "
     "next year, row cover until bloom. Cucumbers and melons wilting from the tips with no hole is bacterial wilt, "
     "spread by cucumber beetles: pull the plant, and control the beetles early. Plants that wilt in afternoon heat "
     "and perk up by evening are only hot: water deeply in the morning and mulch."),
    (r"\bflea beetles?\b|\btiny holes\b[^?]*\bleaves\b",
     "Flea beetles (tiny holes, like shot, in eggplant, radish and brassica leaves): row cover right at planting, "
     "sealed at the edges, until the plants are big enough to shrug it off. A sticky trap or two shows how many."),
    (r"(?![^?]*\b(?:aquariums?|fish ?tanks?|tanks?|fish|chickens?|hens?|ducks?|coop|flock)\b)\b(?:slugs?|snails?)\b",
     "Slugs: lay boards or overturned melon rinds and scrape off what hides under them each morning, set shallow beer "
     "traps sunk to the rim, and water in the morning, not the evening. Iron phosphate bait is far safer than the old "
     "metaldehyde kind, though keep any bait away from pets; keep mulch back from seedlings."),
    (r"\bpowdery mildew\b|\bwhite (?:powder|stuff|film)\b[^?]*\bleaves\b|\bleaves\b[^?]*\bwhite (?:powder|stuff|film)\b",
     "Powdery mildew (white powder on squash, cucumber and other leaves): give plants room for air, water at the base, "
     "pick off the worst leaves, and grow resistant varieties next time. As a preventive, a spray of 1 part milk to 9 "
     "parts water, or 1 tablespoon of baking soda with a few drops of soap in a gallon, weekly. Sulfur works on many "
     "plants but can burn some squash and melons, and never above about 85 F or within two weeks of an oil spray."),
    (r"\bdeer\b[^?]*\b" + _PLANTS + r"\b|\b" + _PLANTS + r"\b[^?]*\bdeer\b",
     "Deer: only a fence really works. An 8 ft fence, or two 4 to 5 ft fences about 4 ft apart (deer won't jump into "
     "a narrow space), or an electric strand baited with peanut butter on foil so they learn it. Repellent sprays and "
     "soap help a little if you switch them every few weeks."),
    (r"(?![^?]*\b(?:my rabbits?|our rabbits?|pet|hutch|kits?|does?|bucks?)\b)(?:\b(?:rabbits?|bunnies)\b[^?]*\b" + _PLANTS +
     r"\b|\b" + _PLANTS + r"\b[^?]*\b(?:rabbits?|bunnies)\b)",
     "Rabbits: a fence of chicken wire or hardware cloth 2 to 3 ft tall, the bottom 6 in buried or bent outward along "
     "the ground; row cover on young plants until then. They come at dawn and dusk, so that's when to look."),
    (r"(?![^?]*\b(?:day|hunting|eat|cook\w*|recipe)\b)\b(?:groundhogs?|woodchucks?)\b",
     "Groundhogs: a fence 3 to 4 ft tall with the top foot left loose and floppy (they climb), and the bottom buried a "
     "foot or bent out 2 ft; an electric strand 4 to 5 in off the ground outside it stops them. Live-trapping is legal "
     "in some places, not others: check your state's rules."),
    # a garden pest sweep (2026-12-13: 12 of 40 went to the model): early blight, insecticidal soap, grubs, holes in
    # beans, crop rotation, ants and earwigs, last so the older rows keep theirs
    (r"\bearly blight\b",
     "Early blight is a fungus of tomatoes and potatoes: brown spots with rings like a target, starting on the "
     "lowest, oldest leaves, which yellow and drop. Pull off spotted leaves as you see them, mulch so soil "
     "doesn't splash up, water at the base in the morning, give plants air, and rotate: no tomatoes or potatoes"
     " in that bed for 3 years. A copper or biological fungicide slows it, used as its label says."),
    (r"\b(?:make|mix)\w*\b[^?]*\binsecticidal soap\b|\binsecticidal soap\b[^?]*\brecipe\b",
     "Homemade insecticidal soap: about 1 tablespoon of pure liquid castile soap (not dish detergent, which has"
     " degreasers that burn leaves) per quart of water. Spray soft-bodied pests directly (aphids, whiteflies, "
     "mites), under the leaves, in the evening; it only works wet on them. Test one leaf and wait a day, and "
     "repeat every 4 to 7 days. A store-bought one is more reliable."),
    (r"\bgrubs?\b[^?]*\b(?:garden|beds?|soil|vegetables)\b|\b(?:garden|beds?|soil)\b[^?]*\bgrubs?\b",
     "White grubs in the garden (the C-shaped larvae of June and Japanese beetles): pick out the ones you dig "
     "up for the chickens or birds, and turn the soil in fall so birds get them. Beneficial nematodes watered "
     "into moist soil in late summer kill them safely; milky spore works in lawns against Japanese beetle "
     "grubs. A few grubs do little harm."),
    (r"\bbeans?\b[^?]*\bholes\b|\bholes\b[^?]*\bbeans?\b",
     "Holes in bean leaves, by the culprit: Mexican bean beetles (copper with black spots; yellow spiny larvae "
     "skeletonizing the undersides) and bean leaf beetles: handpick into soapy water and crush the yellow egg "
     "clusters; slugs (ragged holes, slime, at night); Japanese beetles (lacy leaves). Row cover until bloom "
     "keeps beetles off young plants."),
    (r"\brotat\w*\b[^?]*\bcrops?\b|\bcrop rotation\b",
     "Rotating crops against disease: group plants by family and move each family to a new bed every year, so a"
     " bed grows the same family only once every 3 to 4 years: nightshades (tomatoes, peppers, potatoes, "
     "eggplant), brassicas (cabbage, broccoli, kale), cucurbits (squash, cucumbers, melons), legumes (beans, "
     "peas), and roots and alliums. Beans after the heavy feeders return some nitrogen."),
    (r"\bants?\b[^?]*\b(?:garden|beds?|vegetables|plants?)\b",
     "Ants in the garden: mostly harmless, and they eat other pests, but they farm aphids for their honeydew, "
     "so a plant full of ants usually has aphids: wash those off and the ants leave. For a nest where it's a "
     "nuisance, flood it a few times or put down a borax and sugar bait out of reach of pets and children. Fire"
     " ants are another matter: ask your extension office."),
    (r"\bearwigs?\b",
     "Earwigs: they eat other pests and dead matter as well as seedlings and soft fruit. Trap them: a rolled-up"
     " damp newspaper or a short piece of hose laid out in the evening, emptied into soapy water each morning, "
     "or a shallow can of vegetable oil with a little soy sauce sunk in the soil. Clear boards and debris where"
     " they hide by day."),
    # a hundred-and-eleventh mixed day (2026-12-16): garden troubles said as they are
    (r"\b(?:green |snap |pole |bush |lima )?beans\b[^?]*\b(?:aren'?t|are not|not|won'?t|isn'?t) (?:producing|making beans|setting|flowering|growing beans|bearing)\b",
     "Beans not producing: heat is the usual cause (over about 90 F, or warm nights, and the flowers drop), so they "
     "pick up again when it cools. Too much nitrogen (rich manure or lawn fertilizer) gives big leafy plants and few "
     "beans; dry soil at flowering drops the blossoms too. Keep them evenly watered, and pick every day or two: "
     "beans left to ripen tell the plant it's done."),
    (r"\bcorn\b[^?]*\b(?:has|have|got|getting|full of) (?:worms?|caterpillars?|earworms?)\b|\bworms? in (?:the |my )?corn\b",
     "Worms in the tips of the ears are corn earworms: they eat the tip and the rest is fine, so cut that end off. To "
     "keep them out, put a few drops of mineral oil on the silks a few days after they appear, or spray BT on the "
     "silks. Holes in the stalks and leaves are European corn borer; plow or pull the old stalks in fall."),
    (r"\b(?:garden|beds?|soil|ground|yard)\b[^?]*\b(?:is |are )?(?:too wet|waterlogged|soggy|flooded|always wet|standing water)\b",
     "A garden that stays too wet: stay off it until it dries (walking or digging wet soil packs it hard). For good, "
     "raise the beds 8 to 12 in, work in compost to open the soil, and dig a shallow ditch or a gravel trench to "
     "carry water away from the low spot. Plants sitting in water for days rot at the roots."),
    (r"\b(?:pumpkin|squash|zucchini|cucumber|melon|watermelon)\b[^?]*\bvines?\b[^?]*\b(?:died|dying|dead|collapsed|wilted)\b",
     "Pumpkin or squash vines dying, by what you find: a hole and sawdust-like mush at the base is squash vine "
     "borer; gray bugs and yellow speckled leaves are squash bugs; wilting that comes back each evening then dies, "
     "with sticky strands when you cut a stem, is bacterial wilt from cucumber beetles. Pull dead vines to the trash, "
     "not the compost, and cover young plants with row cover until they flower next year."),
    (r"\btomato(?:es| plants?)?\b[^?]*\b(?:no|not any|aren'?t setting|not setting|won'?t set|without) (?:fruit|tomatoes)\b",
     "Tall tomato plants with no fruit: too much nitrogen (rich manure or lawn fertilizer) makes leaves instead of "
     "fruit, so stop feeding it nitrogen. Heat over about 90 F by day or 75 F at night, or below 55 F, drops the "
     "flowers; they set again when it eases. Give the plant a shake mid-morning to help pollinate, keep it watered "
     "evenly, and make sure it gets at least 6 to 8 hours of sun."),
)
_ASK = re.compile(r"^\s*(?:hey mia,? )?(?:my|our) |"  # a trouble said as it is (a sixth mixed sweep, 2026-12-14)
                  # ...and said any other way (a sixteenth, 2026-12-14): "there are slugs everywhere", "the deer ate
                  # my beans", "something dug up my garden", "I planted too early and it froze"
                  r"^\s*(?:hey mia,? )?(?:there(?:'s| is| are) |the (?:deer|rabbits?|hornworms?|slugs?|squirrels?|"
                  # the pests themselves said first (a hundred-and-fifty-first mixed sweep, 2026-12-17: "the aphids are
                  # all over the kale", "the cutworms cut down my seedlings")
                  r"aphids|(?:colorado )?potato beetles|squash bugs|cabbage worms|cucumber beetles|flea beetles|cut ?worms|"
                  r"(?:squash )?vine borers|powdery mildew|white ?flies|spider mites|grasshoppers|ants|stink bugs|"
                  r"leaf ?miners|raccoons|groundhogs?|woodchucks?|"
                  r"birds?|garden|beds?|weeds?|moles?|voles?|gophers?|soil|dirt|strawberr(?:y|ies)) |"
                  # a crop said as "the ..." too (a thirty-fifth mixed sweep, 2026-12-14: "the tomatoes are splitting"); a fruit tree
                  # too, a forty-second: "the fruit tree has aphids")
                  r"the (?:tomato(?:es)?|tomato (?:leaves|plants?)|zucchini|squash(?: vines?)?|cucumbers?|lettuce|"
                  r"spinach|beans?|peas|carrots|potatoes|onions|corn(?: ears)?|seedlings?|radish(?:es)?|broccoli|garlic(?: "
                  r"leaves)?|cabbages?|kale|peppers?|eggplants?|pumpkins?|melons?|sweet potatoes|herbs|basil|watermelons?|beets?|plants?|crops?|vegetables|compost(?: pile)?|raised beds?|(?:fruit|apple|pear|peach|plum|cherry) trees?) |(?:moles?|voles?|gophers?) (?:are|keep|have)\b|[^?]*\b(?:is|are) covered in (?:aphids|scale|mites)\b|[^?]*\bleaves (?:have|has|are covered in) (?:a )?white powder\b|something(?:'s| is)? (?:eating|digging|dug|got)\b|i planted\b)|"
                  r"\b(?:get rid of|stop|control|kill|keep|deal with|prevent|treat|what(?:'s| is) (?:eating|causing)|"
                  # a pest sweep (2026-12-11): what a trouble or a remedy is, and whether one is safe
                  r"what(?:'s| is) (?:damping[- ]off|dormant oil|bt|companion planting|neem(?: oil)?)|is neem(?: oil)? safe|"  # neem: sweep 571
                  r"what (?:eats|ate|keeps eating) |is (?:food grade )?diatomaceous "
                  r"earth safe|how (?:do|can|should) (?:i|we|you) (?:make|use|attract|mix)|why won'?t|"
                  r"what causes|why (?:are|is|do|does|aren'?t|isn'?t)|how (?:do|can|should) (?:i|we)|"
                  # a garden sweep two (2026-12-11): what a trouble is, by its name ("what is blossom end rot?")
                  r"what(?:'s| is| are) (?:a |an )?(?=[a-z -]*(?:rot|bugs?|borers?|beetles?|worms?|blight|mildew|bolting)\b)|"
                  # a trouble said as it is ("my squash plants are wilting": a garden sweep, 2026-12-10)
                  r"(?:are|is|keep) wilting|"
                  # a garden pest sweep (2026-12-13): holes, whether a remedy is safe or worth using, the good bugs,
                  # what's wrong with a crop, and rotating against disease
                  r"what(?:'s| is) making|is (?:neem(?: oil)?|insecticidal soap|bt|sevin) safe|should (?:i|we) use|"
                  r"what are (?:good|beneficial) (?:bugs|insects)|what(?:'s| is) wrong with|"
                  r"what(?:'s| is) early blight|how (?:do|can|should) (?:i|we) rotate)\b", re.I)


def _whole(pattern: str) -> str:
    """Pure logic. A row's pattern with its leading "(?!...)" exclusion made to look at the whole question: "^(?!...)"
    then anywhere after, so "why is my aquarium full of snails" is excluded wherever "snails" falls (the review)."""
    if not pattern.startswith("(?!"):
        return pattern
    depth, i = 0, 0
    while i < len(pattern):
        if pattern[i] == "\\":
            i += 2
            continue
        if pattern[i] == "(":
            depth += 1
        elif pattern[i] == ")":
            depth -= 1
            if depth == 0:
                break
        i += 1
    return "^" + pattern[:i + 1] + "[^?]*?(?:" + pattern[i + 1:] + ")"


TROUBLES_TWO = (  # a hundred-and-fifty-first mixed day (2026-12-17): garden pests and diseases said as they are, last
    (r"\bsquirrels?\b[^?]*\b(?:dig\w*|dug)\b[^?]*\b(?:bulbs?|tulips?|crocus\w*|garlic|seeds?|pots?|planters?)\b",
     "Squirrels digging up bulbs: lay chicken wire or hardware cloth flat over the bed right after planting (cover it with mulch; shoots grow through), or plant bulbs in wire cages. They leave daffodils, alliums and fritillaries alone, so mix those in. Clean up the papery skins after planting, since the smell draws them, and a sprinkle of cayenne or blood meal helps for a while."),
    (r"^(?![^?]*\b(?:how|prevent\w*|avoid)\b)[^?]*?\btomato(?:es| plants?| leaves)?\b[^?]*\bblight\w*\b|\bblight\w*\b[^?]*\btomato\w*\b",
     "Tomato blight: early blight starts as brown spots with rings (like a target) on the lowest leaves, moving up; late blight is fast, greasy dark patches on leaves and stems with white fuzz underneath in cool, wet weather. Pull off spotted leaves now (bag them, don't compost), mulch so soil doesn't splash up, water the soil not the leaves, and space and prune for air. A copper or chlorothalonil spray slows it. Late blight that's spreading: pull the plants. Next year: resistant varieties and plant tomatoes somewhere else."),
    (r"\bpeppers?\b[^?]*\b(?:spots?|spotted|specks?)\b",
     "Spots on pepper leaves: small, dark, water-soaked spots that turn brown with yellow edges are bacterial leaf spot, spread by splashing water in warm, wet weather. Pick off spotted leaves, water at the soil, mulch, and a copper spray slows it; don't work among wet plants. Pale speckles with fine webbing underneath are spider mites. Next year buy clean seed and rotate where peppers and tomatoes go."),
    (r"\bbeans?\b[^?]*\brust\w*\b|\brust\b[^?]*\bbeans?\b",
     "Bean rust: small, raised, rusty-brown spots (they rub off like powder) under the leaves, worst in humid weather. Pick off spotted leaves, water the soil in the morning, space the plants for air, and don't work in wet beans. A sulfur spray early slows it. Pull and bin the plants at season's end (not the compost), and next year rotate and grow a resistant variety."),
    (r"\bstink ?bugs?\b[^?]*\b(?:tomato\w*|peppers?|garden|plants?|beans?|okra|squash|fruit)\b",
     "Stink bugs on tomatoes and peppers leave cloudy, white or yellow spots under the skin where they sucked; the fruit is still fine to eat. Hand-pick them into soapy water early in the morning (they drop when disturbed, so hold the jar under them), check under leaves for their barrel-shaped egg clusters, and keep weeds down around the garden. Row cover keeps them off young plants."),
    (r"\bleaf ?miners?\b|\b(?:spinach|chard|beets?|lettuce)\b[^?]*\b(?:tunnels?|trails?|squiggl\w*|blotch\w*)\b",
     "Leaf miners: tunnels or pale blotches inside spinach, chard and beet leaves, from tiny larvae living between the leaf's layers. Pick off and bin the mined leaves (squish the larva first), cover the crop with row cover from planting so the flies can't lay eggs, and look under leaves for small white egg clusters to rub off. Sprays don't reach them inside. The rest of the leaf is safe to eat."),
)


def trouble(words: str) -> Optional[str]:
    """Pure logic. The garden trouble his words name (`TROUBLES`, then `TROUBLES_TWO`: squirrels at the bulbs, tomato
    blight, pepper leaf spot, bean rust, stink bugs, leaf miners, sweep 151; each row's exclusion over the whole question:
    `_whole`) when they ask what to do about it or why; None for anything else (another pest, a pet rabbit, an
    aquarium's snails, or a question that isn't about dealing with one); a trouble said as it is counts ("my
    zucchini are rotting on the end", "the tomatoes are splitting", a wilting plant, "there are slugs everywhere",
    "the deer ate my beans", "I
    planted too early and it froze", and a pest said first: "the aphids are all over the kale": `_ASK`)."""
    said = str(words or "")
    if not _ASK.search(said):
        return None
    for pattern, answer in TROUBLES + TROUBLES_TWO:
        if re.search(_whole(pattern), said, re.I):
            return answer
    return None


def register_garden_trouble_actions(registry) -> None:
    """Registers garden_trouble (the Knowledge app's, beside the garden's numbers): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="garden_trouble", domain="project_plans",
        description="A common garden pest or problem by name (aphids, squash bugs, hornworms, blossom end rot, "
                    "powdery mildew, deer, rabbits...) and the least harmful way to deal with it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: trouble(str(a.get("question") or "")) or (
            "Which pest or problem? Tell me what you see (the plant, the damage, any bugs) and I'll say what it is "
            "and the gentlest way to deal with it first."),
        prompt_arg="question", trigger_phrases=("get rid of aphids", "squash bugs", "blossom end rot")))
