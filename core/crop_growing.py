"""
core.crop_growing
===================

How to grow the homestead's crops, one by one, and the common troubles, in code (a growing sweep, 2026-12-02: each
went to the model). `grow_rule` answers by what his words ask (`RULES`, each needing its crop): how to grow potatoes,
tomatoes, peppers, lettuce, beans, corn, zucchini, melons, pumpkins and squash, cucumbers, basil and herbs, kale,
broccoli, spinach, peas, beets, radishes and sunflowers (a planting sweep, 2026-12-11), carrots, onions from seed, strawberries, blueberries (and their pH), raspberries and asparagus (and
when to cut it); why carrots fork, peppers won't set, squash flowers fall and seedlings go leggy; and what grows well
together and what to keep from tomatoes; and (a sweep, 2026-12-02) a tomato's water and feeding; and (a garden
sweep, 2026-12-10, the first rows, with no crop named) watering the garden, faster compost, store-bought seed
potatoes, starting a raised bed and what grows in shade; and (a second garden sweep, 2026-12-11, `GARDEN_HOW`, checked first)
seed depth, saving and testing seed, pruning tomatoes and suckers, trellising, fertilizing and N-P-K (a planting
sweep, 2026-12-11, the first rows), companion planting, good neighbors, tomato blight, bitter cucumbers, hardening off, filling a raised bed, clay soil,
acid soil, how much compost, leaf mold, chicken manure, potatoes in a bucket, garlic, sweet potatoes, a longer season,
a cold frame, winter crops, mulch, drip irrigation and weeds.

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
    (r"\bhow (?:often|much)\b[^?]*\bwater\b[^?]*\b(?:vegetable )?garden\b",
     "A vegetable garden wants about an inch of water a week, rain included (a rain gauge or a tuna can in the bed "
     "measures it), more in hot, windy weather or sandy soil. Water deeply 2 or 3 times a week rather than a little "
     "every day, so the roots go down, at the base and in the morning so the leaves dry. Push a finger in: dry 2 in "
     "down means water. Mulch holds it; seedlings and new transplants need a little every day until they're rooted."),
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
     "flowers the first two years. Net them against birds. Full crops from year 4 to 6, for decades."),
    (_GROW + r"[^?]*\b(?:raspberr\w*|blackberr\w*)\b",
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
    (r"\b(?:aren'?t|not|won'?t)\b[^?]*\bpeppers?\b[^?]*\b(?:producing|setting|fruiting)\b|\bpeppers?\b[^?]*\b(?:not producing|no peppers|won'?t (?:set|produce|fruit|flower)|not (?:setting|fruiting)|"
     r"aren'?t (?:producing|setting|fruiting)|(?:flowers?|blossoms?) (?:fall|drop)\w*|dropping (?:flowers|blossoms))\b",
     "Peppers not setting fruit: heat (they drop blossoms above about 90 F days or 75 F nights) or cold under 60 F "
     "nights, too much nitrogen (all leaves), uneven water, or too little sun. Wait out a heat wave (they set again when "
     "it cools), water deeply and evenly, mulch, and feed with something lower in nitrogen. A gentle shake of the "
     "plants at midday helps pollination."),
    (r"\b(?:squash|zucchini|cucumbers?|pumpkins?|melons?)\b[^?]*\b(?:flowers?|blossoms?)\b[^?]*\b(?:fall\w*|drop\w*|"
     r"wither\w*)\b|\b(?:squash|zucchini|cucumbers?|pumpkins?)\b[^?]*\b(?:not (?:setting|producing)|no fruit|fruit (?:rots|"
     r"shrivels|falls off))\b",
     "Squash flowers falling is normal at first: the first ones are male (no tiny fruit behind the flower), and they "
     "drop after a day. If female flowers (with a tiny squash behind them) wither too, they weren't pollinated: few bees, "
     "rain or heat. Hand-pollinate in the morning: pick a male flower, peel its petals and dab its pollen onto the "
     "female's center. Plant flowers nearby for bees and skip insecticides while they bloom."),
    (r"\b(?:seedlings?|starts|transplants)\b[^?]*\b(?:leggy|stretch\w*|tall and thin|spindly|floppy)\b|\bleggy\b",
     "Leggy seedlings want more light: a shop light or LED grow light 2 to 4 in above them, on 14 to 16 hours a day, "
     "raised as they grow (a sunny window isn't enough). Keep it cooler (60 to 70 F once they're up), brush your hand "
     "across them daily or run a fan to make them sturdy, and don't start them too early. Bury leggy tomatoes deeper at "
     "transplant; other leggy ones can be potted up a little deeper."),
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
GARDEN_HOW = (
    # a planting sweep (2026-12-11), no crop needed
    (r"\bhow deep (?:do|should|to) (?:i |you )?(?:plant|sow|put) (?:the )?seeds?\b|\bseed (?:planting )?depth\b",
     "How deep to plant seeds: about 2 to 3 times the seed's width. Tiny seeds (lettuce, carrots, many flowers) just "
     "pressed onto the surface or barely covered; medium (beets, spinach, tomatoes) 1/4 to 1/2 in; big ones (beans, "
     "peas, corn, squash) about 1 in. The packet says it. Firm the soil over them and keep it moist until they're up."),
    (r"\b(?:save|saving|collect\w*|keep\w*)\b (?:my )?(?:own )?(?:garden |vegetable |tomato |bean |flower )?seeds?\b",
     "Saving seed: from open-pollinated or heirloom plants (hybrids, F1 on the packet, don't come true). The easy ones: "
     "beans, peas, lettuce and tomatoes (they mostly self-pollinate). Let the best plants' pods dry on the vine; scoop "
     "tomato seeds with their gel into a jar of water for 3 days to ferment, then rinse and dry. Squash, corn and "
     "cucumbers cross with others nearby. Dry the seed fully, label it, and store it cool, dark and dry, a sealed jar "
     "in the fridge best."),
    (r"\b(?:test|check)\w*\b (?:old )?seeds? (?:for )?germinat\w*\b|\bgermination test\b|\b(?:are|is) my (?:old )?seeds? "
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
    (r"\bmulch\w*\b[^?]*\b(?:garden|beds?|vegetables?|plants)\b|\bhow (?:do|should) (?:i|we) mulch\b",
     "Mulching the garden: once the soil warms in spring (early mulch keeps it cold), weed and water, then spread 2 to 4 inches of straw (not hay, which carries seed), shredded leaves, or thin layers of grass clippings from untreated lawns, kept an inch or two off the stems; wood chips for paths and perennials. It holds water, smothers weeds, keeps the soil cool and feeds it as it rots. Cardboard underneath smothers stubborn weeds."),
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


def grow_rule(context, words: str = "") -> Optional[str]:
    """Pure logic. The growing guidance or trouble his words ask about (`GARDEN_HOW` first, then `RULES`, the first that matches; a row with
    no answer stops, leaving the words to the model), or None; never for a business, money, livestock, pots or onion
    sets (`_NOT_GROWING`), and a "how do I grow" naming two crops is the model's (each its own), unless asked together
    (the companions' rows, checked first)."""
    said = str(words or "")
    for pattern, answer in GARDEN_HOW:  # a second garden sweep's rows first (2026-12-11)
        if re.search(pattern, said, re.I):
            return answer
    if _NOT_GROWING.search(said):
        return None
    if re.search(r"\btogether\b", said, re.I):  # "potatoes and tomatoes together": the companions' answer first
        for pattern, answer in RULES[-2:]:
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
