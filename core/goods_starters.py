"""
core.goods_starters
=====================

Starter recipes for homestead goods (DEC-0037): a cutting board, a
planter, spice and herb blends, mixes in a jar, eggs, microgreens and
plant starts, to copy into Workshop → Recipes and change to your own.
Since 2026-12-09 (Zac: "all things should have crafting recipes and
material lists"), also carving and whittling (spoons, spreaders,
ornaments, a kitchen set), goods from the land (scented pine cones,
fatwood, pine needle baskets), garden goods (paper-roll starts, printed
plant tags, concrete planters) and fantasy and festival goods (wands,
staves, totems, grimoires, wood rings, pendants, selfbows, arrows).
Every one has a material list, so finishing its build uses its materials
from the Workshop's Materials (core/craft_actions.py).
Generic on purpose: no prices (yours to set), quantities a common
starting point, allergens from the usual ingredients (check your own
ingredients' labels). Baking recipes are in grams so labels can order
the ingredients by weight.

`craft_recipe.starter` (an action, core/goods_actions.py) adds one.
"""

from __future__ import annotations

STARTERS: tuple[dict, ...] = (
    # ---------------------------------------------------------------- wood goods
    {"id": "cutting_board", "group": "Wood goods", "name": "Cutting board", "category": "wood goods",
     "makes": 2, "makes_unit": "boards", "est_hours": 3,
     "materials": "1 board Hardwood 1x8 4ft\n2 oz Food-safe mineral oil\n1 oz Beeswax\n2 sheets Sandpaper",
     "cut_list": "2 @ 16 in x 7.25 in", "tools": "Miter saw, router (round-over bit), random orbit sander",
     "steps": "Cut to length\nRound over the edges\nSand 80 → 120 → 220\nRaise the grain, sand again\nOil, let soak, wax",
     "notes": "Set your price. Hardwood with a closed grain (maple, cherry, walnut) for food contact."},
    {"id": "bread_board", "group": "Wood goods", "name": "Bread board with handle", "category": "wood goods",
     "makes": 2, "makes_unit": "boards", "est_hours": 3,
     "materials": "1 board Hardwood 1x10 4ft\n2 oz Food-safe mineral oil\n1 oz Beeswax\n2 sheets Sandpaper",
     "tools": "Jigsaw or bandsaw, drill (hanging hole), sander",
     "steps": "Trace the shape\nCut it out\nDrill the hanging hole\nSand 80 → 220\nOil and wax",
     "notes": "Set your price. Sells well next to the bread."},
    {"id": "planter_box", "group": "Wood goods", "name": "Cedar planter box", "category": "wood goods",
     "makes": 1, "makes_unit": "planters", "est_hours": 2,
     "materials": "3 board Cedar fence picket 6ft\n1 board 2x2 8ft\n40 pcs Exterior screws 1-1/4in",
     "cut_list": "Sides: 8 @ 24 in · Ends: 8 @ 10.5 in · Bottom: 3 @ 22.5 in · Corners: 4 @ 10 in",
     "tools": "Miter saw, drill/driver", "steps": "Cut the pieces\nBuild the ends on the corner posts\nAdd the sides\nAdd the bottom slats",
     "notes": "Set your price."},
    {"id": "birdhouse", "group": "Wood goods", "name": "Birdhouse", "category": "wood goods",
     "makes": 4, "makes_unit": "birdhouses", "est_hours": 3,
     "materials": "2 board Cedar 1x6 6ft\n80 pcs Exterior screws 1-1/4in",
     "tools": "Miter saw, drill, 1-1/2 in hole saw", "steps": "Cut the pieces\nDrill the entry holes\nAssemble\nHinge one side to clean out",
     "notes": "Set your price. The entry-hole size decides which birds move in."},
    {"id": "wood_sign", "group": "Wood goods", "name": "Wooden sign", "category": "wood goods",
     "makes": 1, "makes_unit": "signs", "est_hours": 2,
     "materials": "1 board Pine 1x10 4ft\n4 oz Stain\n2 oz Paint\n1 pcs Sawtooth hanger",
     "steps": "Cut and sand\nStain\nLay out the words\nPaint or burn the letters\nSeal",
     "notes": "Set your price. Custom names: take an order (Orders & Quotes)."},
    # ---------------------------------------------------------------- seasonings and dry goods
    {"id": "taco_seasoning", "group": "Seasonings & dry goods", "name": "Taco seasoning", "category": "seasoning",
     "makes": 6, "makes_unit": "jars", "net_amount": "2.5 oz", "shelf_days": 0,
     "materials": "160 g Chili powder\n80 g Ground cumin\n60 g Salt\n40 g Paprika\n30 g Garlic powder\n30 g Onion powder\n"
                  "15 g Dried oregano\n6 Spice jar 4oz",
     "steps": "Weigh everything\nMix well\nFill the jars\nLabel", "notes": "Set your price. Keeps; best within a year."},
    {"id": "herb_blend", "group": "Seasonings & dry goods", "name": "Italian herb blend", "category": "seasoning",
     "makes": 6, "makes_unit": "jars", "net_amount": "1 oz",
     "materials": "60 g Dried basil\n50 g Dried oregano\n30 g Dried thyme\n20 g Dried rosemary\n6 Spice jar 4oz",
     "steps": "Crumble the dried herbs\nMix\nFill the jars\nLabel",
     "notes": "Set your price. Grow and dry the herbs yourself: harvest them from the Grow Lab into Materials."},
    {"id": "tea_blend", "group": "Seasonings & dry goods", "name": "Chamomile mint tea", "category": "tea",
     "makes": 6, "makes_unit": "jars", "net_amount": "1 oz",
     "materials": "100 g Dried chamomile\n60 g Dried peppermint\n6 Spice jar 4oz",
     "steps": "Mix gently (don't crush the flowers)\nFill the jars\nLabel", "notes": "Set your price."},
    {"id": "cookie_mix_jar", "group": "Seasonings & dry goods", "name": "Cookie mix in a jar", "category": "mix",
     "makes": 4, "makes_unit": "jars", "net_amount": "1 qt jar",
     "allergens": "Contains: wheat, milk, soy",
     "materials": "1000 g All-purpose flour\n600 g Brown sugar\n400 g Sugar\n680 g Chocolate chips\n20 g Baking soda\n"
                  "20 g Salt\n4 Mason jar 1qt",
     "steps": "Layer flour, sugars, chips in each jar\nTag with the baking directions (add butter, egg, vanilla)\nLabel",
     "notes": "Set your price. A gift-season seller."},
    {"id": "brownie_mix_jar", "group": "Seasonings & dry goods", "name": "Brownie mix in a jar", "category": "mix",
     "makes": 4, "makes_unit": "jars", "net_amount": "1 qt jar", "allergens": "Contains: wheat, milk, soy",
     "materials": "1000 g Sugar\n500 g All-purpose flour\n320 g Cocoa powder\n340 g Chocolate chips\n10 g Salt\n4 Mason jar 1qt",
     "steps": "Layer in each jar\nTag with the baking directions (add eggs, oil, vanilla)\nLabel", "notes": "Set your price."},
    {"id": "kettle_corn", "group": "Seasonings & dry goods", "name": "Kettle corn", "category": "snack",
     "makes": 10, "makes_unit": "bags", "shelf_days": 7, "net_amount": "6 oz",
     "materials": "400 g Popcorn kernels\n200 g Sugar\n120 g Vegetable oil\n15 g Salt\n10 Treat bag",
     "steps": "Heat the oil\nAdd kernels and sugar, keep it moving\nSalt\nCool, bag, seal", "notes": "Set your price. Great at events."},
    # ---------------------------------------------------------------- baked goods
    {"id": "banana_bread", "group": "Baked goods", "name": "Banana bread", "category": "quick bread",
     "makes": 2, "makes_unit": "loaves", "shelf_days": 4, "net_amount": "1 loaf",
     "allergens": "Contains: wheat, milk, egg",
     "materials": "500 g All-purpose flour\n300 g Sugar\n230 g Butter\n6 Bananas\n4 Eggs\n10 g Baking soda\n5 g Salt",
     "label_ingredients": "Flour, bananas, sugar, butter, eggs, baking soda, salt",
     "steps": "Mash the bananas\nCream butter and sugar\nAdd eggs, bananas\nFold in the dry\nBake 350°F about 60 min\nCool, wrap",
     "notes": "Set your price. No cream cheese frosting: it would need refrigeration."},
    {"id": "choc_chip_cookies", "group": "Baked goods", "name": "Chocolate chip cookies", "category": "cookies",
     "makes": 4, "makes_unit": "dozen", "shelf_days": 5, "net_amount": "12 cookies",
     "allergens": "Contains: wheat, milk, egg, soy",
     "materials": "560 g All-purpose flour\n450 g Butter\n400 g Brown sugar\n340 g Chocolate chips\n200 g Sugar\n4 Eggs\n"
                  "10 g Baking soda\n10 g Salt",
     "steps": "Cream butter and sugars\nAdd eggs\nMix in the dry\nFold in chips\nBake 375°F 9-11 min\nCool, bag by the dozen",
     "notes": "Set your price."},
    # ---------------------------------------------------------------- from the coop and the greenhouse
    {"id": "eggs", "group": "From the coop & greenhouse", "name": "Eggs", "category": "eggs",
     "makes": 1, "makes_unit": "dozen", "net_amount": "1 dozen",
     "notes": "Set your price and how many days they keep. Chickens → Into Cartons puts dozens here. "
              "Eggs have their own selling rules: check yours."},
    {"id": "microgreens", "group": "From the coop & greenhouse", "name": "Microgreens", "category": "produce",
     "makes": 8, "makes_unit": "clamshells", "shelf_days": 7, "net_amount": "2 oz",
     "materials": "1 tray Growing mat\n30 g Microgreen seed\n8 Clamshell 4oz",
     "steps": "Soak and sow\nBlackout 3-4 days\nUnder light until ready (7-14 days)\nCut, weigh, pack",
     "notes": "Set your price. Grow it as a Grow Lab batch and harvest straight into stock, or craft it here."},
    {"id": "tomato_starts", "group": "From the coop & greenhouse", "name": "Tomato starts", "category": "plants",
     "makes": 36, "makes_unit": "pots",
     "materials": "1 bag Seed-starting mix\n36 pcs Pot 3.5in\n1 packet Tomato seed",
     "steps": "Sow in cells\nPot up at the first true leaves\nHarden off a week before selling",
     "notes": "Set your price. Spring's big seller; peppers and herbs the same way."},
    {"id": "paper_roll_starts", "group": "From the coop & greenhouse", "name": "Starts in paper-roll pots",
     "category": "plants", "makes": 24, "makes_unit": "starts",
     "materials": "24 pcs Paper towel or toilet paper roll\n1 bag Seed-starting mix\n1 packet Vegetable seed\n"
                  "1 pcs Seed tray",
     "steps": "Cut the rolls to 3 in and fold the bottoms\nStand them in the tray and fill\nSow 2 seeds each, thin to 1\n"
              "Water from below so the paper doesn't stay soggy\nHarden off a week; sell or plant roll and all",
     "notes": "Set your price. Selling plants can need a nursery licence: check yours (Compliance)."},
    {"id": "printed_plant_tags", "group": "From the coop & greenhouse", "name": "3D-printed plant tags",
     "category": "garden goods", "makes": 20, "makes_unit": "tags", "est_hours": 0.5,
     "materials": "60 g PLA or PETG filament",
     "steps": "Print a plate of tags (PETG lasts outdoors)\nTrim and check the lettering\nBundle by ten",
     "notes": "Set your price. Your logo on each, and one in every pot of starts you sell."},
    {"id": "concrete_planter", "group": "From the coop & greenhouse", "name": "Concrete planter", "category":
     "garden goods", "makes": 4, "makes_unit": "planters", "est_hours": 2, "shelf_days": 0,
     "materials": "10 lb Concrete or hypertufa mix\n4 pcs Planter mold\n1 oz Mold release or cooking oil",
     "steps": "Oil the molds\nMix and pack, vibrating out the air\nCure covered 2 days, out of the molds\n"
              "Drill or keep a drain hole\nCure a week more before planting",
     "notes": "Set your price. Wear a dust mask and gloves with dry mix; 3D-print your own molds."},
    # ---------------------------------------------------------------- plants and garden goods (2026-12-12: a season
    # of starts sold from a truck bed and at festivals, and garden decor beside them)
    {"id": "starts_3in_flat", "group": "Plants & garden goods", "name": "Plant starts, 3.5in pots (a flat of 18)",
     "category": "plants", "makes": 18, "makes_unit": "pots", "est_hours": 0.75,
     "materials": "18 pcs Pot 3.5in square\n10 qt Potting mix\n24 pcs Seed\n18 pcs Plant label",
     "tools": "72-cell plug trays, 18-count carry trays (reused), heat mat, shop lights, watering can",
     "steps": "Sow 1-2 seeds a cell in the plug tray, on heat\nThin to one when they're up\n"
              "Pot up into 3.5in pots at the first true leaves\nGrow on under lights or outside in a cold frame\n"
              "Harden off a week\nLabel each pot, price the flat",
     "notes": "Set your price (one price for every 3.5in pot keeps the truck simple). A 3.8 cu ft compressed bale "
              "fluffs to roughly 200 qt of mix (check the bag), about 20 flats; sow a third more seed than you'll sell. Selling plants can need a nursery "
              "licence: check yours (Compliance)."},
    {"id": "starts_cell_pack", "group": "Plants & garden goods", "name": "Plant starts, 6-cell packs (a flat of 12)",
     "category": "plants", "makes": 12, "makes_unit": "packs", "est_hours": 0.75,
     "materials": "1 pcs Cell-pack insert 1206 (12 six-packs)\n5 qt Potting mix\n"
                  "90 pcs Seed\n12 pcs Plant label",
     "tools": "1020 trays (reused), heat mat, shop lights",
     "steps": "Fill the insert and water\nSow 1-2 seeds a cell\nThin to one\nGrow on, harden off a week\n"
              "Label each pack",
     "notes": "Set your price. Cheaper per plant than 3.5in pots: lettuce, cabbage family, onions and bedding "
              "flowers sell well this way."},
    {"id": "wood_mushroom", "group": "Plants & garden goods", "name": "Wooden garden mushroom", "category": "garden goods",
     "makes": 4, "makes_unit": "mushrooms", "est_hours": 2,
     "materials": "4 pcs Log round 5in (from the land)\n4 pcs Branch stem 2in (from the land)\n"
                  "4 pcs Exterior screw 3in\n2 oz Exterior paint\n2 oz Exterior sealer",
     "tools": "Saw, drill, sander, brushes",
     "steps": "Cut the caps and stems; let green wood dry a few weeks\nShape the cap's dome and sand\n"
              "Screw the cap to the stem from above\nPaint the spots\nSeal twice, end grain too",
     "notes": "Set your price. Free wood from the land keeps the cost to paint and screws; sizes from small to "
              "tall sell as a set."},
    {"id": "concrete_statue", "group": "Plants & garden goods", "name": "Concrete garden statue (gnome, mushroom)",
     "category": "garden goods", "makes": 2, "makes_unit": "statues", "est_hours": 1.5, "shelf_days": 0,
     "materials": "10 lb Concrete casting mix\n1 oz Mold release or cooking oil\n2 oz Exterior acrylic paint\n"
                  "2 oz Concrete sealer",
     "tools": "Statue molds (reused: silicone or plastic), bucket, mixing paddle, dust mask, gloves",
     "steps": "Oil the mold\nMix to a thick milkshake and pour in layers, tapping out the air\n"
              "Cure covered 2 days, then out of the mold\nCure a week more\nPaint, then seal",
     "notes": "Set your price. Each mold pays for itself over many pours; wear a dust mask with dry mix."},
    {"id": "garden_stake_sign", "group": "Plants & garden goods", "name": "Garden stake sign", "category": "garden goods",
     "makes": 4, "makes_unit": "signs", "est_hours": 1.5,
     "materials": "1 board Cedar fence picket 6ft\n4 pcs Wooden stake 18in\n8 pcs Exterior screws 1-1/4in\n"
                  "2 oz Exterior paint\n2 oz Exterior sealer",
     "tools": "Miter saw, drill/driver, wood burner or stencils",
     "steps": "Cut the picket into sign blanks\nSand and round the edges\nLetter them (burn, paint or stencil)\n"
              "Screw each to a stake\nSeal",
     "notes": "Set your price. Herb and vegetable names sell beside the starts; a custom name is an order."},
    # ---------------------------------------------------------------- carving and whittling
    {"id": "carved_spoon", "group": "Carving & whittling", "name": "Carved spoon", "category": "carved goods",
     "makes": 1, "makes_unit": "spoons", "est_hours": 2.5,
     "materials": "1 pcs Green hardwood spoon blank\n0.25 oz Food-safe oil\n1 sheets Sandpaper",
     "tools": "Axe or saw, straight knife, hook knife, cut-resistant glove, thumb guard",
     "steps": "Split a blank from fresh-cut hardwood, pith out\nDraw the shape, saw stop cuts at the neck\n"
              "Axe or knife the rough shape\nHollow the bowl with the hook knife\nRefine with clean knife cuts\n"
              "Dry a week in a paper bag\nOil",
     "notes": "Set your price. Maple, cherry, birch, dogwood, walnut; not pine for food. Time each: you'll get "
              "faster, and your hour's pay with you."},
    {"id": "butter_spreader", "group": "Carving & whittling", "name": "Butter spreader", "category": "carved goods",
     "makes": 1, "makes_unit": "spreaders", "est_hours": 1,
     "materials": "1 pcs Hardwood spreader blank\n0.1 oz Food-safe oil",
     "tools": "Straight knife, cut-resistant glove, thumb guard",
     "steps": "Draw the outline\nCarve the blade thin and even\nShape the handle\nDry, oil",
     "notes": "Set your price. The best first carving: they sell as gifts and in kitchen sets."},
    {"id": "whittled_ornament", "group": "Carving & whittling", "name": "Whittled ornament", "category":
     "carved goods", "makes": 1, "makes_unit": "ornaments", "est_hours": 1,
     "materials": "1 pcs Basswood or pine block\n1 pcs Twine or ribbon 8in\n1 pcs Screw eye",
     "tools": "Straight knife, detail knife, thumb guard",
     "steps": "Draw the shape\nRough it out\nDetail\nSeal or paint\nAdd the hanger",
     "notes": "Set your price. Trees, stars, gnomes and animals sell in November and December."},
    {"id": "kitchen_set", "group": "Carving & whittling", "name": "Homestead kitchen set", "category":
     "gift sets", "makes": 1, "makes_unit": "sets", "est_hours": 0.25,
     "materials": "1 pcs Cutting board\n1 pcs Carved spoon\n1 pcs Butter spreader\n1 pcs Gift tag\n"
                  "1 pcs Twine 24in",
     "steps": "Pick a matching set\nTie with twine\nTag with care instructions",
     "notes": "Set your price above the three apart: a set sells the slower pieces with the best one."},
    # ---------------------------------------------------------------- from the land
    {"id": "scented_pine_cones", "group": "From the land", "name": "Scented pine cones", "category": "seasonal",
     "makes": 6, "makes_unit": "bags", "est_hours": 1,
     "materials": "60 pcs Pine cone\n0.5 oz Essential oil (cinnamon, clove or balsam)\n6 pcs Cellophane bag\n"
                  "6 pcs Gift tag",
     "steps": "Gather open, dry cones\nBake 200°F 1 hour to clean and open them\nCool, toss with the oil\n"
              "Seal in a bin 2 weeks to cure\nBag ten to a bag",
     "notes": "Set your price. A fall and Christmas seller; keep oil off the skin."},
    {"id": "fatwood_bundle", "group": "From the land", "name": "Fatwood fire starter bundle", "category": "seasonal",
     "makes": 6, "makes_unit": "bundles", "est_hours": 1.5,
     "materials": "6 lb Fatwood (resin-rich pine)\n6 pcs Jute twine 24in\n6 pcs Gift tag",
     "tools": "Hatchet or saw, gloves",
     "steps": "Cut the resin-soaked heart from old stumps and limb joints\nSplit to finger-thick sticks, 6-8 in\n"
              "Dry\nBundle and tie, a pound each",
     "notes": "Set your price. Sells all fall and winter, at festivals and beside firewood."},
    {"id": "pine_needle_basket", "group": "From the land", "name": "Pine needle basket", "category": "fiber goods",
     "makes": 1, "makes_unit": "baskets", "est_hours": 4,
     "materials": "4 oz Long pine needles\n10 yd Waxed thread or raffia\n1 pcs Wood or stone center",
     "tools": "Needle, gauge ring",
     "steps": "Gather and dry the needles\nSoak to make them bend\nCoil from the center, stitching each row\n"
              "Shape the walls\nFinish the rim",
     "notes": "Set your price. Long-needle pines only (longleaf, slash, loblolly)."},
    # ---------------------------------------------------------------- fantasy and festival
    {"id": "carved_wand", "group": "Fantasy & festival", "name": "Carved wand", "category": "fantasy goods",
     "makes": 1, "makes_unit": "wands", "est_hours": 2,
     "materials": "1 pcs Hardwood wand blank 14in\n0.25 oz Oil or wax finish\n1 sheets Sandpaper",
     "tools": "Knife, rasp, sandpaper, wood burner (optional)",
     "steps": "Taper the shaft\nCarve the handle (bands, spirals, knots)\nSand\nBurn runes or stain\nFinish",
     "notes": "Set your price. Name the wood and its lore on the tag: the story sells it."},
    {"id": "walking_staff", "group": "Fantasy & festival", "name": "Walking staff or stave", "category":
     "fantasy goods", "makes": 1, "makes_unit": "staves", "est_hours": 5,
     "materials": "1 pcs Straight sapling or staff blank 5-6ft\n1 pcs Rubber or metal ferrule\n"
                  "6 ft Leather lace\n2 oz Oil finish",
     "tools": "Drawknife or knife, rasp, sandpaper",
     "steps": "Cut in winter, seal the ends, dry for months\nStrip the bark\nCarve the head\nSand, finish\n"
              "Wrap a grip, fit the ferrule",
     "notes": "Set your price. A long dry; cut several at once and keep them ahead."},
    {"id": "spirit_totem", "group": "Fantasy & festival", "name": "Spirit totem", "category": "fantasy goods",
     "makes": 1, "makes_unit": "totems", "est_hours": 3,
     "materials": "1 pcs Basswood block\n1 oz Paint or stain\n1 pcs Cord 24in",
     "tools": "Knives, gouges, wood burner",
     "steps": "Draw the animal\nRough out\nDetail\nBurn or paint\nSeal, add the cord",
     "notes": "Set your price. Offer each animal's meaning on a card."},
    {"id": "grimoire", "group": "Fantasy & festival", "name": "Leather-bound grimoire or journal", "category":
     "books", "makes": 1, "makes_unit": "books", "est_hours": 4,
     "materials": "1 pcs Leather piece 10x14in\n60 sheets Paper (tea-stained or parchment)\n"
                  "5 yd Waxed linen thread\n2 ft Leather lace",
     "tools": "Awl, bookbinding needles, bone folder, knife",
     "steps": "Fold the signatures\nPunch the spine holes\nCut and shape the cover\nSew the signatures to the cover "
              "(long stitch)\nAdd the wrap tie\nTool or burn the cover",
     "notes": "Set your price. Plain journals at markets, grimoires at ren faires and festivals."},
    {"id": "wood_ring", "group": "Fantasy & festival", "name": "Wood ring with a metal liner", "category":
     "jewelry", "makes": 1, "makes_unit": "rings", "est_hours": 2,
     "materials": "1 pcs Hardwood ring blank\n1 pcs Metal ring liner (stainless, silver or gold-plated)\n"
                  "1 g CA glue\n0.1 oz Finish (CA or hardwax)",
     "tools": "Drill press or lathe, sanding drums, ring mandrel",
     "steps": "Bore the blank to the liner's size\nGlue in the liner\nShape and sand the outside\nFinish in thin coats",
     "notes": "Set your price by size and metal. Dark woods (walnut, ebony, bog oak) look best against the band."},
    {"id": "pendant", "group": "Fantasy & festival", "name": "Carved pendant", "category": "jewelry",
     "makes": 1, "makes_unit": "pendants", "est_hours": 1,
     "materials": "1 pcs Hardwood or antler piece\n1 pcs Cord or chain\n0.1 oz Finish",
     "steps": "Draw it\nCut and carve\nDrill the hole\nSand, finish\nThread the cord",
     "notes": "Set your price."},
    {"id": "selfbow", "group": "Fantasy & festival", "name": "Selfbow", "category": "archery", "makes": 1,
     "makes_unit": "bows", "est_hours": 15,
     "materials": "1 pcs Bow stave (osage, hickory or ash) 6ft\n1 pcs Bowstring\n2 ft Leather for the grip\n"
                  "2 oz Finish",
     "tools": "Drawknife, rasp, scraper, tillering stick, scale",
     "steps": "Follow one growth ring for the back\nLay out and rough the limbs\nFloor tiller, then tiller on the "
              "stick a little at a time\nCut the nocks, string low, bring to weight\nFinish, wrap the grip",
     "notes": "Set your price. Months to learn: make several before selling. Sell to adults; ask about "
              "liability insurance."},
    {"id": "arrows", "group": "Fantasy & festival", "name": "Arrows", "category": "archery", "makes": 6,
     "makes_unit": "arrows", "est_hours": 3,
     "materials": "6 pcs Arrow shaft\n18 pcs Feather fletching\n6 pcs Field point\n6 pcs Nock\n1 g Fletching glue",
     "steps": "Cut to length\nFit nocks and points\nFletch three each\nCrest and seal",
     "notes": "Set your price. Match the spine to the bow's draw weight."},
)
STARTERS_BY_ID = {s["id"]: s for s in STARTERS}


def starter_fields(starter_id: str) -> dict:
    """The recipe fields for a starter (a copy, without its id and group)."""
    s = STARTERS_BY_ID.get(starter_id)
    if s is None:
        raise KeyError(starter_id)
    return {k: v for k, v in s.items() if k not in ("id", "group")}


def starter_list() -> list[dict]:
    """For a picker: id, name and group."""
    return [{"id": s["id"], "name": s["name"], "group": s["group"],
             "makes": f"{s.get('makes', 1):g} {s.get('makes_unit', '')}".strip()} for s in STARTERS]
