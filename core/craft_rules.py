"""
core.craft_rules
==================

The homestead's crafts and trades, in code (a crafts sweep, 2026-12-02: each went to the model). `craft_rule`
answers by what his words ask (`RULES`, each needing its subject, the safety in the answer): starting blacksmithing and
a forge, hardening and tempering steel, bark-tanning a hide, sewing leather and a belt's leather, building a
workbench, the wood and the oil for a cutting board, a forge's heats and fuel, a candle's wick, what a quilt sells for,
selling online (what sells on Etsy, its fees and what a shop makes, in US dollars written as such abroad; Facebook
Marketplace), carving a spoon and the woods for carving, spinning, felting and
starting to knit, sewing a button, a first quilt, a basket, soap without lye, paper, brazing and sweating copper pipe.
And (a woodworking sweep, 2026-12-11, `WOOD_HOW`, checked first) spoon butter, woods for spoons, finishing a spoon,
mineral oil's safety, sharpening a carving knife and a gouge, turning a bowl, a bowl cracking and drying a green
one, keeping wood from cracking, sealing end grain, moisture content and a meter, making a cutting board, a panel
glue-up, food-safe glue, sanding and grits, polyurethane, tearout, a hand plane, jointing and flattening, table saw
kickback and a riving knife, a bowl without a lathe, woodburning, milling a log and stabilizing spalted wood.

The usual practice, said as such; the guild, the class and the tool's manual come next. Read only.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# (what his words ask, the answer), checked in order; each needs its subject
RULES = (
    # a sweep, 2026-12-03: selling online, each went to the model
    # what sells in general, never a quilt's own prices (the review)
    (r"^(?![^?]*\bquilts?\b)[^?]*?\b(?:what|which|things?|items?|products?)\b[^?]*\bsells?\b[^?]*\b(?:well |best |most )?"
     r"(?:on|at) etsy\b|\bbest "
     r"(?:things?|items?) to sell on etsy\b",
     "What sells on Etsy: personalized things (names, dates, custom sizes), gifts for a person or an occasion, home "
     "decor and organizers, jewelry, digital downloads (printables, patterns, templates), craft supplies, and vintage "
     "(20 years and older). Useful 3D prints sell too: organizers, planters, replacement parts, gifts made to order. "
     "Search Etsy for the thing and look at the bestseller tags and reviews; a narrow niche done well beats a little "
     "of everything."),
    # an Etsy shop in general, never his own sales (his books')
    (r"^(?![^?]*\b(?:did|my|our|this (?:month|week|year)|last (?:month|week|year))\b)[^?]*?(?:\bhow much\b[^?]*\b(?:make|"
     r"earn|money)\b[^?]*\b(?:on|from|with) etsy\b|\betsy\b[^?]*\b(?:fees?|worth it|profitable)\b)",
     lambda context: _etsy_money(context)),
    (r"^(?![^?]*\b(?:did|sold|my listing|this (?:month|week)|last (?:month|week))\b)[^?]*?(?:\b(?:sell\w*)\b[^?]*\b(?:on |"
     r"at )?(?:facebook )?marketplace\b|\bmarketplace\b[^?]*\bsell\w*\b)",
     "Selling on Facebook Marketplace: good photos in daylight, a clear title with the brand, size and condition, and a "
     "price a little above what you'll take (check sold listings for it). Local pickup has no fees; shipped sales pay "
     "about a 10% fee. Stay safe: meet in a public place or a police station's lot, take cash or an instant payment app "
     "from a person you can see, never a check, never ship for a local buyer, and ignore anyone who overpays or wants a "
     "code sent to their phone."),
    # woodworking-type work only: food, soap and a quilt have their own (the review)
    (r"^(?!.*\b(?:quilts?|jam|jelly|bread|soap|candles?|eggs?|honey)\b).*\bprice\b[^?]*\b(?:woodwork\w*|wood ?work|crafts?|"
     r"furniture|carvings?|pottery|turnings?|wooden \w+)\b",
     "Pricing handmade work: materials, plus your hours at a wage you'd take for the work, plus about 10 to 20% for "
     "the shop (tools, blades, finish, sandpaper, power, fees); that's the least you sell it for, and it's the "
     "wholesale price if a shop will carry it, which sells at about twice that. Then check what the same thing "
     "sells for near you and online, sold, not listed; if the market won't pay your floor, make it faster, make it "
     "better or make something else. Keep track of your real hours on the first few; nearly everyone guesses low."),
    (r"\bhow hot\b[^?]*\bforge\b|\bforge\b[^?]*\b(?:temperature|temp|how hot)\b|\b(?:forging|welding) (?:temperature|"
     r"heat)\b",
     "A forge's heats, by the steel's color in dim light: forging mild steel at orange to yellow, about 1,700 to 2,100 F "
     "(stop below a cherry red, about 1,500 F, or it cracks); forge welding at a sparkling white, about 2,300 F and up; "
     "hardening carbon steel just past non-magnetic (a magnet stops sticking), about 1,450 to 1,500 F, then the "
     "quench. A propane forge reaches about 2,300 F, a coal fire more. Work in shade to read the colors."),
    # a fuel question, not "how do I build a coal forge" (the review)
    (r"\b(?:what|which|best|use|burn)\b[^?]*\b(?:charcoal|coal|coke|fuel)\b[^?]*\bforge\b|\bforge\b[^?]*\b(?:what|which|"
     r"best|use|burn)\b[^?]*\b(?:charcoal|coal|coke|fuel)\b",
     "Forge fuel: lump hardwood charcoal (never briquettes, whose binders and ash choke the fire) burns clean and is "
     "easy to make yourself, but burns fast; bituminous smithing coal (low sulfur, sold as blacksmith or smithing "
     "coal) cokes up into a hot, lasting fire; coke is the cleanest coal fire. Propane is the simplest start. Never "
     "burn treated or painted wood, and never heat galvanized steel."),
    (r"\bwicks?\b[^?]*\b(?:size|which|what|how big)\b|\b(?:size|which|what)\b[^?]*\bwicks?\b",
     "A candle's wick goes by the container's width and the wax: soy wax in a 2 to 2.5 inch jar takes a small wick "
     "(an ECO 2 to 4 or CD 4 to 6, say), 3 inches a medium (ECO 6 to 8, CD 8 to 10), 3.5 to 4 inches a large one or two "
     "wicks. The maker's chart for your wax is the start; then test-burn one for 3 to 4 hours: a full melt pool to "
     "the edge about 1/4 to 1/2 inch deep and a steady flame under an inch is right; tunneling means a bigger wick, "
     "smoke and a tall flame a smaller one."),
    (r"\b(?:sell|price|charge|worth)\w*\b[^?]*\bquilts?\b|\bquilts?\b[^?]*\b(?:sell|price|charge|worth)\w*\b",
     lambda context: _quilt_prices(context)),
    (r"\b(?:start\w*|begin\w*|get(?:ting)? (?:started|into))\b[^?]*\b(?:blacksmith\w*|forg(?:e|ing))\b|\bblacksmith\w*\b[^?]*\b(?:start|"
     r"begin|need)\b|\bneed\w*\b[^?]*\bblacksmith\w*\b",
     "Starting blacksmithing: a forge (coal, or a two-burner propane forge is the easy start), an anvil or a block of "
     "steel at knuckle height, a 2 to 2 1/2 lb cross-peen hammer, tongs that fit your stock, a quench bucket, and "
     "safety glasses, cotton or wool clothes (never synthetics), leather apron and boots. Never heat galvanized "
     "(zinc-coated) steel: its fumes cause metal fume fever. Start with mild steel: hooks, "
     "S-hooks, a fire poker, then tongs. Work outdoors or with real ventilation (propane and coal both give off carbon "
     "monoxide), keep water and an extinguisher near, and find a local blacksmith guild (ABANA lists them) for a class."),
    (r"\bneed\w*\b[^?]*\bforge\b|\bforge\b[^?]*\b(?:need|build|make|parts|for)\b|\b(?:build|make)\w*\b[^?]*\bforge\b",
     "A forge needs a fire held hot in a small space and air blown into it: a propane forge (a steel shell lined with 2 "
     "in of ceramic wool coated with a refractory, and one or two venturi burners) heats fast and clean; a coal forge "
     "(a firepot with a tuyere underneath and a blower or bellows) is hotter and takes bigger stock. Either way it goes "
     "outdoors or under a hood with a chimney (carbon monoxide), on a non-combustible base, and the ceramic wool needs "
     "a coating so its fibers don't get breathed."),
    (r"\b(?:harden\w*|heat treat\w*|quench\w*)\b[^?]*\b(?:knife|knives|blade|steel|chisel|tool)\b|\b(?:knife|blade)\b[^?]*\bharden\w*\b",
     "Hardening a knife of carbon steel (1084 is the forgiving one; 1095 wants a fast quench oil): heat the blade evenly to just past non-magnetic "
     "(a magnet stops sticking, a cherry red), hold it a moment, and quench it edge first and straight down in canola or "
     "a quenching oil warmed to about 120 F (water cracks most steels). A file should skate off it. Then temper it at "
     "once (it's brittle as glass): ask \"how do I temper steel?\". Do it outside, with a lid for the oil (it can "
     "flash), gloves and a face shield."),
    (r"\btemper\w*\b[^?]*\b(?:steel|knife|blade|chisel|spring)\b|\b(?:steel|knife|blade)\b[^?]*\btemper\w*\b",
     "Tempering hardened steel: right after the quench, bake it in a kitchen oven at about 400 F (a pale straw color "
     "on polished steel) for an hour, cool, and do it again. Hotter is tougher and softer: about 450 to 500 F (bronze) "
     "for a chisel or a punch that gets struck, about 550 to 600 F (blue) for a spring that has to flex (a spring left "
     "too hard can snap and fly). Check the oven with its own thermometer: "
     "the dial often runs 25 degrees off."),
    (r"\b(?:bark|vegetable|veg)[- ]?tan\w*\b|\btan\w*\b[^?]*\b(?:with|using) (?:bark|tannins?|oak)\b",
     "Bark tanning (vegetable tanning): a hide fleshed and dehaired (soaked in lime or wood-ash water until the hair "
     "slips), then soaked for weeks to months in tannin liquor made from steeping chopped oak, hemlock or chestnut bark "
     "in water, stronger and stronger as it goes, until a cut edge shows it tanned all the way through. Then rinse, "
     "oil it (neatsfoot), and work it as it dries. It makes firm leather for belts and sheaths. Gloves and goggles "
     "for the lime or ash water: it's caustic to skin and eyes."),
    (r"\b(?:sew|stitch)\w*\b[^?]*\bleather\b|\bleather\b[^?]*\b(?:sew|stitch)\w*\b",
     "Sewing leather by hand: the saddle stitch, the strongest. Mark a line about 1/8 to 3/16 in from the edge, punch "
     "the holes with a pricking iron or awl, and sew with waxed thread and two blunt harness needles, one on each end, "
     "both passing through every hole from opposite sides. Backstitch two holes at the end and melt or glue the ends. "
     "Glue the pieces together first to hold them, and groove the stitch line so the thread sits below the surface."),
    (r"\b(?:best|what|which)\b[^?]*\bleather\b[^?]*\bbelts?\b|\bbelts?\b[^?]*\bleather\b",
     "A belt is made from vegetable-tanned cowhide, 8 to 10 oz (about 1/8 to 5/32 in thick), cut from the back "
     "(a double shoulder or a side), so it holds its shape and takes tooling and dye; bridle leather comes already "
     "finished and waxed. Chrome-tanned leather is soft and stretches, wrong for a belt."),
    (r"\b(?:build|make)\w*\b[^?]*\bwork ?bench\b|\bwork ?bench\b",
     "A first workbench: a thick, flat, heavy top (two layers of 3/4 in plywood glued and screwed, or 2x lumber "
     "laminated on edge), about 24 in deep and 5 to 6 ft long, on a 2x4 or 4x4 frame with a stretcher low down for "
     "stiffness and a shelf for weight. Height about at your wrist with arms hanging (often 34 to 38 in). A vise on the "
     "front left corner (for a right-hander) and holes for holdfasts make it a real bench."),
    (r"\b(?:best|what|which)\b[^?]*\bwood\b[^?]*\bcutting boards?\b|\bcutting boards?\b[^?]*\b(?:wood|species)\b",
     "Cutting board woods: hard, closed-grain and food-safe: hard maple (the standard), walnut, cherry, beech and "
     "birch. Skip open-grained red oak (it holds food in its pores), softwoods (they cut up), and exotic woods with "
     "toxic or irritating dust or oils unless you know them. End grain is gentlest on knives; edge grain is simplest "
     "to make."),
    (r"\b(?:oil|finish|wax|treat)\w*\b[^?]*\bcutting boards?\b|\bcutting boards?\b[^?]*\b(?:oil|finish|wax)\w*\b",
     "A cutting board's finish: food-grade mineral oil, flooded on and wiped off after 20 minutes, several coats, then "
     "monthly; a board butter of mineral oil and beeswax (about 4 to 1) over it. Pure tung or raw linseed oil also cure "
     "food-safe once fully cured (raw linseed takes weeks to months). Never olive or vegetable oil (they go rancid), "
     "never varnish (it chips into food). Rags soaked in tung or linseed oil can catch fire on their own as they dry: "
     "lay them flat outside or keep them in a metal can of water. Wash the board by hand, never soak it."),
    (r"\b(?:carv|mak)\w*\b[^?]*\b(?:wooden |wood )?spoons?\b",
     "Carving a spoon: green (fresh-cut) wood carves easiest: birch, cherry, maple, or a fruitwood, split from a branch "
     "about 3 in across with no pith in the spoon. Rough the shape with a hatchet, then a straight knife for the outside "
     "and a hook knife for the bowl, always cutting away from your body (a chest-lever grip and a thumb push for control). "
     "Dry it slowly a week in a paper bag, then a final pass and a food-safe oil. Gloves on the holding hand."),
    (r"\b(?:best|what|which)\b[^?]*\bwoods?\b[^?]*\b(?:carv\w*|whittl\w*)\b|\b(?:carv\w*|whittl\w*)\b[^?]*\bbest wood\b",
     "Carving woods: basswood is the beginner's (soft, even, no grain fights), then butternut and white pine; for "
     "spoons and tools, green birch, cherry or maple. Avoid wood with knots or spalted rot for a first piece, and keep "
     "your knife very sharp: a dull one slips."),
    (r"\bspin\w*\b[^?]*\b(?:wool|yarn|fiber|fibre)\b",
     "Spinning wool: start with a drop spindle and washed, carded wool (roving). Pull out (draft) a thin, even strand "
     "from the roving, let the spinning spindle twist it, and wind the yarn onto the shaft as it grows; then ply two "
     "strands together the other way so it doesn't kink. A local fiber guild or a wheel class saves months. Your own "
     "sheep's or goats' fleece needs skirting, washing in hot water and soap, and carding first."),
    (r"\bfelt\w*\b[^?]*\b(?:wool|fleece|yarn|roving)\b|\bwet felt\w*\b|\bneedle felt\w*\b",
     "Felting wool: wet felting lays thin layers of wool roving crosswise, wets them with hot soapy water, and rubs and "
     "rolls them (in bubble wrap or a bamboo mat) until the fibers lock, then shocks it in hot and cold water to shrink "
     "it firm. Needle felting stabs loose wool with a barbed needle into shapes: careful, the needles are sharp. Only "
     "animal fiber felts; superwash wool won't."),
    (r"\b(?:learn\w*|start\w*|how)\b[^?]*\bknit\w*\b",
     "Starting to knit: medium (worsted) wool yarn in a light color and US 8 (5 mm) needles. Learn the long-tail cast "
     "on, the knit stitch, the purl stitch and binding off; a plain scarf in garter stitch (knit every row) is the "
     "classic first piece, then a hat. A video of each stitch beside you, or a local yarn shop's class, beats any "
     "description."),
    (r"\bsew\w*\b[^?]*\bbuttons?\b|\bbuttons?\b[^?]*\bsew\w*\b",
     "Sewing on a button: a doubled thread about 18 in long, knotted. Come up from the back, go through a hole and down "
     "another 6 to 8 times (a pin across the top of the button keeps a little slack for a shank), then bring the needle "
     "up under the button, wind the thread around the stitches a few times to make the shank, and finish with a few "
     "small stitches on the back."),
    (r"\b(?:make|sew|start)\w*\b[^?]*\bquilts?\b|\bquilt\w*\b[^?]*\b(?:start|begin|first)\b",
     "A first quilt: a simple pattern of squares (a patchwork of 5 or 6 in squares) in quilting cotton, washed first. "
     "Cut accurately with a rotary cutter, sew with a 1/4 in seam, and press seams flat. Then the quilt sandwich: back, "
     "batting and top, basted together with pins, quilted with straight lines on a machine or by hand, and bound around "
     "the edge. A throw is a good first size."),
    (r"\b(?:weav|mak)\w*\b[^?]*\bbaskets?\b",
     "A first basket: reed (from a craft supplier) soaked a few minutes until bendy, flat reed for the spokes laid out "
     "in a cross on a base, then round reed woven over and under around them (an odd number of spokes keeps the "
     "pattern going), pulled snug, the spokes turned up to make the sides, and the top finished by tucking the spokes "
     "down. Willow, honeysuckle or grapevine work too, harvested in winter."),
    (r"\bsoap\b[^?]*\bwithout lye\b|\b(?:lye[- ]free|no lye)\b[^?]*\bsoap\b",
     "All true soap is made with lye: it's what turns fat into soap, and none is left in a properly made bar. Soap "
     "\"without lye\" means melt-and-pour: a base someone else made with lye, melted, scented and poured into molds, no "
     "lye handled. To make your own from scratch, ask \"how much lye for soap?\" and work with gloves and goggles."),
    (r"\b(?:make|making)\b[^?]*\bpaper\b",
     "Making paper: tear scrap paper (or plant fiber, cooked soft) into bits, soak it, and blend it with water into a "
     "thin pulp. Dip a mould and deckle (a screen in a frame) into a tub of the pulp, lift it level so an even layer "
     "settles, flip the sheet onto a cloth (couching), press out the water between boards, and let the sheets dry "
     "flat."),
    (r"^(?![^?]*\b(?:alumin\w*|sister|brother)\b)[^?]*?\bbraz\w*\b",
     "Brazing joins metal with a filler rod (brass or silver alloy) that melts below the metal itself: clean the joint "
     "bright, fit it close, flux it (unless the rod is flux-coated), heat the parts (not the rod) with an oxy-acetylene "
     "or MAPP torch until the rod flows into the joint by itself, then let it cool and wash off the flux. Use a "
     "cadmium-free rod (check the label: cadmium fumes can kill), grind off any galvanizing first and never braze over "
     "it, and work with real ventilation (zinc from brass and the flux's fumes are harmful too), gloves and shaded "
     "goggles. Aluminum is its own process with its own rod and flux."),
    (r"\b(?:solder|sweat)\w*\b[^?]*\b(?:copper|pipe|fittings?)\b|\b(?:copper|pipe)\b[^?]*\bsolder\w*\b",
     "Sweating copper pipe: the water off and the line drained (a wet pipe won't take solder; a bit of bread in it "
     "stops a trickle). Cut it square, deburr it, clean the pipe end and the fitting inside to bright copper with emery "
     "or a wire brush, brush on flux, push it together, then heat the fitting (not the solder) with a propane or MAPP "
     "torch until lead-free solder touched to the joint is drawn in all around (flux and solder rated for drinking "
     "water). Wipe it, let it cool undisturbed. A heat shield behind it near wood, a fire extinguisher at hand, and "
     "check the joint and the wall behind it for smoldering for 30 minutes or more afterwards."),
)


# The wood shop (a woodworking sweep, 2026-12-11: 29 of 40 went to the model), checked before `RULES` (whose spoon
# carving took "spoon butter"), so each is as narrow as its route
WOOD_HOW = (
    (r"\b(?:spoon butter|board butter|wood butter|beeswax (?:finish|polish|and (?:mineral )?oil))\b",
     "Spoon butter (board butter): 1 part beeswax to 4 parts food-grade mineral oil by weight (1 to 3 for a firmer "
     "one), melted together in a double boiler or a jar in a pan of water, never straight over a flame (wax catches "
     "fire), stirred, and poured into tins to set. Rub it on, leave it 20 minutes, buff off the extra. Walnut oil in "
     "place of mineral oil cures harder, but say so on the label for anyone with a nut allergy."),
    (r"\b(?:what|which|best)\b[^?]*\bwoods?\b[^?]*\b(?:for|to (?:carve|make)) (?:a |wooden )?(?:spoons?|utensils?|"
     r"spatulas?|ladles?)\b",
     "Woods for spoons: fine, closed-grained, non-toxic hardwoods, carved green: birch, cherry, maple, apple and other "
     "fruitwoods, sycamore, walnut, beech. Skip oak (open pores hold food and its tannin tastes) and softwoods (resin). "
     "Never yew, laburnum, oleander, or anything in the poison ivy and sumac family; some tropical woods (cocobolo, "
     "rosewoods) cause allergies. Straight grain from a branch or split log, the pith split out."),
    (r"\b(?:finish|oil|seal)\w*\b (?:a |my |the )?(?:wooden |wood )?(?:spoons?|utensils?|spatulas?|kuksa|bowls? for food)\b",
     "Finishing a wooden spoon: leave it raw, or use a food-safe oil: food-grade mineral oil, spoon butter, or a "
     "drying oil that cures hard (pure raw linseed, walnut, or pure tung oil, each given weeks to cure before use; "
     "walnut named for nut allergies). Several thin coats, each wiped off after 20 minutes. Not boiled linseed or "
     "\"tung oil finish\" from a hardware store, which have metal driers or varnish in them. Oily rags from drying oils "
     "can catch fire on their own: lay them flat outside to dry or keep them in water in a closed metal can."),
    (r"\b(?:is|are)\b[^?]*\bmineral oil\b[^?]*\b(?:food[- ]safe|safe for (?:food|cutting boards?|spoons?)|toxic)\b",
     "Mineral oil is food-safe when it's food-grade (USP, sold at drugstores and as \"cutting board oil\"): it's the "
     "same oil taken as a laxative. Not the hardware store's lubricating oil, which can have additives. It never "
     "cures, so it wears off: oil a board or spoon again when it looks dry, and wipe off what doesn't soak in."),
    (r"\bsharpen\w*\b (?:a |my |the )?(?:carving|whittling|sloyd|mora|hook|spoon) knife\b",
     "Sharpening a carving knife (a Scandi grind): lay the whole bevel flat on the stone so it rides on it, and push or "
     "pull along until you feel a burr on the other side, the same strokes each side, then a finer stone. Finish on a "
     "leather strop loaded with polishing compound, edge trailing (pulled away from the edge, never into it). A hook "
     "knife: a rod or sandpaper on a dowel inside the curve, then strop the outside. Keep your hand behind the edge."),
    (r"\bsharpen\w*\b (?:a |my |the )?(?:carving |turning |bowl |spindle )?gouges?\b",
     "Sharpening a gouge: a carving gouge, roll the outside bevel across the stone so the whole curve meets it, then "
     "take the burr off inside with a slip stone or rolled sandpaper, and strop inside and out. A turning gouge, on a "
     "grinder with a jig (like a Wolverine) to keep the angle, light touches, the tool kept cool; wear eye protection "
     "and keep the tool rest close to the wheel. Hone it between grinds."),
    (r"\b(?:turn|turning)\b (?:a |my |the )?(?:wooden )?bowl\b|\bbowl\b[^?]*\bon (?:a |the |my )?lathe\b",
     "Turning a bowl: a round blank, no cracks, cut to a circle on the bandsaw, mounted on a faceplate or screw chuck "
     "(a tenon for the chuck turned on the bottom). Start slow, 500 to 800 rpm for a 10 inch blank, faster only once it "
     "runs true. Tool rest close, stand out of the line the blank would fly, a face shield, no gloves or loose sleeves, "
     "hair tied. Shape the outside with a bowl gouge cutting downhill (small to large diameter), then reverse it and "
     "hollow the inside. Green wood: rough turn to walls about 10% of the diameter and dry it before the final turn."),
    (r"\bwhy (?:is|are|did|does|do)\b[^?]*\b(?:bowls?|blanks?|turnings?)\b[^?]*\b(?:crack\w*|split\w*|check\w*)\b|"
     r"\b(?:bowls?|blanks?)\b[^?]*\b(?:keeps?|kept) (?:cracking|splitting)\b",
     "A bowl cracking is wood drying too fast or unevenly: the pith left in, walls thick in places and thin in others, "
     "or end grain drying faster than the rest. Cut the pith out, rough turn to an even wall about 10% of the diameter, "
     "seal the end grain, and dry it slowly in a paper bag with its own shavings, away from heat and sun, weighing it "
     "until it stops losing weight. A crack already there: thin CA glue in it, or a butterfly key."),
    (r"\b(?:dry|drying)\b (?:a |my |the )?(?:green(?: wood)?|wet|rough[- ]turned) (?:wood )?bowls?\b",
     "Drying a green bowl: rough turn it with walls an even 10% of its diameter, seal the end grain (Anchorseal or "
     "wax), and put it in a paper bag with its shavings in a cool spot out of sun and drafts. Weigh it and write it on "
     "it each week; when the weight stops dropping it's dry, often 3 to 6 months. Then turn it to final shape. Faster: "
     "a 24-hour soak in denatured alcohol, then wrapped and dried (keep the alcohol away from flames)."),
    (r"\b(?:stop|keep|prevent)\w*\b (?:my |the )?(?:wood|logs?|lumber|boards?|slabs?|rounds?|cookies)\b[^?]*\b(?:crack\w*|"
     r"split\w*|check\w*)\b",
     "Keeping wood from cracking: seal the ends within hours of cutting (end grain loses water ten times faster) with "
     "a wax end sealer like Anchorseal, melted paraffin, or two coats of latex paint. Split or saw out the pith. Stack "
     "boards on level stickers 3/4 inch thick every 16 to 24 inches, in shade with air moving and a weight on top, and "
     "let it dry slowly: about a year per inch of thickness. A log round (a cookie) nearly always cracks unless it's "
     "dried very slowly or soaked in a stabilizer."),
    (r"\bseal\w*\b (?:the |my )?end ?grain\b|\bend ?grain seal\w*\b",
     "Sealing end grain on fresh-cut wood: a wax emulsion end sealer (Anchorseal) brushed on, melted paraffin, or 2 to 3 "
     "coats of latex paint, as soon as it's cut, before checks start. On a finished piece, end grain soaks up stain and "
     "finish: sand it one grit finer, or put on a thin coat of finish or sanding sealer first."),
    (r"\b(?:what|how)\b[^?]*\bmoisture (?:content|percent\w*|level)\b[^?]*\b(?:dry|dried|kiln|seasoned)\b|"
     r"\bhow dry (?:should|does|is) (?:the )?(?:wood|lumber)\b",
     "Moisture content: air-dried wood settles at about 12 to 15% outdoors; kiln-dried for indoor furniture is 6 to "
     "8%. Wood moves until it matches the house, about 6 to 9% indoors in most of the US, so let it sit in the shop a "
     "couple of weeks before building. Firewood is seasoned under 20%."),
    (r"\b(?:use|read|using)\b (?:a |my |the )?(?:wood )?moisture meter\b",
     "Using a moisture meter: on a fresh-cut face or mid-board, away from the ends (they dry first). A pin meter: push "
     "the pins in along the grain and set the species correction; a pinless one: flat on the face, with the wood's "
     "density set. Read several spots and both faces; for thick stock, cut a board and read the core."),
    (r"\b(?:make|making|build)\w*\b (?:a |my )?(?:end[- ]grain |edge[- ]grain )?(?:cutting|butcher|chopping|charcuterie) "
     r"(?:board|block)\b",
     "Making a cutting board: a closed-grain hardwood (maple, cherry, walnut), milled flat and square, ripped into "
     "strips (push sticks on the table saw for anything thin), glued edge to edge with Titebond III, clamped with even "
     "pressure. Flatten it (a hand plane or a router sled), square the ends, round the edges, and sand to 180 or 220. "
     "Wipe it with a damp cloth, let it dry and sand again so the grain doesn't rise later, then oil it with food-grade "
     "mineral oil. End-grain boards are cut across and glued a second time. Skip red oak (its pores hold food)."),
    (r"\bglu\w*\b (?:up )?(?:a |the )?(?:panel|table ?top|top|boards? together)\b|\bpanel glue[- ]?up\b",
     "Gluing up a panel: joint the edges dead straight, dry-fit them with clamps first, and mark the order. Spread a "
     "thin, even coat on both edges, then clamp every 8 to 12 inches, alternating above and below the panel so it stays "
     "flat, with cauls across the ends if it bows. Snug, not crushing: a thin bead of squeeze-out along the joint is "
     "right. Scrape the squeeze-out when it turns rubbery, clamp an hour, and let it cure a day before working it."),
    (r"\b(?:what|which)\b[^?]*\bglue\b[^?]*\bfood[- ]?safe\b|\bfood[- ]?safe glue\b",
     "Food-safe glue: Titebond III (and Titebond II) are approved for indirect food contact, like a cutting board, once "
     "fully cured, and III stands up to washing. Let it cure at least a day before use. Most cured yellow wood glues "
     "are inert; skip ones not labeled for food contact, and keep glue lines off the cutting surface where you can."),
    (r"\b(?:sand|sanding)\b (?:wood|it|the wood)? ?(?:smooth|properly|by hand)\b|\bhow (?:do|should) (?:i|you) sand\b",
     "Sanding wood smooth: start at the coarsest grit that removes the marks (80 or 100), then go up without skipping "
     "more than one step: 120, 150, 180, 220. Sand with the grain at the last grits, and vacuum or wipe the dust off "
     "between grits so it doesn't scratch. Pencil squiggles on the surface show when each grit has done its work. Wear "
     "a dust mask or N95: fine wood dust harms the lungs, and some woods (walnut, cedar, exotics) cause allergies."),
    (r"\bwhat grit\b|\bwhich grit\b|\bgrit (?:sandpaper|should i|to use)\b",
     "Which grit: 60 to 80 to shape or remove deep marks; 100 to 120 for general smoothing; 150 to 180 before stain "
     "(finer and stain can't soak in evenly); 220 before a clear finish; 320 to 400 lightly between finish coats. Never "
     "skip more than one step."),
    (r"\b(?:apply|applying|put on|brush on|wipe on)\b (?:a |the )?(?:oil[- ]based |water[- ]based )?(?:polyurethane|poly|varnish)\b",
     "Applying polyurethane: a clean, dust-free room. Stir it, never shake it (bubbles). Thin the first coat about 10% "
     "or wipe it on; then brush with the grain in long, light strokes and don't go back over drying finish. Let each coat "
     "dry, sand lightly with 320, wipe the dust, and repeat for 3 coats. It's hard to the touch in a day but fully "
     "cured in about 30 days. Oil-based: good airflow and a respirator with organic vapor cartridges, no flames, and "
     "oily rags laid flat to dry outside or kept in water in a closed metal can (they can catch fire)."),
    (r"\b(?:fix|stop|prevent|avoid)\w*\b (?:the )?tear[- ]?out\b|\btear[- ]?out\b",
     "Tearout, the fixes: a sharp blade first. Cut with the grain (read which way the fibers run up out of the board), "
     "take lighter cuts, skew the plane, and set the chipbreaker close and the mouth tight. Where the grain reverses, "
     "a card scraper takes it smooth. On a saw, a zero-clearance insert or blue tape on the cut line; on a router or "
     "jointer, lighter passes. Torn already: scrape or sand it out, or a damp cloth and an iron to lift a dent."),
    (r"\b(?:use|using|set up|adjust)\w*\b (?:a |my |the )?(?:hand |bench |block |jack |smoothing |no\.? ?\d )?plane\b"
     r"(?! ticket| flight| trip)",
     "Using a hand plane: the iron sharp and set to take a paper-thin shaving, square to the sole (the lateral lever). "
     "Read the grain and plane downhill with it. Press on the front knob as you start, both hands through the middle, "
     "and the back at the end of the stroke so you don't round the ends. Skew it for tough grain. Check flatness with a "
     "straightedge and winding sticks. Lay it on its side when you set it down."),
    (r"\bjoint\w*\b (?:a |the |my )?(?:board|edge|face)\b|\buse (?:a |the )?jointer\b",
     "Jointing a board: on a jointer, the face first (cupped side down), then the edge against the fence, with the guard "
     "in place, push blocks once your hands near the cutter, at most 1/16 inch a pass. Never joint a piece shorter than "
     "12 inches or end grain. By hand, a long jointer plane, checked with a straightedge."),
    (r"\bflatten\w*\b (?:a |the |my )?(?:board|slab|panel|top)\b[^?]*\b(?:without|no) (?:a )?jointer\b|"
     r"\bflatten\w*\b (?:a |the |my )?(?:slab|board) (?:with a router|by hand)\b",
     "Flattening without a jointer: a router sled (the board shimmed so it can't rock, a straight bit taking light "
     "passes across), or a planer sled (the board shimmed and hot-glued on a flat carrier through the planer, then "
     "flipped). By hand, winding sticks to find the high corners, a scrub or jack plane across and diagonally, then a "
     "smoother along the grain."),
    (r"\b(?:prevent|avoid|stop)\w*\b (?:table saw )?kickback\b|\bkickback\b[^?]*\btable saw\b",
     "Preventing table saw kickback: the riving knife or splitter on and the guard in place for every through cut; the "
     "fence parallel to the blade; never the fence and the miter gauge together, and never freehand. Stand to the side "
     "of the blade, use a push stick for anything under 6 inches wide, set the blade about 1/4 inch above the wood, and "
     "never reach over it. Let the blade stop before you clear offcuts. Wear eye and ear protection, no gloves."),
    (r"\bwhat(?:'s| is| does)\b[^?]*\briving knife\b",
     "A riving knife is the curved metal fin behind a table saw blade that rises and falls with it. It keeps the cut "
     "from closing up and pinching the board against the back of the blade, which is what throws it back at you "
     "(kickback). Keep it on for every through cut; take it off only for dadoes and other cuts that don't go through, "
     "and put it back after."),
    (r"\b(?:make|carve|making)\b (?:a )?(?:wooden )?bowl\b[^?]*\b(?:without|no) (?:a )?lathe\b|\bcarve (?:a )?(?:wooden )?bowl\b",
     "A bowl without a lathe: carve it green. Split a log through the pith and hew the outside with a hatchet, hollow "
     "it with an adze or a bent gouge across the grain, and refine with a hook knife; dry it slowly in a paper bag. "
     "Or the old burn-and-scrape bowl: hot coals set in a hollow and blown on through a metal tube, the char scraped "
     "out, again and again, outside on bare ground with water at hand. Carve away from your body, glove the hand "
     "holding the wood."),
    (r"\bburn\w*\b (?:a |the )?(?:designs?|patterns?|pictures?|letters?|names?|logos?|art)\b (?:in|into|on|onto)\b|"
     r"\bwood ?burn\w*\b|\bpyrograph\w*\b",
     "Burning a design into wood (pyrography): pencil the design on light, plain wood (basswood, birch, poplar, maple), "
     "and trace it with a woodburning pen, letting the heat do the work rather than pressing. Lower heat for light "
     "shading. Never burn painted, stained, treated or pressure-treated wood, MDF or plywood (the glues and chemicals "
     "give off toxic smoke), and work with a fan pulling smoke away. The tip burns skin: rest the pen in its stand, and "
     "unplug it when you step away."),
    (r"\bmill\w*\b (?:a |my |the )?(?:logs?|trees?)\b (?:in)?to (?:lumber|boards|slabs)\b|\bchainsaw mill\b|\balaskan mill\b",
     "Milling a log into lumber: a chainsaw mill (an Alaskan) or a bandsaw mill. Raise the log on cradles, screw a "
     "straight rail or ladder on top for the first cut, then run the mill off each flat face. A ripping chain cuts "
     "faster. Chaps, a helmet with a face shield, ear protection, and a second person nearby: logs roll and saws kick. "
     "Seal the board ends, sticker and stack them level in shade with a weight on top, and air-dry about a year per "
     "inch."),
    (r"\bstabiliz\w*\b[^?]*\b(?:spalted|punky|soft|rotten|burl)\b|\bspalted\b[^?]*\b(?:stabiliz\w*|harden)\b",
     "Stabilizing spalted wood: spalting is fungus, so soft, punky spots need hardening: soak them with thin CA glue or "
     "a penetrating epoxy, or for small blanks a vacuum chamber with a stabilizing resin (Cactus Juice) then oven "
     "curing. Spalted wood's dust carries fungal spores: wear a real respirator (an N95 at least) and use dust "
     "collection when you sand or turn it."),
)


def _etsy_money(context) -> str:
    """What an Etsy shop makes and its fees, as US figures written as such outside the US (core/buying_prices)."""
    from core.buying_prices import _m, _where

    return (f"Most Etsy shops are small: many sell a few hundred to a few thousand dollars' worth a year, and a "
            f"steady side income takes a niche, good photos and a few dozen listings. The fees ({_where(context)}): "
            f"{_m(context, 0.20)} a listing (each 4 months or each sale), 6.5% of the sale and shipping, and about 3% "
            f"plus {_m(context, 0.25)} for the payment; offsite ads take 12 to 15% of a sale they bring. So price for "
            "about 10% in fees plus your costs, time and margin. Ask \"what should I charge for my prints?\" for "
            "yours.")


def _quilt_prices(context) -> str:
    """What handmade quilts usually sell for: his currency in the US, else US dollars written as such, never his own
    sign on a US figure (core/buying_prices' `_m` and `_where`, the review)."""
    from core.buying_prices import _m, _where

    def m(value):
        """A figure as core/buying_prices says one."""
        return _m(context, value)

    return (f"Handmade quilts usually sell for ({_where(context)}): a baby quilt about {m(100)} to {m(250)}, a throw "
            f"{m(150)} to {m(400)}, a queen {m(400)} to {m(1000)} and more for hand quilting; a common floor is materials "
            "times three, or materials plus your hours at a fair rate (a queen is often 40 to 80 hours, which is why they "
            f"sell high). Long-arm quilting by someone else runs about {m(0.02)} to {m(0.03)} a square inch.")


def craft_rule(context, words: str = "") -> Optional[str]:
    """Pure logic but for his country. The craft or trade's first steps his words ask about (`WOOD_HOW` first, then
    `RULES`: an answer, or a function of his context for one with money in it), or None."""
    said = str(words or "")
    for pattern, answer in WOOD_HOW + RULES:  # the wood shop's narrow rows first (2026-12-11)
        if re.search(pattern, said, re.I):
            return answer(context) if callable(answer) else answer
    return None


def register_craft_rule_actions(registry) -> None:
    """Registers craft_rule (the Toolbox's, beside the shop's rules): read only, his own words."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="craft_rule", domain="toolbox",
        description="Crafts and trades: blacksmithing and a forge, hardening and tempering, bark tanning, sewing "
                    "leather and belt leather, a workbench, cutting boards' wood and oil, carving spoons and carving "
                    "woods, spinning, felting, knitting, buttons, quilts, baskets, soap without lye, paper, brazing "
                    "and sweating copper.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: craft_rule(c, str(a.get("question") or "")) or (
            "Which craft? I know blacksmithing, steel, leather, workbenches, cutting boards, spoons, spinning, "
            "felting, knitting, buttons, quilts, baskets, soap, paper, brazing and copper pipe."),
        prompt_arg="question", trigger_phrases=("blacksmithing", "temper steel", "saddle stitch")))
