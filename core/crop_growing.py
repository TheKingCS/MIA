"""
core.crop_growing
===================

How to grow the homestead's crops, one by one, and the common troubles, in code (a growing sweep, 2026-12-02: each
went to the model). An herb garden sweep (2026-12-12) put `HERB_GARDEN` first: chamomile grown, picked and dried,
comfrey grown, as the garden's tea and never drunk, yarrow and its folk use (told from the hemlocks), calendula and
its oil, echinacea and its roots, lavender grown, picked and dying, mint kept in, peppermint for tea, lemon balm,
plantain told, herb vinegar, thyme, sage, rosemary and its winter, and picking herbs so they keep growing and when;
a folk use carries the doctor line (`_ASK_FIRST`). A greenhouse and season sweep (2026-12-12) put `COVER` first: a cold frame in winter, a low
tunnel, row cover, greenhouse plastic, anchoring a hoop house, a hot bed, watering and pests under cover, a
walipini, a Chinese solar greenhouse, thermal mass, succession planting, a fall garden, frost-hardy vegetables, a
wall of water, the Persephone period, a greenhouse business and size, one from old windows, insulating, mold and
snow on a hoop house (a greenhouse's snow keeps the weather sweep's row). A winter sweep (2026-12-13) added garden beds put to bed, perennials in fall and roses to
`GARDEN_SEASON`. A berry sweep (2026-12-13) put `BERRIES`
first: planting strawberries, their first-year flowers, runners, June-bearing against everbearing, small berries,
winterizing; summer against fall raspberries, a trellis, picking; thornless blackberries; two blueberry bushes, the
years to a crop, red leaves, feeding them; berries in pots. `grow_rule` answers by what his words ask (`RULES`, each needing its crop): how to grow potatoes,
tomatoes, peppers, lettuce, beans, corn, zucchini, melons, pumpkins and squash, cucumbers, basil and herbs, kale,
broccoli, spinach, peas, beets, radishes and sunflowers (a planting sweep, 2026-12-11), carrots, onions from seed, strawberries, blueberries (and their pH), raspberries and asparagus (and
when to cut it); why carrots fork, peppers won't set, squash flowers fall and seedlings go leggy; and what grows well
together and what to keep from tomatoes; and (a sweep, 2026-12-02) a tomato's water and feeding; and (a garden
sweep, 2026-12-10, the first rows, with no crop named) watering the garden, faster compost, store-bought seed
potatoes, starting a raised bed and what grows in shade; and (a second garden sweep, 2026-12-11, `GARDEN_HOW`, checked first)
seed depth, saving and testing seed, pruning tomatoes and suckers, trellising, fertilizing and N-P-K (a planting
sweep, 2026-12-11, the first rows), companion planting, good neighbors, tomato blight, bitter cucumbers, hardening off, filling a raised bed, clay soil,
acid soil, how much compost, leaf mold, chicken manure, potatoes in a bucket, garlic, sweet potatoes, a longer season,
a cold frame, winter crops, mulch, drip irrigation and weeds. An indoor growing sweep (same day) added
`INDOOR_HOW`, checked first: houseplant watering, yellow and brown leaves, drooping, repotting, fungus gnats, light,
pothos cuttings, snake plants, succulents, a fiddle leaf fig, grow lights, transplanting seedlings, microgreens, sprouts,
mushrooms, a Kratky jar, a self-watering pot, overwintering peppers, a Christmas cactus, orchids, aloe, too much sun,
root rot and potting mix.
A watering sweep (2026-12-13) puts `WATERING` first of all: the time of day, drip and soaker hoses, run times,
how deep, overwatering, rain, seedlings, rain barrels, timers, ollas, raised beds, squash, saving water, mulch,
afternoon wilting, frost, being away, drip pressure and winterizing, and containers.
A compost and soil sweep (2026-12-12) puts `SOIL` ahead of both: greens to browns, a smelly or cold pile, how hot,
turning, meat and manure in compost, pet waste, compost tea, worm bins, biochar, hugelkultur, sheet mulching, raising
pH, sandy soil, nitrogen, amendments, green manure, sawdust, coffee grounds, humus, organic matter, mycorrhizae,
bokashi and a cold pile. A second (2026-12-13) puts `SOIL_BASICS` ahead of everything: what goes in compost and what
stays out, how long manure ages, worm castings and which worms, composting in winter, healthy soil, what mulch does,
compacted soil, yellowing plants and when soil needs nitrogen.

The usual guidance, said as such; his frost dates and the Planner's beds (core/garden_plans) give his own timing, and
a crop's days and depth are core/garden_facts'. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

_GROW = r"\b(?:how (?:do|can|should|would) (?:i|we|you) (?:grow|plant|raise|start)|growing|grow(?:ing)? guide|tips for growing)\b"

# (what his words ask, the answer), checked in order, the most exact first; each needs its crop
RULES = (
    # the garden's everyday questions with no crop named (a garden sweep, 2026-12-10: each went to the model)
    (r"\bhow (?:often|much)\b[^?]*\bwater\b[^?]*\b(?:vegetable )?garden\b|\bwater\w*\b[^?]*\b(?:morning|evening|night)\b[^?]*\b(?:or|vs\.?|versus)\b|"
     r"\bwhen (?:should|do) (?:i|we|you) water (?:the |my |our )?(?:vegetable )?garden\b",
     "A vegetable garden wants about an inch of water a week, rain included (a rain gauge or a tuna can in the bed "
     "measures it), more in hot, windy weather or sandy soil. Water deeply 2 or 3 times a week rather than a little "
     "every day, so the roots go down, at the base and in the morning so the leaves dry. Push a finger in: dry 2 in "
     "down means water. Mulch holds it; seedlings and new transplants need a little every day until they're rooted."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:make|start|build) (?:a |my |the )?compost(?: pile| heap)?\b|\bhow (?:do|can|should) (?:i|we|you) compost\b",
     "Making compost: a pile or bin about 3 ft each way, in a shady spot on bare soil. Layer about 3 parts brown "
     "(dry leaves, straw, shredded cardboard, wood chips) to 1 part green (grass clippings, kitchen scraps, coffee "
     "grounds, manure from plant-eaters), chopped small, kept damp like a wrung-out sponge. Turn it every week or two "
     "for a hot pile that's done in 1 to 3 months, or leave it for 6 to 12. No meat, dairy, grease, pet or human "
     "waste, or diseased plants. It's ready when it's dark and crumbly and smells like earth."),
    (r"\bcompost\b[^?]*\b(?:faster|quicker)\b",
     "Faster compost: about 3 parts brown (dry leaves, straw, cardboard) to 1 part green (grass, kitchen scraps, "
     "manure) by volume, chopped small, a pile at least 3 ft each way so it heats, damp like a wrung-out sponge, and "
     "turned every week or two to get air in. A hot pile (130 to 160 F in the middle) finishes in 1 to 3 months; a "
     "pile left alone takes a year. Too wet and smelly: add browns and turn it. Dry and cold: add greens and water."),
    (r"\b(?:potatoes|sweet potatoes|garlic)\b[^?]*\b(?:grocery|store|supermarket)\b",
     "You can, but it's a gamble: store potatoes are often treated to keep them from sprouting, and they can carry "
     "disease into your soil for years. Certified seed potatoes (from a garden store or seed company) are disease-"
     "checked and sprout reliably. If you try store ones, use organic ones that are already sprouting. Store garlic "
     "is often a variety grown far south of you, so it may not bulb well: buy seed garlic in the fall."),
    (r"\braised (?:garden )?beds?\b",
     "Starting a raised bed: 4 ft wide at most (so you reach the middle from each side), any length, 10 to 12 in "
     "deep, in at least 6 to 8 hours of sun. Untreated wood (cedar lasts longest), metal or block; skip old railroad "
     "ties and old pressure-treated wood (creosote and arsenic). Lay cardboard on the grass, then fill with about 60% "
     "topsoil and 40% compost; ask MIA how much soil a bed needs and she works the cubic yards."),
    # sweep 615: the easiest vegetables for a first garden (went to the model)
    (r"\b(?:easiest|easy|simplest|beginner)\b[^?]*\b(?:vegetables?|veggies|crops?|things)\b[^?]*\bgrow\w*\b|\b(?:vegetables?|veggies)\b[^?]*\b(?:easiest|easy|simplest)\b[^?]*\bgrow\b"
     r"|\bwhat\b[^?]*\bgrow\b[^?]*\b(?:first|beginner'?s?) garden\b",
     "The easiest vegetables for a first garden: bush beans, zucchini and summer squash, radishes, lettuce and "
     "other salad greens, kale and chard, cherry tomatoes (more forgiving than big slicers), peas in the cool of "
     "spring, and potatoes. Herbs like basil, parsley, chives and mint are easy too (mint in a pot: it spreads). "
     "Start small, a bed or two in full sun near a hose, and grow what you like to eat."),
    (r"\bshade\b",
     "What grows in part shade (3 to 6 hours of sun): leafy crops do best, lettuce, spinach, kale, chard, arugula and "
     "Asian greens, then peas, radishes, beets, green onions and herbs like parsley, mint and cilantro. In summer they "
     "bolt later in shade. Fruiting crops (tomatoes, peppers, squash, corn, melons) need full sun, 6 to 8 hours or more. "
     "Nothing much grows in deep shade."),
    (r"\bsweet potato", None),  # not these: sweet potatoes are their own crop (slips, heat), the model's for now
    # a tomato's water and feeding (a sweep, 2026-12-02: each went to the model)
    # a grown plant's, never a seedling's or a start's (the review)
    (r"^(?![^?]*\b(?:seedlings?|leggy|starts?|indoors|transplants?|seeds?)\b)[^?]*?(?:\b(?:water\w*|how much water|how "
     r"often)\b[^?]*\btomato(?:es)?\b|\btomato(?:es)?\b[^?]*\b(?:water\w*|watered)\b)",
     "Tomatoes: about 1 to 2 inches of water a week, given deep at the base 2 or 3 times a week (more often in pots and "
     "heat, every day in a hot spell), never a little every day; mulch to hold it even. Water the soil, not the "
     "leaves, in the morning. Steady water stops blossom-end rot and split fruit; once fruit ripens, a little less "
     "sharpens the flavor."),
    (r"^(?![^?]*\b(?:seedlings?|leggy|starts?|indoors|transplants?|seeds?)\b)[^?]*?(?:\b(?:fertili[sz]\w*|feed\w*|compost|"
     r"side[- ]?dress\w*)\b[^?]*\btomato(?:es)?\b|\btomato(?:es)?\b[^?]*\b(?:fertili[sz]\w*|feed\w*|side[- ]?dress\w*)\b)",
     "Feeding tomatoes: compost or a balanced fertilizer (like 10-10-10, or 5-10-10) worked in at planting; then "
     "side-dress when the first fruit sets, about a tablespoon of fertilizer or a shovel of compost around each plant, "
     "and again every 3 to 4 weeks while they fruit. Go easy on nitrogen: too much grows leaves and few tomatoes. A "
     "soil test says what your bed lacks."),
    (_GROW + r"[^?]*\bpotato(?:es)?\b",
     "Potatoes: plant certified seed potatoes (cut to 2 oz pieces with 2 eyes, dried a day) 4 in deep and a foot apart "
     "in rows 30 in apart, 2 to 4 weeks before your last frost, in loose soil with a pH about 5.0 to 6.0 (below 5.5 "
     "holds scab down; no fresh "
     "manure or wood ash: they bring scab). Hill soil or straw up around the stems as they grow so no tuber sees light "
     "(green is poison), water evenly about an inch a week, and watch for Colorado potato beetles (hand-pick them and "
     "their orange eggs). New potatoes 2 to 3 weeks after flowering; storage potatoes 2 weeks after the vines die."),
    (_GROW + r"[^?]*\btomato(?:es)?\b",
     "Tomatoes: start seed indoors 6 to 8 weeks before your last frost, harden them off a week, and plant out when "
     "nights stay above 50 F, deep, burying the stem up to the first leaves (it roots). Full sun, 18 to 36 in apart, "
     "staked or caged; compost in the hole and a little lime or eggshell if your soil's acid. Water deeply and evenly "
     "(uneven water brings blossom end rot and splitting), mulch, and keep water off the leaves. Pinch suckers on "
     "staked vines; pick at first blush and let them finish indoors if birds find them."),
    (_GROW + r"[^?]*\b(?:peppers?|chiles?|chilies|jalapen\w*)\b",
     "Peppers: start seed indoors 8 to 10 weeks before your last frost on heat (they want 80 F soil to sprout), plant "
     "out 2 weeks after the frost when nights stay above 55 F, 18 in apart in full sun. Warm soil matters more than "
     "anything (black plastic or wait); even water, a stake for heavy plants, and go easy on nitrogen or you'll get "
     "leaves, not peppers. Hot peppers are hotter with a little drought stress near harvest."),
    # more crops, one by one (a planting sweep, 2026-12-11: each went to the model); most exact first
    (_GROW + r"[^?]*\blettuces?\b|" + _GROW + r"[^?]*\bsalad greens\b",
     "Lettuce: a cool-season crop. Sow seed 1/8 in deep (it needs light to sprout) from 4 weeks before your last frost, "
     "and again every 2 weeks for a steady supply, or set out transplants. Part shade is fine and helps in heat. Keep "
     "it evenly moist; pick outer leaves of leaf lettuce from about 30 days, or cut heads whole. Hot weather makes it "
     "bolt (send up a stalk) and turn bitter: sow again in late summer for fall."),
    (_GROW + r"[^?]*\b(?:green |pole |bush |snap |dry |string )?beans?\b",
     "Beans: sow straight in the garden 1 in deep once the soil is warm (60 F, after your last frost), 2 to 4 in apart; "
     "they don't like transplanting. Bush beans need no support and come all at once; pole beans need a trellis 6 to 8 "
     "ft tall and bear all summer. Full sun, little fertilizer (they make their own nitrogen), water at the soil. Pick "
     "snap beans every few days while they're slender, so the plant keeps making them."),
    (_GROW + r"[^?]*\b(?:sweet )?corn\b",
     "Corn: sow seed 1 to 1 1/2 in deep after your last frost, when the soil is 60 F, in a block of at least 4 short "
     "rows rather than one long row (it's wind-pollinated, and a block fills the ears). Seeds 8 to 12 in apart, full "
     "sun, plenty of nitrogen (compost, then a side-dressing when it's knee-high), and steady water at tasseling. Pick "
     "sweet corn when the silks are brown and a kernel pressed with a nail squirts milky juice, about 3 weeks after the "
     "silks show."),
    (_GROW + r"[^?]*\bzucchinis?\b|" + _GROW + r"[^?]*\bsummer squash\b",
     "Zucchini and summer squash: sow 1 in deep after your last frost in warm soil (or transplant carefully), 2 to 3 ft "
     "apart, full sun, rich soil with compost. Water at the base. One or two plants feed a family. Pick at 6 to 8 in "
     "every day or two; big ones slow the plant. Watch for squash bugs and vine borers (a wilting plant with sawdust at "
     "the base): check under leaves and cover young plants with row cover until they flower."),
    (_GROW + r"[^?]*\bwatermelons?\b|" + _GROW + r"[^?]*\b(?:cantaloupes?|musk ?melons?|melons?)\b",
     "Melons: they want heat. Sow 1 in deep, or set out transplants, 2 weeks after your last frost when the soil is 70 "
     "F; black plastic or mulch warms it. Full sun, rich soil, 3 to 4 ft apart (or trellised with slings for small "
     "ones). Water deeply until the fruit is full size, then ease off for sweetness. A watermelon is ripe when the curly "
     "tendril by the fruit dries brown and the belly turns creamy yellow; a cantaloupe slips off the vine with a light "
     "push."),
    (_GROW + r"[^?]*\bpumpkins?\b|" + _GROW + r"[^?]*\bwinter squash\b|" + _GROW + r"[^?]*\bsquash\b",
     "Pumpkins and winter squash: sow 1 in deep after your last frost in warm soil, in hills 4 to 6 ft apart (they "
     "sprawl), full sun, lots of compost. Water deeply at the base, and mulch. For Halloween pumpkins, plant in late "
     "spring to early summer (90 to 120 days). Harvest when the rind won't dent under a fingernail and the stem is "
     "corky, before a hard frost; cure them in the sun or a warm room 10 days to keep for months."),
    (_GROW + r"[^?]*\bcucumbers?\b",
     "Cucumbers: sow 1 in deep after your last frost in warm soil, or transplant gently. Full sun, rich soil, a trellis "
     "4 to 6 ft tall (straighter fruit, fewer diseases, less room). Water deeply and evenly (dry spells make them "
     "bitter). Pick at the size the variety says, every day or two in summer: yellow, overgrown ones stop the plant. "
     "Cucumber beetles spread wilt: row cover until they flower."),
    (_GROW + r"[^?]*\bbasil\b",
     "Basil: start seed indoors 6 weeks before your last frost or sow outside once nights stay above 50 F (cold blackens "
     "it). Full sun, rich, well-drained soil, 12 in apart, water at the base. Pinch the tips above a pair of leaves "
     "from 6 in tall, and pinch off flower buds, so it bushes out; harvest from the top often. It's the first thing a "
     "frost kills."),
    (_GROW + r"[^?]*\bherbs?\b",
     "Herbs: most want full sun and well-drained, not rich soil. Perennials (thyme, oregano, sage, rosemary, chives, "
     "mint) come back each year: mint and oregano spread, so give mint a pot. Annuals (basil, dill, cilantro, parsley "
     "as a biennial) are sown each spring; sow cilantro and dill every few weeks as they bolt fast. Harvest often from "
     "the top, before they flower, for the best flavor. Rosemary dies in hard cold: a pot brought in."),
    (_GROW + r"[^?]*\b(?:kale|collards?|collard greens)\b",
     "Kale and collards: sow 1/2 in deep 4 to 6 weeks before your last frost, or set out transplants, 12 to 18 in "
     "apart, in full sun to part shade, rich soil with compost and steady water. Pick the lower leaves and leave the top "
     "growing, and it'll give for months; frost sweetens it, and it often lasts into winter. Cabbage worms: pick them "
     "off or cover with row cover."),
    (_GROW + r"[^?]*\b(?:broccoli|cauliflower|cabbages?|brussels sprouts)\b",
     "Broccoli and its kin (cabbage, cauliflower): start indoors 6 to 8 weeks before your last frost and set out 2 to 4 "
     "weeks before it, 18 in apart; or plant in midsummer for a fall crop, which is often better. Full sun, rich soil, "
     "steady water and nitrogen. Cut broccoli's main head while the buds are tight and green, with a few inches of "
     "stem, and side shoots keep coming. Row cover against cabbage worms."),
    (_GROW + r"[^?]*\bspinach\b",
     "Spinach: cool weather only. Sow 1/2 in deep as soon as the soil can be worked, 4 to 6 weeks before your last "
     "frost, and again in late summer for fall; it bolts in long, hot days. 3 to 4 in apart, rich soil, steady water. "
     "Pick outer leaves from about 40 days, or cut the whole plant. Swiss chard or New Zealand spinach takes the "
     "summer's heat in its place."),
    (_GROW + r"[^?]*\b(?:snap |snow |shelling |sugar snap |garden )?peas\b",
     "Peas: one of the first crops. Sow 1 in deep, 2 in apart, 4 to 6 weeks before your last frost, as soon as the "
     "soil can be worked; they sprout in cool soil. Give them a trellis or netting 4 to 6 ft tall (a short fence for "
     "bush types). Little fertilizer. Pick every couple of days once pods fill; heat over about 80 F ends them, so a "
     "fall sowing 8 to 10 weeks before frost works too."),
    (_GROW + r"[^?]*\bbeets?\b",
     "Beets: sow 1/2 in deep 2 to 4 weeks before your last frost and every few weeks after, until midsummer. Each "
     "\"seed\" is a cluster, so thin to 3 to 4 in apart (eat the thinnings as greens). Loose soil with no fresh manure, "
     "steady water (dry spells make them woody). Pull at 1 1/2 to 3 in across, about 50 to 60 days."),
    (_GROW + r"[^?]*\bradish(?:es)?\b",
     "Radishes: the quickest crop. Sow 1/2 in deep from 4 weeks before your last frost, 1 in apart, and again every 1 "
     "to 2 weeks; ready in 3 to 4 weeks. Steady moisture keeps them mild and crisp; heat and dry soil make them hot "
     "and pithy, so skip midsummer and sow again in fall. Pull them as soon as they're sized."),
    (_GROW + r"[^?]*\bsunflowers?\b",
     "Sunflowers: sow 1 in deep straight in the garden after your last frost, 6 in apart and thinned to 1 1/2 to 2 ft "
     "for the big ones. Full sun, any decent soil, water to get them going; tall ones may need a stake. For seeds, cut "
     "the head when its back turns yellow-brown and the seeds are plump, and hang it to dry with a paper bag over it "
     "against birds."),
    (_GROW + r"[^?]*\bcarrots?\b",
     "Carrots: sow seed 1/4 in deep straight in the garden (they don't transplant) from 2 to 3 weeks before your last "
     "frost, in loose, stone-free soil with no fresh manure. Keep the top moist until they're up (1 to 3 weeks: a board "
     "or burlap over the row helps), thin to 2 to 3 in apart, and sow a row every 3 weeks for a steady crop. Hill soil "
     "over green shoulders; a fall sowing sweetens after frost."),
    (_GROW + r"[^?]*\bonions?\b",
     "Onions from seed: start indoors 10 to 12 weeks before your last frost, 4 to 6 seeds a cell, and give them a haircut "
     "to 3 to 4 in whenever they flop. Plant out 4 weeks before the frost, 4 in apart, shallow. Pick the right day "
     "length: long-day kinds in the north, short-day in the south, intermediate between (the bulb starts when the days "
     "reach its length). Weed often (they hate competition), water evenly, and stop watering once the tops start to "
     "fall."),
    (_GROW + r"[^?]*\bstrawberr\w*\b|\b(?:how far apart|spacing)\b[^?]*\bstrawberr\w*\b",
     "Strawberries: plant crowns in early spring, 12 to 18 in apart in rows 3 to 4 ft apart (they fill in with "
     "runners), the crown right at the soil line, in full sun and well-drained soil with a pH about 5.5 to 6.5. "
     "June-bearers: pick off the first year's flowers for big plants and a big crop the next June; everbearers and "
     "day-neutrals: pinch flowers until July, then let them fruit. Mulch with straw and renew the bed "
     "every 3 to 4 years."),
    (r"\b(?:ph|acid\w*|soil)\b[^?]*\bblueberr\w*\b|\bblueberr\w*\b[^?]*\b(?:ph|acid\w*)\b",
     "Blueberries need acid soil, pH about 4.5 to 5.5: test first, and lower it with elemental sulfur worked in a year "
     "ahead (about 1 lb per 100 sq ft drops sandy soil about one point, clay needs more), peat moss in the planting "
     "hole, and pine bark or needle mulch. Never lime or wood ash near them. Yellow leaves with green veins mean the pH "
     "is too high."),
    (_GROW + r"[^?]*\bblueberr\w*\b",
     "Blueberries: acid soil is everything (pH 4.5 to 5.5: ask \"what pH do blueberries need?\"), full sun, plants 4 to "
     "6 ft apart, two or more varieties for better crops (highbush in the north, rabbiteye in the south). Plant at the "
     "depth they grew, mulch 3 to 4 in of pine bark or sawdust, water an inch a week (shallow roots), and pick off the "
     "flowers the first two years. Net them against birds. Full crops at about year 6 to 8, for decades."),
    (_GROW + r"[^?]*\b(?:raspberr\w*|blackberr\w*)\b|\b(?:how far apart|spacing)\b[^?]*\braspberr\w*\b",
     "Raspberries: plant canes in early spring, 2 to 3 ft apart in rows 6 to 8 ft apart, in full sun and well-drained "
     "soil (never where tomatoes, potatoes or peppers grew: wilt), with a T-trellis or wires to hold them. Mulch, an "
     "inch of water a week, and a little compost each spring. Fall-bearing kinds are the easiest: mow them to the ground "
     "in late winter. Ask \"when do I prune raspberries?\" for the summer-bearers' pruning."),
    (r"\b(?:when|how soon|how long)\b[^?]*\b(?:harvest|cut|pick)\b[^?]*\basparagus\b|\basparagus\b[^?]*\b(?:harvest|cut|pick)\b",
     "Asparagus: don't cut it the first year after planting crowns; the second year, a couple of weeks; from the third, "
     "6 to 8 weeks each spring, cutting every spear 6 to 8 in tall at the soil line, every day or two. Stop when spears "
     "come up pencil-thin, and let the ferns grow all summer: they feed next year's crop. Cut the brown ferns in late "
     "fall or early spring."),
    (_GROW + r"[^?]*\basparagus\b",
     "Asparagus: a 20-year crop, so pick its spot well (full sun, well-drained, weed-free, pH about 6.5 to 7). Plant "
     "1-year crowns in early spring in a trench 6 to 8 in deep, 12 to 18 in apart, roots spread, covered with 2 in of "
     "soil and filled in as the shoots grow. Weed it hard (it can't compete), mulch, and wait: a light cut the second "
     "year, full harvests from the third. About 10 to 20 crowns a person."),
    (r"\bcarrots?\b[^?]*\b(?:split\w*|crack\w*)\b",
     "Split or cracked carrots come from water: a dry spell, then a soaking (the root swells faster than its skin), or "
     "being left in the ground well past their time. Water evenly, about an inch a week, mulch to hold it, and pull them "
     "when they're ready."),
    (r"\bcarrots?\b[^?]*\b(?:fork\w*|twist\w*|stubby|hairy|deformed|misshapen)\b",
     "Forked or twisted carrots come from the soil: stones, clods, hard layers or fresh manure (too much nitrogen) push "
     "the root aside. Loosen the bed a foot deep, sift out stones, use only well-rotted compost, and sow them where they "
     "grow (transplanting forks them too). Hairy carrots mean too much nitrogen; stubby ones, heavy soil (try short "
     "kinds like Danvers or Chantenay)."),
    # "why won't my peppers produce" (went to the model): sweep 615
    (r"\b(?:aren'?t|not|won'?t)\b[^?]*\bpeppers?\b[^?]*\b(?:produc\w*|set\w*|fruit\w*)\b|\bpeppers?\b[^?]*\b(?:not producing|no peppers|won'?t (?:set|produce|fruit|flower)|not (?:setting|fruiting)|"
     r"aren'?t (?:producing|setting|fruiting)|(?:flowers?|blossoms?) (?:fall|drop)\w*|(?:dropping|losing) (?:their |the |all their )?(?:flowers|blossoms))\b",
     "Peppers not setting fruit: heat (they drop blossoms above about 90 F days or 75 F nights) or cold under 60 F "
     "nights, too much nitrogen (all leaves), uneven water, or too little sun. Wait out a heat wave (they set again when "
     "it cools), water deeply and evenly, mulch, and feed with something lower in nitrogen. A gentle shake of the "
     "plants at midday helps pollination."),
    (r"\b(?:squash|zucchini|cucumbers?|pumpkins?|melons?)\b[^?]*\b(?:flowers?|blossoms?)\b[^?]*\b(?:fall\w*|drop\w*|"
     r"wither\w*)\b|\b(?:squash|zucchini|cucumbers?|pumpkins?)\b[^?]*\b(?:(?:not|aren'?t|isn'?t|won'?t) (?:setting|producing)|no fruit|fruit (?:rots|"
     r"shrivels|falls off))\b",
     "Squash flowers falling is normal at first: the first ones are male (no tiny fruit behind the flower), and they "
     "drop after a day. If female flowers (with a tiny squash behind them) wither too, they weren't pollinated: few bees, "
     "rain or heat. Hand-pollinate in the morning: pick a male flower, peel its petals and dab its pollen onto the "
     "female's center. Plant flowers nearby for bees and skip insecticides while they bloom."),
    # sweep 556: rainwater on the garden (the model's)
    (r"\b(?:water|watering|use|using|irrigat\w*)\b[^?]*\b(?:garden|vegetables|plants|beds?|crops?)\b[^?]*\brain ?water\b|"
     r"\brain ?water\b[^?]*\b(?:garden|vegetables|plants|beds?)\b|\brain ?barrel water\b[^?]*\b(?:garden|vegetables|plants)\b",
     "Rainwater on the garden: yes, plants like it better than chlorinated or hard water. On vegetables, water the "
     "soil, not the leaves, and rinse what you pick, since a roof's runoff carries bird droppings and dust; a "
     "first-flush diverter helps. Skip runoff from a roof treated with moss killer or with treated wood shakes. Use a "
     "barrel within a week or two in warm weather, before it goes stale."),
    # sweep 547: light for seedlings (the model's)
    (r"\bhow (?:much|many hours of) light\b[^?]*\b(?:seedlings?|starts|seeds?)\b|\b(?:seedlings?|starts)\b[^?]*\bhow many hours\b[^?]*\blights?\b|\blight for (?:my |the )?seedlings\b",
     "Light for seedlings: 14 to 16 hours a day under lights (a plug-in timer helps), with 8 hours of dark; more "
     "than 18 doesn't help. Keep a shop light or LED grow light 2 to 4 inches above fluorescents or 6 to 12 above "
     "most LEDs, raising it as they grow. A sunny south window alone is usually too little in late winter, which "
     "is what makes them leggy."),
    (r"\b(?:seedlings?|starts|transplants)\b[^?]*\b(?:leggy|stretch\w*|tall and thin|spindly|floppy)\b|^(?![^?]*\b(?:houseplants?|plant|pothos|succulents?|indoor)\b)[^?]*\bleggy\b",
     "Leggy seedlings want more light: a shop light or LED grow light 2 to 4 in above them, on 14 to 16 hours a day, "
     "raised as they grow (a sunny window isn't enough). Keep it cooler (60 to 70 F once they're up), brush your hand "
     "across them daily or run a fan to make them sturdy, and don't start them too early. Bury leggy tomatoes deeper at "
     "transplant; other leggy ones can be potted up a little deeper."),
    # sweep 337: "what should I plant where the tomatoes were", "what can I plant after tomatoes" (the model's)
    (r"\b(?:plant|grow|put)\b[^?]*\b(?:after|where)\b[^?]*\b(?:tomato\w*|potato\w*|peppers?|eggplants?|cabbage|broccoli|"
     r"kale|brassicas?|beans?|peas|corn|squash|cucumbers?|melons?|onions?|garlic|carrots?|lettuce)\b(?: (?:was|were|grew|"
     r"used to be))?",
     "Rotate by family, so the same family isn't in a bed more than one year in three or four: after tomatoes, peppers, "
     "potatoes or eggplant (the nightshades), plant beans or peas (they add nitrogen), then the cabbage family, then "
     "roots and onions. After beans or peas, heavy feeders like corn, squash or the cabbage family do well. After the "
     "cabbage family, roots, onions or the tomato family. Squash, cucumbers and melons are one family too; keep them "
     "moving. A cover crop of clover or rye over winter helps any bed."),
    # sweep 601: plants that repel bugs (it went to the model); before the last three rows, which
    # grow_rule reads by position for "together"
    (r"\b(?:plants?|flowers?|herbs?)\b[^?]*\b(?:repel|repels|keep away|keeps away|deter|deters)\b[^?]*\b(?:bugs?|insects?|pests?|mosquito\w*|flies)\b"
     r"|\b(?:plants?|flowers?|herbs?)\b[^?]*\b(?:keep|keeps) (?:bugs?|insects?|pests?|mosquito\w*|flies) away\b",
     "Plants that repel bugs: fewer than the claims say. Growing citronella, lavender or marigolds won't keep "
     "mosquitoes off a porch (crushed leaves rubbed on skin help a little, briefly). What works in a garden: strong "
     "herbs and onions mixed among crops confuse some pests' noses; nasturtiums draw aphids off other plants; "
     "marigolds' roots cut root-knot nematodes when grown thickly a season ahead; and dill, fennel, yarrow, alyssum "
     "and other small flowers bring in the ladybugs, lacewings and wasps that eat pests, which helps most."),
    # sweep 337: "can I plant potatoes next to tomatoes", "can tomatoes and potatoes be planted together"
    (r"^\s*(?:hey mia,? )?(?:can|should) (?:i|we|you) (?:plant|grow|put) (?:my |the )?(?:potato\w*|tomato\w*) (?:next to|near|"
     r"with|beside) (?:my |the )?(?:tomato\w*|potato\w*)|^\s*(?:hey mia,? )?(?:can|should) (?:potato\w* and tomato\w*|tomato\w* "
     r"and potato\w*) (?:be planted|be grown|go|grow) together",
     "Better not: potatoes and tomatoes are the same family and share early and late blight, so either one can give it "
     "to the other, and a bed of both is twice the target. Keep them at least 10 feet apart if you can, and don't put "
     "either where the other grew in the last 3 to 4 years. Good with tomatoes instead: basil, marigolds, carrots, "
     "onions and lettuce."),
    (r"\b(?:shouldn'?t|should not|can'?t|cannot|not|never|don'?t|bad to)\b[^?]*\b(?:plant|grow)\b[^?]*\b(?:next to|near|with|beside)\b[^?]*"
     r"\btomato(?:es)?\b|\bbad companions?\b[^?]*\btomato\w*\b",
     "Keep from tomatoes: potatoes, peppers and eggplant in the same spot year to year (they share blight and wilt: "
     "rotate the family on a 3 to 4 year cycle), corn (the same worm, the earworm), fennel, brassicas like cabbage and "
     "broccoli, and black walnut trees (their roots poison tomatoes). Good with them: basil, marigolds, carrots, onions, "
     "lettuce and borage."),
    (r"\b(?:plant|grow)\w*\b[^?]*\btogether\b|\bcompanion plant\w*\b|\bplant (?:next to|near|beside|with) "
     r"(?:my |the |a )?(?:tomato\w*|potato\w*|peppers?|carrots?|onions?|beans?|peas|corn|squash|cucumbers?|cabbage|"
     r"lettuce)\b|\bgood companions? (?:for|of) "
     r"(?:my |the |a )?(?:tomato\w*|potato\w*|peppers?|carrots?|onions?|beans?|peas|corn|squash|cucumbers?|cabbage|"
     r"lettuce|vegetables?|garden|herbs?)\b",
     "Good neighbors in the garden: tomatoes with basil, marigolds, carrots and onions; the three sisters, corn, pole "
     "beans and squash; carrots with onions and leeks; cabbage family with dill, onions and nasturtiums; beans and peas "
     "near nearly anything but onions and garlic. Keep apart: onions and garlic from beans and peas, the tomato family "
     "from fennel and walnut trees, and potatoes from tomatoes. Most of it is helping bees and confusing pests; "
     "rotation matters more."),
)


# a second garden sweep (2026-12-11: 21 of 40 went to the model), checked before `_NOT_GROWING` and the crop rows so a
# bucket of potatoes or a raised bed's fill is answered; each needs its own subject
# indoors: houseplants, seedlings under lights and growing inside (an indoor growing sweep, 2026-12-11: 30 of 40
# went to the model); checked before everything else in grow_rule
# Compost and soil, checked first (a compost and soil sweep, 2026-12-12: 31 of 40 went to the model). The older rows
# keep making compost, clay, acid soil, how much compost, leaf mold and chicken manure.
# growing under cover and stretching the season (a greenhouse and season sweep, 2026-12-12: 27 of 40 went to the
# model); checked first. The greenhouse course's own lessons (heat, ventilation, winter crops, pollination,
# whiteflies) answer before any of these.
# the herb garden: growing, harvesting and drying the kitchen and medicinal herbs (an herb garden sweep, 2026-12-12: 30
# of 40 went to the model, and a harvest's "which crop?" and fire cider's fire-making page were wrong), checked first;
# what a herb is used for is the folk use, said as such, with core/craft_rules.HERBS' doctor line
_ASK_FIRST = (" Ask a doctor or pharmacist first when pregnant or nursing, for a child, or alongside medicines, and see "
              "one for anything that doesn't clear up.")
# The seasonal sweep (2026-12-12: each went to the model), checked first: dividing perennials and when manure goes on.
GARDEN_SEASON = (
    # a winter sweep (2026-12-13): beds put to bed, perennials in fall, roses through winter
    # an eighty-eighth mixed day (2026-12-15): potatoes, onions, garlic and root crops said as they are, each went to the model
    # an eighty-ninth mixed day (2026-12-15): squash, cucumbers and melons said as they are, each went to the model
    # a ninetieth mixed day (2026-12-15): tomatoes, peppers and eggplant said as they are, each went to the model
    # a ninety-first mixed day (2026-12-15): greens, cabbage family, beans and peas said as they are, each went to the model
    # a ninety-second mixed day (2026-12-15): seed starting, sweet corn and weeds said as they are, each went to the model
    (r"\bseedlings?\b[^?]*\bleaves\b[^?]*\b(?:curl\w*|cupp\w*|twist\w*)\b",
     "Seedling leaves curling: under a light, curling up or brown edges mean too much heat or light too close (raise "
     "it to 3 to 4 in for LEDs, check it's not hot to the touch); curling down with dark leaves is overwatering or too "
     "much feed. Let the mix dry a little between waterings and feed at quarter strength once true leaves show."),
    (r"\bseeds?\b[^?]*\bcame up\b[^?]*\b(?:disappeared|vanished|gone)\b|\bseedlings?\b[^?]*\b(?:disappeared|vanished|eaten overnight|got eaten)\b",
     "Seedlings that came up and then vanished were eaten: slugs and snails (slime, at night), cutworms (cut off at "
     "the soil line), or birds pulling sprouts (peas, corn, beans). Check by flashlight after dark. Boards or beer traps "
     "for slugs, a cardboard collar around each stem for cutworms, and netting or row cover until they're bigger."),
    (r"\bseedlings?\b[^?]*\b(?:stunted|not growing|stopped growing|stalled)\b",
     "Stunted seedlings: usually hungry or cold. Seed-starting mix has little food, so once the first true leaves "
     "show, feed with a quarter-strength liquid fertilizer weekly, and pot up into bigger pots when roots fill the cell. "
     "Cold soil (below 60 F for peppers and tomatoes) stalls them too; a heat mat helps."),
    (r"^(?!.*\b(?:popcorn|cornbread|corn ?meal|cornstarch|corn syrup|creamed|canned|frozen|chowder|soup|tortillas?|grits|corn dogs?|corned beef|on the cob was)\b).*\bcorn\b[^?]*\btassels?\b[^?]*\b(?:early|too soon|before)\b",
     "Corn tasseling early, while short: stress: drought, cold, crowding or poor soil, or a quick early kind. It will "
     "still make ears if the silks appear and get pollen, but they may be small. Water deeply at tasseling and silking, "
     "side-dress with nitrogen when it's knee high, and plant in blocks of at least 4 rows."),
    (r"^(?!.*\b(?:popcorn|cornbread|corn ?meal|cornstarch|corn syrup|creamed|canned|frozen|chowder|soup|tortillas?|grits|corn dogs?|corned beef|on the cob was)\b).*\bcorn\b[^?]*\b(?:ear ?worms?|worms? in the (?:ears?|tips?))\b|\bcorn ?earworms?\b",
     "Corn earworms eat the tip of the ear. A few drops of mineral oil (or oil with Bt) on the silks 3 to 7 days after "
     "they appear stops most of them; a clothespin on the tip of the silk also helps. Damage is only at the tip: cut it "
     "off and the rest of the ear is fine. Early plantings miss the worst."),
    (r"^(?!.*\b(?:popcorn|cornbread|corn ?meal|cornstarch|corn syrup|creamed|canned|frozen|chowder|soup|tortillas?|grits|corn dogs?|corned beef|on the cob was)\b).*\b(?:sweet corn\b[^?]*\b(?:not|isn'?t|aren'?t) sweet|corn\b[^?]*\b(?:starchy|bland|tasteless))\b",
     "Sweet corn that isn't sweet was picked too late, or kept too long: the sugar turns to starch within hours of "
     "picking. Pick when the silks are brown and dry and a kernel gives milky juice when pressed, then cook or chill it "
     "right away. Sweet kinds planted next to field corn or popcorn can cross and turn starchy; keep them apart."),
    (r"\bcorn\b[^?]*\bleaves\b[^?]*\b(?:roll\w*|curl\w*)\b",
     "Corn leaves rolling up is the plant saving water: it's dry or hot. Water deeply right away, especially from "
     "tasseling on, when dry soil means poorly filled ears. Mulch helps. Leaves that roll in the afternoon and open "
     "again by evening are coping; rolled by morning means it badly needs water."),
    (r"\braccoons?\b[^?]*\bcorn\b",
     "Raccoons take sweet corn the night before you'd pick it. What works: a two-wire electric fence (wires at about "
     "4 and 8 in high) switched on as the silks start to brown; or taping each ear to the stalk, or a paper bag over "
     "each ear. Pick at the first sign of ripeness. Lights and radios work for a night or two."),
    (r"^(?!.*\b(?:popcorn|cornbread|corn ?meal|cornstarch|corn syrup|creamed|canned|frozen|chowder|soup|tortillas?|grits|corn dogs?|corned beef|on the cob was)\b).*\bcorn\b[^?]*\b(?:short|stunted|small|yellow\w*)\b",
     "Short or yellowish corn is usually hungry for nitrogen (pale yellow running up the middle of the lower leaves) or "
     "was planted in cold soil or crowded. Corn is a heavy feeder: side-dress with nitrogen (manure tea, blood meal or "
     "urea) when knee high and again at tasseling, water deeply, and plant once the soil is 60 F."),
    (r"\bbindweed\b[^?]*\b(?:taking over|everywhere|spreading|keeps coming back|is back|choking)\b",
     "Bindweed: its roots go down 10 ft or more, so you beat it by starving them. Cut or pull it every week or two, "
     "all season, for a couple of years; never let it flower or seed. Thick mulch over cardboard slows it, and a "
     "crowded, healthy bed leaves it less light. Digging chops the roots into more plants."),
    (r"\b(?:quack ?grass|couch grass|bermuda grass|wire ?grass)\b[^?]*\b(?:beds?|garden|everywhere|taking over|spreading|in the)\b",
     "Quackgrass in the beds spreads by white runners: every piece left grows a new plant. Fork it out (don't till, "
     "which chops it up) and pick out every runner, then cover paths with cardboard and thick mulch. A buried edging "
     "6 in deep keeps it from creeping back in from the lawn."),
    (r"\bthistles?\b[^?]*\b(?:keep coming back|everywhere|taking over|spreading|in the (?:garden|beds?))\b",
     "Thistles in the garden: Canada thistle spreads by deep roots, so cut it at the soil line every time it shows, "
     "especially when the flower buds form, when its roots are weakest; after 2 to 3 years it gives up. Bull thistle is "
     "biennial: dig out the taproot or cut it before it flowers. Never let either go to seed."),
    (r"\bpurslane\b[^?]*\b(?:everywhere|all over|taking over|spreading)\b",
     "Purslane: pull it before it flowers, and take the pulled plants out of the garden, because it can re-root and "
     "seed even lying on the soil. Mulch keeps new seeds from sprouting. It's also good to eat (lemony, high in omega-3), "
     "so some people let a patch grow."),
    (r"\bpoison (?:ivy|oak|sumac)\b[^?]*\b(?:on|in|growing|by|near|along|up|all over|everywhere|taking over)\b",
     "Poison ivy (leaves of three, shiny or dull, a vine or shrub): wear long sleeves, gloves and old clothes, pull or "
     "cut it with the roots when the soil is moist, and bag it. Never burn it: the smoke harms lungs. The oil stays on "
     "tools and clothes for months, so wash them with soap. Cut a big vine at the base and let it die."),
    (r"\bnut ?sedge\b|\bnut ?grass\b",
     "Nutsedge (shiny grass-like leaves, a triangular stem): it spreads by little nutlets underground, and pulling "
     "leaves them behind to sprout. Dig it out with a trowel when small, getting the nutlets, keep pulling new shoots "
     "before they have 5 leaves (when it makes more nutlets), and fix wet spots: it loves poor drainage."),
    (r"\bweeds?\b[^?]*\b(?:going to seed|went to seed|seeding|have seeds?)\b",
     "Weeds going to seed: cut the seed heads off now, before they ripen, and bag them (don't compost them unless the "
     "pile gets hot). One plant can drop thousands of seeds that last years in the soil. Mow or cut what you can't pull, "
     "and mulch thickly afterwards so the seeds that did fall can't sprout."),
    (r"\bspinach\b[^?]*\b(?:went to seed|going to seed|bolt\w*|flower\w*)\b",
     "Spinach going to seed: long days and warmth trigger it, not anything you did. Spinach is a cool-season crop: sow "
     "in early spring as soon as the soil can be worked, and again in late summer for fall; pick the whole plant once "
     "it starts to stretch. For summer greens grow Malabar or New Zealand spinach, which don't bolt."),
    (r"\b(?:kale|collards?|cabbage|broccoli|cauliflower|brussels sprouts?|bok choy)\b[^?]*\b(?:(?:little |small |tiny )?green (?:worms?|caterpillars?))\b",
     "Little green worms on kale and the cabbage family are cabbage worms (from the white butterflies) or cabbage "
     "loopers. Hand-pick them and the yellow eggs under the leaves, spray Bt (it only harms caterpillars) weekly or "
     "after rain, and keep floating row cover over the crop from planting. Soak picked leaves in salty water to float "
     "out any left."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\bbroccoli\b[^?]*\bheads?\b[^?]*\b(?:tiny|small|little|button\w*)\b",
     "Tiny broccoli heads (buttoning): the plants were stressed young: transplants too old or root-bound, a cold snap "
     "after planting, or too little water and nitrogen. Set out young, unstressed transplants, keep the soil evenly "
     "moist, side-dress with nitrogen a few weeks in, and time it to head in cool weather. Cut the small head now; side "
     "shoots still come."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\bcauliflower\b[^?]*\b(?:purple|pink|pinkish)\b",
     "Cauliflower turning purple or pink: sun on the curd (or a purple kind). It's safe to eat. For white heads, fold "
     "the outer leaves over the head and tie them when it's the size of an egg (blanching), or grow a self-blanching "
     "kind. Heat makes it worse, so time it for cool weather."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\bcauliflower\b[^?]*\b(?:brown|browning|turning brown)\b",
     "Brown cauliflower heads: sunburn on an uncovered head, or boron shortage (brown, water-soaked patches and a "
     "hollow stem), or rot after rain sits in the curd. Tie the leaves over the head, keep the water even, and a little "
     "boron (a pinch of borax per 100 sq ft, no more) fixes a shortage. Cut off brown spots; the rest is fine."),
    (r"\bcollards?\b[^?]*\bholes?\b",
     "Holes in collard leaves: ragged holes with green droppings are cabbage worms or loopers (hand-pick, Bt, row "
     "cover); many tiny round holes are flea beetles (row cover, keep them watered); holes with slime trails are slugs "
     "(boards to trap them, beer traps). Older leaves with a few holes are still good to eat."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\barugula\b[^?]*\b(?:too )?(?:spicy|hot|peppery|bitter)\b",
     "Arugula gets spicy and bitter in heat and as it ages. Pick the leaves young, when about 3 to 4 in long, keep it "
     "watered, and sow it in spring and fall, every 2 weeks for a steady supply; give it afternoon shade in warm "
     "weather. Once it flowers it's at its hottest (the flowers are edible)."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\b(?:swiss )?chard\b[^?]*\b(?:spots?|spotted)\b",
     "Spots on chard leaves: small round spots with pale centers and purple edges are Cercospora leaf spot; pale "
     "tunnels and blotches are leaf miners. Pick off spotted leaves, water at the base, give the plants room for air, "
     "and rotate where you grow chard and beets. Row cover keeps the leaf miner flies off."),
    (r"\bbean (?:plants?|bushes|vines?)\b[^?]*\b(?:no beans|no pods|not producing|aren'?t producing|won'?t produce)\b|\bbeans?\b[^?]*\bflowers? but no (?:beans|pods)\b",
     "Bean plants with no beans: heat above about 90 F makes them drop flowers, too much nitrogen makes leaves instead "
     "of pods, and dry soil at flowering stops them setting. Water deeply when they bloom, skip the fertilizer (beans "
     "make their own nitrogen), and pick the pods young so they keep making more. They set again when it cools."),
    (r"\bbean (?:leaves|plants?)\b[^?]*\brust\b|\bbeans?\b[^?]*\brust (?:spots?|colou?red spots?)\b",
     "Bean rust (reddish-brown powdery spots under the leaves): a fungus that spreads in damp weather. Pick off the "
     "spotted leaves, don't work among wet plants, give them room for air, and water at the base. Clear the old plants "
     "away in the fall, don't plant beans in the same spot next year, and choose rust-resistant kinds."),
    (r"\bmexican bean beetles?\b",
     "Mexican bean beetles: copper beetles with 16 black spots, and yellow spiny larvae that skeletonize the leaves "
     "from underneath. Hand-pick adults and larvae into soapy water and crush the yellow egg clusters under the leaves "
     "every few days. Row cover until bloom, and an early planting misses the worst of them."),
    (r"\b(?:peas?|snap peas|snow peas|pea plants?|pea vines?)\b[^?]*\b(?:stopped|quit|aren'?t|isn'?t|not) (?:producing|making|flowering|bearing)\b",
     "Peas that stopped producing: heat. Once days go above about 80 F peas stop flowering and the vines fade; that's "
     "the end of the season. Pick every pod at its best every couple of days (leaving pods on tells the plant it's "
     "done), and sow a fall crop 8 to 10 weeks before first frost."),
    (r"\bpea (?:vines?|plants?|leaves)\b[^?]*\b(?:turned |turning |are )?yellow\b",
     "Pea vines turning yellow: from the bottom at the end of the season is normal as heat arrives. Yellowing and "
     "wilting while young is root rot (wet, cold soil) or fusarium wilt: improve drainage, don't plant peas in the "
     "same spot each year, and grow wilt-resistant kinds."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\b(?:snap|snow|sugar snap|garden) peas\b[^?]*\b(?:tough|stringy|starchy|woody)\b",
     "Tough snap peas were picked too late: pick them when the pods are plump but still bright and crisp, every 1 to 2 "
     "days in season. Pull the string off before cooking. Heat makes them tough sooner, so they're best in spring."),
    (r"\bpea seeds?\b[^?]*\b(?:rotted|rotting|didn'?t come up|won'?t come up|never came up)\b",
     "Pea seeds rotting in the ground: the soil was too cold and wet. Wait until the soil is at least 45 F and not "
     "soggy, plant 1 in deep in well-drained ground or a raised row, and don't soak the seeds long. Pre-sprouting them "
     "on a damp paper towel and planting the sprouted ones gets around a cold spring."),
    (r"\bpole beans?\b[^?]*\b(?:won'?t|don'?t|aren'?t|not) (?:climb\w*|grabbing|twining)\b",
     "Pole beans that won't climb: they need something thin and rough to wrap around: string, twine, or a pole up to "
     "about 1 in wide (smooth metal and thick posts are too much). Guide each vine onto it once, winding "
     "counterclockwise as they grow naturally; they take it from there."),
    (r"\blima beans?\b[^?]*\b(?:won'?t|aren'?t|not|no) (?:set\w*|pods?|producing)\b",
     "Lima beans not setting pods: heat. Limas drop their flowers in days above about 90 F and in dry air; they set "
     "again when the weather cools. Water deeply at flowering, mulch, and in hot places grow small baby limas, which "
     "handle heat better."),
    (r"\b(?:bok choy|pak choi|chinese cabbage|napa cabbage)\b[^?]*\b(?:bolted|bolting|went to seed|flower\w*)\b",
     "Bok choy bolting: long days, heat or a cold snap after planting set it off. Sow it in early spring or, better, "
     "in late summer for fall, keep it watered, and pick it young. Baby kinds bolt less; harvest the whole plant as "
     "soon as it starts to stretch (the flowering stems are edible)."),
    (r"^(?!.*\b(?:salad|soup|stew|smoothie|chips|sauce|pesto|canned|jar|jars|pan|pot|casserole|cooked|frozen|dish|rice|mash\w*|roasted|steamed)\b).*\bcelery\b[^?]*\b(?:hollow|stringy|tough|bitter|thin)\b",
     "Hollow or tough celery: too little water while it grows (it wants steady moisture, like a bog), heat, or picking "
     "late. Water often, mulch, feed it well (it's a heavy feeder), and blanch the stalks with a collar of cardboard "
     "for the last few weeks to make them tender."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\btomato(?:es)?(?: plants?)?\b[^?]*\b(?:all (?:leaves|vines?|green)|no (?:fruit|tomatoes)|not (?:setting|making|producing))\b",
     "Tomato plants all leaves and no fruit: too much nitrogen (rich manure or lawn fertilizer), too little sun (8 hours "
     "is the goal), or nights too hot or cold for the flowers to set. Stop feeding nitrogen, give a little phosphorus "
     "and potassium, and shake the flower clusters gently at midday to help them pollinate."),
    (r"\btomato(?:es)?\b[^?]*\b(?:flowers?|blossoms?)\b[^?]*\b(?:drop\w*|fall\w*)\b|\b(?:flowers?|blossoms?)\b[^?]*\btomato(?:es)?\b[^?]*\b(?:drop\w*|fall\w*)\b",
     "Tomato flowers dropping: the usual cause is temperature: days above about 90 F or nights above 75 F or below 55 F "
     "stop them setting. Also uneven water, too much nitrogen or too few pollinators. It passes when the weather "
     "settles; water evenly and mulch, and gently shake the plants at midday."),
    (r"\btomato(?:es)?\b[^?]*\b(?:yellow|green) shoulders?\b|\byellow shoulders?\b",
     "Yellow or green shoulders on tomatoes come from heat and strong sun on the top of the fruit, and some from low "
     "potassium. Leave enough leaves to shade the fruit (don't over-prune), use shade cloth in a heat wave, and pick "
     "at first blush to ripen indoors. Cut off the hard part; the rest is fine."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\btomato(?:es)?\b[^?]*\b(?:white|hard|tough) (?:spots?|core|patches|streaks?|areas?) inside\b|\btomato(?:es)?\b[^?]*\b(?:white|hard) inside\b",
     "White, hard spots inside tomatoes (white core or internal whitening) come from heat and strong sun while they "
     "ripen, or from stink bugs feeding (pinpricks on the skin). Shade cloth in a heat wave, enough leaves left on the "
     "plant, and steady potassium help; cut the white part out, the rest is fine to eat."),
    (r"\btomato(?:es)?(?: plants?| seedlings?)?\b[^?]*\b(?:stems?|leaves|undersides?)\b[^?]*\bpurple\b",
     "Purple tomato stems or leaf undersides: cold soil (below about 60 F), which stops roots taking up phosphorus. "
     "Seedlings often do it and grow out of it once the soil warms. Wait to plant out until nights are above 50 F; if "
     "it lasts in warm soil, a little bone meal or a balanced feed helps. Some kinds have purple stems naturally."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\btomato(?:es)?\b[^?]*\b(?:mealy|grainy|mushy|bland|tasteless)\b",
     "Mealy, bland tomatoes: picked overripe or kept in the fridge (cold ruins the texture: keep them on the counter). "
     "In the garden, too much water just before harvest dilutes the flavor, and some kinds are mealy by nature. Pick "
     "when fully colored but still firm."),
    (r"\btomato(?:es)?(?: plants?| cages?| stakes?)?\b[^?]*\b(?:fell over|falling over|toppled|blew over|flopp\w*|collapsed)\b",
     "A tomato plant that fell over: stand it up gently, without bending the main stem, and tie it loosely to a strong "
     "stake or a sturdy cage with soft strips of cloth. Pile soil around the base: tomatoes root along buried stems. "
     "Indeterminate kinds need a 6 ft stake or a big cage; small cages fold under the weight."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\b(?:peppers?|jalape(?:n|ñ)os?|chil(?:e|i)s?)\b[^?]*\b(?:soft spots?|soft|mushy|sunken|rott\w*)\b",
     "Soft spots on peppers: a pale, papery patch on the sunny side is sunscald (too little leaf cover); a dark sunken "
     "spot at the bottom is blossom end rot (uneven water); soft and mushy with an odor is rot, often after sunscald or "
     "insect damage. Leave the leaves on for shade, water evenly, and pick at full size."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\b(?:peppers?|bell peppers?|jalape(?:n|ñ)os?)\b[^?]*\b(?:small|tiny|stunted|not growing)\b",
     "Small peppers: too many fruits on a young plant, cool nights, too little water or feed, or a crowded spot. Pick "
     "the first few small so the plant grows, water evenly, feed lightly once fruit sets, and give them full sun and "
     "warmth; peppers stall below about 60 F."),
    (r"\bpeppers?\b[^?]*\bleaves?\b[^?]*\b(?:curl\w*|puckered|crinkl\w*|cupp\w*)\b",
     "Pepper leaves curling: look underneath first: aphids, thrips or mites cause curled, puckered new leaves (a strong "
     "spray of water, then insecticidal soap). Leaves curling up in strong sun and heat are just stress. Mottled, "
     "twisted leaves with stunted growth can be a virus: pull that plant."),
    (r"^(?!.*\b(?:sauce|soup|salsa|salad|paste|juice|sandwich|pizza|stuffed|roasted|fried|canned|jar|jars|pan|stew|chili)\b).*\b(?:peppers?|bell peppers?)\b[^?]*\b(?:holes?|tunnels?)\b",
     "Holes in peppers: a small round hole near the stem with mush inside is the pepper maggot or the European corn "
     "borer, or a tomato fruitworm. Pick and throw out damaged fruit, row cover early in the season, and hand-pick "
     "caterpillars. Holes in the leaves: slugs, flea beetles or hornworms."),
    (r"\b(?:jalape(?:n|ñ)os?|peppers?|chil(?:e|i)s?|habaneros?|serranos?)\b[^?]*\b(?:aren'?t|not|isn'?t|never) (?:hot|spicy)\b|\bmild jalape(?:n|ñ)os?\b",
     "Jalapenos that aren't hot: lots of water and rich soil make them mild. Let the soil dry a little between "
     "waterings once fruit sets, skip extra fertilizer, and leave them on longer: they get hotter as they mature, and "
     "red ones are hottest. Cool weather makes them milder too. Some kinds are bred mild."),
    (r"\bbell peppers?\b[^?]*\b(?:thin|thin[- ]walled|thin walls)\b|\bpeppers?\b[^?]*\bthin walls?\b",
     "Thin-walled bell peppers: picked young, too little water, too little potassium, or a hot spell. Water deeply and "
     "evenly, feed a little once fruit sets, and leave them until full size and firm; letting them color adds more."),
    (r"\beggplants?\b[^?]*\b(?:flowers?|blossoms?)\b[^?]*\b(?:drop\w*|fall\w*)\b",
     "Eggplant flowers dropping: heat over about 90 F, cool nights, or poor pollination. Short-styled flowers (the "
     "stigma below the pollen) rarely set: a stressed plant makes those. Water evenly, feed lightly, and tap the "
     "flowers in the morning; it sets again when the weather evens out."),
    (r"\beggplants?\b[^?]*\b(?:(?:tiny|small|little|pin) holes|flea beetles?)\b",
     "Tiny holes in eggplant leaves are flea beetles. Young plants suffer most: cover them with row cover from planting "
     "until they flower, use yellow sticky traps, and keep them watered and growing; older plants outgrow the damage. "
     "A trap crop of radishes nearby draws them off."),
    (r"^(?!.*\b(?:parm\w*|parmigiana|baba|curry|sauce|soup|stew|lasagna|casserole|dip|roasted|fried|grilled)\b).*\beggplants?\b[^?]*\b(?:bitter|seedy|spongy|tough)\b",
     "Bitter eggplant was picked too old (brown seeds inside, dull skin) or grew in stress. Pick them glossy and "
     "firm, with skin that springs back when pressed, while the seeds are small and pale; smaller long kinds are rarely "
     "bitter. Salting slices for 30 minutes and rinsing takes some bitterness out."),
    (r"\beggplants?\b[^?]*\b(?:small and hard|hard|stunted|not growing|tiny)\b",
     "Small, hard eggplants: cold (they stall below about 60 F), dry soil or too little feed, or poor pollination. "
     "Warm soil (black plastic mulch helps), steady water, a little feed once fruit sets, and pick the first ones small "
     "so the plant keeps making more."),
    (r"\btomatillos?\b[^?]*\b(?:empty|hollow|no fruit|husks? only|not filling)\b",
     "Empty tomatillo husks: they weren't pollinated. Tomatillos can't pollinate themselves, so you need at least two "
     "plants, near each other, with bees around. Plant more next year; the husks that fill come right after."),
    (r"\bground cherr(?:y|ies)\b[^?]*\b(?:drop\w*|fall\w*|on the ground)\b",
     "Ground cherries dropping is how they ripen: they fall when they're ready. Gather them every day or two; the husk "
     "turns papery tan and the fruit inside golden. Green ones aren't safe to eat, so leave any green ones in their "
     "husks to ripen on the counter."),
    (r"\b(?:zucchini|squash|cucumbers?|pumpkins?|melons?)\b[^?]*\b(?:rot\w*|black|mushy|soft)\b[^?]*\b(?:tip|end|bottom|blossom end)\b",
     "Zucchini rotting at the tip: an unpollinated fruit shrivels and rots from the blossom end (pick it off); a dark, "
     "sunken end on a growing one is blossom end rot, from uneven water. Water deeply and evenly, mulch, and hand "
     "pollinate if few bees visit: a male flower's pollen dabbed into a female (the one with a tiny squash behind it)."),
    (r"\bcucumbers?\b[^?]*\b(?:curl\w*|crooked|bent|hooked|misshapen|skinny at one end)\b",
     "Curled or crooked cucumbers: poor pollination (few bees, or hot weather), uneven water, or the fruit lying "
     "against something as it grew. Water evenly, feed lightly, pick often, and trellis them so they hang straight. "
     "They taste the same."),
    (r"\bcantaloupes?\b[^?]*\b(?:isn'?t|not|won'?t|never) (?:ripen\w*|ripe)\b|\bwhen\b[^?]*\bcantaloupe\b[^?]*\bripe\b",
     "A cantaloupe is ripe when it slips: the stem pulls free from the fruit with a light push (full slip), the skin "
     "under the netting turns from green to tan, and it smells sweet at the blossom end. Cool weather slows it; stop "
     "watering much the last week for sweetness. It won't ripen more off the vine."),
    (r"\b(?:pumpkins?|squash|melons?|watermelons?)\b[^?]*\b(?:rott\w*|soft spots?)\b[^?]*\b(?:ground|bottom|underneath|soil)\b",
     "Pumpkins rotting on the ground: the wet soil under them. Set each on a board, a tile, a flat stone or straw "
     "mulch, turn them gently now and then, and water at the roots, not over the fruit. Pick any with soft spots and "
     "use them now."),
    (r"\b(?:squash|zucchini|pumpkins?)\b[^?]*\b(?:holes?|sawdust|frass)\b[^?]*\b(?:stem|base|vine)\b|\bsquash vine borers?\b|\bvine borers?\b",
     "A hole at the base of a squash stem with sawdust-like frass is the squash vine borer, a caterpillar inside the "
     "stem. Slit the stem lengthwise above the hole with a sharp knife, pull out the white grub, and bury that part of "
     "the stem in soil so it roots again; keep it watered. Next year: row cover until it flowers, or a second planting "
     "in midsummer after the moths are gone."),
    (r"\bcucumbers?\b[^?]*\bhollow\b",
     "Hollow pickling cucumbers come from uneven water or picking them too big, or waiting too long to pickle them. "
     "Pick them small, water evenly, and pickle within a day; hollow ones float in the brine, so use them for relish."),
    (r"\b(?:melons?|cantaloupes?|watermelons?|cucumbers?|squash|pumpkins?|zucchini)\b[^?]*\bleaves?\b[^?]*\b(?:brown|yellow|black|dark) (?:spots?|patches|blotches)\b",
     "Spots on squash, melon and cucumber leaves: yellow spots turning brown between the veins, with grey fuzz under "
     "them, are downy mildew; round brown spots with rings are alternaria or anthracnose. Pick off the worst leaves, "
     "water at the roots in the morning, give them air and mulch so soil doesn't splash. Most crops still ripen; "
     "rotate next year."),
    (r"\b(?:pumpkin|squash|melon|watermelon|gourd)s? vines?\b[^?]*\b(?:taking over|took over|everywhere|spread\w*|too long|out of control)\b",
     "A pumpkin vine taking over: pinch off the growing tip once it has 2 or 3 fruits set, and the side shoots past "
     "them; the plant then feeds the fruit instead of the vine. Turn the vines back into the bed as they grow; bush "
     "kinds or a trellis save room next year."),
    (r"\bgourds?\b[^?]*\b(?:won'?t|aren'?t|not|never) dry\w*\b|\bdry\w*\b[^?]*\bgourds?\b",
     "Drying gourds takes months: leave them on the vine until the vine dies, then cut with a few inches of stem and "
     "set them somewhere airy, not touching, for 1 to 6 months. They mold on the outside (wipe it with diluted "
     "bleach), which is normal; they're dry when they're light and the seeds rattle. Throw out any that go soft."),
    (r"\bwinter squash\b[^?]*\b(?:isn'?t|not|un) ?ripe\b|\bwhen\b[^?]*\b(?:winter squash|butternut|acorn squash|pumpkins?)\b[^?]*\bripe\b",
     "Winter squash is ripe when the rind is hard enough that a thumbnail won't dent it, the color is deep, and the "
     "stem is dry and corky. Leave it on the vine until then, but pick before a hard frost; cure it 1 to 2 weeks "
     "somewhere warm, then store it cool and dry."),
    (r"^(?!.*\b(?:leaf|leaves|powder\w*|mildew|vines?|plants?|flowers?|stems?)\b).*\bcucumbers?\b[^?]*\b(?:turned |turning |going )?yellow\b",
     "Yellow cucumbers are overripe: they were left too long and the seeds hardened. Pick them at 6 to 8 in (smaller "
     "for pickling) every day or two once they start. Yellow kinds like lemon cucumbers are meant to be yellow."),
    (r"^(?!.*\b(?:leaf|leaves|powder\w*|mildew|vines?|plants?|flowers?|stems?)\b).*\b(?:zucchini|squash|cucumbers?)\b[^?]*\b(?:shrivel\w*|shrink\w*|wither\w*)\b",
     "A young zucchini that shrivels wasn't pollinated. Early on the plant makes mostly male flowers; once females "
     "come (a tiny fruit behind the flower), bees should do it. If few visit, hand pollinate in the morning with a "
     "male flower or a small brush. Hot spells and heavy rain stop pollination for a while."),
    (r"^(?!.*\b(?:leaf|leaves|powder\w*|mildew|vines?|plants?|flowers?|stems?|pie|pies|bread|soup|latte|puree|purée|filling|muffins?|spice)\b).*\bpumpkins?\b[^?]*\b(?:pale|not orange|still green|won'?t turn orange|white\w*)\b",
     "Pale pumpkins: picked early, or not enough sun on them. Turn them so the green side faces the sun, and leave "
     "them until the stem is dry and hard. A picked one keeps coloring somewhere sunny and warm. Some kinds are white "
     "or pale by nature."),
    (r"\bwatermelons?\b[^?]*\b(?:white|pale|pink) (?:inside|flesh|in the middle)\b|\bwatermelons?\b[^?]*\bnot red\b",
     "A watermelon white inside was picked too early. Next time look for three signs together: the curly tendril "
     "nearest the melon dry and brown, a creamy yellow spot where it lay, and a dull, not shiny, rind. It won't ripen "
     "off the vine."),
    (r"\b(?:cucumbers?|squash|zucchini|pumpkins?|melons?)\b[^?]*\b(?:no|only male|don'?t have|haven'?t got) female flowers\b",
     "No female flowers yet is usual early on: squash and cucumbers make male flowers first for a week or two. Too "
     "much nitrogen, heat or too little light delays the females. Hold off on feeding, keep watering, and they come; "
     "female flowers have a tiny fruit behind them."),
    (r"^(?!.*\b(?:potato\w*|grapes?|tomato\w*|beans?|peas?|hops|kiwi|roses?|ivy|clematis|berr\w*|sweet potato\w*)\b).*\b(?:melon|squash|cucumber|pumpkin)?\s?vines?\b[^?]*\b(?:dying back|dying off|dying early|dried up early|died early)\b",
     "Vines dying back early: from the base up, with a hole or frass at the stem, is the vine borer; wilting fast in "
     "the heat with sticky sap is bacterial wilt (cucumber beetles carry it); leaves white or browning, mildew. Late "
     "in the season it's just age: pick what's ripe and pull the plants."),
    (r"\b(?:butternut|acorn|winter|spaghetti|hubbard) squash\b[^?]*\b(?:spots?|blotch\w*|patches)\b",
     "Spots on a butternut: pale patches where it lay are just shade; sunken, dark, wet spots are rot, so use that "
     "squash first and cut well around them; small corky scabs are harmless. Store only squash with clean, hard rinds."),
    (r"\bspaghetti squash\b[^?]*\b(?:stringy|watery|mushy|soggy)\b",
     "Spaghetti squash is meant to be stringy: that's the spaghetti. Watery or mushy means overcooked: roast it cut "
     "side down at 400 F for 30 to 40 minutes, until a fork just goes in, then rake the strands and let them drain."),
    (r"\bpotato(?:es)?\b[^?]*\bscab\w*\b",
     "Potato scab: rough, corky patches on the skin. It's only skin deep, so peel and eat them. It's worse in dry, "
     "alkaline soil, after lime, wood ash or fresh manure. Next year: keep the soil evenly moist while tubers form, "
     "plant scab-resistant kinds (Kennebec, Russet Burbank), and rotate potatoes to a new bed for 3 years."),
    (r"\bpotato(?:es)?(?: plants?| vines?)?\b[^?]*\b(?:falling over|fell over|flopp\w*|dying back|yellow\w* and dying)\b",
     "Potato plants falling over: late in the season it's normal: the vines yellow and die back as the tubers finish. "
     "Leave them 2 to 3 weeks after the tops die so the skins set, then dig. Early in summer it's wind or no hilling: "
     "hill soil up around the stems. Wilting with dark stem bases: a disease, so dig and use those first."),
    (r"\bpotato(?:es)?\b[^?]*\bhollow\b",
     "Hollow heart in potatoes: a hollow in the middle from growing too fast in spurts (a dry spell then heavy water "
     "or feeding). They're safe to eat; cut the hollow out. Even watering and spacing the plants 12 in apart prevents it."),
    (r"\bpotato(?:es)?(?: plants?)?\b[^?]*\bleaves?\b[^?]*\b(?:black|brown|dark) (?:spots?|patches|blotches)\b",
     "Black spots on potato leaves: target-like brown rings on the lower leaves are early blight: pick those off, "
     "mulch and water at the soil. Fast-spreading, water-soaked dark patches with white fuzz underneath, often in cool "
     "wet weather, are late blight: pull and bag the plants now and dig the tubers in 2 weeks, before it reaches "
     "them; tell your neighbors, since it travels on the wind."),
    (r"\b(?:colorado )?potato beetles?\b|\bbeetles?\b[^?]*\bpotato(?:es)?\b",
     "Colorado potato beetles: hand-pick the striped adults into soapy water every few days, and crush the orange "
     "egg clusters under the leaves and the soft red larvae. Row cover from planting keeps them off; mulch with straw, "
     "and rotate the bed, since they come up from the soil where potatoes grew. Spinosad works on the larvae."),
    (r"\bonions?\b[^?]*\bnecks?\b[^?]*\b(?:won'?t|aren'?t|isn'?t|not|never) dry\w*\b|\bthick[- ]necked onions?\b",
     "Onion necks that won't dry: thick necks come from bolting or too much nitrogen late. Use those onions first; "
     "they won't keep. Cure the rest in a dry, airy, shady spot 2 to 3 weeks until the necks are papery and tight. "
     "Stop watering when half the tops fall over."),
    (r"\bonions?\b[^?]*\b(?:rott\w*|soft|mushy)\b[^?]*\b(?:ground|bed|garden|field)\b|\bonions?\b[^?]*\b(?:rotting|rotted) in\b",
     "Onions rotting in the ground: soggy soil or a disease (white mold at the base is white rot, which lives in the "
     "soil for years). Pull and throw out the rotten ones, don't compost them, and grow onions somewhere else with "
     "better drainage; a raised bed helps. Don't water once the tops start to fall."),
    (r"\bgarlic\b[^?]*\b(?:didn'?t|did not|won'?t|no) (?:form|make|split into|divide into)? ?cloves?\b|\bgarlic\b[^?]*\bone big (?:clove|bulb)\b|\bgarlic rounds?\b",
     "Garlic with no cloves (a round): it was planted too late, in spring, or didn't get its winter cold, or a clove "
     "was too small. Replant the rounds in fall: they'll make a full head next year. Plant big cloves in mid-fall, "
     "a few weeks before the ground freezes."),
    (r"\bgarlic\b[^?]*\brust\w*\b",
     "Garlic rust: orange spots on the leaves, a fungus. Pick off the worst leaves, space and weed for air, water at "
     "the soil, and don't feed it more nitrogen. Bulbs are usually fine if it came late. Rotate garlic and onions to "
     "a new bed next year."),
    (r"\bgarlic scapes?\b[^?]*\b(?:curl\w*|loop\w*)\b",
     "Garlic scapes curling is right on time: pick them when they've made one loop, before they straighten, so the "
     "plant puts its energy into the bulb. Snap or cut them at the top leaf. They're good stir-fried, grilled or in "
     "pesto. Harvest the bulbs about 3 to 4 weeks later."),
    (r"\bcarrots?\b[^?]*\b(?:hairy|fuzzy|roots? all over)\b",
     "Hairy carrots: lots of fine side roots from too much nitrogen (fresh manure), or from the soil drying and "
     "flooding. Use well-rotted compost only, dug in the fall before, and water evenly. They're fine to eat once "
     "scrubbed."),
    (r"\bcarrots?\b[^?]*\bgreen shoulders?\b",
     "Green shoulders on carrots: the tops stuck out of the soil in the sun. Hill a little soil or mulch over the "
     "shoulders as they grow. Cut the green part off: it's bitter."),
    (r"\bradish(?:es)?\b[^?]*\b(?:woody|tough|pithy|hot|spongy)\b",
     "Woody or pithy radishes were left too long or grew in heat or dry soil. Pick them small, 3 to 4 weeks after "
     "sowing, sow a short row every week or two in spring and fall rather than one big one, and keep them watered."),
    (r"\b(?:turnips?|radish(?:es)?|rutabagas?)\b[^?]*\b(?:worms?|maggots?|tunnels?|grubs?)\b",
     "Worms tunneling in turnips or radishes are root maggots (the fly's larvae). Cover the bed with row cover right "
     "from sowing, edges buried, and rotate. Trim out the tunnels and eat the rest; badly tunneled ones go to the "
     "chickens. Sowing after the first spring flight (or in late summer) misses most of them."),
    (r"\bsweet potato(?:es)?\b[^?]*\b(?:crack\w*|split\w*)\b",
     "Cracked sweet potatoes come from uneven water: a dry spell, then a soaking, late in the season. Water evenly "
     "and stop a few weeks before harvest. Cracks heal over in curing (a week warm and humid, then cool and dry), but "
     "use the cracked ones first."),
    (r"\bsweet potato slips?\b[^?]*\b(?:wilt\w*|droop\w*|dying)\b",
     "Wilting sweet potato slips: transplant shock, normal for a few days. Plant them deep, up to the top leaves, "
     "in warm soil (above 65 F), water them in well and shade them for 2 or 3 hot days. They look dead, then perk up."),
    (r"\bparsnips?\b[^?]*\b(?:won'?t|didn'?t|haven'?t|never|not) (?:come up|sprout\w*|germinat\w*)\b",
     "Parsnips not coming up: they're slow (3 weeks or more) and need fresh seed every year: last year's rarely "
     "sprouts. Keep the row evenly moist the whole time, a board over it until the first sprouts helps, and sow "
     "radishes in the same row to mark it and break the crust."),
    (r"^(?!.*\b(?:soup|sauce|broth|stew|gratin)\b).*\bleeks?\b[^?]*\b(?:thin|skinny|small|spindly)\b",
     "Thin leeks: too crowded, too little feed or water, or planted late. They need about 6 in apart, rich soil, "
     "steady water and a long season. Plant them deep in a trench or hill soil up the stems to get long white shanks."),
    (r"\bshallots?\b[^?]*\b(?:split\w*|dividing|bolting|flower\w*)\b",
     "Shallots splitting into a cluster is what they do: each set makes a clump of 5 to 10. If they bolted, use those "
     "first. Plant them in fall or early spring, tips just showing, and harvest when the tops fall over."),
    (r"\brutabagas?\b[^?]*\b(?:bitter|hot|strong|woody)\b",
     "Bitter rutabagas grew in heat or dry soil. They're a fall crop: sow in early to mid summer so they size up in "
     "the cool, water evenly, and harvest after a few frosts, which sweetens them."),
    (r"\b(?:winteriz\w*|put\w* (?:the )?(?:garden|beds?) to bed|prepar\w*|ready)\b[^?]*\b(?:garden|beds?|raised beds?)\b[^?]*"
     r"(?:\bwinter\b|\bfall\b|$)|\bwinteriz\w*\b[^?]*\b(?:garden|beds?)\b",
     "Putting the garden beds to bed: pull spent crops (bin diseased ones, never compost them), weed, and spread 1 to "
     "2 in of compost or rotted manure; then cover the soil, never leave it bare: a cover crop sown 4 to 6 weeks "
     "before frost (winter rye, oats, crimson clover), or 3 to 4 in of shredded leaves or straw. Plant garlic now. "
     "Drain and coil the hoses, and clean and oil the tools. Leave some seed heads and hollow stems for birds and "
     "overwintering bees."),
    (r"\b(?:cut\w* back|prune|trim)\b[^?]*\bperennials?\b|\bperennials?\b[^?]*\b(?:cut\w* back|fall|autumn)\b",
     "Cutting back perennials in fall: only what's diseased or flopping into mush (peonies, bee balm with mildew, "
     "hostas, daylilies) needs it. Leave the rest standing until spring: seed heads feed birds, hollow stems shelter "
     "native bees, and the stalks catch snow that insulates the crowns. Never cut back the tender or borderline ones "
     "(mums, lavender, Russian sage, butterfly bush) till new growth shows. Clear it all in spring when it's warm."),
    (r"\broses?\b[^?]*\bwinter\w*\b|\bwinter\w*\b[^?]*\broses?\b",
     "Roses through winter: stop feeding by late summer, and stop deadheading in fall so they harden off. After a few "
     "hard frosts, mound 10 to 12 in of soil or compost over the base (not mulch from the bed: bring it in), and in "
     "cold zones cover the mound with leaves or straw. Grafted roses: keep the graft union buried in cold country. "
     "Tie climbers' canes so wind can't whip them. Pull the mound back in spring when the forsythia blooms, then "
     "prune."),
    (r"\b(?:divid\w*|split\w*)\b[^?]*\bperennials?\b|\bperennials?\b[^?]*\b(?:divid\w*|split\w*)\b",
     "Dividing perennials: every 3 to 5 years, when a clump dies out in the middle or flowers less. Spring bloomers "
     "(peonies, irises, poppies) in late summer or early fall; summer and fall bloomers (daylilies, hostas, asters, "
     "mums) in early spring as the shoots show, or in fall 4 to 6 weeks before the ground freezes. Water the day "
     "before, dig the whole clump, cut or pull it into pieces each with roots and 3 to 5 shoots, replant at the same "
     "depth and water well. Irises are dug in late summer and their rhizomes cut apart."),
    (r"\b(?:when|can|should)\b[^?]*\b(?:spread|put|add|use)\w*\b[^?]*\bmanure\b[^?]*\b(?:garden|beds?|soil)\b|"
     r"\bmanure\b[^?]*\b(?:on|in) (?:the |my |our )?(?:garden|beds?)\b[^?]*\bwhen\b",
     "Spreading manure on the garden: fresh manure goes on in the fall, after harvest, and is worked in or mulched "
     "over so it rots by spring; it burns plants and can carry E. coli and salmonella. US organic rules: raw manure "
     "worked in at least 120 days before harvesting a crop that touches the soil (root crops, greens), 90 days for "
     "others. Composted manure (hot-composted until it smells of earth) can go on any time, in spring before "
     "planting. Never dog, cat, or pig manure on food crops; chicken manure is hot, so age or compost it first."),
)

HERB_GARDEN = (
    # an eighty-seventh mixed day (2026-12-15): herbs and the herb garden said as they are, each went to the model
    (r"\bbasil\b[^?]*\b(?:brown|black|dark) (?:spots?|patches|blotches)\b",
     "Brown spots on basil: dark patches with a fuzzy grey-purple coat on the undersides are basil downy mildew: pull "
     "and bag the plant (don't compost it) and grow a resistant kind next year (Prospera, Rutgers Devotion). Spots with "
     "no fuzz are usually water splashing or a bacterial spot: water at the soil, in the morning, and space the plants "
     "for air. Below 50 F, cold blackens it too."),
    (r"\bcilantro\b[^?]*\bbolt\w*\b",
     "Cilantro bolting: heat and long days do it, and once it flowers the leaves are done. Let it go to seed for "
     "coriander, or for green seeds. Next time sow small batches every 3 weeks in spring and again in late summer, in "
     "part shade, with a slow-bolt kind (Calypso, Santo), and pick often."),
    (r"\bparsley\b[^?]*\b(?:yellow\w*|pale)\b",
     "Yellow parsley: the outer, oldest leaves yellow as it grows, so pick those first. All of it yellowing: soggy "
     "soil (it needs drainage), or it's hungry (a little compost or fish emulsion). Parsley lives two years: in its "
     "second spring it flowers, yellows and is done, so sow fresh each year."),
    (r"\bmint\b[^?]*\b(?:rust|orange (?:spots|bumps)|rusty)\b",
     "Mint rust: orange-brown bumps under the leaves are a fungus. Cut the whole patch to the ground and bag the "
     "cuttings (not the compost), thin it for air, and water at the soil. It comes back clean; if it returns every "
     "year, start a new bed from a healthy plant elsewhere."),
    (r"\bchives\b[^?]*\b(?:flop\w*|falling over|fell over|lying down)\b",
     "Chives flopping over: it happens after they flower or in wet weather. Cut the whole clump down to 2 in and it "
     "regrows fresh in weeks. A crowded clump flops more: divide it every 3 years in spring."),
    (r"\bdill\b[^?]*\b(?:fell over|falling over|flop\w*|blew over|leaning)\b",
     "Dill falling over: it's tall and top-heavy. Stake it or grow it in a block so the stems hold each other up, out "
     "of the wind. Harvest what's down, and let a few heads seed: it comes back on its own."),
    (r"\boregano\b[^?]*\b(?:spread\w*|everywhere|taking over|took over)\b",
     "Oregano spreading: it creeps by runners. Cut it back hard after flowering, dig out the runners at the edges each "
     "spring, and divide the clump every few years. In a pot or a bed with an edging it stays put."),
    (r"\b(?:lemon balm|garlic chives|borage|chamomile|catnip|fennel|feverfew)\b[^?]*\b(?:everywhere|seeding|reseed\w*|"
     r"spread\w*|taking over|took over)\b",
     "An herb seeding everywhere: cut the flowers off as they fade, before the seed forms, and it stops. Pull the "
     "seedlings while they're small (or pot them up to give away). Cutting the plant back by half mid-summer also "
     "gives fresh leaves."),
    (r"\b(?:potted |indoor )?(?:herbs?|basil|plants?)\b[^?]*\b(?:gnats|fungus gnats|little flies)\b",
     "Gnats in potted herbs are fungus gnats, living in wet soil. Let the top inch dry between waterings (or water "
     "from the bottom), put yellow sticky traps on the soil, and a thin layer of sand on top. For many, mosquito bits "
     "(BTI) soaked in the watering water kill the larvae and are safe on food plants."),
    (r"\bbasil\b[^?]*\bholes\b",
     "Holes in basil: ragged holes with slime trails are slugs or snails; neat holes or skeleton leaves, Japanese "
     "beetles; chewed edges, grasshoppers or caterpillars. Look at night with a flashlight. Hand-pick, set beer traps "
     "for slugs, or cover young plants with row cover."),
    (r"\btarragon\b[^?]*\b(?:no flavou?r|tasteless|bland|no taste|doesn'?t taste)\b",
     "Tarragon with no flavor is likely Russian tarragon, which grows from seed and tastes of little. French tarragon "
     "(the licorice one) grows only from cuttings or divisions: rub a leaf before you buy. Too much shade or feeding "
     "dulls French tarragon too."),
    (r"^(?!.*\b(?:horse|mare|gelding|window|weigh\w*|bathroom|fish)\b).*(?:\bbay\b[^?]*\bscale\b|\bscale\b[^?]*\bbay\b)",
     "Scale on a bay tree: brown bumps on the stems and under the leaves, often with sticky leaves and black sooty "
     "mold. Scrape them off with a fingernail, wipe the rest with rubbing alcohol on a cotton pad, then spray "
     "horticultural oil or insecticidal soap every week for 3 or 4 weeks. Wash the leaves before you cook with them."),
    (r"\bcilantro\b[^?]*\b(?:tastes?|smells?) (?:like )?soap\w*\b",
     "Cilantro tasting like soap is in your genes, not the plant: a common smell gene makes some people pick up its "
     "soapy compounds. Crushing or cooking it softens it a little. Parsley, Thai basil or mint stand in."),
    (r"\bstevia\b[^?]*\b(?:not sweet|isn'?t sweet|bitter|no sweetness)\b",
     "Stevia not sweet: the leaves are sweetest in full sun, late in summer, just before it flowers; pinch the flower "
     "buds off to keep it there, and pick in the morning. Dried leaves are sweeter than fresh; the stems and flowers "
     "are bitter."),
    (r"\brosemary\b[^?]*\b(?:drying out|dried out|brown\w*|crispy|needles? (?:falling|dropping))\b",
     "Rosemary browning or drying out is more often too much water than too little: wet roots rot and the top dries. "
     "In a pot, water only when the top inch is dry, with a drainage hole and gritty soil; in the ground, a raised, "
     "well-drained spot. Indoors in winter it wants the brightest window and a cool room."),
    (r"\bthyme\b[^?]*\b(?:woody|leggy|bare)\b",
     "Woody thyme is age: trim it by a third after it flowers, cutting into green growth but never into old bare wood, "
     "which won't resprout. Replace a plant every 3 or 4 years from cuttings or layering."),
    (r"\bsage\b[^?]*\b(?:leggy|woody|sprawl\w*|bare)\b",
     "Leggy sage: cut it back by about a third in spring once new leaves show, just above a pair of buds, and lightly "
     "after it flowers. Don't cut into bare wood. After 4 or 5 years it's best replaced with a cutting."),
    (r"\blavender\b[^?]*\b(?:won'?t|doesn'?t|didn'?t|isn'?t|not|never) (?:bloom|flower)\w*\b",
     "Lavender not blooming: too little sun (it needs 6 to 8 hours), soil too rich or fed (no fertilizer), or a plant "
     "still young. Prune right after it flowers, never in fall, and never into the bare wood at the base."),
    (r"\bchamomile\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not|never) (?:bloom|flower)\w*\b",
     "Chamomile not flowering: it needs full sun and lean soil (feeding gives leaves, not flowers), and German "
     "chamomile flowers about 8 to 10 weeks from seed. Roman chamomile flowers little; it's grown as a ground cover. "
     "Pick the flowers every few days and it makes more."),
    (r"\bdried herbs?\b[^?]*\b(?:moldy|mouldy|mold\w*|musty)\b",
     "Moldy dried herbs weren't dry enough when they were jarred: throw them out. Next time dry them until a leaf "
     "crumbles and the stems snap, then jar them. A few days in a jar, check for any moisture on the glass; if it's "
     "there, dry them more."),
    (r"\b(?:harvest|pick|cut|gather)\w*\b[^?]*\bchamomile\b|\bchamomile\b[^?]*\b(?:harvest|pick|ready)\w*\b",
     "Harvesting chamomile: pick the flowers when they're fully open, the white petals flat or starting to fold "
     "back, on a dry morning; pinch or comb off just the flower heads. Pick every few days: the more you pick, "
     "the more it flowers, for 6 to 8 weeks."),
    (r"\bdr(?:y|ying|ied)\b[^?]*\bchamomile\b|\bchamomile\b[^?]*\bdr(?:y|ying|ied)\b",
     "Drying chamomile for tea: spread the flower heads one layer deep on a screen or paper in a warm, dark, airy "
     "room for 1 to 2 weeks, or in a dehydrator at 95 F or below for a few hours, until they crumble. Store them in "
     "a sealed jar out of light; they keep their flavor about a year. Tea: 1 to 2 teaspoons dried (or a tablespoon "
     "fresh) in a cup of hot water, covered, 5 minutes. Chamomile is in the ragweed family: skip it if those make "
     "you sneeze or itch."),
    (r"\bchamomile\b",
     "Growing chamomile: German chamomile is the tea one, a self-seeding annual. Sow the tiny seed on the surface "
     "in early spring (it needs light to sprout, so don't cover it), in full sun or light shade and ordinary, "
     "well-drained soil; thin to 6 to 8 in. It flowers in 6 to 10 weeks and drops seed for next year. Roman "
     "chamomile is a low perennial used as a ground cover."),
    (r"\bcomfrey\b[^?]*\b(?:safe|drink\w*|internal\w*|eat\w*)\b|\b(?:drink|eat)\w*\b[^?]*\bcomfrey\b",
     "Comfrey tea to drink: no. Comfrey holds pyrrolizidine alkaloids that damage the liver, and the US, Canada "
     "and others warn against taking it by mouth. It's used only on unbroken skin (in a salve or poultice, for a "
     "short time, not on open wounds), and as the garden's fertilizer."),
    (r"\bcomfrey\b[^?]*\b(?:tea|fertili[sz]\w*|liquid feed|garden|compost)\b",
     "Comfrey tea for the garden: fill a bucket with chopped comfrey leaves, weigh them down, cover with water and "
     "a lid, and leave it 3 to 6 weeks (it smells strongly). Dilute the brown liquid about 1 part to 10 to 15 of "
     "water and give it to tomatoes, peppers and fruit: it's rich in potassium. Or lay the leaves as mulch, or "
     "under potatoes when planting. Not for drinking."),
    (r"\bcomfrey\b",
     "Growing comfrey: plant root cuttings or crowns in spring or fall, 2 to 3 ft apart, in sun or part shade, "
     "where you want it for good: any piece of root left in the ground regrows. Bocking 14 is sterile and won't "
     "seed itself around. Cut it to 2 in 4 to 5 times a summer for mulch, compost and liquid feed. Wear gloves: "
     "the hairy leaves itch. Only for the skin's outside and the garden, never to eat or drink."),
    (r"\byarrow\b[^?]*\b(?:used?|good|for what|benefits?|medicin\w*)\b|\bwhat\b[^?]*\byarrow\b[^?]*\bfor\b",
     "Yarrow, by folk use: the fresh leaves crushed and pressed on a small cut to help stop the bleeding (the old "
     "name is woundwort), and a hot tea at the start of a cold or fever to make you sweat; in the garden it draws "
     "ladybugs and hoverflies, and its leaves help a compost pile. Not in pregnancy, and not for people allergic "
     "to ragweed or daisies. Be sure of it: yarrow's feathery leaves set it apart from poison hemlock and water "
     "hemlock, whose flower heads look alike and can kill." + _ASK_FIRST),
    (r"\byarrow\b",
     "Growing yarrow: an easy, drought-hardy perennial. Sow seed on the surface in spring (it needs light) or "
     "plant divisions, in full sun and poor to average, well-drained soil: rich soil makes it flop. 1 to 2 ft "
     "apart. It spreads by roots: divide it every 2 to 3 years. Cut the flowers when fully open for drying."),
    (r"\bcalendula\b[^?]*\boil\b|\boil\b[^?]*\bcalendula\b",
     "Calendula oil: fill a clean, dry jar loosely with fully dried calendula flowers (fresh ones bring water and "
     "mold), cover them with olive or sunflower oil by an inch, and either leave it in a warm spot 4 to 6 weeks, "
     "shaking it daily, or warm it in a water bath below 120 F for a few hours. Strain through cloth, squeeze, "
     "and store it dark: it keeps about a year. Use it on dry or chapped skin, or make it a salve with beeswax." + _ASK_FIRST),
    (r"\bcalendula\b",
     "Growing calendula (pot marigold): a cheerful annual sown straight in the garden in spring, 1/4 in deep, "
     "9 to 12 in apart, full sun, any decent soil. It flowers from early summer to frost if you keep picking the "
     "flowers; pick them fully open and dry them on screens for oil and salves. It reseeds itself. The petals are "
     "edible in salads."),
    (r"\b(?:harvest|dig|pick)\w*\b[^?]*\bechinacea\b|\bechinacea\b[^?]*\broots?\b",
     "Harvesting echinacea: the roots from plants 3 to 4 years old, dug in fall after the tops die back; wash, "
     "chop small while fresh and dry them. Take a few roots and replant a division to keep the patch. Flowers and "
     "leaves can be cut in summer. Skip it if you're allergic to ragweed or daisies." + _ASK_FIRST),
    (r"\bechinacea\b|\bconeflowers?\b",
     "Growing echinacea (purple coneflower): a tough perennial for full sun and well-drained soil, drought hardy "
     "once settled. Start from plants or sow seed in fall (it needs a winter's cold to sprout), 18 to 24 in apart. "
     "It flowers from its second year; leave the seed heads for the goldfinches."),
    (r"\blavender\b[^?]*\b(?:dying|dead|die|brown|grey|gray|woody|rot\w*|black)\b",
     "Lavender dying is almost always too much water or too rich soil: its roots rot in wet, heavy ground, "
     "especially in winter. It wants full sun, sharp drainage (gravel, a slope or a raised bed), no mulch against "
     "the stem, and little water once settled. Prune it every year after flowering, cutting the green growth by "
     "about a third but never into the bare wood, which doesn't regrow: an old, woody plant is best replaced."),
    (r"\b(?:harvest|pick|cut)\w*\b[^?]*\blavender\b|\blavender\b[^?]*\b(?:harvest|ready)\w*\b",
     "Harvesting lavender: cut the stems when about half the buds on each spike have opened, on a dry morning, "
     "cutting above the leaves. Tie small bunches and hang them upside down in a dark, airy place for 1 to 2 weeks. "
     "Strip the buds for sachets or cooking (English lavender for the kitchen)."),
    (r"\blavender\b",
     "Growing lavender: full sun, poor and very well-drained soil (add gravel, or plant on a mound), 2 to 3 ft "
     "apart. English lavender (Hidcote, Munstead) is the hardiest, to about zone 5. Water it in its first year, then "
     "seldom. Prune by a third after flowering, never into old wood."),
    (r"\b(?:mint|peppermint|spearmint)\b[^?]*\b(?:spread\w*|taking over|invasive|contain\w*)\b|\b(?:contain|stop)\w*\b[^?]*\bmint\b",
     "Mint without it spreading: grow it in a pot, or in a bottomless bucket or pot sunk in the ground with 2 in "
     "standing above the soil so the runners can't hop over. Cut it back often; repot or divide it every 2 to 3 "
     "years when the middle dies out. Keep it out of the main herb bed: one root starts a new patch."),
    (r"\b(?:peppermint|spearmint|mint)\b[^?]*\btea\b|\btea\b[^?]*\b(?:peppermint|spearmint)\b|\bgrow\w*\b[^?]*\b(?:peppermint|spearmint)\b",
     "Peppermint for tea: grow it from a plant or a rooted cutting (seed doesn't come true), in sun or part shade "
     "and moist soil, contained in a pot. Cut stems just before it flowers, when the oil is strongest, leaving 2 "
     "sets of leaves to regrow; you'll get 2 to 3 cuttings a summer. Use it fresh (a handful of leaves) or dried "
     "(a teaspoon) per cup. Peppermint can worsen heartburn."),
    (r"\blemon ?balm\b",
     "Growing lemon balm: a mint-family perennial for sun or part shade, any decent soil; start from a plant or sow "
     "seed on the surface in spring. It seeds itself everywhere: cut it back before it flowers. Pick leaves fresh "
     "for tea (best fresh; dried it loses its lemon). Folk use is a calming tea. It may interact with thyroid "
     "medicine." + _ASK_FIRST),
    (r"\b(?:identif\w*|recogni[sz]\w*|tell|look like)\b[^?]*\bplantain\b",
     "Identifying plantain (the lawn weed): a flat rosette of leaves at ground level; broadleaf plantain's are oval, "
     "narrowleaf's long and slim, both with 3 to 7 strong parallel veins running end to end; tear a leaf and the "
     "veins pull out as stringy threads. Its flowers are thin green spikes on leafless stalks. It grows in paths, "
     "lawns and packed ground. Gather it away from roads and sprayed lawns."),
    (r"\b(?:herb\w*|garlic|tarragon|rosemary|thyme)\b[^?]*\bvinegar\b|\bvinegar\b[^?]*\bherb\w*\b",
     "Herb-infused vinegar: fill a clean glass jar about a third full with clean, dry herbs (tarragon, thyme, "
     "rosemary, chive blossoms, dill), cover them with white wine or cider vinegar, cap with a plastic lid (vinegar "
     "corrodes metal) and leave 2 to 4 weeks in a cool, dark place. Strain it into a clean bottle; it keeps "
     "about 6 months. Add garlic only for a vinegar kept in the fridge and used within a month."),
    (r"\bthyme\b",
     "Growing thyme: buy a plant or root a cutting (seed is slow), plant it in full sun and lean, well-drained soil, "
     "9 to 12 in apart; water seldom once settled. Trim it after flowering to keep it bushy, never into the bare "
     "wood. Replace it every 3 to 4 years when it gets woody."),
    (r"\bsage\b",
     "Growing sage: full sun, well-drained soil, 18 to 24 in apart; start from a plant or a cutting. Water little "
     "once settled. Pick leaves through the summer, lightest in its first year, and cut it back by a third in "
     "spring to keep it from going woody; replace it after 4 to 5 years."),
    (r"\brosemary\b[^?]*\b(?:winter|cold|frost|freez\w*|survive|hardy)\b|\bover-?winter\w*\b[^?]*\brosemary\b",
     "Rosemary in winter: most kinds die below about 15 to 20 F; Arp and Madeline Hill are hardier, to about 0 F, in "
     "a sheltered spot, a south wall, and dry, well-drained soil. North of zone 7, grow it in a pot and bring it in "
     "to a cool, bright window (40 to 60 F), watering only when the top inch is dry: indoors it dies of wet roots "
     "or dry air more than cold."),
    (r"\brosemary\b",
     "Growing rosemary: full sun and sharp drainage, from a plant or a cutting (seed is slow and uneven), 2 to 3 ft "
     "apart. Let the soil dry between waterings. Cut sprigs any time, never more than a third of the plant. In cold "
     "places, grow it in a pot to bring in for the winter."),
    (r"\b(?:harvest|pick|cut)\w*\b[^?]*\bherbs?\b[^?]*\b(?:keep|grow\w*|regrow|come back|again)\b",
     "Harvesting herbs so they keep growing: never take more than a third of the plant at once; cut leafy herbs "
     "(basil, mint, oregano) just above a pair of leaves, so two new stems grow from there; cut chives, parsley and "
     "cilantro from the outside, low down; pinch off flower buds on basil and mint so the plant keeps making "
     "leaves. Little and often is best."),
    (r"\b(?:time of day|when)\b[^?]*\b(?:pick|harvest|cut)\w*\b[^?]*\bherbs?\b|\bbest time\b[^?]*\bherbs?\b",
     "The best time to pick herbs is mid-morning, after the dew has dried and before the day's heat: the oils that "
     "give flavor are strongest then. For drying, pick just before the plant flowers. Leaves picked wet mold, and "
     "picked in hot sun they wilt and lose flavor."),
)


COVER = (
    # sweep 436: the first planting of spring (it went to the model)
    (r"\bwhat (?:should|do|can) (?:i|we) (?:plant|sow) first\b|\bfirst (?:things?|crops?|vegetables?) to (?:plant|sow)\b",
     "First in spring, as soon as the soil can be worked (about 4 to 6 weeks before your last frost): peas, spinach, "
     "onion sets, lettuce, radishes, and potatoes a couple of weeks later. Broccoli, cabbage and kale transplants go "
     "out 2 to 4 weeks before the last frost. Wait for warm soil, after the last frost, for tomatoes, peppers, beans, "
     "squash, cucumbers and corn. Ask \"when do I plant peas?\" with your last frost date for the day."),
    # sweep 429: starting seeds indoors (each went to the model)
    (r"\b(?:best|good|which|what)\b[^?]*\bseed[- ]?start\w* (?:mix|soil|medium)\b|\bseed[- ]?start\w* (?:mix|soil)\b[^?]*\b(?:best|use|buy)\b|"
     r"\b(?:what|which|best)\b[^?]*\b(?:soil|mix|medium)\b[^?]*\bfor (?:starting )?(?:my |the )?seeds\b",  # "soil for seeds": sweep 470
     "Seed-starting mix: a fine, light, sterile mix made for seeds: peat moss or coir with vermiculite or perlite, "
     "little or no fertilizer, no garden soil (it packs down and carries damping-off). Any bagged \"seed starting\" "
     "mix works; wet it before filling the cells so it takes water evenly. Once seedlings have true leaves, feed them "
     "a half-strength liquid fertilizer, or pot them up into a potting mix with compost."),
    (r"\bseeds?\b[^?]*\bneed (?:any )?light\b[^?]*\b(?:germinat\w*|sprout\w*|come up)\b|\blight to (?:germinate|sprout)\b|\bgerminat\w*\b[^?]*\b(?:in the )?(?:light|dark)\b",
     "Light for germinating: most seeds don't need it, only warmth and moisture, so cover them about twice as deep as "
     "they are wide. A few need light to sprout and are pressed onto the surface, not covered: lettuce, petunias, "
     "snapdragons, dill, celery, many herbs and wildflowers (the packet says). The moment the first ones break the "
     "surface, every seedling needs strong light, 14 to 16 hours a day, or it stretches."),
    # sweep 415: the greenhouse in winter (each went to the model)
    (r"\bvent\w*\b[^?]*\b(?:greenhouse|hoop ?house|high tunnel)\b[^?]*\b(?:winter|cold)\b|\b(?:greenhouse|hoop ?house)\b[^?]*\bvent\w*\b[^?]*\b(?:winter|cold)\b",
     "Venting a greenhouse in winter: yes, a little, on sunny days. A closed greenhouse can pass 80 F at noon even in "
     "January, and the trapped damp brings mold. Open the vents or the door when it's above about 75 F inside, and "
     "close them by mid-afternoon to keep the day's heat for the night. On cloudy, freezing days keep it shut."),
    (r"\b(?:propane|kerosene|gas|paraffin)\b[^?]*\bheaters?\b[^?]*\b(?:greenhouse|hoop ?house|high tunnel)\b|\b(?:greenhouse|hoop ?house)\b[^?]*\b(?:propane|kerosene)\b",
     "A propane or kerosene heater in a greenhouse: only one vented to the outside, made for greenhouses. An unvented "
     "one puts carbon monoxide in the air for anyone working inside, and ethylene and other fumes that yellow, curl "
     "and drop leaves and blossoms. Crack a vent for its air, keep it clear of plastic and anything that burns, and "
     "put a carbon monoxide alarm inside. Electric heaters on a thermostat and a GFCI outlet have none of that."),
    (r"\bcold ?frames?\b[^?]*\b(?:winter|use|using|open|vent)\b|\b(?:use|using)\b[^?]*\bcold ?frames?\b",
     "Using a cold frame in winter: sow or plant cold-hardy greens (spinach, mâche, kale, lettuce, scallions) by early "
     "fall so they're grown before the short days. Prop the lid open a few inches on any sunny day above about 40 F "
     "(it overheats fast; 80 F inside is too hot), close it by mid-afternoon to hold heat, and add a blanket over it "
     "on bitter nights. Water sparingly, in the morning. Brush off snow so light gets in."),
    (r"\blow tunnels?\b|\bcaterpillar tunnels?\b",
     "A low tunnel: hoops of 9 or 10 gauge wire or bent 1/2 in conduit every 3 to 4 ft over a bed, about 2 ft high, "
     "covered with row cover (frost and bugs) or greenhouse plastic (winter), the edges held down with sandbags or "
     "buried. Gains about 4 to 8 F; plastic plus row cover underneath more. Vent plastic tunnels on sunny days by "
     "opening the ends or lifting a side."),
    (r"\brow cover\w*\b|\bfloating (?:row )?cover\b|\bfrost cloth\b|\breemay\b",
     "Row cover is a light spun fabric laid over crops, on hoops or loose: light weight keeps bugs off (flea beetles, "
     "cabbage moths) with almost no shade; medium and heavy weights add 4 to 8 F of frost protection. Bury or weigh "
     "the edges all round. Take it off squash, melons and cucumbers when they flower so bees can reach them, and "
     "lift it on hot days."),
    (r"\b(?:best|which|what)\b[^?]*\bgreenhouse (?:plastic|film|covering)\b|\bgreenhouse (?:plastic|film)\b[^?]*\b(?:best|buy|thick|mil)\b",
     "Greenhouse plastic: UV-treated greenhouse film, 6 mil, rated for 4 years; plain hardware-store plastic breaks "
     "down in a season. Infrared (IR) and anti-condensate (anti-drip) film hold heat better and keep drips off plants. "
     "Two layers inflated with a small blower insulate much better. Polycarbonate panels (twin-wall) last 10 to 15 "
     "years for a rigid house."),
    (r"\b(?:how long|last|lifespan|replace)\b[^?]*\bgreenhouse (?:plastic|film)\b|\bgreenhouse (?:plastic|film)\b[^?]*\b(?:last|replace)\b",
     "Greenhouse plastic lasts about as long as its rating, usually 4 years for 6-mil UV film (some are rated 5 or "
     "more), less where it rubs on hot metal hoops (tape the hoops), flaps in the wind, or in strong sun. Plain "
     "construction plastic lasts one season. Replace it when it yellows, clouds or tears; pull it on a calm, warm day."),
    (r"\b(?:anchor|secure|tie down|hold down)\w*\b[^?]*\b(?:hoop ?house|high tunnel|greenhouse)\b|\bwind\b[^?]*\b(?:hoop ?house|high tunnel)\b",
     "Anchoring a hoop house: wind lifts it like a kite. Set the hoops in ground posts driven 2 ft or more (or in "
     "concrete), add earth anchors (auger anchors) at the corners and along the sides, tied to the baseboard, and "
     "fasten the plastic in wiggle-wire channel, not staples. Brace the end walls diagonally. Close it up before a "
     "storm: wind getting inside tears it off."),
    (r"\bhot ?beds?\b",
     "A hot bed: a cold frame heated from below by rotting fresh manure. Dig a pit 18 to 24 in deep, fill it with "
     "fresh horse manure mixed with straw, packed and watered, then 4 to 6 in of soil on top, and the frame over it. "
     "It heats to over 100 F; wait a few days until the soil cools to about 75 to 85 F before sowing. Good for "
     "starting seed in late winter. Gloves, and wash your hands; keep manure off leaves you'll eat."),
    (r"^(?![^?]*\b(?:barrels?|drums?|mass)\b)[^?]*?(?:\bwater\w*\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\bwater\w*\b)",
     "Watering a greenhouse: at the soil, not the leaves (drip lines or a wand), in the morning so plants dry by "
     "night (wet leaves at night breed mold). Water deeply and less often; pots dry far faster than beds. In winter "
     "plants need much less. Warm water from a barrel inside doesn't chill the roots. Check by finger an inch down."),
    (r"\b(?:control|deal with|prevent|stop)\w*\b[^?]*\bpests?\b[^?]*\bgreenhouse\b|\bgreenhouse pests?\b",
     "Pests in a greenhouse multiply fast with no rain or predators. Check the leaf undersides weekly, quarantine new "
     "plants, and hang yellow sticky cards to catch whiteflies, fungus gnats and aphids early. Blast aphids off with "
     "water; insecticidal soap for soft bugs; release beneficials (ladybugs, lacewings, predatory mites) in a "
     "closed house. Clean it out between seasons. Ask about one pest by name for more."),
    (r"\bwalipini\b|\bunderground greenhouse\b|\bpit greenhouse\b|\bsunken greenhouse\b",
     "A walipini (underground or pit greenhouse): dug 6 to 8 ft into the ground so the earth's steady warmth keeps it "
     "from freezing, with a sloped clear roof facing the winter sun (south in the northern hemisphere) and earth walls. "
     "Needs a water table well below the floor, drainage around it, and walls stepped or shored so they can't cave "
     "in; never work in a deep, unshored trench. Vent it well in summer."),
    (r"\bchinese (?:solar )?greenhouse\b|\bpassive solar greenhouse\b",
     "A Chinese-style passive solar greenhouse: a long east-west house with a thick insulated north wall (earth, "
     "masonry or straw bale) that soaks up the day's sun and gives it back at night, a curved clear south face angled "
     "to the winter sun, and an insulating blanket rolled down over the plastic at night. It grows through cold "
     "winters with little or no heat."),
    (r"\b(?:thermal mass|water barrels?|water drums?)\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\b(?:thermal mass|water barrels?)\b",
     "Thermal mass in a greenhouse: dark-painted water barrels (55 gal) along the north side where the sun hits them "
     "soak up heat by day and give it back at night, holding off a few degrees of frost. Roughly 2 to 5 gallons of "
     "water per square foot of glazing makes a difference; stone, brick or earth floors help too. Fill them with a "
     "cap of oil or close them against mosquitoes, and they make good shelving tops."),
    (r"\bsuccession (?:planting|sowing)\b",
     "Succession planting: sowing a little every 2 to 3 weeks instead of all at once, so you harvest steadily instead "
     "of in one glut: lettuce, radishes, beans, carrots, cilantro. It also means following one crop with another in "
     "the same bed (early peas, then beans, then fall greens). Count back from your first frost for the last sowing."),
    (r"\bfall garden\b|\b(?:plant|sow)\w*\b[^?]*\bfor (?:fall|autumn)\b",
     "A fall garden: count back from your average first frost: each crop's days to maturity plus about 2 weeks "
     "(days grow short and growth slows). Mid to late summer, sow or transplant kale, collards, cabbage, broccoli, "
     "carrots, beets, turnips, radishes, spinach, lettuce and peas. Shade and water seedlings in the heat; row cover "
     "stretches it past the first frosts. Frost sweetens many of them."),
    (r"\b(?:vegetables?|crops?|plants?)\b[^?]*\b(?:survive|handle|tolerate|take)\b[^?]*\b(?:frost|freez\w*|cold)\b|\bfrost[- ]hardy\b|\bcold[- ]hardy (?:vegetables?|crops?)\b",
     "Vegetables that survive frost: light frost (to about 28 F): lettuce, chard, beets, peas, cauliflower, Chinese "
     "cabbage. Hard frost (into the low 20s and below): kale, collards, spinach, Brussels sprouts, cabbage, leeks, "
     "carrots, parsnips, turnips, garlic, mâche. Tomatoes, peppers, beans, squash, cucumbers and basil die at 32 F."),
    (r"\bwalls? of water\b|\bwater ?walls?\b",
     "A wall of water: a ring of water-filled plastic tubes set around a transplant (tomato, pepper) a few weeks early. "
     "Set it up a week before planting to warm the soil; fill the tubes about three-quarters so the tops lean in into "
     "a cone. The water holds the day's heat, and freezing water gives off heat, protecting to the high 20s. Open it "
     "as the plant grows and remove it when nights stay warm."),
    (r"\bpersephone (?:period|days)\b",
     "The Persephone period is the stretch of winter when days are shorter than about 10 hours, and plants barely "
     "grow, even under cover. Where it falls depends on your latitude (in the northern US, roughly mid-November to "
     "late January). Have winter crops fully grown before it starts and harvest from them through it; sow again as "
     "the days lengthen."),
    (r"\bgreenhouse business\b|\bstart\w*\b[^?]*\bgreenhouse\b[^?]*\b(?:business|selling)\b|\bsell\w*\b[^?]*\bfrom (?:a |my )?greenhouse\b",
     "Starting a greenhouse business: pick what sells near you first (spring bedding plants and vegetable starts, "
     "microgreens, winter greens, early tomatoes), then size the greenhouse to it. Check the local rules: a nursery "
     "license or inspection to sell plants, sales tax, zoning. Heat is the biggest running cost, so a passive "
     "design or selling in spring and fall keeps it down. Start small, sell at a market or roadside stand, and "
     "track each crop's cost and price; MIA's business tools can keep the books."),
    (r"\bhow big\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\b(?:size|how big)\b",
     "How big a greenhouse: bigger than you think, since everyone fills it. For a family's starts and some winter "
     "greens, 8 by 12 ft to 10 by 16; for growing much of a family's food, a 14 by 30 to 20 by 48 ft hoop house. "
     "Larger houses hold temperature better (more air to swing). Allow a 2 to 3 ft path and benches or beds about "
     "30 to 48 in wide."),
    (r"\b(?:old|salvaged|recycled|reclaimed) windows?\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\b(?:old|salvaged) windows?\b",
     "A greenhouse from old windows: gather windows of similar size, then build a frame to fit them, sills on a level "
     "base and posts at each window's edge, with a solid back (north) wall or more windows, and a roof of clear "
     "polycarbonate (glass overhead is dangerous if it breaks). Caulk the gaps, and hinge a few windows for vents. "
     "Old window frames often carry lead paint: don't sand or scrape them; paint over it, and wash your hands."),
    (r"\binsulat\w*\b[^?]*\bgreenhouse\b|\bbubble wrap\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\bbubble wrap\b",
     "Insulating a greenhouse: horticultural bubble wrap (UV-stable, large bubbles) clipped or pinned inside the glass "
     "or plastic adds a layer of trapped air, keeping in heat for little light lost (bubble side to the glass). "
     "Insulate the north wall and the base solid (foam board, it gets little light anyway), seal drafts, use a double "
     "inflated plastic layer on a hoop house, and drape row cover over plants on the coldest nights."),
    (r"\b(?:mold|mildew|botrytis|damping)\b[^?]*\bgreenhouse\b|\bgreenhouse\b[^?]*\b(?:mold|mildew|humid\w*|condensation)\b|\bcondensation\b[^?]*\bgreenhouse\b",
     "Preventing mold in a greenhouse: move the air (a small fan running all the time), vent on every mild day even in "
     "winter, water in the morning at the soil, space plants so air passes, and pick off dead leaves and fallen "
     "flowers (gray mold, botrytis, starts on them). Anti-drip film stops condensation raining onto leaves. Remove "
     "moldy plants promptly."),
    (r"\bsnow\b[^?]*\b(?:hoop ?house|high tunnel)s?\b|\b(?:hoop ?house|high tunnel)s?\b[^?]*\bsnow\b|\bsnow (?:on|off) (?:the |my |our )?greenhouse"
     r"\b",  # a greenhouse's snow too: sweep 415
     "Keeping snow off a hoop house: a gothic (peaked) shape and taut plastic shed snow best. Knock snow off from "
     "inside with a soft broom as it falls, before it piles; keep a little heat on so it slides; brace the hoops with "
     "props in heavy snow; and clear the sides so the sliding snow has somewhere to go. Never stand under a sagging "
     "roof loaded with heavy snow: it can collapse."),
)

# Compost and soil basics (a compost and soil sweep, 2026-12-13: 19 of 40 went to the model): what goes in a
# compost pile and what doesn't, how long manure ages, worm castings and which worms, composting in winter, building
# healthy soil, what mulch does, compacted soil, plants yellowing and telling when soil needs nitrogen. Checked first.
SOIL_BASICS = (
    (r"\bwhat (?:can|should|do) (?:i|we|you) (?:put|throw|add) in (?:my |a |the )?compost\w*\b|"
     r"\bwhat (?:can|should) go in (?:my |a |the )?compost\w*\b|\bwhat (?:is|'s) compostable\b",
     "What goes in compost: greens (nitrogen): vegetable and fruit scraps, coffee grounds and filters, tea leaves, "
     "grass clippings, garden trimmings, and manure from plant-eaters (chickens, rabbits, goats, horses, cows). "
     "Browns (carbon): dry leaves, straw, shredded cardboard and plain paper, wood chips and sawdust from untreated "
     "wood, and eggshells. Aim for about 3 parts brown to 1 part green, chopped small, damp as a wrung-out sponge."),
    (r"\bwhat (?:should|shouldn'?t|can'?t|cannot|not to)\b[^?]*\b(?:go|put|add)\b[^?]*\bcompost\w*\b|"
     r"\bwhat (?:not|never) to compost\b|\bwhat can'?t (?:i|we|you) compost\b",
     "What stays out of compost: meat, fish, bones, dairy and grease (smell and rats); dog and cat waste (parasites); "
     "diseased plants and weeds gone to seed (unless the pile runs hot); treated or painted wood and its sawdust; "
     "glossy or coated paper; coal ash; and plants sprayed with a persistent herbicide (clopyralid and aminopyralid "
     "pass through compost and manure and kill tomatoes and beans)."),
    (r"\bhow long\b(?![^?]*\bchicken\b)[^?]*\bmanure\b[^?]*\b(?:age|aged|sit|rot|compost\w*|before)\b|\bhow (?:aged|old) should manure be\b",
     "Ageing manure: hot-compost it (131 F or more for days, turned), or let it sit 6 months to a year, until it's "
     "dark, crumbly and smells like earth. Fresh manure burns plants and can carry E. coli and salmonella. A common "
     "food-safety rule (the US organic standard) is raw manure at least 120 days before harvesting crops that touch "
     "the soil, like carrots, lettuce and strawberries, and 90 days for the rest."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:make|get|harvest|collect) worm castings\b|\bworm castings\b[^?]*\b(?:make|harvest)\b|"
     r"\bwhat (?:kind of |type of )?worms?\b[^?]*\b(?:best|good|use)\b[^?]*\bcompost\w*\b|\bbest worms? for compost\w*\b",
     "Worm castings come from a worm bin: red wigglers (Eisenia fetida), the best composting worm, not garden "
     "earthworms, which burrow and won't live in a bin. A tote with air and drain holes, damp shredded cardboard and "
     "leaves for bedding, scraps buried a little at a time (no meat, dairy, citrus or onion), kept at 55 to 77 F. In "
     "3 to 6 months, push everything to one side and add fresh bedding and food to the other: the worms move over, "
     "and you scoop out the castings."),
    (r"\bcompost\w*\b[^?]*\bin (?:the )?winter\b|\bwinter compost\w*\b|\bcompost\w*\b[^?]*\b(?:freez\w*|cold weather)\b",
     "Composting in winter: a pile slows or stops below freezing, and that's fine: keep adding scraps (frozen layers "
     "with browns between) and it starts again in spring. To keep it working, make it big (a cubic yard or more), "
     "insulate it with straw bales or bags of leaves round it, cover it against snow and rain, and turn it less. A "
     "worm bin moves indoors, to a garage or basement that stays above freezing."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:build|make|get|have) (?:healthy|good|better|living|rich) soil\b|"
     r"\bhow (?:do|can|should) (?:i|we|you) (?:improve|build up) (?:my |the )?(?:garden )?soil\b|"
     r"\bhow (?:do|can|should) (?:i|we|you) make (?:my |the |our )?(?:garden |yard )?soil (?:better|richer|healthier)\b",  # sweep 588
     "Building healthy soil: feed it organic matter every year (an inch or two of compost), keep it covered (mulch or "
     "cover crops; bare soil washes and bakes), disturb it as little as you can (no-till or light digging), keep "
     "living roots in it as long as you can, never walk on the beds or work it wet, and test it every few years for "
     "pH and nutrients rather than guessing. Earthworms are the sign it's working."),
    (r"\bwhat (?:is|does|'s) mulch (?:good for|for|do)\b|\bwhy (?:should|do) (?:i|we|you) mulch\b|\bwhat does mulch\w* do\b",
     "Mulch keeps the soil under it moist (half the watering), cool in summer and warmer in winter, smothers weeds, "
     "stops rain splashing soil (and disease) up onto leaves, and feeds the soil as it rots. Straw, shredded leaves, "
     "wood chips, grass clippings or compost, 2 to 4 inches deep, pulled back an inch or two from stems and trunks."),
    (r"\b(?:fix|loosen|improve|break up|help)\w*\b[^?]*\bcompact\w* (?:soil|ground|clay|dirt)\b|\bcompact\w* (?:soil|ground)\b[^?]*\b(?:fix|what|how)\b",
     "Fixing compacted soil: loosen it once, deeply, with a broadfork or digging fork (rock it, don't turn it), when "
     "it's moist but not wet; work in 2 to 3 inches of compost; then keep it from packing again: permanent paths and "
     "beds you never step on, mulch, and cover crops with deep roots (daikon radish, cereal rye, clover). Core aerate "
     "a lawn. Never work clay wet."),
    (r"\bwhy (?:are|is) (?:my |the )?(?:garden |vegetable )?plants? (?:turning |going |getting )?yellow\w*\b|"
     r"\bwhy (?:are|do) (?:my |the )?(?:garden |vegetable )?plants? (?:keep )?turn\w* yellow\b",
     "Plants yellowing: look at where. The oldest, lowest leaves first, all over: too little nitrogen (feed them). "
     "New leaves yellow with green veins: iron or manganese, often from a pH too high. Yellow with wilting in wet "
     "soil: overwatering or poor drainage, the most common cause; in dry soil, too little water. Yellow spots or "
     "blotches spreading: a disease or pests (look under the leaves). And a few bottom leaves yellowing is normal."),
    (r"\bhow (?:do|can) (?:i|we|you) (?:know|tell)\b[^?]*\b(?:soil|plants?|garden)\b[^?]*\bneeds? (?:more )?nitrogen\b|"
     r"\b(?:does|do) (?:my |the )?(?:soil|garden|plants?) need (?:more )?nitrogen\b",
     "Telling when soil needs nitrogen: the plants show it first: pale green or yellow older leaves (lowest first), "
     "slow, spindly growth and small leaves. A soil test kit or a lab test (through your local extension or "
     "agriculture office) gives the numbers. Fix it with compost, aged manure, blood meal, fish emulsion or a "
     "legume cover crop; nitrogen washes out, so feed through the season rather than all at once."),
)


SOIL = (
    # sweep 516: what goes in, and worms in it (the model's)
    (r"^\s*(?:hey mia,? )?what (?:can|should|do) (?:i|we|you) (?:put in(?:to)? (?:the |my |a )?compost|compost)(?: pile| bin)?\s*[?.!]*\s*$|"
     r"\bwhat (?:goes|can go) (?:in|into) (?:the |my |a )?compost\b|\bwhat (?:can|can'?t|cannot) (?:i|we|you) compost\b",
     "What goes in compost: greens (kitchen scraps, coffee grounds and filters, tea bags without plastic, eggshells, "
     "grass clippings, garden trimmings, plant-eaters' manure with its bedding) and browns (dry leaves, straw, wood "
     "chips and sawdust from untreated wood, shredded cardboard and plain paper), about 3 parts brown to 1 green. "
     "Keep out: meat, bones, fish, dairy and grease (rats and smell), dog and cat waste, diseased plants, weeds gone "
     "to seed, treated or painted wood, glossy paper and coal ash."),
    (r"\b(?:worms?|earthworms?|red wigglers?)\b[^?]*\b(?:in|inside) (?:the |my |our )?compost(?: pile| bin| heap)?\b(?![^?]*\b(?:bin|farm)\b[^?]*\bstart)",
     "Worms in the compost are a good sign: red wigglers and earthworms move in on their own once a pile is cool, "
     "damp and full of food, and they finish it into rich, crumbly compost. Leave them; they'll move down out of a "
     "hot pile and come back. Grubs or wriggling brown larvae are usually black soldier flies, also harmless."),
    (r"\bratio\b[^?]*\b(?:greens?|browns?)\b|\b(?:greens?|browns?)\b[^?]*\b(?:ratio|to (?:greens?|browns?))\b|\bc:?n ratio\b|"
     r"\bcarbon to nitrogen\b",
     "Greens to browns: about 3 parts brown (dry leaves, straw, cardboard, wood chips: carbon) to 1 part green "
     "(grass clippings, kitchen scraps, coffee grounds, fresh manure: nitrogen) by volume, about 25 to 30 to 1 by "
     "carbon to nitrogen. Too many greens and it turns slimy and smells; too many browns and it sits cold. Mix "
     "rather than layer thickly, and keep it as damp as a wrung-out sponge."),
    (r"\bcompost\b[^?]*\b(?:smell\w*|stink\w*|stinks|odou?r)\b|\b(?:smell\w*|stink\w*)\b[^?]*\bcompost\b",
     "A smelly compost pile: a rotten-egg or sour smell means it's too wet and packed, with no air; ammonia means too "
     "many greens. Turn it, mix in plenty of dry browns (shredded leaves, straw, cardboard), and make sure it drains. "
     "A rotting-meat smell means meat or dairy got in: dig it out. A good pile smells like earth."),
    (r"\bcompost\b[^?]*\b(?:not|isn'?t|won'?t|never)\b[^?]*\b(?:heat\w*|hot|warm\w*|work\w*|break\w*)\b|\bcold compost\b[^?]*\bwhy\b",
     "A compost pile that won't heat up: too small (it needs about 3 ft each way, a cubic yard), too dry (wet it like "
     "a wrung-out sponge), too few greens (add grass clippings, fresh manure or coffee grounds), or pieces too big "
     "(chop them). Turn it to mix in air. In cold weather it slows; it'll start again in spring."),
    (r"\bhow hot\b[^?]*\bcompost\b|\bcompost\b[^?]*\b(?:temperature|how hot)\b",
     "A hot compost pile runs 130 to 160 F in its middle (a long compost thermometer reads it). Held at 131 F or more "
     "for 3 days in a turned pile (15 days in a windrow, turned 5 times), it kills most weed seeds and pathogens: the "
     "standard for composting manure. Over 160 F it kills the good microbes too: turn it to cool it."),
    (r"\bhow often\b[^?]*\bturn\b[^?]*\bcompost\b|\bturn\w*\b[^?]*\bcompost\b[^?]*\bhow often\b",
     "Turning compost: a hot pile, when its middle drops below about 110 F after peaking, about every 1 to 2 weeks; "
     "move the outside into the middle. It's done in 1 to 3 months that way. A cold pile needs no turning and takes "
     "6 to 12 months. Turn it more when it smells (too wet) or stalls."),
    (r"\bcan (?:i|we|you) compost\b[^?]*\b(?:meat|bones?|fish|dairy|cheese|milk|grease|oil)\b|\b(?:meat|bones|dairy)\b[^?]*\bin (?:the )?compost\b",
     "Meat, bones, fish, dairy and grease don't go in a home compost pile: they smell, draw rats, raccoons and dogs, "
     "and a backyard pile rarely gets hot enough to make them safe. Bokashi (a fermenting bucket) takes them, as "
     "does a sealed digester or a hot, well-managed pile in a rodent-proof bin. Otherwise the trash."),
    (r"\bcan (?:i|we|you) compost\b(?![^?]*\b(?:dog|cat|pet|puppy|kitten|human)\b)[^?]*\b(?:manure|poop|dung)\b|"  # never a pet's: sweep 577
     r"\b(?:manure)\b[^?]*\bin (?:the )?compost\b|"
     r"\b(?:is|are) (?:horse|cow|chicken|goat|rabbit|sheep|llama|alpaca|steer) (?:manure|poop|dung)\b[^?]*\b(?:good|ok|okay|safe)\b[^?]*\b(?:garden|soil|beds?|plants?|vegetables)\b",  # is it good: sweep 548
     "Composting manure: yes, from plant-eaters (cows, horses, goats, sheep, rabbits, chickens), with its bedding: "
     "it's the best green there is. A hot pile, over 131 F for several days and turned, kills most pathogens and weed "
     "seeds. Rabbit and goat pellets can go on the garden fresh; others age 6 months. Not dog, cat, pig or human waste "
     "for food crops. Horse manure can carry broadleaf herbicide (aminopyralid) from treated hay: ask the owner."),
    # sweep 548: weeds gone to seed and wood ash in compost (the model's)
    (r"\bcompost\b[^?]*\bweeds?\b[^?]*\b(?:seeds?|seeded|gone to seed)\b|\bweeds?\b[^?]*\b(?:seeds?|seeded|gone to seed)\b[^?]*\bcompost\b",
     "Weeds with seed heads go in compost only if the pile gets hot, over 140 F in the middle for several days and "
     "turned so every part spends time there; a cool backyard pile spreads them. Otherwise drown them first: a "
     "lidded bucket of water for 3 to 4 weeks makes a weed tea, and the sludge goes on the pile. Never compost "
     "bindweed, quackgrass or other weeds that grow back from roots, or anything diseased."),
    (r"\bcompost\b[^?]*\b(?:(?:wood|fireplace|stove|fire|campfire) ash(?:es)?|ashes)\b|\b(?:wood|fireplace|stove|fire|campfire) ash(?:es)?\b[^?]*\bcompost\b",
     "Wood ash in compost: a little, yes: a thin dusting between layers, no more than about a shovelful to a "
     "3-foot pile, since it's strongly alkaline and drives off the pile's nitrogen. Only ash from plain, untreated "
     "wood, cold for a few days, never from charcoal briquettes, painted or treated lumber, or coal. Not near "
     "blueberries or potatoes, which want acid soil."),
    (r"\b(?:dog|cat|pet) (?:poop|waste|feces|manure|droppings)\b",
     "Dog and cat waste doesn't go in a food garden's compost: it can carry roundworms, hookworms and (cat) "
     "toxoplasmosis, which a home pile won't reliably kill. A separate pet waste digester buried away from the "
     "garden and the well, or the trash, is the way. Its compost, if any, only around ornamentals."),
    (r"\bcompost tea\b",
     "Compost tea: a shovelful of finished compost in a cloth bag soaked in a 5-gallon bucket of water (chlorine-free: "
     "rainwater, or tap water left out a day), stirred now and then, 1 to 3 days, then strained and used within hours, "
     "watered onto the soil around plants, diluted to the color of weak tea. Bubbling it with an aquarium pump keeps "
     "it fresh. Don't spray it on leaves of food you'll eat soon (raw manure compost can carry E. coli)."),
    # sweep 577: finished compost used, and a pile too wet (the model's)
    (r"\bhow (?:do|should|can) (?:i|we|you) use (?:my |the |finished |homemade )*compost\b(?! tea)|\bwhat (?:do|can) (?:i|we) do with "
     r"(?:my |the )?(?:finished )?compost\b",
     "Using finished compost (dark, crumbly, smelling of earth, the scraps no longer known): spread 1 to 2 inches on "
     "the beds and work it into the top few inches in spring or fall, put a shovelful in each planting hole, "
     "side-dress growing plants with an inch around them, top-dress the lawn with about 1/4 inch raked in, or mix "
     "about a third into potting soil. Screen out the lumps and put them back in the pile."),
    (r"\b(?:compost|compost pile|compost bin)\b[^?]*\b(?:too wet|soggy|slimy|waterlogged)\b",
     "A compost pile that's too wet (soggy, slimy, or smelling sour or of rotten eggs): mix in browns (dry leaves, "
     "straw, shredded cardboard or paper) and turn it to let air in, cover it against the rain, and keep it where it "
     "drains. Squeezed, a handful should feel like a wrung-out sponge: a drop or two, no more."),
    (r"\bvermicompost\w*\b|\bworm (?:bins?|farms?|composting|compost)\b",  # "worm compost": sweep 577
     "Vermicomposting is composting with red wiggler worms in a bin: a plastic tote with holes for air and drainage, "
     "bedding of shredded damp cardboard or newspaper and a handful of soil, about a pound of red wigglers (not "
     "earthworms from the yard), fed vegetable scraps buried in the bedding a little at a time, kept at 55 to 77 F and "
     "damp. In 3 to 6 months the castings are the richest compost there is. No meat, dairy, citrus or onions."),
    (r"\bwhat(?:'s| is)\b[^?]*\bbiochar\b",
     "Biochar is charcoal made for the soil: wood or crop waste burned with little air until it's charred, then "
     "\"charged\" by soaking it a few weeks in compost tea, urine or manure (raw char first robs the soil of "
     "nutrients). Mixed into soil, about 5 to 10% by volume, it holds water and nutrients and houses microbes for "
     "centuries. Ask \"how do I make biochar?\" for the burn."),
    (r"\bhugel\w*\b",
     "Hugelkultur is a raised bed built on rotting wood: logs and branches (alder, apple, birch, maple, oak, poplar, "
     "willow; not cedar, black walnut, black locust or treated wood) piled 2 to 3 ft high, soaked, topped with "
     "upside-down sod or grass, then manure or green stuff, then 3 to 6 inches of compost and soil. The wood holds "
     "water like a sponge and feeds the bed for years. It settles a lot in the first years; the first year it can rob "
     "nitrogen, so feed it."),
    (r"\bsheet mulch\w*\b|\blasagn\w* (?:garden\w*|beds?)\b",
     "Sheet mulching (lasagna gardening) builds a bed with no digging: mow or flatten the weeds, cover with plain "
     "cardboard (tape and labels off) overlapped 6 inches, soak it, then layer greens and browns (manure, grass "
     "clippings, leaves, straw) 8 to 12 inches deep, and top with 2 to 3 inches of compost. Plant right into the "
     "compost, or let it sit a season (best done in fall for spring)."),
    (r"\b(?:raise|increase|sweeten)\w*\b[^?]*\b(?:soil'?s? )?ph\b|\bph\b[^?]*\b(?:too low|raise|up)\b|\bsoil (?:is )?too acid\w*\b|"
     r"\b(?:make|get)\b[^?]*\bsoil\b[^?]*\bless acid\w*\b|"  # sweep 604
     r"\bhow much (?:garden |ag |agricultural |dolomit\w* )?lime\b(?![^?]*\b(?:juice|zest|lemon|margarita|recipe|cups?|tablespoons?|teaspoons?)\b)",  # how much lime: sweep 558
     "Raising soil pH (less acid): test it first; most vegetables like 6.0 to 7.0. Garden lime (ground limestone, or "
     "dolomite if magnesium is low) is the standard: about 5 to 10 lb per 100 sq ft raises a loam one pH point "
     "(less for sand, more for clay), worked in, ideally in fall since it acts slowly over months. Wood ash works "
     "faster: no more than about 5 to 10 lb per 100 sq ft a year. Test again next year; never lime by guess."),
    (r"\bsandy soil\b|\bsoil\b[^?]*\bsandy\b",
     "Improving sandy soil: organic matter, as with clay: 2 to 3 inches of compost worked in, then an inch or two a "
     "year, plus mulch to keep it cool and moist, cover crops, and leaf mold or aged manure. Sand drains and loses "
     "nutrients fast, so water more often, feed little and often, and drip irrigation helps. Biochar holds water too."),
    (r"\bwhat does nitrogen do\b|\bnitrogen\b[^?]*\b(?:for plants|do for|deficien\w*|need\w*)\b",
     "Nitrogen grows leaves and stems: it's in chlorophyll, the green. Too little and older leaves yellow from the "
     "bottom up and growth is slow; too much and you get lush leaves, few fruits, and soft growth pests love. Sources: "
     "compost, aged manure, blood meal, fish emulsion, legumes and cover crops, or a fertilizer's first number."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\bsoil amendments?\b|\bsoil amendments?\b[^?]*\b(?:what|which|best)\b",
     "A soil amendment changes the soil itself (texture, water-holding, pH), where a fertilizer feeds the plant: "
     "compost, aged manure, leaf mold, peat or coir, biochar, lime or sulfur for pH, gypsum for some clays, sand only "
     "in huge amounts. Compost is the one nearly every soil wants; the rest by a soil test."),
    # sweep 604: compost or manure, and a fall cover crop (each went to the model)
    (r"\b(?:difference|different)\b[^?]*\bcompost\b[^?]*\bmanure\b|\bdifference\b[^?]*\bmanure\b[^?]*\bcompost\b|\bcompost (?:or|vs\.?|versus) manure\b",
     "Compost or manure: compost is anything organic (leaves, scraps, manure too) broken down by a hot pile until it's "
     "dark, crumbly and earthy-smelling; it feeds gently and builds the soil, and you can plant straight into it. "
     "Manure is animal droppings: richer in nitrogen, but fresh it burns plants, carries weed seed and can carry E. "
     "coli, so compost it first or spread it in fall, at least 90 to 120 days before harvesting food that touches the "
     "soil. Rotted or composted manure is both."),
    (r"\b(?:what|which|best|good)\b[^?]*\bcover crops?\b[^?]*\b(?:plant|sow|grow|use)\b|\bcover crops? (?:for|in) (?:the )?(?:fall|winter|autumn)\b",
     "A cover crop for fall: cereal rye is the toughest (sow until about a month before the ground freezes; it "
     "survives winter and holds the soil); crimson clover or hairy vetch add nitrogen (sow 6 to 8 weeks before frost, "
     "often mixed with rye or oats); oats winter-kill in the cold and leave an easy mulch for an early spring bed; "
     "daikon radish breaks up hard ground and rots away. Cut or turn it in 2 to 3 weeks before planting in spring."),
    (r"\bgreen manure\b",
     "A green manure is a cover crop grown to be turned in or cut and left as mulch, to feed the soil: legumes (crimson "
     "clover, hairy vetch, field peas) add nitrogen; rye, oats and buckwheat add organic matter and smother weeds. Cut "
     "or turn it in at flowering, before it goes to seed, and wait 2 to 3 weeks before planting into it."),
    (r"\bsawdust\b[^?]*\b(?:garden|soil|mulch|compost)\b|\b(?:garden|mulch)\b[^?]*\bsawdust\b",
     "Sawdust in the garden: fine as a path mulch, or composted with plenty of manure or greens. Dug into the soil "
     "fresh, it robs nitrogen while it rots (plants yellow), so add a nitrogen source if you do. Never sawdust from "
     "treated, painted or plywood lumber, and go light with walnut."),
    (r"\bcoffee grounds?\b",
     "Coffee grounds in the garden: they're a green (about 2% nitrogen), best composted or scattered thinly and mixed "
     "in, not in thick layers, which crust and shed water. Used grounds are close to neutral, not very acid. Worms "
     "love them. Mixed into compost at up to about a quarter of the pile, they're a good boost."),
    (r"\bwhat(?:'s| is)\b[^?]*\bhumus\b",
     "Humus is the dark, stable organic matter left when compost and plant remains have fully broken down: it holds "
     "water and nutrients like a sponge, binds soil into crumbs, and lasts for years. Compost, mulch, cover crops "
     "and not tilling build it; tilling and bare soil burn it away."),
    (r"\b(?:increase|build|add|raise|improve)\w*\b[^?]*\borganic matter\b",
     "Building organic matter: compost an inch or two a year, mulch the beds (leaves, straw, wood chips on paths), "
     "cover crops over winter, leave roots in the ground, till little or none, and keep the soil covered. A healthy "
     "garden soil runs about 5% organic matter or more; a soil test reports it."),
    (r"\bmycorrhiza\w*\b",
     "Mycorrhizae are fungi that live on plant roots and stretch far into the soil, trading water and phosphorus for "
     "the plant's sugars. Healthy soil already has them: tilling, bare soil, fungicides and heavy phosphorus "
     "fertilizer set them back; mulch, cover crops and no-till help. Store inoculants help most in new beds or sterile "
     "mixes. Brassicas and beets don't use them."),
    (r"\bbokashi\b",
     "Bokashi is fermenting food scraps (meat and dairy too) in a sealed bucket with a bran inoculated with microbes: "
     "a layer of scraps, a sprinkle of bran, pressed down, the lid on, the liquid drained off every few days (diluted "
     "100 to 1, it's a fertilizer). After 2 weeks full, bury it in the garden or add it to compost, where it breaks "
     "down in 2 to 4 weeks. It smells sour, not rotten."),
    (r"\bcold (?:compost\w*|pile)\b",
     "A cold compost pile is one you add to as you go and don't turn: no work, but it takes 6 to 12 months or more, "
     "and it doesn't get hot enough to kill weed seeds or disease, so keep those out. Pile it, keep it damp, and "
     "harvest the finished compost from the bottom."),
)

INDOOR_HOW = (
    (r"\bwhy (?:are|is) (?:my |the )?(?:house ?plant|indoor plant|plant)(?:'?s)? leaves (?:turning |going )?yellow\b",
     "Yellow leaves on a houseplant: most often too much water. Feel the soil 2 inches down: wet and the pot heavy m"
     "eans let it dry out and check the pot drains (a pot with no hole, or one sitting in water, rots roots). Old bo"
     "ttom leaves yellowing one at a time is normal. Pale yellow all over on a plant that dries fast: it needs feedi"
     "ng (half-strength fertilizer in spring and summer) or more light. Yellow with fine webbing or speckles: look u"
     "nder the leaves for mites."),
    (r"\bhow (?:often|much) (?:should|do) (?:i|we|you) water (?:my |the )?(?:house ?plants?|indoor plants?|plants? (?:indoors|inside))\b",
     "Watering houseplants: by the soil, not the calendar. Push a finger in: water when the top inch or two is dry ("
     "most leafy plants), or when it's dry all through (succulents, cactus, snake plants). Water until it runs out t"
     "he bottom, empty the saucer after 15 minutes, and wait until it's dry to that depth again. That's often weekly"
     " in summer and every 2 to 3 weeks in winter, when they grow slowly. A pot without a drainage hole is the most "
     "common killer."),
    (r"\bhow (?:do|can|should) (?:i|we|you) repot (?:a |my |the )?(?:house ?plant|plant|pothos|snake plant|succulent|orchid|fiddle leaf fig)\b",
     "Repotting: in spring or summer, when roots circle the pot or poke out the bottom. Go up only 1 to 2 inches in "
     "pot size, with a drainage hole. Water the day before, tip it out, loosen circling roots with your fingers, set"
     " it at the same depth on fresh potting mix, fill around it and firm gently. Water well, keep it out of hot sun"
     " for a week, and don't feed it for a month. Orchids go in bark, cactus and succulents in gritty mix."),
    (r"\bwhy (?:is|are) (?:my |the )?(?:house ?plants?|indoor plants?|plants?) (?:drooping|wilting|limp|droopy)\b",
     "A drooping plant: feel the soil. Bone dry: water it well and it should perk up within hours. Wet and still dro"
     "oping: the roots are too wet and may be rotting: let it dry out, and if the roots are brown and mushy, see roo"
     "t rot. Also check for a cold draft, a hot window, or a recent move (it may just be settling in)."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:get rid of|kill|stop|control) (?:fungus|soil) gnats\b|"
     r"\b(?:fungus|soil) gnats\b[^?]*\b(?:on|in) (?:the |my |our )?(?:seedlings?|plants?|pots?|soil|houseplants?)\b|"
     r"\b(?:seed (?:trays?|flats?|starts?)|seedlings?|seed starting mix)\b[^?]*\b(?:fungus|soil) gnats\b",
     "Fungus gnats: they breed in wet potting soil. Let the top 2 inches dry out between waterings (the larvae die),"
     " water from the bottom for a while, and hang yellow sticky traps to catch the adults. Mosquito bits (BTi) soak"
     "ed in your watering water kill the larvae and are safe for people and pets. A layer of sand on top of the soil"
     " helps keep them from laying eggs. It takes 2 to 3 weeks to break the cycle."),
    (r"\b(?:what (?:are|causes) (?:the )?brown tips|why (?:are|do) (?:my |the )?(?:plant'?s? |house ?plant'?s? )?leaves? (?:have|getting|get|turning) brown tips|brown (?:leaf )?tips on (?:my |the )?(?:plant|house ?plant))",
     "Brown leaf tips: usually dry air, uneven watering (dry, then soaked) or salt and fluoride from tap water and f"
     "ertilizer. Water thoroughly when the top dries, don't let it go bone dry, flush the pot with plenty of water e"
     "very few months, and use rain or filtered water for fussy plants. Grouping plants or a humidifier helps in win"
     "ter. Trim the brown tips with clean scissors following the leaf's shape; they won't turn green again."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:propagate|root|take cuttings? (?:of|from)) (?:a |my |the )?(?:pothos|philodendron|spider plant|snake plant|tradescantia|houseplant)\b",
     "Propagating a pothos (or philodendron): cut a piece with 2 to 4 leaves just below a node (the bump where a lea"
     "f and root nub grow). Strip the bottom leaf, stand it in a jar of water in bright, indirect light and change t"
     "he water weekly. When roots are 2 inches long (2 to 4 weeks), pot it in moist potting mix and keep it a little"
     " damp for a couple of weeks. Several cuttings in one pot make a fuller plant."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:a |my |the )?snake plants?\b",
     "A snake plant: very easy. Any light from low to bright (it grows faster in bright, indirect light). Water only"
     " when the soil is dry all the way through: every 2 to 4 weeks in summer, once a month or less in winter. Overw"
     "atering is about the only way to kill it. Gritty, fast-draining mix, a pot with a hole; feed once or twice in "
     "summer. Toxic to cats and dogs if chewed."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:a |my |the )?succulents?\b",
     "Succulents: as much light as you can give (a sunny south or west window, or a grow light; they stretch in dim "
     "light). Gritty cactus mix in a pot with a hole. Soak them when the soil is completely dry, then leave them unt"
     "il it's dry again, about every 1 to 2 weeks in summer and every 3 to 4 in winter. Wrinkled leaves mean thirsty"
     "; soft, see-through leaves mean too much water."),
    (r"\bwhy (?:is|are) (?:my |the )?succulents? (?:getting |growing |so )?(?:leggy|stretch\w*|tall and thin)\b|\bsucculents? (?:is|are) (?:stretching|getting leggy|leggy)\b",
     "A leggy succulent is reaching for light (etiolation). Move it to the sunniest window or under a grow light, tu"
     "rning it each week; ease it into strong sun over a week so it doesn't scorch. The stretched part won't shrink "
     "back: cut the top off with an inch of stem, let it dry for a few days, set it on dry mix and it roots; the old"
     " stem often sprouts again."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:keep|take care of|care for) (?:a |my |the )?fiddle ?leaf figs?(?: alive)?\b",
     "A fiddle leaf fig: bright light, right by a bright window (some morning sun is good), and then don't move it; "
     "they drop leaves when moved or chilled. Water when the top 2 inches are dry, thoroughly, and empty the saucer."
     " Keep it away from drafts and heater vents, wipe the leaves now and then, turn it a quarter each month, and fe"
     "ed it in spring and summer. Brown spots in the middle of leaves usually mean too much water."),
    (r"\bhow much (?:light|sun) (?:does|do) (?:a |my |the )?(?:house ?plants?|indoor plants?|plants? (?:indoors|inside))\b",
     "Light for houseplants: most leafy ones want bright, indirect light, near a window but out of hours of hot dire"
     "ct sun. South and west windows are brightest, east is gentle morning sun, north is low light (snake plants, ZZ"
     ", pothos manage there). Light drops fast with distance: a few feet from the glass is much dimmer. Stretching, "
     "small new leaves or leaning means too little; bleached or crispy patches mean too much."),
    (r"\bhow (?:far|close|high) (?:should|do) (?:a |my |the )?grow lights? (?:be )?(?:from|above|over) (?:my |the )?(?:seedlings|plants|seeds)\b",
     "Grow light height: LED shop lights and strips, 2 to 4 inches above seedlings; stronger LED panels, 12 to 24 in"
     "ches (by the maker's chart). Raise it as they grow. Leggy, leaning seedlings mean it's too far; pale or bleach"
     "ed tops mean too close."),
    (r"\bhow (?:long|many hours) (?:should|do) (?:i|we|you) (?:leave|keep|run|have) (?:my |the )?grow lights? on\b|\bhow many hours of (?:light|grow light) do (?:seedlings|plants) need\b|^\s*how long (?:under|with) (?:the )?grow lights?\s*[?.!]*\s*$",
     "Grow light hours: 14 to 16 hours a day for seedlings and leafy greens, then 8 hours of dark (they need the dar"
     "k too). A cheap plug-in timer keeps it steady."),
    (r"\bwhen (?:should|do|can) (?:i|we|you) (?:transplant|plant out|move|pot up) (?:my |the )?seedlings\b",
     "Transplanting seedlings: pot them up into a bigger cell or pot once they have their first true leaves (the sec"
     "ond pair). They go out to the garden after hardening off for a week, once your last frost has passed (warm cro"
     "ps like tomatoes and peppers when nights stay above 50 F), on a cloudy day or in the evening, watered in well."),
    (r"\bhow (?:do|can|should) (?:i|we|you) grow microgreens\b",
     "Microgreens: a shallow tray with drainage, an inch of moist potting mix, seeds sown thickly (radish, broccoli,"
     " pea, sunflower are easy), pressed in and misted. Cover with another tray for 2 to 4 days to germinate, then u"
     "ncover under a bright window or grow light and bottom-water. Cut them with scissors just above the soil at 7 t"
     "o 14 days, when the first leaves open."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:grow|make) (?:bean |alfalfa |broccoli )?sprouts(?: in a (?:jar|mason jar))?\b",
     "Sprouts in a jar: 1 to 2 tablespoons of sprouting seed (sold for sprouting) in a jar with a mesh lid, soaked o"
     "vernight, then drained. Rinse and drain twice a day, the jar tipped upside down at an angle out of sun. They'r"
     "e ready in 3 to 6 days. Keep everything clean, since sprouts can carry E. coli and salmonella; anyone pregnant"
     ", very young, old or with weak immunity should eat them cooked."),
    (r"\bhow (?:do|can|should) (?:i|we|you) grow mushrooms (?:at home|indoors|inside)\b|\bhow (?:do|can) (?:i|we) grow (?:oyster |shiitake )?mushrooms\b|\bgrow\w* (?:oyster )?mushrooms on "
     r"(?:straw|coffee grounds|sawdust|cardboard)\b",
     "Growing mushrooms at home: the easy start is an oyster mushroom kit or grain spawn. Oysters grow on pasteurize"
     "d straw or coffee grounds in a bag with holes: keep it dark and warm until it's white with mycelium (2 to 3 we"
     "eks), then move it to indirect light, mist 2 to 3 times a day and they fruit in about a week. Shiitake grow on"
     " fresh hardwood logs inoculated with plugs and take 6 to 12 months. Only eat what you grew from known spawn; n"
     "ever wild mushrooms without an expert."),
    (r"\bkratky\b",
     "A Kratky jar: a wide-mouth quart jar wrapped to keep out light, a net cup in the lid with a seedling in rockwo"
     "ol or clay pebbles, and water mixed with hydroponic nutrient (by the label) filled until it touches the bottom"
     " of the cup. Don't top it up: as the plant drinks, the water drops and the roots grow into the air gap they br"
     "eathe from. Lettuce and herbs are ideal, ready in 4 to 6 weeks. If it runs low early, top up only to below the"
     " roots' top."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:a |my own )?self[- ]watering (?:pot|planter|container)s?\b",
     "A self-watering pot: two containers, one inside the other, with a water space below. Cut a 2-liter bottle in h"
     "alf, turn the top upside down into the bottom, thread a cotton or felt wick through the cap into the water, an"
     "d fill the top with potting mix (not garden soil). Or set a pot on a stand inside a bucket with a fill tube an"
     "d a drain hole at the reservoir's top so it can't drown the roots."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:overwinter|keep|save) (?:my |the )?(?:pepper|chili|chile) plants?(?: (?:indoors|inside|over (?:the )?winter))?\b|\bhow (?:do|can|should) (?:i|we|you) overwinter peppers\b",
     "Overwintering peppers: before frost, cut the plant back to a Y of main stems 6 to 8 inches tall, dig it up, ri"
     "nse the roots, and pot it in fresh mix. Check for pests (rinse it, maybe insecticidal soap). Keep it in a cool"
     ", bright spot and water lightly; it rests. In late winter give it more light and warmth and it leafs out for a"
     "n early start and bigger harvest next year."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after) (?:a |my |the )?(?:christmas|thanksgiving|holiday) cactus\b",
     "A Christmas cactus: bright, indirect light, and water when the top inch is dry (it's a jungle cactus, so not a"
     "s dry as a desert one). Feed monthly in spring and summer. It likes to be a little pot-bound. It's safe for ca"
     "ts and dogs."),
    (r"\bwhy (?:won'?t|doesn'?t|isn'?t) (?:my |the )?(?:christmas|thanksgiving|holiday) cactus (?:bloom|flower)\w*\b|\bhow (?:do|can|should) (?:i|we|you) get (?:my |a |the )?(?:christmas|holiday) cactus to (?:bloom|flower)\b|\b(?:christmas|thanksgiving|holiday) cactus (?:won'?t|doesn'?t|isn'?t|is not) (?:bloom|flower)\w*\b",
     "Getting a Christmas cactus to bloom: from about late September it needs 6 weeks of long nights: 12 to 14 hours"
     " of full dark each night (a spare room with the light off, or covered) and cool nights of 50 to 60 F, with les"
     "s water. When buds form, give normal light and don't move it, or it drops them."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after) (?:an |my |the )?orchids?\b",
     "An orchid (the moth orchid sold in stores): bright, indirect light (an east window is ideal). Water about once"
     " a week by soaking the bark for 10 minutes then draining fully; silver roots mean water, green mean wait. Neve"
     "r let it sit in water, and no ice cubes. Orchid bark, not soil, in a pot with holes. Weak orchid fertilizer ev"
     "ery other watering."),
    (r"\bhow (?:do|can|should) (?:i|we|you) get (?:an |my |the )?orchids? to (?:re-?bloom|bloom again|flower again)\b|\bwhy (?:won'?t|doesn'?t) (?:my |the )?orchid (?:re-?)?bloom\b|\borchids? (?:won'?t|doesn'?t|isn'?t) (?:re-?bloom|bloom|flower)\w*\b",
     "Getting an orchid to rebloom: after the flowers drop, cut the spike above the second node below the old flower"
     "s (or at the base if it browns). Keep it growing with good light and feeding. Then about a month of nights 10 "
     "to 15 F cooler than days (55 to 65 F, by a cool window in fall) usually starts a new spike. It can take 6 to 1"
     "2 months."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:take care of|care for|look after|grow) (?:an |my |the )?aloe(?: vera)?(?: plant)?\b",
     "An aloe: a bright, sunny window, gritty cactus mix in a pot with a hole, and water only when the soil is dry a"
     "ll the way through (every 2 to 3 weeks, less in winter). Soft or mushy leaves mean too much water; thin, curli"
     "ng ones mean thirsty. Pups at the base can be split off and potted. Toxic to cats and dogs if eaten."),
    (r"\bis (?:my |the )?(?:house ?plant|plant) getting too much (?:sun|light)\b|\btoo much (?:sun|light) (?:for|on) (?:my |a |the )?(?:house ?plant|plant)\b",
     "Too much sun shows as bleached, pale or yellow-white patches, brown crispy spots on the sunny side, or leaves "
     "curling away from the window. Move it back a few feet or behind a sheer curtain. Too little shows as stretchin"
     "g, leaning and small new leaves. Damaged leaves won't recover, but new growth will be healthy."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:fix|treat|save (?:a plant|my plant) from|stop) root rot\b",
     "Root rot: tip the plant out and look. Healthy roots are firm and white or tan; rotten ones are brown, mushy an"
     "d smell. Cut off every rotten root with clean scissors, rinse what's left, and repot in fresh, dry mix in a cl"
     "ean pot with drainage (smaller if most roots are gone). Water lightly only when it dries, and keep it out of h"
     "ot sun while it recovers. If no healthy roots are left, take cuttings from healthy stems."),
    (r"^(?![^?]*\bfor (?:starting )?(?:my |the )?seeds\b)(?:[^?]*\bwhat (?:potting )?(?:mix|soil) (?:should|do) (?:i|we) use (?:for )?(?:my |the )?(?:house ?plants?|plants|pots|containers|succulents|seedlings)?\b|[^?]*\bwhat potting mix\b)",  # seeds' is the seed-starting row (sweep 470)
     "Potting mix: for most houseplants and containers, a bagged peat or coir potting mix, never garden soil (it pac"
     "ks down and drowns roots). Add a third perlite for plants that like to dry out; cactus and succulents get grit"
     "ty cactus mix; orchids get bark; seeds start in fine seed-starting mix. Containers outside dry fast, so a mix "
     "with some compost holds water better."),
    (r"\bhow (?:do|can|should) (?:i|we|you) make (?:my own |your own |homemade )?(?:potting (?:soil|mix)|seed starting mix)\b",
     "Homemade potting mix: equal parts sifted compost, peat moss or coir, and perlite or vermiculite. For seed star"
     "ting, skip the compost (or sieve it fine) and use more vermiculite. For cactus, half the mix is coarse sand or"
     " perlite. Wet peat before mixing, since dry peat repels water. Bake compost at 180 F for 30 minutes if you wan"
     "t to kill weed seeds."),
)

GARDEN_HOW = (
    # a planting sweep (2026-12-11), no crop needed
    (r"\bhow deep (?:do|should|to) (?:i |you )?(?:plant|sow|put) (?:the )?seeds?\b|\bseed (?:planting )?depth\b",
     "How deep to plant seeds: about 2 to 3 times the seed's width. Tiny seeds (lettuce, carrots, many flowers) just "
     "pressed onto the surface or barely covered; medium (beets, spinach, tomatoes) 1/4 to 1/2 in; big ones (beans, "
     "peas, corn, squash) about 1 in. The packet says it. Firm the soil over them and keep it moist until they're up."),
    # sweep 595: seed from store-bought produce (the row after said nothing of it)
    (r"^(?![^?]*\b(?:buy|buying|bought at|sell|sells|packets?)\b)[^?]*\b(?:store[- ]?bought|grocery|supermarket)\b[^?]*\bseeds?\b"
     r"|^(?![^?]*\b(?:buy|buying|sell|sells|packets?)\b)[^?]*\bseeds?\b[^?]*\b(?:store[- ]?bought|grocery|supermarket)\b",
     "Seed from store-bought produce: you can try, but most grocery tomatoes, peppers and squash are hybrids, so "
     "their seed grows plants unlike the parent, often worse, and some won't ripen in time. Heirloom tomatoes (often "
     "labeled so) and dry beans from the bulk bin come truer. Peppers and melons must be fully ripe inside. For a "
     "tomato: scoop the seeds with their gel into a jar of water for 3 days to ferment, rinse, and dry on a plate. A "
     "packet of seed you like is the surer bet."),
    (r"\b(?:save|saving|collect\w*|keep\w*)\b (?:my )?(?:own )?(?:garden |vegetable |tomato |bean |flower )?seeds?\b",
     "Saving seed: from open-pollinated or heirloom plants (hybrids, F1 on the packet, don't come true). The easy ones: "
     "beans, peas, lettuce and tomatoes (they mostly self-pollinate). Let the best plants' pods dry on the vine; scoop "
     "tomato seeds with their gel into a jar of water for 3 days to ferment, then rinse and dry. Squash, corn and "
     "cucumbers cross with others nearby. Dry the seed fully, label it, and store it cool, dark and dry, a sealed jar "
     "in the fridge best."),
    (r"\b(?:test|check)\w*\b (?:old )?seeds? (?:for )?germinat\w*\b|\bgermination test\b|"
     r"\b(?:test|check)\w* (?:the |my )?old seeds?\s*[?.!]*\s*$|"  # "how do I test old seeds": sweep 510
     r"\b(?:are|is) my (?:old )?seeds? "
     r"(?:still )?(?:good|viable)\b",
     "Testing seed: roll 10 seeds in a damp paper towel, put it in a plastic bag in a warm spot (70 to 80 F), and check "
     "after the days to sprout on the packet (often 5 to 10). 8 sprouted is 80%: sow as usual. 5 is 50%: sow twice as "
     "thick. Few or none: buy fresh."),
    (r"\bprun\w*\b[^?]*\btomato\w*\b|\btomato\w*\b[^?]*\bprun\w*\b|\b(?:pinch|remove|take off|cut off)\w*\b[^?]*\bsuckers?\b|"
     r"\btomato suckers?\b",
     "Pruning tomatoes: suckers are the shoots in the joint between the main stem and a leaf branch. On staked or "
     "trellised indeterminate tomatoes, pinch them off when small (under 4 in) for bigger fruit and better air; leave a "
     "couple for a two-stem plant. In cages, prune lightly. Don't prune determinate (bush) types beyond the bottom: it "
     "cuts the crop. Strip the leaves touching the soil, and prune on a dry day so diseases don't spread."),
    (r"\btrellis\w*\b[^?]*\b(?:cucumbers?|cukes|melons?|squash|beans|peas)\b|\b(?:cucumbers?|melons?|beans|peas)\b[^?]*\btrellis\w*\b",
     "Trellising cucumbers (and peas, pole beans, small melons): a panel of cattle or hog wire, or netting, 4 to 6 ft "
     "tall on T-posts, set when you plant so you don't disturb roots. Guide the vines up the first week or two and "
     "their tendrils take over. A sling of netting or old cloth holds a melon. Straighter fruit, fewer diseases, easier "
     "picking, and a fraction of the ground."),
    (r"\b(?:how often|when) (?:should|do) (?:i|we) fertiliz\w* (?:my |the )?(?:garden|vegetables|veggies)\b",
     "Fertilizing the garden: test the soil first (your county extension office does it cheaply) so you add only what's "
     "missing. Then compost worked in each spring, plus a balanced fertilizer at planting by the label. Heavy feeders "
     "(corn, tomatoes, squash, cabbage family) get a side-dressing once or twice a season, about when they flower or "
     "set fruit; beans and peas need little. Too much nitrogen gives leaves, not fruit. Follow the label's rate: more "
     "burns roots and washes into water."),
    (r"\bwhat (?:does|do) n-?p-?k\b|\bnpk\b|\bn-p-k\b|\bwhat do the (?:three )?numbers on (?:a |the )?fertilizer\b",
     "N-P-K, the three numbers on fertilizer, are percent by weight of nitrogen (N, leaves and green growth), "
     "phosphorus (P, roots, flowers and fruit) and potassium (K, overall health and hardiness). A 10-10-10 bag is 10% of "
     "each; 50 lb of it holds 5 lb of nitrogen. Compost is low in numbers but feeds the soil life; a soil test says "
     "which you need."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\bcompanion planting\b(?![^?]*\bwith\b)",
     "Companion planting is growing plants side by side that help each other: some confuse or repel pests (onions and herbs among cabbages), some draw the insects that eat pests or pollinate (dill, flowers), some feed others (beans add nitrogen), and some shade or hold others up (the three sisters: corn, beans and squash). Much of the old lore is unproven; rotation, good soil and a mix of plants matter more. Ask \"what grows well with tomatoes?\" for pairings."),
    (r"\b(?:grows?|plants?) well (?:with|next to|beside)|(?:goes|does) well (?:with|next to|beside) (?:my )?[a-z]+ (?:plants|in the garden)\b|\bwhat (?:to|should i|can i) plant with\b",
     RULES[-1][1]),
    (r"\b(?:tomato|early|late)\s+blight\b|\bblight\b[^?]*\btomato\w*\b|\btomato\w*\b[^?]*\bblight\b",
     "Preventing tomato blight (early blight and septoria: brown spots, ringed or specked, starting on the lowest leaves): rotate (no tomatoes, potatoes or peppers in that bed for 3 years), mulch so soil can't splash up, stake or cage and strip the lowest leaves a foot up for air, water the soil in the morning, never the leaves, space plants well, and pull spotted leaves as they show, bagging them. Resistant varieties help; a copper or chlorothalonil spray labeled for it slows it, used as the label says. Late blight (big greasy gray-brown patches with white fuzz under them, fast in cool wet weather) is different: pull and bag the plants at once, as it spreads to tomatoes and potatoes nearby."),
    (r"\bcucumbers?\b[^?]*\bbitter\b|\bbitter\b[^?]*\bcucumbers?\b",
     "Bitter cucumbers come from stress: uneven watering (dry spells, then soaking), heat over about 90 F, or poor soil; the bitterness sits mostly near the stem end and in the skin, so peel them and cut the stem end off. Keep the soil evenly moist under mulch, water deeply once or twice a week, shade them in a heat wave, and pick them young. \"Burpless\" varieties are bred not to turn bitter."),
    (r"\bharden\w* off\b",
     "Hardening off seedlings, over 7 to 10 days before planting out: start with an hour or two outside in a sheltered, shady spot out of the wind, then a little longer and a little more sun each day, until they stay out day and night. Bring them in below about 50 F (45 for cool-weather crops). Water them well, and plant out on a cloudy day or in the evening. Skipping it scorches and stunts them."),
    (r"\b(?:fill\w*|what (?:soil|dirt|to put))\b[^?]*\braised (?:garden )?beds?\b|\braised (?:garden )?beds?\b[^?]*\b(?:soil mix|fill\w*|what soil)\b",
     "Filling a raised bed: about 60% screened topsoil and 40% compost is the classic (or equal parts topsoil, compost and something to loosen it, like aged bark fines or coir). A deep bed's bottom third can be logs, branches and leaves, which rot down over the years. Not bagged potting soil alone (too light and dear) or treated wood scraps. Top it up with an inch or two of compost each year."),
    (r"\bclay\b[^?]*\bsoil\b|\bsoil\b[^?]*\bclay\b|\bheavy soil\b",
     "Improving clay soil: organic matter, and keep adding it: 2 to 3 inches of compost worked into the top 6 to 8 inches the first year, then an inch or two on top each year, with mulch and cover crops (their roots open it). Never work it wet (it sets like brick), and keep off the beds. Sand doesn't help unless it's a huge amount (it can make a kind of concrete). Raised beds are the quick fix while it improves."),
    (r"\b(?:more acid\w*|acidify|lower\w*\b[^?]*\bph|ph\b[^?]*\blower\w*)\b",
     "Making soil more acidic (a lower pH, for blueberries and the like): test it first. Elemental sulfur is the standard: roughly a pound per 100 square feet lowers a sandy soil about one pH point (clay takes 2 to 3 times as much), worked in months before planting since soil bacteria convert it slowly; test again after a season. Pine needle or bark mulch and peat help a little and keep it there. Never aluminum sulfate in quantity: it's toxic to plants."),
    (r"\bhow much compost\b",
     "Compost for the garden: 1 to 2 inches spread over the beds each year and worked into the top few inches (or left on top as mulch); 2 to 3 inches for a new bed. An inch over 100 square feet is about 8 cubic feet; over 1,000 square feet about 3 cubic yards."),
    (r"\bleaf mo(?:ld|uld)\b",
     "Leaf mold: gather fallen leaves (shredded with a mower they're twice as fast), pile them in a wire bin or in black bags with a few holes, wet them like a wrung-out sponge, and leave them a year or two, wetting now and then. It becomes a dark, crumbly conditioner that holds water: great for seed-starting mixes, mulch and loosening soil. Leave walnut leaves out for vegetables."),
    (r"\bchicken (?:manure|poop|droppings)\b|\b(?:manure|poop|droppings)\b[^?]*\bchickens?\b",
     "Chicken manure is hot: fresh, it burns plants and can carry salmonella and E. coli. Compost it first, with the coop's bedding, in a hot pile for several months, or let it age 6 months or more; then spread it like compost. Raw manure on vegetables: at least 120 days before harvesting anything that touches the soil, 90 days for crops that don't (the USDA organic rule). Gloves on, and wash your hands after."),
    (r"\bpotato\w*\b[^?]*\b(?:buckets?|containers?|grow bags?|bags?|tires?|barrels?|towers?)\b",
     "Potatoes in a bucket: a 5-gallon bucket (or a grow bag) with drainage holes in the bottom grows 1 or 2 seed potato pieces. Put 4 to 6 inches of potting mix and compost in the bottom, set the pieces on it and cover them with 3 inches, then keep covering the stems as they grow, all but the top few inches of leaves, until it's full (the new potatoes form along the buried stem). Keep it evenly moist (containers dry fast) in full sun, and tip it out when the tops die back, about 90 to 120 days on: usually a few pounds."),
    (r"\bgarlic\b[^?]*\b(?:freez\w*|froze\w*|frost\w*|cold|winter\w*|mulch\w*|cover\w*|snow)\b(?![^?]*\b(?:deep|depth|when "
     r"(?:to|should|do) (?:i |we )?plant)\b)|\b(?:mulch\w*|cover\w*|protect\w*)\b[^?]*\bgarlic\b",  # sweep 372
     "Garlic in winter: it's made for it. Planted in fall, it roots before the ground freezes and sits dormant; a few "
     "green shoots in a warm spell are fine. Once the ground starts to freeze, mulch it 4 to 6 inches deep with straw "
     "or shredded leaves, which keeps the soil from heaving the cloves out as it freezes and thaws. Pull most of the "
     "mulch back in spring when the shoots come up strong, and leave a thin layer to hold the weeds down."),
    (r"\b(?:grow\w*|plant\w*|rais\w*)\b[^?]*\bgarlic\b(?![^?]*\b(?:deep|depth)\b)",
     "Growing garlic: plant in fall a few weeks before the ground freezes, cloves pointed end up, 2 inches deep and 6 inches apart, in rich, well-drained soil in full sun, then mulch with 4 to 6 inches of straw for winter. In spring pull the mulch back as it grows, keep it weeded and watered and feed it nitrogen; cut hardneck scapes in early summer. Harvest when the lower third to half of the leaves are brown, cure 2 to 3 weeks somewhere dry, shady and airy, then store it cool and dry. Plant the biggest heads' cloves next fall."),
    (r"\b(?:grow\w*|plant\w*|rais\w*)\b[^?]*\bsweet ?potato\w*\b|\bsweet ?potato slips?\b",
     "Growing sweet potatoes: from slips (sprouted shoots), not seed, planted once the soil is warm (about 65 F, 2 to 3 weeks after the last frost), 12 to 18 inches apart in loose, raised rows in full sun. They need 90 to 120 warm days and little fertilizer (too much nitrogen gives vines, not roots), and water until they're established. Dig them gently before the first frost, cure them 7 to 10 days warm and humid (80 to 85 F), then store at 55 to 60 F, never in the fridge. Grow your own slips from a sweet potato half set in water."),
    (r"\b(?:extend\w*|longer|lengthen\w*)\b[^?]*\b(?:growing )?season\b|\bseason extension\b",
     "Extending the growing season: start seeds indoors early; row cover (frost cloth gives a few degrees, more layers more); cold frames and low tunnels of plastic over hoops for greens into winter; a hoop house or greenhouse for the biggest jump; black plastic to warm the soil in spring; and quick, cold-hardy crops planted in late summer for fall, counted back from your first frost."),
    (r"\bcold ?frames?\b",
     "A cold frame: a bottomless box of wood, straw bales or blocks, about 3 by 6 ft, the back 12 to 18 inches high and the front 8 to 12 so the lid slopes to the south, with an old window or a polycarbonate sheet hinged on top, on well-drained ground. Prop the lid open on sunny days (it can pass 80 F inside even in winter and cook the plants) and close it at night. Good for hardening off, early starts and greens all winter."),
    (r"\b(?:what|which)\b[^?]*\b(?:grow|plant)\b[^?]*\b(?:in|over|through) (?:the )?winter\b|\bwinter (?:garden\w*|crops|vegetables)\b",
     "What grows in winter with protection (a cold frame, low tunnel or row cover) in most places: spinach, kale, lettuce and mache, arugula, chard, Asian greens, scallions, and carrots and leeks left in the ground under mulch; garlic overwinters for summer. Plant them in late summer to early fall so they're nearly grown before days get short (under about 10 hours of light they barely grow); then they hold and are picked all winter."),
    (r"\bmulch\w*\b[^?]*\b(?:garden|beds?|vegetables?|plants)\b|\bhow (?:do|should) (?:i|we) mulch\b"
     r"|^\s*(?:hey mia,? )?(?:what|which) (?:kind of |type of )?mulch (?:should|do|can) (?:i|we) use\b",  # sweep 604
     "Mulching the garden: once the soil warms in spring (early mulch keeps it cold), weed and water, then spread 2 to 4 inches of straw (not hay, which carries seed), shredded leaves, or thin layers of grass clippings from untreated lawns, kept an inch or two off the stems; wood chips for paths and perennials. It holds water, smothers weeds, keeps the soil cool and feeds it as it rots. Cardboard underneath smothers stubborn weeds."),
    # sweep 528: starting a first garden, and the pH vegetables like (the model's)
    (r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we) (?:start|begin|plant|make) (?:a |my |our )?(?:first |new |vegetable |veggie |food )?garden(?: (?:next|this) (?:spring|year)| in (?:the )?spring| from scratch| for the first time)?\s*[?.!]*\s*$",  # from scratch: sweep 558
     "Starting a garden: pick the sunniest spot (8 hours of sun), close to water and the house. Start small: one or two "
     "4 by 8 ft beds is plenty the first year. Test the soil through the county extension office, then dig or build "
     "the beds and mix in a few inches of compost. Grow what you eat that's easy: lettuce, peas, bush beans, zucchini, "
     "tomatoes, peppers, herbs. Plant by your last frost date, mulch, and water about an inch a week. Say \"teach me "
     "gardening\" and I'll set it up as a course, a stage at a time."),
    (r"\bph\b[^?]*\b(?:for|do|does|of)\b[^?]*\b(?:tomatoes|vegetables|veggies|the garden|peppers|garden soil)\b|"
     r"\b(?:tomatoes|vegetables|peppers)\b[^?]*\b(?:like|want|need|prefer)\b[^?]*\bph\b",  # potatoes and blueberries keep their own
     "Soil pH for the garden: most vegetables, tomatoes included, like 6.0 to 7.0 (6.2 to 6.8 is the sweet spot). "
     "Potatoes like it a little lower and blueberries acid (ask about either). A soil test says where yours is: lime raises it and sulfur lowers it, by the test's numbers, and either takes "
     "months, so add it in the fall."),
    (r"\bdrip (?:irrigation|lines?|system|tape|hose)\b",
     "Setting up drip irrigation: at the spigot a backflow preventer, a filter and a pressure regulator (drip runs at about 25 psi), then a timer if you like, to a 1/2 inch mainline along the beds, with drip tape or emitter line down each row (emitters every 12 inches is typical) or an emitter at each plant. End caps on each line, flushed before closing. Run it long and seldom so it soaks deep, a couple of times a week in summer, checked with a finger in the soil."),
    (r"\b(?:keep|stop|control|prevent|get rid of|kill)\w*\b[^?]*\bweeds?\b|\bweeds?\b[^?]*\b(?:down|under control|out)\b",
     "Keeping weeds down: mulch thickly (straw or leaves on beds, wood chips on paths), never let a weed go to seed, hoe weekly while they're tiny (a sharp stirrup hoe on a dry day takes minutes), plant closely so crops shade the soil, and water at the roots (drip) rather than the whole bed. Before a new bed, smother it under cardboard or a tarp for a few weeks."),
)


# a business, money, livestock, pots, cuttings, onion sets or scallions are never a field crop's guide (the review,
# 2026-12-02: "how do I start a tomato business" had got the tomato guide)
_NOT_GROWING = re.compile(r"\b(?:business|sell\w*|profit|money|sauce|farm|market|pigs?|chickens?|hens|cattle|cows?|"
                          r"goats?|kids|dogs?|pots?|containers?|buckets?|bags?|cuttings?|vines?|green onions?|scallions?|"
                          r"onion sets?|from sets|hydroponic\w*|indoors? (?:all year|year round))\b", re.I)
_CROPS = r"\b(potato|tomato|pepper|carrot|onion|strawberr|blueberr|raspberr|asparagus)"


# Houseplants, a second round (a houseplant sweep, 2026-12-13: 25 of 40 went to the model): brown tips, when to
# repot, potting soil, mealybugs, easy and low-light plants, a pothos, peace lily, monstera, jade, spider plant,
# rubber plant and poinsettia, watering succulents and rooting them, an overwatered plant, misting and humidity,
# feeding, leggy growth, watering while away, plants safe for cats, dusty leaves and tap water. Checked last, so the
# older rows keep what they answered.
INDOOR_TWO = (
    (r"\bbrown (?:leaf )?tips\b|\btips\b[^?]*\b(?:leaves|leaf)\b[^?]*\bbrown\b",
     "Brown leaf tips: most often dry air or uneven watering (dry, then soaked); also salt and fluoride build-up from "
     "tap water and fertilizer. Water deeply when the top inch or two is dry, until it runs out the bottom, flush the "
     "pot with plain water every few months, and raise the humidity for tropicals. Trim the brown tips with clean "
     "scissors, following the leaf's shape; they won't turn green again."),
    (r"\b(?:know|tell)\b[^?]*\b(?:needs?|time to be|ready to be)\b[^?]*\brepot\w*\b|\bwhen\b[^?]*\brepot\b",
     "When a plant needs repotting: roots coming out of the drainage hole or circling the top, water running straight "
     "through, the soil drying out in a day or two, or it lifting out as a solid block of roots. Most need it every 1 "
     "to 2 years, in spring; go up only 1 to 2 inches in pot size."),
    (r"\b(?:best|what|which)\b[^?]*\b(?:soil|potting mix)\b[^?]*\b(?:houseplants?|indoor plants?|potted plants?)\b",
     "Soil for houseplants: a bagged indoor potting mix (peat or coir with perlite), never garden soil (it packs down "
     "and brings pests). Add a third perlite or bark for aroids like monstera and pothos; cactus mix for succulents; "
     "orchid bark for orchids. Always a pot with a drainage hole."),
    (r"\bmealy ?bugs?\b",
     "Mealybugs (white cottony fluff in leaf joints): isolate the plant. Dab each one with a cotton swab dipped in "
     "rubbing alcohol, then spray the whole plant with insecticidal soap or neem oil, under the leaves too, every 5 to "
     "7 days for a few weeks. Check the roots and nearby plants; a bad case, throw it out."),
    (r"\b(?:easy|easiest|hard to kill|low[- ]maintenance|beginner)\b[^?]*\b(?:houseplants?|indoor plants?)\b|\b(?:houseplants?|indoor plants?)\b[^?]*\beasy\b",
     "Easy houseplants: snake plant, ZZ plant, pothos, spider plant, cast iron plant, Chinese evergreen, philodendron "
     "and rubber plant; aloe and jade for a sunny window. Most deaths are overwatering, so a pot with a hole and "
     "watering only when the top inch or two is dry matters more than the plant."),
    (r"\blow light\b[^?]*\b(?:houseplants?|plants?)\b|\b(?:houseplants?|plants?)\b[^?]*\blow light\b",
     "Houseplants for low light: ZZ plant, snake plant, pothos, heartleaf philodendron, cast iron plant, Chinese "
     "evergreen and peace lily. Low light still means a window in the room; they grow slowly there, so water them "
     "less. No plant lives in a room with no window; a small LED grow light fixes that."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\bpothos\b",
     "A pothos: very easy. Bright, indirect light is best (it holds on in low light, with smaller leaves and less "
     "variegation). Water when the top 2 inches are dry; drooping means thirsty, yellow leaves too wet. Feed monthly "
     "in spring and summer, trim long vines to make it bushier, and root the cuttings in water."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\bpeace lil(?:y|ies)\b",
     "A peace lily: medium to low, indirect light (no direct sun). It droops dramatically when thirsty and perks up "
     "within hours of watering: water when the top inch is dry or it starts to droop. Likes humidity and warmth, "
     "filtered or rested water (brown tips from fluoride), and feeding monthly in summer. Poisonous to cats and dogs."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\bmonsteras?\b",
     "A monstera: bright, indirect light (it splits its leaves with more light), chunky soil (potting mix with bark and "
     "perlite), water when the top 2 to 3 inches are dry, and a moss pole or stake to climb as it grows. Feed monthly "
     "in spring and summer, wipe the big leaves, and keep it from cold drafts. Poisonous to pets."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\bjade(?: plants?)?\b",
     "A jade plant: as much sun as you can (a south or west window), cactus mix in a pot with a hole, and water only "
     "when the soil is completely dry (every 2 to 3 weeks; less in winter). Wrinkled leaves mean thirsty, soft yellow "
     "ones too wet. Feed a few times in summer. Mildly poisonous to pets."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\bspider plants?\b",
     "A spider plant: easy. Bright, indirect light, water when the top inch is dry, and room temperature. Brown tips "
     "come from fluoride and salts in tap water, so use rain or filtered water if they bother you. Its babies "
     "(spiderettes) root easily in water or soil. Safe for cats and dogs."),
    (r"\b(?:care for|take care of|grow)\b[^?]*\brubber (?:plants?|trees?)\b",
     "A rubber plant: bright, indirect light (some morning sun is fine), water when the top 2 inches are dry (it drops "
     "leaves if soaked or moved), and wipe the big leaves monthly. Pinch or cut the top to make it branch; the white "
     "sap irritates skin and is mildly poisonous to pets."),
    (r"\b(?:care for|take care of|keep)\b[^?]*\bpoinsettias?\b",
     "A poinsettia: a bright spot without drafts, away from heat vents and cold windows, at 60 to 70 F. Water when the "
     "top is dry to the touch, through a hole (take off the foil sleeve or poke holes in it so it doesn't sit in "
     "water). It lasts through the holidays and well into winter; getting it to color again next year takes 14 hours "
     "of total darkness a night from October. Only mildly irritating to pets, not deadly."),
    (r"\bhow often\b[^?]*\bwater\b[^?]*\bsucculents?\b|\bwater\w*\b[^?]*\bsucculents?\b[^?]*\bhow often\b",
     "Watering succulents: soak and dry: water deeply until it runs out the bottom, then not again until the soil is "
     "dry all the way through: about every 1 to 2 weeks in summer, every 3 to 4 in winter. Never a mister or little "
     "sips, and never a pot without a hole. Wrinkled leaves are thirsty; mushy, see-through ones are rotting."),
    (r"\bpropagat\w*\b[^?]*\bsucculents?\b|\bsucculents?\b[^?]*\b(?:from (?:a )?leaf|cuttings?)\b",
     "Propagating succulents: twist off a whole, healthy leaf (or cut a stem piece), let it dry out of the sun for "
     "2 to 3 days until the end calluses, then lay it on dry cactus mix in bright, indirect light. Mist or water "
     "lightly only once roots appear (a couple of weeks); a tiny plant grows from the end over a month or two."),
    (r"\bsave\b[^?]*\boverwatered\b|\boverwatered (?:plant|houseplant)\b|\b(?:snake plant|succulent|cactus|jade(?: plant)?|aloe)\b[^?]*\b(?:mushy|squishy|rotting|turning soft|is soft|going soft)\b",
     "Saving an overwatered plant: stop watering, move it out of direct sun, and tip it out of the pot to look. If the "
     "roots are firm and white, let the soil dry, then water less. Mushy, dark, smelly roots: cut them off with clean "
     "scissors, repot in fresh, dry mix in a pot with a hole, and water lightly only when the top inch is dry."),
    (r"\bmist\w*\b[^?]*\b(?:houseplants?|plants?)\b",
     "Misting houseplants: it raises the humidity for only a few minutes, so it does little, and wet leaves in still "
     "air can spread fungus. Better: group plants together, a pebble tray with water under the pot, or a humidifier. "
     "Ferns, calatheas and air plants enjoy it; never mist fuzzy leaves or succulents."),
    (r"\b(?:increase|raise|more)\b[^?]*\bhumidity\b[^?]*\bplants?\b|\bhumidity\b[^?]*\b(?:houseplants?|plants?)\b",
     "More humidity for plants: a humidifier nearby is the best; grouping plants together; a tray of pebbles with water "
     "just below the pot's base; or a bathroom or kitchen with enough light. Keep them away from heat vents and "
     "radiators, which dry the air most in winter."),
    (r"\bfertiliz\w*\b[^?]*\b(?:houseplants?|indoor plants?)\b|\bfeed\w*\b[^?]*\bhouseplants?\b",
     "Feeding houseplants: a balanced liquid houseplant fertilizer at half strength, about once a month from spring to "
     "early fall while they're growing. Little or none in winter, when they rest (and never a dry or freshly repotted "
     "plant). White crust on the soil means too much: flush the pot with plain water."),
    (r"\b(?:houseplants?|plant|pothos)\b[^?]*\bleggy\b|\bleggy\b[^?]*\b(?:houseplants?|plant)\b",
     "A leggy houseplant: it's reaching for light: long bare stems with leaves far apart. Move it closer to a bright "
     "window or add a grow light, and turn it a quarter turn every week. Cut the long stems back just above a leaf "
     "node to make it bushier; most root the cuttings in water to fill the pot."),
    (r"\bwater\w*\b[^?]*\bplants?\b[^?]*\b(?:vacation|away|gone|trip)\b|\b(?:vacation|away)\b[^?]*\bwater\w*\b[^?]*\bplants?\b",
     "Watering plants while you're away: water them well the day before and move them out of direct sun. For a week "
     "or two: group them in a bathtub on wet towels; a wick (a cotton string from a jug of water into the soil); "
     "self-watering spikes or an upside-down water bottle; or clear plastic bags over small pots. Succulents need "
     "nothing for 2 weeks; longer, ask a neighbor."),
    (r"\b(?:houseplants?|plants?)\b[^?]*\bsafe for (?:cats|dogs|pets)\b|\b(?:cat|dog|pet)[- ](?:safe|friendly) (?:houseplants?|plants?)\b",
     "Houseplants safe for cats (and dogs): spider plant, Boston fern, calathea, parlor palm, areca palm, African "
     "violet, peperomia, haworthia, ponytail palm, polka dot plant and most orchids. Keep away: lilies (deadly to "
     "cats, even the pollen), pothos, philodendron, monstera, peace lily, snake plant, aloe, jade and sago palm."),
    (r"\bclean\w*\b[^?]*\b(?:houseplant|plant)s?(?:'s)? leaves\b|\bdust\w*\b[^?]*\bplant leaves\b",
     "Cleaning houseplant leaves: wipe each leaf with a soft, damp cloth, supporting it from below; or give the plant "
     "a lukewarm shower and let it drip dry. A drop of mild dish soap in the water for sticky or dirty leaves. No leaf "
     "shine, oil or milk, which clog the pores. Fuzzy leaves: a soft brush instead."),
    (r"\btap water\b[^?]*\b(?:houseplants?|plants?)\b|\b(?:houseplants?|plants?)\b[^?]*\btap water\b",
     "Tap water for houseplants: fine for most. Let it sit out overnight so it reaches room temperature and the "
     "chlorine escapes (chloramine doesn't, but plants mostly cope). Softened water has salt: use a tap before the "
     "softener. Spider plants, peace lilies, calatheas and dracaenas brown at the tips from fluoride; give them rain "
     "or filtered water."),
)


# Watering the garden (a watering sweep, 2026-12-13: 27 of 30 went to the model, and drip's run time, pressure and
# winterizing got its setup): the time of day, drip and soaker hoses, how long and how deep, overwatering, rain,
# seedlings, rain barrels, timers, ollas, raised beds, squash, saving water, mulch, afternoon wilting, frost, being
# away, pressure and containers. Checked first.
WATERING = (
    (r"\bwhat time\b[^?]*\bwater\b|\bwhen\b[^?]*\bday\b[^?]*\bwater\b|\bbest time to water\b",
     "The best time to water is early morning: less is lost to evaporation, and the leaves dry quickly, which "
     "keeps fungus down. Evening is second best, at the soil, not the leaves. Watering at midday doesn't hurt "
     "plants, it just wastes more water."),
    (r"\bdrip irrigation\b[^?]*\bworth\b|\bis drip\b[^?]*\bworth\b",
     "Drip irrigation is worth it for beds and rows you water all summer: it uses about 30 to 50% less water "
     "than a sprinkler, puts it at the roots, keeps the leaves dry (less disease), and runs on a timer. A basic"
     " kit for a few beds costs little; skip it only for a tiny garden you hand-water anyway."),
    (r"\bsoaker hoses?\b[^?]*\b(?:vs\.?|versus|or)\b[^?]*\bdrip\b|\bdrip\b[^?]*\b(?:vs\.?|versus|or)\b[^?]*\bsoaker\b",
     "Soaker hose or drip: a soaker hose is cheap and simple, but waters unevenly on runs over about 100 ft or "
     "on a slope, clogs, and lasts a few seasons. Drip costs more and takes more parts, but waters evenly, lets"
     " you set how much each plant gets, and lasts for years. A soaker hose for a few straight beds; drip for a"
     " bigger garden."),
    (r"\bwhat(?:'s| is) a soaker hose\b|\bsoaker hoses?\b[^?]*\b(?:work|how|use)\b",
     "A soaker hose is a porous hose that weeps water all along its length, laid along the plants, often under "
     "mulch. It runs at low pressure (about 10 psi: open the spigot only partway, or use a regulator), waters "
     "slowly at the roots, and costs little. Run it until the soil is wet about 6 in down."),
    (r"\bhow long\b[^?]*\b(?:run|leave)\b[^?]*\bdrip\b|\bdrip\b[^?]*\bhow long\b",
     "How long to run drip: by the emitters' rate. An inch of water over a square foot is about 0.6 gallons, so"
     " a plant with a 1 gallon an hour emitter covering about 2 square feet needs about 1.2 hours a week for an"
     " inch. Commonly 30 to 60 minutes, 2 or 3 times a week, more in heat. Then dig down 6 in after a run: "
     "moist that deep is right."),
    (r"\b(?:know|tell)\b[^?]*\bplants?\b[^?]*\bneed\w*\b[^?]*\bwater\b|\bwhen to water\b",
     "Knowing when plants need water: push a finger 1 to 2 in into the soil: dry there, water; damp, wait. "
     "Plants drooping in the morning are thirsty; drooping in an afternoon's heat often isn't (see if they perk"
     " up by evening). Pots: lift them; a light pot is dry."),
    (r"\b(?:can|could)\b[^?]*\bover[- ]?water\w*\b[^?]*\b(?:garden|vegetables|beds?)\b|\bover[- ]?water\w*\b[^?]*\b(?:garden|vegetables)\b",
     "Overwatering: yes, it happens: soggy soil drowns roots, and they rot. Signs: yellowing lower leaves, "
     "wilting even though the soil is wet, mold or fungus gnats. Water deeply but less often, let the top inch "
     "dry between, and make sure beds and pots drain."),
    (r"\bhow deep\b[^?]*\bwater\b|\bwater\w*\b[^?]*\bhow deep\b",
     "How deep to water: wet the soil 6 to 8 in down for most vegetables, where their roots are; about an inch "
     "of water does that in loam. Deep and less often grows deep roots; a little every day keeps them shallow "
     "and thirsty. Check with a trowel an hour after watering."),
    (r"\bwater\w*\b[^?]*\b(?:in|after|when it) (?:the )?rain\w*\b|\bshould\b[^?]*\bwater\b[^?]*\brain\w*\b",
     "Watering when it rains: usually skip it if the week's rain comes to about an inch (a rain gauge or a can "
     "in the garden tells you); a light shower under 1/4 in barely counts. Pots, plants under eaves and raised "
     "beds may still need water."),
    (r"\bwater\w*\b[^?]*\bseedlings?\b|\bseedlings?\b[^?]*\bwater\w*\b",
     "Watering seedlings: gently, with a fine rose, a mister or from below (set the tray in water for 20 to 30 "
     "minutes), keeping the soil evenly moist, never soggy (soggy brings damping off). Transplants: water them "
     "in well, then daily for the first week until they root."),
    (r"\bwhat\b[^?]*\brain barrels?\b[^?]*\bgood for\b|\bwhy\b[^?]*\brain barrels?\b|\bwhat(?:'s| is) a rain barrel\b",
     "A rain barrel catches roof water from a downspout for the garden: an inch of rain on a 1,000 square foot "
     "roof is about 600 gallons, so one storm can fill several. Screen the top against mosquitoes, run the "
     "overflow away from the house's foundation, and check your local rules (a few places limit collecting it)."),
    (r"^(?![^?]*\b(?:safe|ok|okay)\b)[^?]*?(?:\b(?:water|use)\b[^?]*\b(?:garden|plants?|vegetables|beds?)\b[^?]*\brain barrels?\b|\brain barrels?\b[^?]*\b(?:to )?water\b)",
     "Watering from a rain barrel: yes. A barrel's gravity pressure is low, so use a watering can, a soaker "
     "hose or a low-pressure drip kit, and raise the barrel on blocks: each foot higher adds about 0.43 psi. "
     "Use the water within a week or two and keep the lid screened."),
    (r"\brain barrel water\b[^?]*\b(?:safe|ok|okay)\b|\b(?:safe|ok)\b[^?]*\brain barrel\b",
     "Rain barrel water on vegetables: generally fine for watering the soil. Roofs collect bird droppings and "
     "some roof materials shed chemicals, so water at the soil rather than over leaves, rinse produce well, and"
     " don't use it on leafy greens close to harvest if you're unsure. Never drink it untreated."),
    (r"\btimer\b[^?]*\b(?:garden|water\w*|drip|hose)\b|\b(?:garden|water\w*|drip)\b[^?]*\btimer\b",
     "Watering on a timer: a battery hose timer on the spigot, then a backflow preventer, and for drip a filter"
     " and pressure regulator. Set it for early morning, deep and every few days rather than a little daily, "
     "and change it with the weather (or add a rain sensor). Check it weekly: batteries die and lines get "
     "kicked."),
    (r"\bollas?\b",
     "An olla is an unglazed clay pot buried up to its neck beside the plants and kept full of water: the water"
     " seeps slowly through the clay to the roots around it, about as wide as twice the pot. Fill it every few "
     "days, keep a lid on it, and it saves a lot of water. A terracotta pot with its hole plugged and a saucer "
     "for a lid works."),
    (r"\bwater\w*\b[^?]*\braised beds?\b|\braised beds?\b[^?]*\bwater\w*\b",
     "Watering raised beds: they drain and dry faster than the ground, so check them more often. Drip line or a"
     " soaker hose snaked across the bed every 12 in or so, on a timer, waters evenly; about 1 to 1.5 in a week"
     " in summer heat. A layer of mulch helps a lot."),
    (r"\bhow much water\b[^?]*\b(?:squash|zucchini|pumpkins?|cucumbers?|melons?)\b",
     "Squash and their kin (zucchini, pumpkins, cucumbers, melons): about 1 to 2 in of water a week, more once "
     "they're fruiting and in heat, given deep at the base. Keep the leaves dry against powdery mildew, and "
     "mulch to keep the soil evenly moist (uneven water makes bitter cucumbers)."),
    (r"\b(?:save|saving|conserv\w*|less)\b[^?]*\bwater\b[^?]*\b(?:garden|plants?|beds?)\b",
     "Saving water in the garden: mulch 2 to 3 in deep; drip or soaker hoses at the roots instead of "
     "sprinklers; water early morning, deep and less often; build soil with compost (it holds water); catch "
     "rain in barrels; group plants by thirst; keep weeds down; shade cloth in the worst heat."),
    (r"\bmulch\b[^?]*\b(?:hold|keep|retain|save)\w*\b[^?]*\b(?:water|moisture)\b",
     "Mulch holds water: yes, 2 to 3 in of straw, shredded leaves, grass clippings (thin, dry layers) or wood "
     "chips cut evaporation a great deal, keep the soil cooler and evenly moist, and smother weeds. Water well "
     "first, then mulch, and keep it an inch off stems."),
    (r"\bwilt\w*\b[^?]*\b(?:afternoon|midday|heat|hot)\b|\b(?:afternoon|midday)\b[^?]*\bwilt\w*\b",
     "Plants wilting in the afternoon: in hot sun many (squash, cucumbers, tomatoes) droop to save water and "
     "recover by evening: normal if the soil is moist. Still wilted the next morning means water. Wilted in wet"
     " soil may be root trouble, a vine borer in squash, or a wilt disease."),
    (r"\bwater\w*\b[^?]*\bbefore\b[^?]*\bfrost\b|\bfrost\b[^?]*\bwater\w*\b",
     "Water before a frost: yes: moist soil holds more heat and gives it off through the night, so water during"
     " the day ahead of it. Then cover tender plants with sheets or row cover to the ground before dark, and "
     "don't wet the leaves in the evening."),
    (r"\bwater\w*\b[^?]*\b(?:garden|beds?|vegetables)\b[^?]*\b(?:away|vacation|holiday|gone|trip)\b|"
     r"\bwater when (?:i'm|we're|i am|we are) (?:away|gone|on vacation)\b",
     "Watering while you're away: drip or a soaker hose on a timer is best. Before you go, water deeply and add"
     " thick mulch; group pots in the shade, on trays, or with a wick into a bucket of water; ollas help too. "
     "For more than a few days, a neighbor checking once is worth it."),
    (r"\bwhat\b[^?]*\bpressure\b[^?]*\bdrip\b|\bdrip\b[^?]*\bpressure\b",
     "Drip pressure: most drip systems run at about 10 to 30 psi (25 is typical), while household water runs 40"
     " to 80, so you need a pressure regulator unless your emitters are rated for full pressure. A soaker hose "
     "wants about 10 psi. A rain barrel's gravity feed is far lower: use a low-pressure kit."),
    (r"\bpressure regulator\b",
     "A pressure regulator for drip: yes, on household or city water: it drops the 40 to 80 psi to the 10 to 30"
     " drip wants, so fittings don't blow off and emitters water evenly. Put it after the backflow preventer "
     "and the filter. Not needed on a gravity-fed rain barrel."),
    (r"\bwinteriz\w*\b[^?]*\b(?:drip|irrigation|soaker)\b|\b(?:drip|irrigation)\b[^?]*\bwinter\b",
     "Winterizing drip: before the hard freeze, shut off the water, take the timer, filter, regulator and "
     "backflow preventer inside, open the end caps and drain the lines (or blow them out with low-pressure "
     "air), and leave the ends open. The poly tubing itself can stay out once drained."),
    (r"\bhow often\b[^?]*\bwater\b[^?]*\b(?:containers?|pots?|potted)\b|\b(?:containers?|pots?)\b[^?]*\bhow often\b[^?]*\bwater\b",
     "Watering containers: often daily in summer heat for small pots, every few days for big ones: check with a"
     " finger an inch down. Water until it runs out the bottom. Terracotta and small pots dry fastest; group "
     "them, use bigger pots, and add mulch on top to stretch it."),
)


BERRIES = (  # a berry sweep, 2026-12-13: the questions a berry patch raises that the growing rows didn't answer
    (r"\bwhen\b[^?]*\bplant\w*\b[^?]*\bstrawberr\w*\b",
     "Planting strawberries: early spring, as soon as the soil can be worked (about 4 weeks before your last frost), "
     "so they root before the heat; in mild-winter country (the Deep South, low-desert and coastal California) plant "
     "in fall instead and pick the next spring. Set the crown right at the soil line: buried it rots, high it dries "
     "out."),
    (r"\b(?:pinch\w*|pick\w*|remov\w*|cut\w*)\b[^?]*\b(?:flowers?|blossoms?|blooms?)\b[^?]*\bstrawberr\w*\b"
     r"|\bstrawberr\w*\b[^?]*\b(?:flowers?|blossoms?|blooms?)\b[^?]*\bfirst year\b",
     "Pinching strawberry flowers the first year: June-bearers, yes, every flower the whole first season, so the plant "
     "puts it into roots and runners and gives a much bigger crop the next June. Everbearers and day-neutrals: pinch "
     "the flowers until about early July, then let them fruit for a late-summer and fall crop the same year."),
    (r"\bstrawberr\w*\b[^?]*\brunners?\b|\brunners?\b[^?]*\bstrawberr\w*\b",
     "Strawberry runners: the long stems a plant sends out in summer, each rooting a new daughter plant where it "
     "touches the soil. June-bearers: let enough root to fill the row (a matted row about 18 to 24 in wide, daughters "
     "6 to 8 in apart) and cut the rest, since a crowded bed gives small berries. Everbearers and day-neutrals make "
     "few: snip them for bigger berries. Pin a runner into a pot of soil to root a free plant; cut it loose once it's "
     "rooted, in 3 to 4 weeks."),
    (r"\bjune[- ]?bear\w*\b[^?]*\b(?:ever[- ]?bear\w*|day[- ]?neutral)\b|\b(?:ever[- ]?bear\w*|day[- ]?neutral)\b[^?]*\bjune[- ]?bear\w*\b",
     "June-bearing strawberries give one big crop over 2 to 3 weeks in late spring (the best for jam and freezing) "
     "and make lots of runners. Everbearers give a crop in early summer and another in late summer to fall. "
     "Day-neutrals fruit on and off all season while it stays under about 85 F, and make few runners. For a lot at "
     "once, June-bearers; for berries all summer, day-neutrals; many growers plant some of each."),
    (r"\bwhy\b[^?]*\bstrawberr\w*\b[^?]*\b(?:small|tiny|little|lumpy|deformed|misshapen)\b",
     "Small strawberries, the usual reasons: an old bed (after 3 to 4 years berries shrink: renovate it or start a new "
     "one), a crowded row (too many runners left), too little water while the berries swell (an inch a week, more in "
     "heat), or a hungry bed. Small and lumpy or seedy at the tip means poor pollination (cold or wet weather in bloom, "
     "few bees) or tarnished plant bugs feeding on the young fruit. The first berry in each cluster is always the "
     "biggest; later ones are smaller."),
    (r"\b(?:winteriz\w*|overwinter\w*)\b[^?]*\bstrawberr\w*\b|\bstrawberr\w*\b[^?]*\bneeds? (?:mulch\w*|straw|covering)\b|\b(?:protect\w*|mulch\w*|cover\w*)\b[^?]*\bstrawberr\w*\b[^?]*\bwinter\b"
     r"|\bstrawberr\w*\b[^?]*\b(?:in|for|over) (?:the )?winter\b",
     "Winterizing strawberries: wait until a few hard frosts have the plants flattened and dull (often late fall, soil "
     "near 20s F at night), then cover them with 3 to 4 in of loose straw, not hay (its seeds become weeds). Pull it "
     "back into the aisles in spring when new leaves start to yellow under it, and keep it close: thrown back over the "
     "plants on a frosty night it saves the blossoms."),
    (r"\b(?:summer|june)[- ]?(?:bearing|fruiting)?\b[^?]*\b(?:fall|ever)[- ]?(?:bearing|fruiting)?\b[^?]*\braspberr\w*\b"
     r"|\b(?:floricane|primocane)\b",
     "Summer-bearing raspberries (floricane) fruit once, in early summer, on last year's canes: cut those canes out "
     "after harvest and keep the new ones for next year. Fall-bearing (everbearing, primocane) raspberries fruit in "
     "late summer to fall on the canes that grew that year: mow everything to the ground in late winter for one big "
     "fall crop (or leave them for a small early crop too). Fall-bearers are the easiest to grow; summer-bearers give "
     "berries before the heat."),
    (r"\braspberr\w*\b[^?]*\b(?:trellis\w*|support\w*|stak\w*|wires?)\b|\b(?:trellis\w*|support\w*|stak\w*)\b[^?]*\braspberr\w*\b",
     "Raspberries and a trellis: yes for most, since the canes bend to the ground under fruit. The simple one is a "
     "T-trellis: posts every 15 to 20 ft, a 2 to 3 ft crossbar at about 3 1/2 to 4 ft, and a wire down each side so "
     "the canes stand between them. Fall-bearers do fine with just a pair of wires either side at about 3 ft. Keep the "
     "row narrow (about 18 in) so light and air get in."),
    (r"\bthornless\b[^?]*\bblackberr\w*\b|\bblackberr\w*\b[^?]*\bthornless\b",
     "Thornless blackberries: yes, today's are as good as thorny ones (Triple Crown, Natchez, Navaho, Ouachita, "
     "Prime-Ark Freedom), and far easier to pick and prune. The catch is cold: most are hardy only to about zone 6, a "
     "few (Chester, Triple Crown) to zone 5, so in colder country choose a hardy thorny kind. The semi-erect ones "
     "sprawl and need a trellis; the erect ones mostly stand alone."),
    (r"\b(?:two|2|more than one|multiple|another)\b[^?]*\bblueberr\w*\b|\bblueberr\w*\b[^?]*\b(?:pollinat\w*|cross)\b",
     "Two blueberry bushes: yes, plant at least two varieties of the same type that bloom together. Highbush are partly "
     "self-fertile, but cross-pollination still gives bigger, earlier and more berries; rabbiteye blueberries need it "
     "to fruit well. Plant them within about 50 ft of each other (a hedge row is fine) so the bees carry pollen "
     "between them."),
    (r"\b(?:how long|how many years|when)\b[^?]*\bblueberr\w*\b[^?]*\b(?:produc\w*|fruit\w*|bear\w*|berries)\b",
     "Blueberries and time: pick off the flowers for the first year or two so the bush grows. A light crop comes around "
     "the third year, more each year after, and a full crop at about 6 to 8 years (8 to 15 lb or more a highbush plant) "
     "for 40 years or longer. Buying 2- or 3-year-old plants saves a year."),
    (r"\bblueberr\w*\b[^?]*\b(?:leaves|leaf)\b[^?]*\b(?:red|purple|reddish)\b",
     "Red blueberry leaves: in fall it's normal, their autumn color. Red or purple in spring or summer: cold soil early "
     "in the season or a short supply of phosphorus (often passes as the soil warms), drought, or a hungry bush, light "
     "red-yellow with little growth means it needs nitrogen. Red spots or rings on the leaves can be a virus: dig out "
     "that bush. One cane suddenly red and dying is stem blight or canker: cut it out well below the brown part."),
    (r"\bwhen\b[^?]*\b(?:pick|harvest)\w*\b[^?]*\b(?:raspberr\w*|blackberr\w*)\b|\bhow\b[^?]*\b(?:raspberr\w*|blackberr\w*)\b[^?]*\b(?:ripe|ready)\b",
     "Picking raspberries: when they're full color and slip off the core with a gentle pull (if you have to tug, wait a "
     "day). Pick every 2 or 3 days in the morning once they're dry, into shallow containers so they don't crush, and "
     "chill them right away; wash only before eating. Black raspberries turn red before black: pick them black. "
     "Blackberries are ripe when the shine goes dull, a few days after they turn black."),
    (r"\b(?:berr\w*|strawberr\w*|blueberr\w*|raspberr\w*|blackberr\w*)\b[^?]*\b(?:containers?|pots?|planters?|buckets?)\b",
     "Berries in containers: yes. Strawberries are easiest: day-neutrals in a pot, window box or hanging basket, about "
     "3 to a 12 in pot. Blueberries in a 15 to 20 gal pot of acid mix (half peat, half pine bark), a compact kind like "
     "Top Hat, Northsky or Sunshine Blue, or two for pollination. Raspberries: a dwarf like Raspberry Shortcake in a "
     "15 gal pot or bigger. Pots dry fast (water daily in heat) and freeze harder than ground: in winter move them to an "
     "unheated garage or sink them in the soil."),
    (r"\b(?:fertiliz\w*|feed\w*|fertilizer)\b[^?]*\bblueberr\w*\b|\bblueberr\w*\b[^?]*\b(?:fertiliz\w*|fertilizer)\b",
     "Fertilizing blueberries: use an ammonium form of nitrogen (ammonium sulfate, or an azalea or rhododendron "
     "fertilizer), never nitrate, lime or wood ash, and never fresh manure. Split it: half at bud break in spring, half "
     "about 6 weeks later, nothing after early July. A rough guide is about 1 oz of ammonium sulfate a bush the first "
     "year, 1 oz more each year, to about 8 oz for a grown bush, spread around the drip line (their roots are shallow "
     "and burn easily). Cottonseed meal is the organic choice. A soil test every few years keeps the pH right."),
)


SPRING_GARDEN = (  # a spring sweep (2026-12-13): beds in spring, row covers off, strawberries uncovered; checked first
    # a forty-ninth mixed sweep, 2026-12-15: greenhouse and seed-starting troubles said as they are
    # a fifty-ninth mixed sweep, 2026-12-15: irrigation, hose and rain barrel troubles said as they are
    # a sixty-third mixed sweep, 2026-12-15: flower and houseplant troubles said as they are
    # a sixty-fifth mixed sweep, 2026-12-15: summer vegetable garden troubles said as they are
    # a seventieth mixed sweep, 2026-12-15: the garden in fall said as it is
    # a seventy-sixth mixed day (2026-12-15): weather on the homestead, said as it happened
    # a seventy-seventh mixed day (2026-12-15): compost, mulch and soil, said as they are
    (r"\bcompost\w*\b[^?]*\b(?:flies|fruit flies|gnats|maggots?|larvae)\b|\b(?:flies|maggots?|larvae)\b[^?]*\bcompost\b",
     "Flies and maggots in the compost: big brown wriggling larvae are usually black soldier fly larvae, which "
     "are harmless and eat scraps fast, so let them be (chickens love them). House flies and fruit flies come "
     "from food scraps left on top: bury each load of scraps 6 to 8 in down in the pile and cover it with a "
     "layer of browns (leaves, straw, shredded cardboard). Keep meat, fish and dairy out. A pile that heats up,"
     " turned every week or two, kills most fly eggs, and a lid or a cover of finished compost or soil helps a "
     "lot."),
    (r"\b(?:rats?|mice|rodents?)\b[^?]*\bcompost\w*\b|\bcompost\w*\b[^?]*\b(?:rats?|mice|rodents?)\b",
     "Rats in the compost come for food and a warm, dry place to nest. Keep meat, fish, dairy, bread, grease "
     "and pet food out, and bury scraps deep in the middle, never on top. Line the bottom and sides of the bin "
     "with 1/4 in hardware cloth, and put kitchen scraps in a closed bin or a tumbler. Keep the pile damp and "
     "turn it often, since rats don't like a wet, disturbed pile. Set snap traps in covered boxes nearby, out "
     "of reach of pets, kids and chickens, rather than poison, which can also kill a dog, cat or owl that eats "
     "a poisoned rat. Wear gloves when you work it."),
    (r"\bworm (?:bins?|farms?|boxes)\b[^?]*\b(?:smells?|stinks?|reeks?)\b|\bvermicompost\w*\b[^?]*\b(?:smells?|stinks?)\b",
     "A worm bin that smells is too wet or overfed, with food rotting before the worms can eat it. Stop feeding"
     " for a week or two, take out rotting or moldy food, and mix in plenty of dry shredded cardboard or "
     "newspaper to soak up the water. Check the drainage and air holes. Then feed less, a little at a time, "
     "buried in the bedding, and only once the last feeding is mostly gone. No meat, dairy, oily food, onions "
     "or citrus. A healthy bin smells like damp earth."),
    (r"\bworms?\b[^?]*\b(?:escaping|crawling out|climbing out|climbing up|trying to get out)\b|\bworms?\b[^?]*\b(?:leaving|on the lid)\b[^?]*\bbin\b",
     "Worms leaving the bin are telling you something is off: most often it's too wet, too acidic (lots of "
     "citrus, coffee or fruit), too hot, or a new bin they haven't settled in. Add dry shredded cardboard, take"
     " out the acidic food, add a little crushed eggshell, and keep it between 55 and 77 F out of the sun. For "
     "the first few nights in a new bin, leave a light on over it: worms avoid light and stay down. A heavy "
     "rain or a storm coming can set them wandering too."),
    (r"\bsoil test\b[^?]*\blow (?:in |on )?nitrogen\b|\b(?:soil|garden)\b[^?]*\b(?:is low in|lacks|is short on) nitrogen\b",
     "Soil low in nitrogen: work in 1 to 2 in of compost or aged manure before planting, and side-dress hungry "
     "crops (corn, squash, cabbage family, leafy greens) about a month after planting with blood meal, feather "
     "meal or a balanced organic fertilizer, at the rate on the bag. Nitrogen washes out of soil, so most tests"
     " show it low; organic matter is what keeps feeding it. A legume cover crop over winter (clover, vetch, "
     "field peas) adds more. Older leaves turning yellow are the sign plants are short. Don't overdo it: too "
     "much gives tomatoes and peppers all leaves and little fruit."),
    (r"\b(?:mulch|wood chips|bark)\b[^?]*\b(?:moldy|mold|white (?:fuzz|stuff|threads)|slime mold|fungus|yellow (?:foam|goo|slime))\b",
     "Mold on mulch is normal and harmless: white threads in wood chips or bark are fungi breaking it down, and"
     " they don't hurt plants. A bright yellow or orange foam (slime mold) looks alarming but is harmless too, "
     "and dries to a powder; break it up and let it dry. Rake the mulch to stir and air it if it bothers you, "
     "keep it 2 to 3 in deep rather than piled thick and wet, and pull it back a few inches from stems and the "
     "house. Tiny black specks stuck to siding or cars are artillery fungus: use a different mulch near the "
     "house."),
    (r"^(?![^?]*\b(?:grow\w*|plant\w*|inoculat\w*|spawn|cook\w*|eat|forag\w*)\b)[^?]*?(?:\b(?:mulch|wood chips|bark|garden|beds?|compost)\b[^?]*\b(?:full of |covered in |has |have )mushrooms?\b|\bmushrooms?\b[^?]*\b(?:in|on) (?:the |my |our )?(?:mulch|wood chips|garden|beds?|compost)\b)",
     "Mushrooms in mulch, wood chips or a bed are a good sign: they're the fruit of fungi turning wood into "
     "soil, and they don't harm plants. Many are poisonous to eat, though, so with kids or dogs around, knock "
     "them over or rake them up as they appear (they'll keep coming while it's damp). Raking the mulch so it "
     "dries a little slows them. Never eat one you aren't sure of."),
    (r"\b(?:grass )?clippings\b[^?]*\b(?:slimy|stinks?|smells?|rotting|moldy|matted|mushy)\b",
     "Slimy, smelly grass clippings: fresh clippings are wet and full of nitrogen, so piled thick they pack "
     "down and rot without air. Spread them thin, an inch or so, to dry before using them as mulch, or mix them"
     " into compost with two or three times as much dry brown stuff (shredded leaves, straw, cardboard) and "
     "turn it. Better still, leave them on the lawn, where they feed the grass. Don't use clippings from a lawn"
     " treated with weed killer on the garden."),
    (r"\bcompost tea\b[^?]*\b(?:smells?|stinks?|reeks?|slimy|bad)\b",
     "Compost tea that smells bad (rotten eggs, sewer, sour) went without air and grew the wrong microbes: "
     "don't put it on leaves or food crops. Pour it on the compost pile and start again. Good tea smells earthy"
     " or sweet: brew it with an aquarium air pump bubbling the whole time, in water left out a day so the "
     "chlorine goes, for 24 to 36 hours, and use it within a few hours."),
    (r"\bclover\b[^?]*\b(?:taking over|everywhere|all over|in)\b[^?]*\b(?:garden|beds?|vegetable)\b",
     "Clover in the garden isn't all bad: it puts nitrogen in the soil and feeds bees. In beds, pull or hoe it "
     "while it's small and before it seeds, getting the whole crown (it roots wherever its runners touch), then"
     " cover the soil with 3 to 4 in of mulch so it can't come back. In paths, mow it short and let it be a "
     "living path. Cardboard under wood chips smothers a big patch in a season."),
    (r"\bearthworms\b[^?]*\b(?:gone|disappeared|missing)\b|\bworms\b[^?]*\b(?:gone|disappeared|missing)\b[^?]*\b(?:garden|soil|beds?|yard|lawn)\b|\b(?:no|can'?t find (?:any )?)(?:earth)?worms\b[^?]*\b(?:garden|soil|beds?)\b",
     "No earthworms in the garden: they leave soil that's bare, dry, packed, low in organic matter or treated "
     "with chemicals. Feed them: spread compost and keep the soil covered with mulch (leaves, straw, grass "
     "clippings) so it stays moist and cool. Dig less, since deep tilling breaks their burrows, and stop "
     "synthetic fertilizers, fungicides and pesticides near the beds. They also go deep in a hot, dry summer or"
     " frozen ground and come back up when the soil is moist in spring and fall. Buying worms won't help until "
     "the soil feeds them."),
    (r"\bhail\b[^?]*\b(?:shredded|destroyed|ruined|beat up|tore up|wrecked|damaged|hit|got|flattened)\b[^?]*\b(?:garden|plants|crops|tomato\w*|vegetables|beds|squash|lettuce|peppers)\b|\b(?:garden|plants|crops)\b[^?]*\b(?:shredded|damaged|ruined|beaten) by (?:the )?hail\b",
     "A garden hit by hail: wait a day or two before judging, because most plants recover better than they "
     "look. Trim off leaves that are shredded or hanging and stems snapped clean through, so rot doesn't start "
     "in them; leave leaves that are only torn or holed, since they still make food. Tomatoes, peppers and "
     "squash usually push new growth if the main stem isn't broken. Bruised fruit will rot, so pick it and use "
     "it soon. Feed lightly and water evenly to help the regrowth. Shredded lettuce and greens can be cut back "
     "to an inch and often regrow, and beans, greens and other quick crops can be sown again if there's season "
     "left. Photograph the damage first if you'd claim it on insurance."),
    (r"\b(?:late )?frost\b[^?]*\b(?:got|killed|hit|nipped|burned|damaged|froze)\b[^?]*\b(?:blossoms?|blooms?|flowers?|buds)\b|\b(?:blossoms?|blooms?|buds)\b[^?]*\b(?:froze|got frosted|frosted|frost ?bitten|frost damage)\b",
     "Frost on the blossoms: wait 3 or 4 days, then cut a few flowers open. A dark brown or black center means "
     "that flower is killed and won't set fruit; a green one is fine. Often only some are lost, and an apple or"
     " pear tree needs only about 1 blossom in 10 to set a full crop, so a light frost may just thin it. "
     "There's nothing to fix on the tree: don't prune or feed it for this, and it will bloom again next year. "
     "Next time frost is forecast at bloom, cover small trees and bushes with a sheet or frost cloth down to "
     "the ground, water the ground the day before, and pull row cover back over strawberries. Late-blooming "
     "varieties, and planting on a slope rather than in a low spot where cold air pools, avoid most of it."),
    (r"^\s*(?:hey mia,? )?(?:the |an |we (?:got|had) (?:an |the )?)?(?:first )?frost (?:came|is coming|hit|is here) early\b|\bearly frost\b[^?]*\b(?:came|hit|got|killed|is coming|coming|tonight)\b|\bwe (?:got|had) an early frost\b",
     "An early frost: before the next cold night, pick everything tender that's ripe or close. Tomatoes showing"
     " any color ripen indoors at room temperature, and green ones in a paper bag; also take peppers, summer "
     "squash, beans, cucumbers and basil. The morning after, check what's left: blackened, water-soaked leaves "
     "are killed, but plants are often only nipped on top, and covering them at night with frost cloth or old "
     "sheets down to the ground (off by mid-morning) can carry them through the warm spell that often follows. "
     "Kale, cabbage, carrots, beets, chard, lettuce and onions take a light frost and taste sweeter after it. "
     "Winter squash and pumpkins with frost-damaged skin won't keep, so eat those first."),
    (r"\b(?:wind|storm|rain)\b[^?]*\b(?:knocked|blew|flattened|laid|pushed) (?:down |over )?(?:the |my |our )?(?:sweet )?corn\b|\bcorn\b[^?]*\b(?:blew over|blown over|blown down|laid over|lodged|fell over)\b|\bcorn\b[^?]*\b(?:knocked down|flattened) by (?:the )?(?:wind|storm|rain|hail)\b",
     "Corn knocked down by wind: young corn, before it tassels, usually straightens itself in a few days by "
     "bending up from the lower joints, so leave it, or hill soil against the stalks on the leaning side. "
     "Taller corn: stand it gently back up within a day or two and firm the soil around the base, or run twine "
     "along the row to stakes. Stalks snapped through are done; don't force them. Ears on stalks that are down "
     "but not broken still fill, but raccoons find them easier, so watch for them. Planting in blocks instead "
     "of single rows, and hilling soil around the stalks at knee height, keeps it standing next time."),
    (r"\bsnow\b[^?]*\b(?:collapsed|crushed|flattened|caved in|broke|bent)\b[^?]*\b(?:hoop ?house|greenhouse|high tunnel|low tunnel|cold frame)\b|\b(?:hoop ?house|greenhouse|high tunnel)\b[^?]*\b(?:collapsed|caved in|crushed)\b[^?]*\bsnow\b",
     "A hoop house crushed by snow: stay out from under it until the snow is off and you know what's still "
     "holding, because bent hoops can spring back. Pull the snow off from outside with a roof rake, or cut the "
     "plastic to drop it if the cover is lost anyway. Inside, cold-hardy greens like spinach, kale and lettuce "
     "often come through; dig out what's frozen after a thaw. Kinked steel hoops need replacing; check the end "
     "walls and baseboards for cracks too. When you rebuild: a peaked (gothic) shape, purlins and cross braces "
     "on every hoop, props under the ridge when heavy snow is forecast, taut plastic so snow slides, and "
     "knocking snow off from inside with a soft broom as it falls."),
    (r"\bfrost\b[^?]*\b(?:killed|got|hit|nipped|burned)\b[^?]*\b(?:tomato\w*|peppers?|squash|beans|basil|cucumbers?|garden)\b|\b(?:tomato\w*|peppers?|squash|beans|basil|cucumbers?)\b[^?]*\b(?:got )?frost ?(?:bit|bitten|killed|nipped)\b",
     "Frost-killed tender plants (tomatoes, peppers, squash, beans, basil) won't come back: blackened, limp "
     "leaves mean the cells froze. Pick every fruit right away: green tomatoes ripen indoors, frosted squash "
     "and peppers should be eaten within days (they won't store). Pull the plants and compost them unless they "
     "were diseased. Next fall, cover them with a sheet or row cover on a frosty night and they'll often get "
     "through a light frost or two."),
    # what to do with them at the season's end (a hundred-and-seventy-third mixed sweep, 2026-12-18: it went to the
    # model); rotting ones stay core/kitchen_making's
    (r"\bgreen tomato(?:es)?\b[^?]*\b(?:won'?t|aren'?t|not|never) (?:ripen\w*|turn\w* red|turning)\b|"
     r"^(?![^?]*\b(?:rott\w*|mold\w*|spoil\w*|recipe|fr(?:y|ied)|pickl\w*|can(?:ning)?)\b)[^?]*?(?:\bwhat (?:do|should|can) "
     r"(?:i|we) do with\b[^?]*\bgreen tomato(?:es)?\b|\bgreen tomato(?:es)?\b[^?]*\b(?:end of (?:the )?season|before "
     r"(?:the |a )?(?:frost|freeze)|frost (?:is )?coming|ripen\w*)\b|\bripen\w*\b[^?]*\bgreen tomato(?:es)?\b)",
     "Green tomatoes ripening indoors: only full-sized ones with a glossy look or a hint of color ripen well; "
     "small, hard green ones won't (fry or pickle them). Wrap each in newspaper or set them in a single layer "
     "in a box at 60 to 70 F, with an apple or a ripe banana to speed them up, out of sun, and check every few "
     "days. Cooler slows it, which spreads them out. Or pull the whole plant and hang it upside down in a "
     "garage."),
    (r"\bcarrots?\b[^?]*\b(?:frozen|froze) (?:in the ground|into the ground)\b|\bcarrots?\b[^?]*\bin the ground\b[^?]*\b(?:frozen|froze)\b",
     "Carrots frozen in the ground are fine if the ground thaws: frost makes them sweeter. Dig them on a thaw "
     "day and they keep. Next time, mulch the row with a foot of straw or leaves before the ground freezes and "
     "you can dig them all winter. If they froze solid and turned soft and watery once thawed, they're done."),
    (r"\b(?:fall |dead )?leaves\b[^?]*\b(?:piling up|piled up|everywhere|all over)\b[^?]*\b(?:garden|beds|yard|lawn)\b|^\s*(?:hey mia,? )?(?:the )?(?:fall |dead )?leaves are (?:piling up|piled up|everywhere)\s*[?.!]*\s*$",
     "Fallen leaves are free mulch and soil food. Shred them with a mower (whole leaves mat and smother), then "
     "spread 2 to 4 in on garden beds, around shrubs and over perennials, or pile them in a wire bin to make "
     "leaf mold, the best soil conditioner there is, in a year or two. Mix them with grass or manure for "
     "compost. Keep them off a lawn so the grass doesn't smother."),
    (r"\b(?:garden )?beds?\b[^?]*\b(?:are |is )?(?:bare|empty)\b[^?]*\b(?:winter|fall)\b",
     "Bare garden beds over winter lose soil to rain and wind. Cover them: sow a cover crop (cereal rye or oats"
     " with crimson clover) by early fall, or mulch with shredded leaves, straw or compost a few inches deep, "
     "or lay cardboard topped with compost. Any cover keeps worms working and the soil ready for spring."),
    (r"\bgarlic\b[^?]*\b(?:coming up|sprouting|up|showing|poking up)\b[^?]*\b(?:already|fall|before winter|in the fall)\b|\bgarlic\b[^?]*\balready (?:up|sprouted|coming up)\b",
     "Garlic sprouting in the fall is normal and fine: a few inches of green leaves get through winter, even if"
     " the tips burn. Mulch it with 4 to 6 in of straw or shredded leaves once the ground starts freezing, to "
     "keep it from heaving. It grows on in spring. Plant a couple of weeks later next year if it gets tall in "
     "fall."),
    (r"\bkale\b[^?]*\b(?:froze|frozen|frosted)\b|\b(?:collards|chard|cabbage)\b[^?]*\bfroze\b",
     "Frozen kale usually recovers: it's one of the hardiest greens and frost makes it sweeter. Leave it alone "
     "and don't pick it while frozen (the leaves bruise); wait for it to thaw and see. Limp leaves that stay "
     "dark and slimy after thawing were killed: pick them off and the center often grows again. Under about 10 "
     "F it needs a row cover."),
    (r"\bbrussels sprouts?\b[^?]*\b(?:are |stay |stayed )?(?:small|tiny|loose|not forming|not growing)\b",
     "Small Brussels sprouts: they need a long season (about 90 to 110 days from transplant) and cool weather "
     "to size up. Snip off the top growing tip about a month before your first hard frost so the plant puts its"
     " energy into the sprouts. Loose, open sprouts come from heat or too little water while forming, or too "
     "much nitrogen. Plant earlier next year."),
    (r"\bcover crops?\b[^?]*\b(?:didn'?t|did not|never|won'?t|isn'?t) (?:come up|sprout|germinat\w*|grow)\b",
     "A cover crop that didn't come up: usually sown too late (cold soil), too dry, or the seed sat on top for "
     "birds. Rake seed in or press it into the soil with a roller, and water it if no rain is coming. Cereal "
     "rye still sprouts into late fall; oats and clover need earlier, warmer soil. Too late now: mulch the beds"
     " with leaves or straw instead and sow earlier next year."),
    (r"\b(?:garden |water )?hoses?\b[^?]*\b(?:still out|left out|outside)\b|\bwinteriz\w*\b[^?]*\bhoses?\b",
     "Hoses left out in winter: drain them, coil them and bring them into a shed or garage before a hard "
     "freeze; ice inside splits them and the fittings. Disconnect them from the spigot (a hose left on keeps a "
     "frost-free spigot from draining and can burst the pipe), then shut off and drain the spigot."),
    (r"\basparagus (?:ferns?|fronds?|tops?)\b[^?]*\b(?:brown|turning brown|yellow|dead|died back)\b",
     "Brown asparagus ferns in fall are normal: the plants are going dormant after sending their food to the "
     "roots. Cut them to the ground once they're fully brown (or leave them standing over winter to catch snow,"
     " then cut in early spring), and burn or bin them if asparagus beetles were around. Mulch the bed with "
     "compost or straw."),
    (r"\bherbs?\b[^?]*\b(?:dying back|died back|dying down|going dormant)\b",
     "Herbs dying back in fall: perennial ones (thyme, oregano, sage, mint, chives, tarragon) go dormant and "
     "come back; cut them back lightly, leave a little growth on, and mulch around them. Rosemary and lavender "
     "in cold places are best in a pot brought in. Basil, cilantro and dill are annuals: they're done. Dig up a"
     " chive or parsley clump to pot on a sunny windowsill."),
    (r"\brhubarb\b[^?]*\bleaves\b[^?]*\b(?:are )?(?:dead|dying|brown|wilted|collapsed)\b",
     "Dead rhubarb leaves in fall are normal: it's going dormant. Pull or cut the old stalks and leaves "
     "(compost them; the leaves are toxic to eat but fine in compost) and mulch the crown with compost or well-"
     "rotted manure for spring. It'll send up new stalks in spring."),
    (r"\braised (?:garden )?beds?\b[^?]*\b(?:are |is )?(?:sinking|settling|shrinking|low|losing soil)\b",
     "Raised beds sinking is normal: compost and organic matter break down and settle, often a few inches a "
     "year. Top them up each fall or spring with 2 to 3 in of compost or a compost and topsoil mix. Fluffy fill"
     " (lots of wood or leaves) sinks fastest."),
    (r"\bseeds?\b[^?]*\b(?:got|are|is|were) (?:wet|damp|soaked)\b",
     "Seeds that got wet: if they've only been damp a short time, spread them out to dry fast in a warm, airy "
     "spot (no heat over about 95 F) and use them this coming season. Seeds that soaked long enough to swell or"
     " sprout are done for storing; plant them now or toss them. Next time store them in a sealed jar with a "
     "desiccant packet, somewhere cool and dark."),
    (r"\b(?:green |snap |pole |bush )?beans\b[^?]*\b(?:stopped|quit|aren'?t|not|won'?t) (?:producing|making beans|bearing|setting)\b",
     "Beans that stopped producing: pick every bean every 2 or 3 days, even the big ones you missed; one seedy "
     "pod left on the plant tells it to stop. Heat over about 90 F makes them drop flowers, so they'll start "
     "again when it cools; water deeply in dry spells and mulch. Old bush beans are done after a few weeks: sow"
     " a new row every 3 weeks until midsummer for a steady supply."),
    (r"\b(?:garden |the )?soil\b[^?]*\b(?:is |keeps )?(?:cracking|cracked|cracks)\b",
     "Cracking garden soil is clay drying out. Water deeply and slowly (a soaker hose) instead of often and "
     "light, and mulch 2 to 4 in of straw, leaves or wood chips so the top stays damp. Long term, dig in "
     "compost every year: it makes clay crumbly so it holds water without cracking or crusting."),
    (r"\b(?:cantaloupes?|melons?|honeydews?)\b[^?]*\b(?:split\w*|crack\w*)\b",
     "A cantaloupe splitting: a big drink after a dry spell (or a heavy rain) as it ripens. Water evenly "
     "through the season and cut back the last week or two before harvest so the sugar builds. Eat split ones "
     "right away, before bugs and rot get in. A ripe cantaloupe slips off the vine with a light push and smells"
     " sweet at the stem end."),
    (r"\bokra\b[^?]*\b(?:is |are |got |getting )?(?:tough|woody|stringy|hard)\b",
     "Tough okra was picked too big: pick pods at 2 to 4 in long, every day or two in hot weather, since they "
     "grow fast and turn woody in a couple of days. Cut them with a knife or pruners, and wear gloves and long "
     "sleeves because the plants are prickly. Cut off any big pods you missed so the plant keeps making new "
     "ones."),
    (r"\bgarlic\b[^?]*\b(?:is |looks )?(?:ready|done)\b|\b(?:when|how)\b[^?]*\b(?:harvest|dig|pull)\w*\b[^?]*\bgarlic\b",
     "Garlic is ready when the lower third to half of its leaves have turned brown, usually early to midsummer."
     " Dig a test bulb: the cloves should fill the wrapper. Loosen it with a garden fork instead of pulling, "
     "don't wash it, and cure it 2 to 3 weeks somewhere dry, shady and airy with leaves on, then trim and store"
     " it cool and dry. Left too long, the wrappers split and it won't keep."),
    (r"\bbeets?\b[^?]*\b(?:are |is |stayed |staying )?(?:small|tiny|not getting bigger|all leaves|all tops)\b",
     "Small beets: usually too crowded (each beet seed is a cluster that sends up several plants, so thin them "
     "to 3 or 4 in apart and eat the thinnings), too much nitrogen (all leaves), or too little water. Loose "
     "soil without fresh manure, even watering and a little phosphorus and boron help; a pinch of borax in a "
     "gallon of water fixes boron-poor soil if the centers turn black."),
    (r"\bpeas?\b[^?]*\b(?:drying up|dried up|shriveling|shriveled|done|giving up)\b",
     "Peas drying up in summer is normal: they're a cool-weather crop and quit when it gets over about 80 F. "
     "Pick the last pods, pull the vines (leave the roots: they add nitrogen) and plant beans, squash or a fall"
     " crop in their place. Sow peas again in late summer for a fall crop, or earlier in spring next year so "
     "they finish before the heat."),
    (r"\broses?\b[^?]*\bblack spots?\b|\bblack spot\b[^?]*\broses?\b",
     "Black spots on roses are black spot, a fungus: the leaves yellow around the spots and drop. Pick off and "
     "bin the spotted leaves (never compost them) and clean up fallen ones, water at the base in the morning "
     "and never on the leaves, and give the bush sun and air (prune out crowded canes). A fungicide for roses "
     "or a weekly spray of sulfur or neem helps from spring. Disease-resistant varieties are the long fix."),
    (r"\broses?\b[^?]*\b(?:aren'?t|not|won'?t|isn'?t|don'?t) (?:bloom\w*|flower\w*)\b|\bno (?:blooms|flowers) on (?:the |my )?roses?\b",
     "Roses not blooming: too little sun first (they want 6 hours or more), then too much nitrogen (lush "
     "leaves, no buds: switch to a rose or bloom food), pruning at the wrong time or too hard, or a young plant"
     " still rooting in. Deadhead spent flowers so it makes more, water deeply in dry spells, and check for "
     "thrips or midge if buds form and fail."),
    (r"\bhydrangeas?\b[^?]*\b(?:wilt\w*|droop\w*|limp)\b",
     "A hydrangea wilting: on a hot afternoon a bigleaf hydrangea droops even with damp soil, and perks up by "
     "evening; that's normal. Wilting in the morning means it's dry: water deeply at the base, mulch 2 to 3 in,"
     " and give it afternoon shade. Soggy soil and wilting is root rot. Newly planted ones need water twice a "
     "week the first summer."),
    (r"\bhydrangeas?\b[^?]*\b(?:flowers?|blooms?|heads?)\b[^?]*\b(?:brown|turning brown|crispy|dried)\b|\bbrown hydrangea (?:flowers|blooms)\b",
     "Hydrangea flowers turning brown: in late summer and fall it's normal aging, and you can leave the dried "
     "heads for winter or cut them. Browning early, crisp at the edges, is heat and dry soil or afternoon sun: "
     "water deeply and mulch. Buds browning in spring is a late frost. Cut spent heads above the first pair of "
     "fat buds, and on bigleaf kinds don't prune more than that."),
    (r"\b(?:tulips?|daffodils?|bulbs?|crocus\w*|hyacinths?)\b[^?]*\b(?:didn'?t|did not|never) come up\b|\b(?:tulips?|bulbs?)\b[^?]*\b(?:no show|missing)\b",
     "Tulips that didn't come up: squirrels, voles and chipmunks dig and eat tulip bulbs (dig where they were: "
     "empty holes or chewed scraps say so), or the bulbs rotted in wet soil. Plant next fall in well-drained "
     "ground, 6 to 8 in deep, with chicken wire over them or a little gravel in the hole, or switch to "
     "daffodils and alliums, which animals leave alone. Many tulips also fade after a year or two: treat them "
     "as annuals or choose 'perennial' kinds."),
    (r"\b(?:daffodils?|tulips?|bulbs?|irises)\b[^?]*\b(?:no (?:flowers|blooms|buds)|won'?t (?:bloom|flower)|aren'?t (?:blooming|flowering)|just leaves)\b",
     "Daffodils with leaves but no flowers: most often the leaves were cut or tied up too soon last year (leave"
     " them to yellow for 6 weeks after flowering; they feed next year's bloom), too much shade, or the clump "
     "is crowded. Dig and divide crowded clumps once the leaves yellow, replant a hand's width apart in sun, "
     "and feed with a bulb or low-nitrogen fertilizer."),
    (r"\bpeon(?:y|ies)\b[^?]*\bants?\b|\bants?\b[^?]*\bpeon(?:y|ies)\b",
     "Ants on peonies are normal and harmless: they're drinking the sweet nectar on the buds, and they don't "
     "hurt the flowers or help them open either. Leave them be. Before bringing cut peonies inside, cut them in"
     " the bud stage or shake and rinse the flowers gently."),
    (r"\blilacs?\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|aren'?t|not|didn'?t) (?:bloom\w*|flower\w*)\b",
     "A lilac that won't bloom: pruned at the wrong time (they set next year's buds soon after flowering, so "
     "prune only right after blooming), too much shade (they want full sun), or too much nitrogen from lawn "
     "fertilizer nearby. A young lilac can take 3 or 4 years to start. Old, overgrown ones: take a third of the"
     " oldest stems to the ground each year for 3 years."),
    (r"\bsunflowers?\b[^?]*\b(?:droop\w*|wilt\w*|bending|falling over|heads? (?:hanging|down))\b",
     "Sunflowers drooping: heavy heads nodding down as the seeds ripen is normal. Wilting leaves in the "
     "afternoon heat is thirst: water deeply at the base. Stems bending or falling over: stake tall ones "
     "loosely and hill soil around the base. Heads hanging when the back turns yellow-brown means the seeds are"
     " nearly ready: cover them with a paper bag or mesh against birds."),
    (r"\b(?:petunias?|calibrachoa|annuals|million bells)\b[^?]*\b(?:leggy|straggly|stretched out|spindly)\b",
     "Leggy petunias in midsummer: cut the stems back by a third to a half (just above a leaf), and they bush "
     "out and bloom again in 2 weeks. Feed them every week or two with a liquid bloom food (they're hungry), "
     "give them full sun, and pinch or deadhead the spent flowers. Wave and calibrachoa kinds need less cutting"
     " back."),
    (r"\bhanging baskets?\b[^?]*\b(?:drying out|dries out|dry|wilt\w*)\b|\b(?:pots?|containers?|planters?)\b[^?]*\b(?:dry(?:ing)? out (?:too )?fast|keep drying out)\b",
     "A hanging basket drying out: in summer they need water every day, twice on hot, windy days. Water until "
     "it runs out the bottom; if it runs straight through, the soil has shrunk from the sides, so soak the "
     "whole basket in a bucket for 20 minutes. Mix water-holding crystals or extra compost into the soil next "
     "time, use a bigger basket, a liner or a saucer, and move it out of the afternoon sun."),
    (r"\bgeraniums?\b[^?]*\b(?:yellow\w*|turning yellow|yellow leaves|leaves are yellow)\b",
     "Geraniums with yellow leaves: overwatering is the most common cause (let the top inch dry between "
     "waterings, and make sure the pot drains). A few lower leaves yellowing is old age. Pale yellow all over: "
     "hungry, feed every 2 weeks. Yellow with red edges: cold nights. Pick off yellow leaves and spent flower "
     "stems to keep it blooming."),
    (r"\b(?:zinnias?|phlox|bee balm|lilacs?|roses?|peon(?:y|ies)|dahlias?|flowers?)\b[^?]*\bpowdery mildew\b|\bpowdery mildew\b[^?]*\b(?:zinnias?|phlox|bee balm|flowers?)\b",
     "Powdery mildew on zinnias (a white, dusty coating on the leaves): it comes in humid late summer when "
     "nights are cool and the air doesn't move. Pick off the worst leaves, water at the base in the morning, "
     "and thin plants for air. A spray of 1 tablespoon baking soda or potassium bicarbonate and a drop of soap "
     "per gallon of water, or sulfur or neem, slows it. Plant mildew-resistant kinds (the Profusion and Zahara "
     "zinnias) next year."),
    (r"\bdahlias?\b[^?]*\b(?:rot\w*|mushy|soft|moldy)\b",
     "Dahlias rotting: in the ground, it's wet, heavy soil or overwatering before they sprout (don't water "
     "tubers until shoots show). In storage, the tubers weren't dry enough or were too warm and damp: cut off "
     "any soft or moldy part with a clean knife back to firm flesh, let it dry, and store them in barely damp "
     "peat or wood shavings at about 40 to 50 F, checking monthly. Throw out any that are mushy all through."),
    (r"\birises\b[^?]*\b(?:crowded|overcrowded|too thick|not blooming)\b|\b(?:divid\w*|split\w*)\b[^?]*\birises\b",
     "Crowded irises: divide them every 3 to 4 years, in late summer after they bloom. Dig the clump, cut the "
     "rhizomes apart so each has a fan of leaves and some roots, and throw out the old, woody middle and "
     "anything soft or with borer holes. Trim the leaves to about 6 in, and replant with the top of the rhizome"
     " just at the soil surface (not buried), a foot apart, in sun."),
    (r"\b(?:houseplants?|house plants?|indoor plants?|potted plants?)\b[^?]*\b(?:leaves )?(?:are |is )?(?:turning brown|brown (?:tips|edges|leaves|spots)|browning|crispy)\b|\b(?:houseplant|plant)'?s? leaves are turning brown\b",
     "Houseplant leaves turning brown: crispy brown tips and edges are usually dry air or uneven watering "
     "(water thoroughly when the top inch is dry, and raise the humidity with a tray of pebbles and water), or "
     "salts from fertilizer and tap water (flush the pot with lots of water, and feed less). Soft brown patches"
     " with yellowing are overwatering. Brown, scorched patches facing a window are sunburn: move it back a "
     "little."),
    (r"\bpothos\b[^?]*\b(?:yellow\w*|turning yellow)\b",
     "A pothos turning yellow: overwatering, most of the time: let the top inch or two of soil dry before "
     "watering, and check the pot drains and isn't sitting in water. A few old leaves yellowing is normal. "
     "Yellow with brown, crispy spots is underwatering. Pale and stretched: more light. Pull off the yellow "
     "leaves; they won't turn green again."),
    (r"\bfiddle ?leaf(?: fig)?\b[^?]*\b(?:dropping|losing|shedding) (?:its |her )?leaves\b",
     "A fiddle leaf fig dropping leaves: it hates change. A move, a cold draft or a heater blowing on it, or a "
     "change in light makes it shed. Keep it in one bright spot near a window (no direct hot afternoon sun), "
     "away from vents and doors, and water only when the top 2 in of soil is dry, thoroughly, letting it drain."
     " Brown spots in the middle of leaves with drops is overwatering. It'll settle and grow new leaves in a "
     "few weeks."),
    (r"\bpeace lil(?:y|ies)\b[^?]*\b(?:droop\w*|wilt\w*|limp)\b",
     "A drooping peace lily is almost always thirsty: it wilts dramatically when dry and perks up within hours "
     "of a good watering. Water until it drains, then again when the top inch is dry. If it droops with wet "
     "soil, the roots are rotting from overwatering: let it dry, and repot in fresh soil if the roots are brown"
     " and mushy. Keep it out of hot sun."),
    (r"\bmonstera\b[^?]*\b(?:leaves )?(?:are |is )?(?:curling|curl|drooping|yellow\w*|brown\w*)\b",
     "Monstera leaves curling: usually thirst or dry air: water thoroughly once the top 2 in of soil dries, and"
     " raise the humidity. Curling with crisp edges near a window or heater: too much heat or direct sun. Check"
     " the undersides for spider mites (fine webbing, speckles) too. New leaves unfurling from a curl is "
     "normal."),
    (r"\bspider plants?\b[^?]*\b(?:tips?|ends?)\b[^?]*\bbrown\b|\bbrown tips?\b[^?]*\bspider plants?\b",
     "Brown tips on a spider plant: usually fluoride and salts in tap water or from fertilizer, or dry air. "
     "Water with rainwater or distilled water, or let tap water sit out overnight; flush the pot with plenty of"
     " water every few months; and feed only lightly. Snip the brown tips off at an angle with clean scissors; "
     "it's cosmetic."),
    (r"\b(?:bugs?|insects?|pests?|gnats|mealy ?bugs?|scale|mites|aphids)\b[^?]*\b(?:on|in) (?:my |the |our )?(?:houseplants?|house plants?|indoor plants?|potted plants?)\b",
     "Bugs on houseplants, by what you see: little flies over the soil are fungus gnats (let the soil dry out "
     "between waterings, yellow sticky cards, and BTI mosquito bits in the water). White cottony fluff in the "
     "joints is mealybugs, and brown bumps on stems are scale: dab with rubbing alcohol on a cotton swab. Fine "
     "webbing and speckled leaves are spider mites: rinse the plant in the shower and raise the humidity. Then "
     "insecticidal soap or neem every week for a month, and keep it apart from other plants."),
    (r"\baloe(?: vera)?\b[^?]*\b(?:turning brown|brown|red\w*|orange)\b",
     "An aloe turning brown: reddish brown leaves in a bright window are sun stress (move it to bright, "
     "indirect light and it greens up). Brown and soft or mushy is overwatering: water only when the soil is "
     "completely dry, in a pot with a drainage hole and cactus mix. Brown, dry and shriveled is thirst after a "
     "very long time without water. A cold window can brown it in winter too."),
    (r"\bjade(?: plant)?\b[^?]*\b(?:losing|dropping|shedding) (?:its )?leaves\b",
     "A jade plant losing leaves: overwatering, most often (water only when the soil is dry all the way down, "
     "less in winter), or a sudden move or cold draft. Shriveled leaves dropping: underwatering. Give it lots "
     "of bright light, a heavy pot that drains, and cactus mix. Fallen leaves can root: lay them on dry soil."),
    (r"\b(?:potted plants?|houseplants?|plants?|pots?)\b[^?]*\b(?:mold|white fuzz|mildew) on (?:the )?soil\b|\b(?:mold|white fuzz)\b[^?]*\bsoil\b[^?]*\b(?:pot|houseplant)\b",
     "Mold on a potted plant's soil (white fuzz on top) is harmless to the plant but means the soil stays too "
     "wet. Scrape off the top half inch and throw it away, let the soil dry out more between waterings, give it"
     " more light and air, and make sure the pot drains. A sprinkle of cinnamon on the surface slows it. Repot "
     "in fresh mix if it keeps coming back."),
    (r"\bdrip (?:line|lines|tubing|system|irrigation)\b[^?]*\b(?:clog\w*|plugged|blocked)\b|\b(?:emitters?|drippers?)\b[^?]*\b(?:clog\w*|aren'?t dripping|not dripping|won'?t drip|stopped)\b",
     "A clogged drip line or emitters: open the end caps and flush the lines with the water on until it runs "
     "clear. Clean the filter at the spigot (a drip system needs a 150 to 200 mesh filter, and most clogs come "
     "from skipping it). Pull a clogged emitter and soak it in vinegar overnight (lime) or just replace it; "
     "they're cheap. Hard or well water leaves lime: a vinegar or citric acid flush once a season helps. Low "
     "pressure at the far end means the run is too long for the tubing."),
    (r"\bsoaker hoses?\b[^?]*\b(?:spray\w*|squirt\w*|spurt\w*|leak\w*|burst)\b",
     "A soaker hose spraying instead of seeping: the pressure is too high. Put a pressure reducer (about 10 to "
     "25 psi) at the spigot, or open the faucet only a quarter turn. A single jet is a split: cut it out and "
     "join with a hose mender. Bury it under mulch so any spray stays down, and keep runs under about 100 ft so"
     " the far end gets water."),
    (r"\b(?:garden )?hoses?\b[^?]*\b(?:keeps? kinking|kinks|kinked|kinking|tangl\w*)\b|\b(?:fix|stop|unkink)\w* (?:a |the |my )?kinked (?:garden )?hose\b",  # a kinked hose: sweep 499
     "A hose that keeps kinking: uncoil it fully in the sun so it relaxes, and store it on a reel or loosely "
     "looped, never wrapped tight around a hook. Cheap vinyl hoses kink most; a rubber or rubber blend hose, "
     "5/8 in, barely kinks at all. A spring or kink guard at the spigot end stops the commonest kink."),
    (r"\bsprinklers?\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:turn|rotat\w*|spin\w*|oscillat\w*|move)\b|\b(?:impact|oscillating|rotating) sprinkler\b[^?]*\bstuck\b",
     "A sprinkler that won't turn: low water pressure first (too many on at once, or a kinked hose). Then dirt:"
     " unscrew the nozzle and the filter screen at the inlet and rinse them. An impact sprinkler stuck: check "
     "the arm's spring tension and that the trip collars aren't pinched together; an oscillating one with a "
     "stuck arm usually has a gummed or broken gear, so a new one is cheaper than fixing it."),
    (r"\bsprinkler heads?\b[^?]*\b(?:broken|broke|cracked|snapped|geyser\w*|spraying everywhere|won'?t pop up|stuck)\b",
     "A broken sprinkler head: turn the zone off, dig around the head with a trowel, unscrew it from the riser "
     "and take it to the store to match it (pop-up height, spray or rotor, the same brand for that zone). Flush"
     " the line a few seconds with the head off, screw the new one on with plumber's tape, set its spray arc "
     "and distance, and backfill. A geyser with no head at all means the riser snapped too: replace it."),
    (r"\b(?:hose |water |irrigation |sprinkler )?timer\b[^?]*\b(?:isn'?t|won'?t|doesn'?t|not) (?:turn\w* (?:the water )?on|working|watering|com\w* on)\b",
     "A water timer that won't turn the water on: new batteries first (most failures), then check the clock, "
     "the start time, the run time and the days it's set for, and that the spigot is open all the way. A "
     "battery timer's valve can stick with grit: take it off and flush it. For a sprinkler controller, check "
     "rain delay or a rain sensor isn't stopping it, and run the zone manually to see if the valve answers."),
    (r"\b(?:sprinkler |irrigation )?valve\b[^?]*\bwon'?t (?:shut|turn|close) off\b|\bsprinkler\b[^?]*\b(?:won'?t (?:shut|turn) off|keeps running|stays on)\b",
     "A sprinkler valve that won't shut off: turn the water off at the irrigation shutoff or backflow valve. "
     "Grit under the valve's diaphragm is the usual cause: with the water off, unscrew the valve's top, rinse "
     "the diaphragm and the little ports, and reassemble. A torn diaphragm gets replaced. If it stops when you "
     "unplug the controller, the controller or its wiring is the fault, not the valve."),
    (r"\b(?:sprinkler |irrigation )?zone\b[^?]*\bwon'?t (?:come on|turn on|run|work)\b",
     "A sprinkler zone that won't come on: run it manually from the controller. A click at the valve with no "
     "water means a stuck diaphragm or a closed flow control: open the flow knob and clean the valve. No click:"
     " check the controller's terminal for that zone with a meter (about 24 to 28 V AC when on), then the wire "
     "and the valve's solenoid; a bad solenoid unscrews and is cheap. Other zones working rules out the water "
     "supply."),
    (r"\b(?:water|rain)\b[^?]*\b(?:pool\w*|puddl\w*|sitting|standing)\b[^?]*\braised beds?\b|\braised beds?\b[^?]*\b(?:pool\w*|puddl\w*|not draining|won'?t drain|waterlogged|soggy)\b",
     "Water pooling in raised beds: the soil is too fine or compacted, or the bed sits on hard clay. Mix in "
     "compost and coarse material (shredded bark, pine fines, or a little coarse sand with plenty of compost), "
     "never straight topsoil or clay. Break up the ground under the bed with a fork. Raise it higher, and leave"
     " gaps at the bottom of the sides so water can leave. Water less often and deeper."),
    (r"\bdrip tape\b[^?]*\b(?:split\w*|burst|torn|leak\w*|blew)\b",
     "Split drip tape: the pressure is too high (tape wants about 8 to 15 psi), so add a pressure regulator "
     "after the filter. Cut out the split and join with a tape coupler (a goof plug fixes a tiny hole). Keep "
     "tape out of the sun when you can (under mulch), lay it emitters up, and watch for mice and crows pecking "
     "it."),
    (r"\b(?:hose )?nozzle\b[^?]*\b(?:stuck|won'?t (?:come off|unscrew|turn))\b|\bhose reel\b[^?]*\b(?:leak\w*|drip\w*)\b",
     "A stuck hose nozzle or a leaky hose reel: a stuck nozzle comes off with a little penetrating oil and two "
     "pairs of pliers, one on each side (or hot water over the fitting). A reel leaks at its swivel or its "
     "leader hose: replace the O-ring or the washer at each connection, and if it's the swivel itself, a repair"
     " kit or a new reel. Fresh rubber washers in every coupling stop most hose leaks."),
    (r"\b(?:water )?pressure\b[^?]*\b(?:in|at|for) (?:the |my |our )?(?:garden|yard|hose|sprinklers?)\b[^?]*\blow\b|\blow (?:water )?pressure\b[^?]*\b(?:garden|hose|sprinklers?)\b",
     "Low water pressure in the garden: too many things on at once is the usual cause, so water one zone at a "
     "time. Check for a kinked hose, a clogged filter at the spigot, a pressure reducer set too low, or a "
     "spigot not fully open. A long, thin hose loses a lot: 5/8 or 3/4 in for long runs. On a well, the "
     "pressure switch setting (40 to 60 psi is common) caps it."),
    (r"\bseedlings?\b[^?]*\b(?:turning |are |going )?(?:yellow|pale)\b",
     "Seedlings turning yellow: once they have their first true leaves they've used up the seed's food, so feed them "
     "weekly with a fertilizer at quarter to half strength (seed starting mix has almost none). Lower leaves yellow "
     "and soggy mix means too much water: let the top dry between waterings and water from below. Pale and stretching "
     "means too little light. Old seed leaves (the first two) yellowing and dropping is normal."),
    (r"\b(?:mold|mould|white fuzz|fuzz)\b[^?]*\b(?:seed starting|seedlings?|seed trays?|potting (?:mix|soil)|soil)\b|\b(?:seed starting (?:mix|soil)|seed trays?|seedlings?)\b[^?]*\b(?:moldy|mouldy|white fuzz)\b",
     "White fuzz or mold on seed starting mix is too much moisture and too little air: it's on the surface, mostly "
     "harmless to the seedlings. Take the humidity dome off once they sprout, water from below and only when the top "
     "is dry, run a small fan on them for air, and scrape it off or sprinkle a little cinnamon. Stems pinching and "
     "falling over at the soil is damping off, a different thing: those seedlings won't recover."),
    (r"\bgreenhouse\b[^?]*\b(?:is |gets |getting )?(?:too hot|overheating|over ?heat\w*|cooking|roasting)\b",
     "A greenhouse getting too hot: most crops stop growing above about 85 to 90 F and are damaged near 100. Open the "
     "door and vents early on sunny days (even cold ones: a closed greenhouse heats fast), roll up the sides of a hoop"
     " house, run an exhaust fan with an intake at the other end, and put 30 to 50 percent shade cloth over it in "
     "summer. Water and damp the floor on hot days. Automatic vent openers need no power."),
    (r"\bgreenhouse\b[^?]*\b(?:is |gets |getting )?(?:too cold|freezing|froze)\b",
     "A greenhouse too cold at night: close it up an hour before sunset to hold the day's heat, add thermal mass (dark"
     " water barrels along the north wall), a second layer of plastic or bubble wrap, and row cover or frost cloth "
     "over the plants inside (each layer adds a few degrees). For heat, an electric heater with a thermostat on a GFCI"
     " outlet is safest. A propane or kerosene heater must be one made for greenhouses, vented, with a CO alarm."),
    (r"\bgreenhouse (?:fan|exhaust fan|vent fan|circulation fan)s?\b[^?]*\b(?:stopped|quit|isn'?t|is not|won'?t|not|died|broke)\b",
     "A greenhouse fan that stopped: open the door and vents now if it's sunny, since it can overheat in an hour. "
     "Check the breaker or GFCI, the thermostat setting (and that its probe isn't in the sun), then with the power "
     "off, whether the blade spins freely; a seized motor or a dead capacitor on a shutter fan is a common, cheap fix."
     " Clean dust and cobwebs off the shutters so they open."),
    (r"\bgreenhouse heaters?\b[^?]*\b(?:quit|stopped|died|isn'?t|is not|won'?t|not|went out|broke)\b",
     "A greenhouse heater that quit on a cold night: cover the plants with row cover or blankets, close everything up,"
     " and set jugs of hot water among them while you fix it. Electric: the breaker or GFCI, the thermostat, and the "
     "tip-over switch. Propane: the tank isn't empty or frozen, the pilot and thermocouple. Never run an unvented "
     "propane, kerosene or charcoal heater in a closed greenhouse you go into: carbon monoxide. Keep heaters clear of "
     "plastic and dry plants."),
    (r"\b(?:tomato|pepper|cabbage|broccoli)?\s?seedlings?\b[^?]*\b(?:purple|purplish)\b|\bpurple\b[^?]*\b(?:stems?|undersides?|leaves)\b[^?]*\bseedlings?\b",
     "Purple tomato seedlings (purple undersides and stems): usually too cold, around 55 F or below, which stops them "
     "taking up phosphorus. Keep them warmer (65 to 75 F), especially the roots, and feed them a balanced fertilizer "
     "at half strength. Once they're warm and fed, new leaves come in green. Some varieties are naturally purplish."),
    (r"\b(?:transplants?|seedlings?|starts)\b[^?]*\b(?:are |is )?(?:wilting|wilted|drooping|droopy|flopping)\b",
     "Transplants wilting after planting out is transplant shock: water them in well and keep the soil evenly moist "
     "(not soggy) for the first week, shade them with a sheet, a board or row cover for a couple of days in sun or "
     "wind, and plant on a cloudy afternoon next time. Harden them off over 7 to 10 days first. Most perk up in a few "
     "days; wilting at the soil line with a pinched stem is damping off or cutworms."),
    (r"\b(?:seedlings?|transplants?|starts|plants)\b[^?]*\b(?:got |are |is )?(?:sunburned|sunburnt|sun ?scald\w*|scorched|bleached|white patches)\b",
     "Seedlings sunburned (white or papery patches on the leaves) went into strong sun before they were hardened off. "
     "Burned leaves won't recover, but the plant grows new ones: keep them in light shade a few days, then harden them"
     " off properly, an hour or two of sun the first day and a little more each day over a week. Don't fertilize until"
     " they're growing again."),
    (r"\bgrow lights?\b[^?]*\b(?:too close|too near|burn\w*|bleach\w*)\b",
     "A grow light too close bleaches or burns leaves (pale, white or crispy tops). LED shop lights can sit 2 to 4 "
     "inches above seedlings, strong LED grow panels 12 to 24 inches (follow the label), fluorescent tubes 2 to 3. "
     "Hold your hand at leaf level: if it feels warm, raise it. Too far makes them leggy, so keep it just above them "
     "and raise it as they grow. 14 to 16 hours a day, with darkness at night."),
    (r"\bheat mats?\b[^?]*\b(?:too hot|overheat\w*|cooking|drying)\b|\bseedling (?:heat )?mats?\b[^?]*\btoo hot\b",
     "A heat mat too hot: put it on a thermostat controller with the probe in the soil, set for 75 to 80 F for most "
     "seeds (70 for lettuce and cool crops). Without one, set the tray on a board or folded towel over the mat. Take "
     "the tray off the mat once most seeds are up: warm roots and a dome together breed damping off and leggy "
     "seedlings. Never let a mat get wet or run under a dry, empty tray."),
    (r"\b(?:seed trays?|flats?|cells|seed starting (?:mix|soil)|seedlings?)\b[^?]*\b(?:drying out|dry out|dries out)\b",
     "Seed trays drying out too fast: until they sprout, keep a humidity dome or plastic wrap on and the mix evenly "
     "moist. After, water from below: set the tray in an inch of water for 20 minutes until the top darkens, then "
     "drain. Small cells dry fast under lights and a fan, so check daily, and pot up seedlings that have filled their "
     "cells. Pre-moisten the mix before filling trays; dry mix sheds water."),
    (r"\bcold frames?\b[^?]*\b(?:too hot|overheat\w*|cooking|roasting|hot inside)\b",
     "A cold frame overheats fast: on a sunny day it can pass 100 F even when it's 40 out. Prop the lid open a few "
     "inches when it's above about 45 F and sunny, wider as it warms, and close it in the afternoon to hold heat for "
     "the night. A cheap automatic vent opener (no power needed) does it for you. A thermometer inside tells you."),
    (r"\brow covers?\b[^?]*\b(?:blew off|blown off|blew away|keeps? blowing|won'?t stay)\b",
     "Row cover that blew off: put it back and weigh the edges down every few feet with sandbags, rocks, boards or "
     "soil, or hold it with landscape pins or clips on hoops. Leave some slack so the plants can grow and wind doesn't"
     " rip it. Check that nothing froze or got eaten while it was off."),
    (r"\bcuttings?\b[^?]*\b(?:aren'?t|are not|not|won'?t|didn'?t) (?:rooting|root|taking)\b|\bcuttings?\b[^?]*\b(?:rotting|rotted|wilting|died)\b",
     "Cuttings that aren't rooting: take them from fresh, non-flowering growth, 4 to 6 inches with the lower leaves "
     "off, dipped in rooting hormone, in a light mix (perlite and peat or coir), kept humid under a clear cover or bag"
     " but not soggy, with bright indirect light and bottom warmth (70 to 75 F). Most softwood cuttings root in 2 to 6"
     " weeks; hardwood ones take months. Rotting means too wet: more air and drier mix."),
    (r"\b(?:potting (?:soil|mix)|soil|peat|seed starting (?:mix|soil))\b[^?]*\b(?:hydrophobic|repels water|won'?t (?:absorb|take|soak up) water|water runs (?:off|through))\b",
     "Hydrophobic potting soil (water beads up or runs straight through): peat and dry mix shed water once dried out. "
     "Soak the pot in a tub of water for 30 minutes until bubbles stop, or water a little, wait, and water again. A "
     "drop of dish soap in a gallon of water helps it wet. Pre-moisten new mix before using it, and don't let pots dry"
     " out completely."),
    (r"\bhydropon\w*\b[^?]*\broots?\b[^?]*\b(?:brown|slimy|rotting|smell\w*)\b|\broots?\b[^?]*\b(?:brown|slimy)\b[^?]*\bhydropon\w*\b|\b(?:dwc|deep water culture|kratky)\b[^?]*\broots?\b[^?]*\b(?:brown|slimy)\b",
     "Brown, slimy hydroponic roots are root rot (often pythium): the water's too warm or low on oxygen. Keep the "
     "reservoir below about 70 F (shade it, add frozen water bottles), run an air pump and stone around the clock, "
     "change the solution, and clean the reservoir. Cut off mushy roots; white, firm new ones mean it's recovering. "
     "Brown roots that are firm can be just tea-colored nutrients."),
    (r"\bgreenhouse doors?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:close|shut|latch|stay (?:closed|shut))\b",
     "A greenhouse door that won't close: the frame has usually racked (wind, frost heave or snow), so check it's "
     "square with a level, tighten or add diagonal bracing, and adjust or shim the hinges. A sliding door: clean the "
     "track and check the rollers. Meanwhile tie it shut or prop a board across so wind can't catch it and tear the "
     "plastic."),
    (r"\bshade cloth\b[^?]*\b(?:ripped|torn|tore|has a hole|blew)\b",
     "Ripped shade cloth: knitted shade cloth won't run, so a patch of the same cloth zip-tied or sewn on with UV-"
     "rated thread holds; woven cloth frays, so hem or tape the edges first. Shade cloth tape or greenhouse repair "
     "tape works for small tears. Fasten it with clips or grommets every 2 to 3 feet so wind doesn't rip it again."),
    (r"\b(?:garden|beds?|raised beds?|plots?)\b[^?]*\b(?:ready|prep\w*)\b[^?]*\bspring\b|\bspring\b[^?]*\b(?:ready|prep\w*)\b[^?]*\b(?:garden|beds?)\b",
     "Getting garden beds ready in spring: wait until the soil crumbles when you squeeze a handful, since working it "
     "wet ruins its structure for the year. Pull back the mulch, cut down or turn in a cover crop 2 to 3 weeks before "
     "planting, pull the weeds, spread 1 to 2 inches of compost and loosen it with a fork rather than tilling deep. A "
     "soil test every few years says what lime or fertilizer it needs. Fix the edges and paths, set up the watering, "
     "and plan what goes where, moving each crop family away from last year's spot."),
    (r"\b(?:take|taking|remove|removing|pull|pulling|uncover)\b[^?]*\brow covers?\b|\brow covers?\b[^?]*\b(?:off|come off)\b",
     "Taking row covers off: cover kept on for frost comes off once your last frost has passed and the nights stay "
     "mild; take it off on a cloudy day so the plants don't scorch. On squash, cucumbers and melons, take it off when "
     "the first female flowers open (a tiny fruit behind the flower) so bees can pollinate. Insect cover on cabbage "
     "family, carrots or greens can stay all season since they don't need bees, but lift it on hot days: it runs "
     "warmer underneath and bolts lettuce and spinach."),
    (r"\b(?:uncover\w*|unmulch\w*|take (?:the )?(?:straw|mulch) off|remov\w* (?:the )?(?:straw|mulch))\b[^?]*\bstrawberr\w*\b"
     r"|\bstrawberr\w*\b[^?]*\b(?:uncover\w*|mulch off|straw off)\b",
     "Uncovering strawberries: pull the winter straw off when new leaves start growing under it and turn pale, "
     "usually in early spring as the soil thaws. Rake it into the paths rather than away: it keeps the berries clean "
     "later, and can go back over the plants on a frost night once they bloom, since frost kills open flowers (their "
     "centers turn black)."),
)

SUMMER_GARDEN = (  # a summer sweep (2026-12-13): a garden in drought, tomatoes in the heat, compost drying out; corn
    # not filled out, strawberries rotting, raspberry canes dying back, seeds that didn't come up (an eighth mixed sweep)
    (r"\bcorn\b[^?]*\b(?:didn'?t|doesn'?t|won'?t|not) fill(?:ed)?(?: out| in)?\b|\b(?:missing|gaps? in the) kernels\b|\bcorn\b[^?]*\bkernels?\b[^?]*\bmissing\b",
     "Corn ears that didn't fill out were poorly pollinated: each kernel needs its own silk to catch pollen falling "
     "from the tassels. Corn planted in a single long row gets little; plant blocks at least 4 rows wide. Heat over "
     "about 95 F or drought at tasseling also kills pollen, so water well then. For a small patch, shake the tassels "
     "over the silks in the morning a few days running. Empty tips can also mean too little nitrogen or water late."),
    (r"\bstrawberr(?:y|ies)\b[^?]*\b(?:rot\w*|moldy|mouldy|gray fuzz|grey fuzz|mushy)\b",
     "Strawberries rotting on the plant, usually gray mold (botrytis), worst in wet weather: pick every day and "
     "throw out any rotting berry (don't leave it in the bed), mulch with straw so fruit doesn't sit on wet soil, "
     "water the soil in the morning not the leaves, and thin the plants so air moves. Slugs leave holes, not fuzz: "
     "beer traps or a ring of grit. Move the bed every 3 or 4 years; old beds hold the disease."),
    (r"\braspberr(?:y|ies)\b[^?]*\b(?:dying|die back|dieback|dead canes|canes (?:are )?dying|wilting)\b",
     "Raspberry canes dying back: first, it may be normal. A cane fruits in its second year (a floricane) and then "
     "dies; cut those to the ground after harvest. Canes dying in their first year: cane blight or spur blight "
     "(purple-brown patches on the canes, often from pruning wounds; cut them out below the damage, thin for air, "
     "prune in dry weather), cane borers (a wilted tip with two rings of punctures: cut 6 in below), or wet roots "
     "(root rot: they want raised beds or well-drained soil)."),
    (r"\bseeds?\b[^?]*\b(?:didn'?t|did not|won'?t|aren'?t|are not|never) (?:come up|coming up|sprout\w*|germinat\w*|grow\w*)\b"
     r"|\bwhy (?:aren'?t|are not|won'?t|didn'?t|did not|haven'?t) (?:my |the |our )?seeds? (?:sprout\w*|germinat\w*|com\w* up)\b"  # sweep 563
     r"|\bseeds? (?:not|aren'?t) (?:sprout\w*|germinat\w*|coming up)\b",
     "Seeds that didn't come up, the usual causes: soil too cold (beans, squash and corn rot below about 60 F), too "
     "deep (plant about twice the seed's width), the soil dried out while they sprouted (keep it evenly moist), "
     "a crust they couldn't push through, old seed (do a paper towel test: 10 seeds rolled in a damp towel for a "
     "week), or something ate them (birds, mice, slugs, cutworms). Replant now; most of a season is still ahead."),
    (r"\b(?:garden|plants|crops|vegetables|beds)\b[^?]*\b(?:drought|dry spell|no rain)\b|\b(?:garden|beds|crops) (?:is|are) (?:too|so|bone) dry\b|\b(?:drought|dry spell)\b[^?]*\b(?:garden|plants|crops|vegetables)\b",
     "Keeping a garden alive in a drought: water deeply and less often (an inch or so at a time, once or twice a week, "
     "early in the morning) so roots go down, rather than a little every day. Soaker hoses or drip put it at the "
     "roots and lose far less than a sprinkler. Mulch 2 to 4 inches deep (straw, leaves, wood chips) to keep the soil "
     "cool and wet, pull weeds (they drink too), and shade cloth over greens on the worst afternoons. Put water where "
     "it pays: fruiting tomatoes, peppers, squash and young transplants first; established perennials and anything "
     "nearly done last. Save gray water from washing up for ornamentals, never on leafy crops you eat raw."),
    (r"\btomato\w*\b[^?]*\b(?:not|no|won'?t|aren'?t|isn'?t)\b[^?]*\b(?:set\w*|fruit\w*|producing)\b[^?]*\b(?:heat|hot)\b"
     r"|\b(?:heat|hot)\b[^?]*\btomato\w*\b[^?]*\b(?:not|no|won'?t)\b[^?]*\b(?:set\w*|fruit\w*)\b",
     "Tomatoes not setting fruit in the heat: above about 90 F by day or 75 F at night the pollen goes sterile and the "
     "flowers drop; it's the weather, not the plant. They start setting again when it cools. Meanwhile keep them "
     "evenly watered and mulched, shade cloth (30 to 40%) over them in the afternoon helps, go easy on nitrogen (it "
     "gives leaves, not fruit), and a gentle shake of the flowering stems mid-morning helps pollen fall. Next year, "
     "heat-set varieties and cherry tomatoes cope best."),
    (r"\bcompost\w*\b[^?]*\b(?:dry\w*|drying out|too dry)\b",
     "Compost drying out: it should feel like a wrung-out sponge; dry, it stops working. Water it as you turn it, "
     "wetting each layer, and add green, wet material (grass clippings, kitchen scraps, manure). Cover it with a tarp "
     "or old carpet, or move it to the shade, to keep the water in, and a pile at least 3 ft each way holds moisture "
     "better than a small one. In a dry climate a pit or a closed bin dries out far less than an open heap."),
)


FALL_GARDEN = (  # a fall sweep (2026-12-13): the garden into fall, spring bulbs, beans dried on the vine; a mixed sweep
    # (2026-12-14): a cover crop for clay, a compost bin from pallets, seeds kept over winter
    (r"\b(?:stor\w*|keep\w*|save)\b[^?]*\bseeds?\b[^?]*\b(?:winter|year|next year|long)\b|\bseeds?\b[^?]*\b(?:over|through) (?:the )?winter\b",
     "Keeping seeds over winter: cool, dark and dry, which matters most. Dry them well, then into paper envelopes "
     "inside a jar or tin with a packet of silica gel or a spoon of dry rice in a tissue, labeled with the kind and "
     "year. A cool closet works; the fridge is better in a sealed jar (let it warm before opening so no damp gets "
     "in); never a hot shed or a damp basement. Most keep 2 to 5 years (onion, parsnip and leek about 1 to 2; "
     "tomatoes and squash 4 to 6). Do a germination test on a damp paper towel before planting old ones."),
    (r"\bcover crops?\b[^?]*\bclay\b|\bclay\b[^?]*\bcover crops?\b",
     "Cover crops for clay soil: deep, strong roots break it up. Daikon or tillage radish drills down and rots in "
     "place over winter, leaving channels; cereal rye's mass of roots and straw add organic matter; crimson clover or "
     "hairy vetch add nitrogen. A mix of rye with radish and a clover is a good start. Sow in late summer to early "
     "fall, cut it down 2 to 3 weeks before planting in spring, and add compost each year as well."),
    (r"\bcompost\w*\b[^?]*\bpallets?\b|\bpallets?\b[^?]*\bcompost\w*\b",
     "A compost bin from pallets: four pallets stood on edge in a square, tied at the corners with wire, zip ties or "
     "screws, with the front one hinged or loose as a gate; two or three bins side by side let you turn from one into "
     "the next. Use pallets stamped HT (heat-treated), never MB (methyl bromide), and skip painted or stained ones. "
     "Each holds about a cubic yard, the size that heats up well."),
    (r"\b(?:garden|beds?)\b[^?]*\bready\b[^?]*\b(?:fall|autumn)\b|\b(?:fall|autumn)\b[^?]*\b(?:garden|beds?)\b[^?]*\bready\b",
     "Getting the garden ready for fall: about 6 to 10 weeks before your first frost, sow the cool crops that "
     "finish in the cold (spinach, lettuce, kale, radishes, turnips, peas, carrots) where summer crops are done. Pull "
     "spent and diseased plants (diseased ones in the trash, not the compost), keep picking what's still bearing, and "
     "have row cover or old sheets ready for the first frost nights. Sow a cover crop on beds you won't replant, and "
     "save seed from your best open-pollinated plants before they go."),
    (r"\b(?:tulips?|daffodils?|crocus\w*|hyacinths?|alliums?|spring[- ]flowering bulbs|spring bulbs)\b[^?]*\b(?:plant\w*|go in|put in)\b"
     r"|\b(?:plant\w*|put in)\b[^?]*\b(?:tulips?|daffodils?|crocus\w*|hyacinths?|spring[- ]flowering bulbs|spring bulbs)\b",
     "Spring bulbs (tulips, daffodils, crocus, hyacinths) go in in fall, once the soil has cooled below about 60 F "
     "and roughly 6 weeks before the ground freezes, so they root first. Plant them pointy end up, about three times "
     "as deep as the bulb is tall (6 to 8 inches for tulips and daffodils), in well-drained soil and sun, in clumps "
     "rather than rows. Water them in. Squirrels and voles eat tulips and crocus but leave daffodils alone; chicken "
     "wire over the bed keeps squirrels from digging them."),
    (r"\bdry\w*\b[^?]*\bbeans?\b[^?]*\b(?:on the vine|on the plant|vines?|plants?)\b|\bdry beans?\b[^?]*\b(?:harvest\w*|pick\w*|when)\b",
     "Drying beans on the vine: leave the pods on the plant until they're brown, dry and papery and the beans rattle "
     "inside, and a bean is too hard to dent with a fingernail. If rain or frost is coming first, pull the whole "
     "plants and hang them upside down somewhere airy and dry to finish. Shell them by hand, or in a sack you stomp "
     "on, then winnow the chaff in a breeze. Dry the shelled beans a week or two more, then freeze them for 2 to 3 "
     "days to kill any weevils before storing them airtight."),
)


SEEDLINGS_TWO = (  # a hundred-and-twenty-eighth mixed day (2026-12-17): seed starting and the greenhouse said as
    # they are; after the older tables, whose answers stand where they match
    (r"\b(?:fungus )?gnats\b[^?]*\b(?:seed ?trays?|seedlings?|starts|flats|pots|greenhouse|potting (?:soil|mix))\b|"
     r"\bfungus gnats\b",
     "Fungus gnats in seed trays: their larvae live in wet mix and can chew seedling roots. Let the top half inch dry "
     "between waterings and water from below, set yellow sticky cards just above the trays for the adults, and "
     "for the larvae water with BTI (mosquito bits soaked in the water) or a light layer of sand on top. A fan "
     "helps too."),
    (r"\bpeppers?\b[^?]*\b(?:won'?t|didn'?t|aren'?t|not) (?:germinat\w*|sprout\w*|come up|coming up)\b|"
     r"\bpepper seeds?\b[^?]*\b(?:slow|nothing|won'?t)\b|\bhow long\b[^?]*\bpeppers?(?: seeds?)?\b[^?]*\b(?:germinat\w*|sprout\w*|come up)\b",  # sweep 450
     "Peppers are slow and want heat: 80 to 85 F soil on a heat mat (a thermostat keeps it there), and then 7 to 14 "
     "days, hot peppers up to 3 weeks or more. Keep the mix moist, not wet, under a dome. Old seed (past 2 or 3 years) "
     "germinates poorly: test 10 in a damp paper towel in a bag on the mat. Cold soil is the usual reason nothing "
     "came up."),
    (r"\baphids?\b[^?]*\b(?:greenhouse|seedlings?|starts|indoors|grow (?:room|tent))\b|"
     r"\b(?:greenhouse|seedlings?|starts)\b[^?]*\baphids?\b",
     "Aphids in a greenhouse: they multiply fast with no rain or predators, so start now. Wipe or spray them off with "
     "water, then insecticidal soap on every leaf's underside every 5 to 7 days for a few weeks; cut off the worst "
     "shoots. Ladybugs or lacewing larvae (sold for greenhouses) work once it's closed up. Check new plants before "
     "they come in, and go easy on nitrogen: soft lush growth draws them."),
    (r"\bwhite ?fl(?:y|ies)\b",
     "Whiteflies: yellow sticky cards among the plants catch the adults and show how many there are; spray the leaves' "
     "undersides with insecticidal soap or neem every 5 to 7 days for three weeks to get each hatch; vacuum the "
     "adults off early in the morning when they're slow. In a greenhouse, Encarsia wasps control them for good. "
     "Throw out a badly infested plant rather than let it seed the rest."),
    (r"\b(?:starts|seedlings?|transplants|plants)\b[^?]*\b(?:too big for (?:their|the) (?:pots?|cells?|trays?)|outgrow\w*|"
     r"root ?bound|roots (?:coming out|out the bottom))\b",
     "Starts too big for their pots: pot them up into the next size (a 4-inch pot or a quart), tomatoes buried "
     "deeper up the stem (they root along it). Water them first, ease them out, and keep them out of strong sun a "
     "day. If it's nearly planting time, harden them off and plant out instead; a cooler spot and less water slows "
     "them a little meanwhile."),
    (r"\bgrow ?lights?\b[^?]*\b(?:too far|too high|how (?:far|close|high))\b|\bhow (?:far|close|high)\b[^?]*\bgrow ?lights?\b",
     "Grow lights: LED shop lights or grow lights 2 to 4 inches above the seedlings (fluorescent tubes the same; "
     "strong LED panels 12 to 18 in, by their maker), raised as the plants grow, on 14 to 16 hours a day on a timer. "
     "Too far and they stretch, leggy and pale; too close with a hot light and the tips bleach or crisp."),
    (r"^(?=[^?]*\bcucumbers?\b)(?=[^?]*\bgreenhouse\b)(?=[^?]*\b(?:won'?t|aren'?t|not|no) (?:set|setting|fruit\w*|making)\b)",
     "Greenhouse cucumbers not setting: no bees inside. Hand pollinate in the morning: pick a male flower (no tiny "
     "cucumber behind it), peel back its petals and brush it onto the center of each female flower (the one with the "
     "baby cucumber), or use a small brush. Or grow a parthenocarpic variety, which sets fruit without pollination. "
     "Above about 90 F the flowers drop either way: vent and shade."),
    (r"\b(?:lettuce|spinach|cilantro|arugula|greens)\b[^?]*\bbolt\w*\b[^?]*\bgreenhouse\b|"
     r"\bgreenhouse\b[^?]*\b(?:lettuce|spinach|cilantro|arugula|greens)\b[^?]*\bbolt\w*\b",
     "Greens bolting in the greenhouse: heat and long days set them off, and a greenhouse runs warm. Pull the bolted "
     "ones (the leaves turn bitter); grow greens there in the cool months, and in spring vent hard, add 30 to 40% "
     "shade cloth, keep them watered, and sow bolt-resistant kinds (summer crisp and romaine lettuce). Sow a little "
     "every two weeks so there's always young ones."),
    (r"\bonion (?:seedlings?|starts|sprouts)\b[^?]*\b(?:falling over|flopp\w*|fall over|lying down|bend\w*)\b",
     "Onion seedlings flopping over is normal: their thin grassy tops can't stand tall. Trim them back to 3 or 4 "
     "inches with scissors every few weeks (the trimmings are good to eat); it makes sturdier plants with thicker "
     "necks. Pinched, dark stems at the soil line, though, is damping off: more air and less water."),
    (r"\b(?:seedlings?|starts)\b[^?]*\b(?:growing (?:so |really |too )?slow\w*|not growing|stunted|haven'?t grown)\b",
     "Seedlings growing slowly: usually cold (most want 65 to 75 F air, peppers and tomatoes warmer), too little "
     "light (14 to 16 hours, lights 2 to 4 in above), or hungry once their true leaves are out (a half-strength "
     "fertilizer every week or two: plain seed starting mix has almost no food). Soggy mix stunts roots too; let it "
     "dry a little between waterings."),
    (r"\bgreenhouse (?:floor|path)\b[^?]*\b(?:mud\w*|wet|puddl\w*|soggy)\b",
     "A muddy greenhouse floor: lay landscape fabric and 3 to 4 inches of gravel or wood chips on the paths (pavers or "
     "bricks on sand for a firmer walk), keep water from running in under the walls with a ditch or gutter outside, "
     "and fix drips from the roof and hoses. Some damp floor in summer helps humidity; in winter it breeds mold, so "
     "keep it drier and move the air."),
    (r"\b(?:potting soil|potting mix|seed starting mix|seed mix|soil in (?:the|my) (?:trays?|pots))\b[^?]*\b(?:crust\w*|"
     r"hard (?:on|on top)|caked|won'?t (?:soak|take) (?:up )?water)\b",
     "Crusty potting mix: it dried out, or overhead watering packed the top, and seedlings struggle to push through. "
     "Break it gently with a fork, water from below (set the tray in an inch of water 20 minutes), and keep it from "
     "drying out. A thin top layer of vermiculite over newly sown seeds keeps it from crusting. Mix that sheds water "
     "has gone dry: soak it from below until it's dark all through."),
    (r"\b(?:my |the )?seeds?\b[^?]*\b(?:rotted|rotting|rot|went moldy|moldy)\b",
     "Seeds that rot before sprouting sat too cold and too wet: in cold soil they take up water but can't grow, and "
     "fungi move in. Start them warmer (a heat mat for most, 70 to 85 F), keep the mix moist but not soggy, use fresh "
     "sterile seed starting mix and clean trays, and sow at the depth on the packet. Big seeds outdoors (beans, corn, "
     "squash) wait until the soil is past about 60 F."),
)



def _seedling(start: str) -> str:
    """Pure logic. The `SEEDLINGS_TWO`, `SPRING_GARDEN` or `INDOOR_TWO` answer that starts with `start`, so a later row
    says it without a copy."""
    return next(answer for _, answer in SEEDLINGS_TWO + SPRING_GARDEN + INDOOR_TWO
                if isinstance(answer, str) and answer.startswith(start))


_STARTS = r"\b(?:seedlings?|seedling's|starts|transplants|seed ?trays?|flats|soil blocks|seed starting mix)\b"

SEEDLINGS_THREE = (  # a hundred-and-sixtieth mixed day (2026-12-17): seed starting said as it is; checked first of all, each
    # sweep 383: planning the garden in January (each went to the model)
    # sweep 403: seed starting indoors (each went to the model)
    (r"\b(?:need|use|want)\b[^?]*\b(?:a )?(?:heat|heating|seedling) mats?\b|\bheat mats?\b[^?]*\b(?:need|worth|for seeds?)\b|"
     r"\bhow (?:warm|hot)\b[^?]*\b(?:seed[- ]starting (?:mix|soil)|seed trays?|germinat\w*)\b|"
     r"\b(?:temperature|temp)\b[^?]*\b(?:to germinate|for germinat\w*|seed[- ]starting mix)\b",  # how warm: sweep 510
     "A heat mat: worth it for warm-weather crops started in a cool room. Peppers, tomatoes, eggplant and melons "
     "sprout fastest at 75 to 85 F soil, and peppers can sit for weeks in a cold room. Lettuce, onions, brassicas and "
     "most flowers don't need one. Use it with a thermostat if you can, and take the tray off as soon as most have "
     "sprouted, or they stretch and dry out."),
    (r"^(?![^?]*\b(?:make|making|homemade|mold\w*|fuzz\w*|white)\b)[^?]*\b(?:what|which|best)\b[^?]*\b(?:soil|mix|potting)\b"
     r"[^?]*\b(?:seed[- ]?start\w*|starting seeds)\b",
     "Seed-starting soil: a fine, light, sterile seed-starting mix (peat or coir with vermiculite or perlite), "
     "moistened before you fill the cells. Not garden soil, which packs down and carries the fungus that causes damping "
     "off, and not regular potting mix with chunks and slow-release fertilizer. Home mix: equal parts coir or peat, "
     "vermiculite and sifted compost. Feed seedlings at half strength once they have true leaves."),
    (r"\b(?:thin|thinning)\b[^?]*\bseedlings?\b|\bseedlings?\b[^?]*\bthin\w*\b",
     "Thinning seedlings: yes, to one per cell or to the spacing on the packet, once they have their first true "
     "leaves. Snip the extras at the soil line with small scissors instead of pulling, so the roots of the one you "
     "keep aren't torn. Keep the strongest. Crowded seedlings stay weak and leggy, and grow into stunted plants. The "
     "thinnings of greens, beets and radishes are good to eat."),
    (r"\b(?:start|grow|plant|sow)\w*\b[^?]*\bonions?\b[^?]*\bfrom seeds?\b|\bonion seeds?\b[^?]*\b(?:start|indoors|when)\b",
     "Onions from seed: yes, and you get far more varieties than as sets. Sow indoors 10 to 12 weeks before your "
     "last frost, thickly in a tray, 1/4 in deep. Give them grow lights 14 to 16 hours, and trim the tops to about "
     "4 in whenever they flop, which thickens them. Harden off and plant out 2 to 4 weeks before the last frost, 4 "
     "to 6 in apart. Pick a long-day variety in the north, short-day in the south."),
    (r"^(?![^?]*\b(?:how (?:far|high|close|long|many hours)|height|distance|hours)\b)(?:[^?]*\b(?:do|does|should)\b[^?]*\b(?:need|use|get)\b[^?]*"
     r"\b(?:grow ?lights?|shop lights?|a light)\b[^?]*\bseedlings?\b|[^?]*\bseedlings?\b[^?]*\bneed\b[^?]*\b(?:grow ?lights?|a light)\b|[^?]*"
     r"\bwindow\b[^?]*\b(?:enough|instead)\b[^?]*\bseedlings?\b)",  # its height or hours: the older rows
     "Seedlings and light: a sunny window is rarely enough in late winter (they stretch and flop), so a light helps "
     "a lot. Plain LED shop lights work as well as costly grow lights: hang them 2 to 4 inches above the leaves, "
     "raise them as they grow, and run them 14 to 16 hours a day on a timer. Leggy, pale seedlings mean too little "
     "light or the light too high."),
    (r"\b(?:seed.?starting|potting|starting) (?:mix|soil|medium)\b[^?]*\b(?:make|recipe|diy|homemade)\b|\b(?:make|recipe|diy|homemade)\b[^?]*"
     r"\bseed.?starting (?:mix|soil|medium)\b",
     "Homemade seed-starting mix: 1 part peat moss or coco coir, 1 part perlite or vermiculite, and 1 part finished "
     "compost sifted fine (or leave the compost out for a sterile mix, then feed the seedlings once they have true "
     "leaves). Moisten it until it's like a wrung-out sponge before filling the cells. Never plain garden soil: it "
     "packs down and carries damping-off."),
    (r"\b(?:what|which) (?:vegetables?|seeds?|plants?|crops?)? ?(?:can|should|do) (?:i|we) (?:start|plant|sow)\w*\b[^?]*\b(?:january|in jan)\b|"
     r"\b(?:start|plant|sow)\w*\b[^?]*\b(?:in )?january\b",
     "Starting in January: indoors, onions and leeks from seed (they're slow, 10 to 12 weeks before transplant), "
     "celery, and in the South peppers and eggplant late in the month. Outdoors, in mild areas, garlic is already in "
     "and peas can go in where the ground works; elsewhere, it's the month to order seeds, check old ones for "
     "germination, and plan the beds. Tell me your last frost date and I'll work out each crop's start."),
    (r"\bhow (?:do|should|can) (?:i|we) plan (?:my |the |our |a )?garden\b|\bwhat (?:should|do) (?:i|we) (?:plant|grow) (?:this|next) year\b|\bplan\w* "
     r"(?:my |the |our )?garden\b",
     "Planning the garden: list what you actually eat and how much (\"how much garden do I need\" works it out), "
     "then check last year's beds so no family follows itself (\"plan my crop rotation\"). Put tall crops on the "
     "north side, give tomatoes, peppers and squash the sunniest beds, and count back from your last frost for each "
     "crop's seed starting (\"when do I start tomatoes\"). Order seeds early: the popular ones sell out."),
    # row narrow (flopping onion seedlings aren't transplant shock, a cold frame too cold isn't how to build one)
    (_STARTS + r"[^?]*\b(?:fell over|falling over|keel\w* over|collaps\w*|pinched|thin and dark) (?:at|near|by) (?:the )?"
     r"(?:soil|base|stem|soil line)\b|\bdamping[- ]off\b|\bseedlings?\b[^?]*\bfell over and died\b",
     "Seedlings falling over at the soil line, the stem pinched thin and dark: damping off, a fungus in wet, cool, "
     "still conditions. The ones down won't recover. Save the rest: let the mix dry a little between waterings and "
     "water from below, run a small fan for air, keep them warmer (70 F), and thin crowded ones. A dusting of "
     "cinnamon on the surface helps. Next time: fresh sterile seed mix, clean trays, and don't cover the seeds too "
     "deep or keep a dome on after they're up."),
    (r"\bonion (?:seedlings?|starts|sprouts)\b[^?]*\b(?:falling over|flopp\w*|fall over|lying down|bend\w*)\b",
     _seedling("Onion seedlings flopping over is normal")),
    (r"^(?![^?]*\bfungus gnats\b)(?:[^?]*\bgnats\b[^?]*" + _STARTS + r"|[^?]*" + _STARTS + r"[^?]*\bgnats\b)",  # "fungus
     # gnats" keeps its older answer (sweeps 49 and 92)
     _seedling("Fungus gnats in seed trays")),
    (_STARTS + r"[^?]*\b(?:mold|mould|fuzz|fuzzy)\b",
     _seedling("White fuzz or mold on seed starting mix")),
    (r"\b(?:cucumber|squash|melon|pumpkin|zucchini) (?:seedlings?|starts|transplants)\b[^?]*\b(?:curl\w*|cupp\w*|twist\w*)\b",
     "Cucumber or squash seedlings with curled leaves: most often cold (they sulk below about 60 F nights) or "
     "the shock of moving out; also aphids under the leaves (look) or overwatering. Keep them warm, wait to plant "
     "out until nights stay above 55 F, cover them with row cover the first week, and water only when the top inch "
     "is dry. New leaves coming in flat means it's passed."),
    (r"\bsoil blocks?\b[^?]*\b(?:dry\w*|crumbl\w*|falling apart)\b",
     "Soil blocks drying out: they dry fast from every side, so water from below: set the tray in a half inch of "
     "water for 10 to 15 minutes, then pour off the rest. Pack them in tight so they touch, cover them with a dome "
     "until the seeds sprout, and mist the tops. Blocks that crumble need a wetter, peat- or coir-heavy mix, mixed "
     "to the feel of wet chocolate cake and pressed firm."),
    (r"\b(?:transplants|seedlings?|starts|plants)\b[^?]*\b(?:got frost\w*|got frozen|froze|frost ?bitten|frost ?damaged)\b",
     "Frosted transplants: wait a day or two before deciding. Leaves gone dark, limp and translucent are dead, but "
     "the plant may live if the stem and growing tip are firm and green: snip off the dead leaves. Tomatoes, "
     "peppers, squash and basil usually don't come back from a hard frost; replant. Cabbage family, onions, lettuce "
     "and peas shrug off a light one. Watch the forecast and cover them with a sheet or buckets on frosty nights."),
    (r"\b(?:cold ?frame|hoop ?house|low tunnel)\b[^?]*\b(?:too cold|freezing|froze|not warm)\b",
     "A cold frame too cold at night: close it before sunset to trap the day's heat, bank soil, straw bales or leaves "
     "around the outside, and lay an old blanket or a tarp over the glass on the coldest nights. Jugs of water "
     "inside soak up the sun and give heat back at night; a second layer of plastic or row cover over the plants "
     "adds several degrees. Cold-hardy crops only (greens, onions, cabbage family) until spring warms up."),
    (r"\bhardening(?: them)? off\b[^?]*\b(?:went bad|went wrong|failed|didn'?t work|killed|burned|wilted)\b",
     "Hardening off gone wrong (leaves bleached white or burned, plants wilted): they got too much sun or wind too "
     "soon. Move them back into shade and let them recover a few days; new leaves will come in fine, the burned ones "
     "won't green up. Then start over slowly: an hour of morning sun the first day in a sheltered spot, adding an "
     "hour or two a day over 7 to 10 days, back in at night while it's below 50 F."),
    (_STARTS + r"[^?]*\b(?:brown|crispy|burnt|burned) (?:edges|tips|leaf edges)\b|\b(?:brown|crispy) (?:edges|tips)\b[^?]*" + _STARTS,
     "Seedlings with brown, crispy leaf edges: too much fertilizer (salts burn the edges: flush the pots with plain "
     "water and feed at quarter strength), drying out between waterings, or a light too close or a heat mat too "
     "hot. Water from below when the top is dry, and keep LED lights 2 to 4 in above. The damaged leaves stay brown; "
     "watch the new ones."),
)


def grow_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The growing guidance or trouble his words ask about (`SEEDLINGS_THREE`, seed starting said as it
    is, first of all: a heat mat, seed-starting soil, thinning and onions from seed (sweep 403); damping off, flopping onion seedlings, gnats and mold in trays, curled cucumber seedlings, soil
    blocks drying, frosted transplants, a cold frame too cold, hardening off gone wrong, brown edges: sweep 160;
    `SEEDLINGS_TWO`, seed starting and the greenhouse
    said as they are: gnats, slow peppers, aphids and whiteflies, starts too big, grow light height, cucumbers not
    setting, greens bolting, flopping onion seedlings, slow seedlings, a muddy floor, crusty mix and rotted seeds: sweep
    128, after `INDOOR_TWO` so the older rows' fuller answers stand; `SPRING_GARDEN`, beds in spring, row covers
    off and strawberries uncovered, greenhouse and seed-starting troubles said as they are, `SUMMER_GARDEN`, drought, tomatoes in the heat and dry compost, and `FALL_GARDEN`, the garden into fall, spring bulbs,
    beans dried on the vine, a cover crop for clay, a pallet compost bin and seeds kept over winter, first; `BERRIES`, a berry patch's questions, next;
    `WATERING`, watering the garden, next; `SOIL_BASICS`, compost and soil
    basics, next;
    then `HERB_GARDEN`, the kitchen and medicinal herbs,
    first, after `GARDEN_SEASON` (dividing perennials, manure's timing); `COVER`, under cover and the season's ends,
    then `SOIL`, compost and soil, then `INDOOR_HOW`,
    then `GARDEN_HOW`, then `INDOOR_TWO`, a second houseplant sweep's gaps, then `RULES`, the first that matches; a row with
    no answer stops, leaving the words to the model), or None; never for a business, money, livestock, pots or onion
    sets (`_NOT_GROWING`), and a "how do I grow" naming two crops is the model's (each its own), unless asked together
    (the companions' rows and potatoes beside tomatoes, sweep 337, checked first)."""
    said = str(words or "")
    for pattern, answer in SEEDLINGS_THREE + SPRING_GARDEN + SUMMER_GARDEN + FALL_GARDEN + BERRIES + WATERING + SOIL_BASICS + GARDEN_SEASON + HERB_GARDEN + COVER + SOIL + INDOOR_HOW + GARDEN_HOW + INDOOR_TWO + SEEDLINGS_TWO:  # compost and soil basics first (2026-12-13), the herb garden (2026-12-12), compost and soil, indoors, a second garden sweep's rows
        if re.search(pattern, said, re.I):
            return answer
    if _NOT_GROWING.search(said):
        return None
    if re.search(r"\btogether\b", said, re.I):  # "potatoes and tomatoes together": the companions' answers first (the
        for pattern, answer in RULES[-3:]:  # potatoes-beside-tomatoes row, sweep 337, then the two companion rows)
            if re.search(pattern, said, re.I):
                return answer
    if re.search(_GROW, said, re.I) and len({m.lower() for m in re.findall(_CROPS, said, re.I)}) > 1:
        return None
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_crop_growing_actions(registry) -> None:
    """Registers grow_rule (the Knowledge app's, in its project_plans domain): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="grow_rule", domain="project_plans",
        description="How to grow a crop (potatoes, tomatoes, peppers, carrots, onions from seed, strawberries, "
                    "blueberries and their pH, raspberries, asparagus) and common troubles (forked carrots, peppers "
                    "not setting, squash flowers falling, leggy seedlings), companions and tomatoes' bad neighbors.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: grow_rule(c, str(a.get("question") or "")) or (
            "Which crop? I know potatoes, tomatoes, peppers, carrots, onions, strawberries, blueberries, raspberries "
            "and asparagus, and the common troubles."),
        prompt_arg="question", trigger_phrases=("how do i grow", "companion plant", "leggy seedlings")))
