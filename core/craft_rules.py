"""
core.craft_rules
==================

The homestead's crafts and trades, in code (a crafts sweep, 2026-12-02: each went to the model). A sewing sweep
(2026-12-13) put `SEWING` first of all (the machine, garments, quilting and quick projects), then a chainsaw sweep's
`CHAINSAW` (saws, chains, carburetors, felling, limbing, firewood and when to call an
arborist), then a welding sweep's `WELDING` (machines, settings, faults, positions, metals, gear, fumes and safety), then
an epoxy sweep's `EPOXY` (river tables, molds, pours, curing, finishing and safety); a 3D printing sweep
put `PRINTING` next: bed leveling (auto-calibrating printers do it themselves), the first
layer, z offset, stringing, warping, PLA's temperature, PLA and PETG, strength, drying and storing filament, infill,
walls, layer height, supports, brims and rafts, layer shifts, under-extrusion, clogs and nozzles, e-steps,
retraction, slicers, design and CAD, threads, fits, smoothing, painting, PLA and food, outdoor parts, TPU, ASA and
selling (others' designs only by their license). A cutting board sweep
(2026-12-12) put `BOARDS` first of all: edge grain, woods to avoid, oak, thickness and size, flattening end grain
(never through a planer), a glue-up, juice grooves, handles, feet, edges, raising the grain, cracks and warps,
cleaning, the dishwasher, sanitizing, stains, charcuterie, serving, bread and pastry boards, a butcher block,
patterns, engraving, epoxy, the time it takes, pricing and a care card. A knifemaking sweep
(2026-12-12) put `KNIVES` first of all: a knife from a file, steels and 1084, quench oil, normalizing, decarb,
testing hardness, warps and cracks, grinding and the grinds, handles (scales, pins, wood, a hidden tang), a guard,
etching and a maker's mark, a strop, serrated edges, chips and rust, kydex, a belt grinder, a knife without a forge,
damascus, a kitchen knife and its thickness, pricing and selling (check his own laws). A studio pottery sweep
(2026-12-12) put `POTTERY` first of all: centering, throwing a bowl and a mug, handles, trimming, leather-hard and
bone-dry, drying and its cracks, bisque, cones, earthenware and stoneware, glazing, glaze thickness, crawling,
crazing and pinholes, making glaze, glaze food safety, loading, timing and costing a kiln firing (`_kiln_cost`, in his
currency), buying and venting a kiln, wedging, reclaim, slip, underglaze, slabs, raku, pricing and what sells,
dishwasher-safe ware, a wheel, keeping clay moist and signing. A workshop setup sweep
(2026-12-12) put `WORKSHOP` first of all: a small shop, first tools, a table saw or bandsaw, dust collection and its
size, a shop vac, cooling, wiring and outlets (a licensed electrician for the panel), light, the floor, a bench's
height, organizing, a lumber rack, clamps, a French cleat wall, soundproofing, humidity, a garage shop, mobile bases,
fire, safety gear, a finishing room, a router table, a crosscut sled, an outfeed table, and tuning a table saw and
a bandsaw. A wood finishing sweep (2026-12-12) put `FINISHING` first of all: polyurethane's kinds, brush marks, coats and
sanding between them, wipe-on poly, Danish, tung, boiled linseed and hardwax oils (each with `_RAGS`), shellac and
French polish, lacquer and spraying, staining evenly, conditioner, gel stain, cherry, ebonizing, grain filler, a
tacky finish, fisheyes, rubbing out, durability, outdoor and tabletop finishes, refinishing, stripping, water rings,
scratches, wax and food safety. A clay and crafts
sweep (2026-12-12) put `CLAY` first: finding and processing wild clay, pinch and coil pots, grog, drying before firing,
a pit kiln and its heat (the burn rules, `_PITFIRE`), a wood stove, why a pot cracks, wild clay not food safe, an ash
glaze, cutting willow, vine, pine needle and cattail baskets, walnut ink, drawing charcoal, milk and natural paint,
broomcorn and a broom, a burl bowl, a corn husk doll and a clay soap dish. A fiber sweep (2026-12-12) put `FIBER` first: skirting a
fleece, hand carders, a drop spindle, a spinning wheel, plying, setting the twist, mordants and alum, onion skin,
walnut hull and indigo dyes (the dye pot kept out of the kitchen, `_DYEPOT`), needle felting, felted soap, a loom
warped and woven, a frame loom, a rigid heddle, a willow basket, flax to linen, casting on, a braided rug, storing
and selling fleece. A hide and leather
sweep (2026-12-12) put `LEATHER` next: brain tanning and smoking (chronic wasting disease named), fleshing, salting,
rawhide, softening, cowhide, sheepskin, buckskin, the saddle stitch, thread, holes, cutting, dyeing, edges, a sheath,
moccasins, tears, stretching, vegetable tanning, sinew, hide glue, a pouch, a saddle's care,
storing a hide and carding wool. `craft_rule`
answers by what his words ask (`RULES`, each needing its subject, the safety in the answer): starting blacksmithing and
a forge, hardening and tempering steel, bark-tanning a hide, sewing leather and a belt's leather, building a
workbench, the wood and the oil for a cutting board, a forge's heats and fuel, a candle's wick, what a quilt sells for,
selling online (what sells on Etsy, its fees and what a shop makes, in US dollars written as such abroad; Facebook
Marketplace), carving a spoon and the woods for carving, spinning, felting and
starting to knit, sewing a button, a first quilt, a basket, soap without lye, paper, brazing and sweating copper pipe,
and (a metalwork sweep, 2026-12-11) annealing steel and what a forge is made of.
A leather goods sweep (2026-12-12) puts `LEATHERGOODS` before everything: a belt, a wallet, an axe mask, leather's
weight, chrome-tan, stitching chisels, even dye and sealing it, stamping, tooling, casing, wet-molding, rivets, snaps,
a belt's holes, skiving, glue, a scratch, waterproofing, patterns, pricing, a leather knife's strop, starter tools,
a journal cover, a dog collar, stretch and a tool roll.
A joinery and furniture sweep (2026-12-12) puts `JOINERY` after it: dovetails, a half lap, box joints,
rabbets, pocket screws, biscuits, a Domino, a bridle joint, drawboring, the strongest joint, clamps, squeeze-out,
glue, a tabletop and wood movement, a bookshelf, a table, drawers, a frame-and-panel door, squaring a cabinet, a
loose chair, a blanket chest, a Shaker box, steam bending, a cut list, milling rough lumber, snipe, table saw safety
and a tight miter.
A lumber and sawmilling sweep (2026-12-12) puts `LUMBER` after it: a milling chain, quartersawing and
flat-sawing, warping and sealed ends, end checks, moisture for furniture, a solar kiln, free wood and tree services,
figure, crotches and burls, toxic woods, cedar boards, handle wood, bowl and outdoor woods, oak from ash, identifying
wood, a board foot, a walnut log's worth, selling and storing lumber, powderpost beetles, killing bugs, and kiln- or
air-dried.
A woodturning, carving and finishing sweep (2026-12-12) puts `WOODTURN` after it: a hook knife, drying
and cracked spoons, a bowl's finish, an end-grain board, walnut, oiling a board, rough-turning and
drying a bowl, warping, lathe speed, a catch, friction polish, spalted wood, epoxy and CA fills, a glass-smooth
finish, tung and linseed oil and their rags, time between coats, blotchy stain, a live-edge table and slabs.
A soap and candle sweep (2026-12-12) puts `SOAP` after it: lye's danger and a splash on the skin, a lye
calculation, soda ash, melt-and-pour, body butter, beard oil, pricing soap and a wax's flash point.
A home-making sweep (2026-12-12) puts `HOMEMADE` first: hot-process and liquid soap, superfat, trace, lye from wood
ash, soft and crumbly soap, oils and scent for soap, laundry soap, tunneling candles and candles of beeswax, tallow
or dipped, infused oil, lotion, deodorant, a tincture, beeswax wraps, shampoo bars, toothpaste, bath bombs, a
poultice, herbal tea, drying herbs, an oil lamp, rush lights, natural dyes, soap molds and fire cider; lye's safety
(`LYE`) rides on each soap answer that uses it, and the remedies carry `HERBS`.
And (a woodworking sweep, 2026-12-11, `WOOD_HOW`, checked first) spoon butter, woods for spoons, finishing a spoon,
mineral oil's safety, sharpening a carving knife and a gouge, turning a bowl, a bowl cracking and drying a green
one, keeping wood from cracking, sealing end grain, moisture content and a meter, making a cutting board, a panel
glue-up, food-safe glue, sanding and grits, polyurethane, tearout, a hand plane, jointing and flattening, table saw
kickback and a riving knife, a bowl without a lathe, woodburning, milling a log and stabilizing spalted wood.
And (a mending sweep, 2026-12-11, `MEND_HOW`, checked before them) patching clothes and gloves, darning, hemming, a
zipper, threading and unjamming a sewing machine, a straight seam, a ripped seam, waterproofing boots and a jacket, a
tent's hole, repairing and resoling boots, leather's care, sharpening scissors, a granny square, a rag rug, a snag, an
unshrunk sweater, a backpack strap, a canvas tarp, a feed sack tote, soap with lye (the safety first), lip balm, a salve
and cordage from plants. A second mending sweep (2026-12-13, `MEND_TWO`, checked first; a thirty-ninth mixed sweep, 2026-12-15, added a
breaking needle, puckering, a wavy seam, tight knitting, a dropped stitch, splitting yarn, a curling scarf, curving
crochet, quilt corners, fraying, soda ash (soap that didn't set joined the soft soap row), candle sinkholes and a
candle going out, a split carving, sticky clay, wool that won't felt, cracking paint and puckered embroidery): threading a needle, a
knot in the thread, a backstitch and a running stitch, sewing on a patch, taking in a shirt, canvas, a whole tent's
repair (a hole keeps the row above), a pocket, sleeves, thread for jeans, a blind hem, a down jacket and work pants'
knees.

The usual practice, said as such; the guild, the class and the tool's manual come next. Read only.
A power tool sweep (2026-12-13) puts `POWER_TOOLS` first: saws and blades, a router's feed, drills, drilling concrete
and tile, the grinder, oscillating tool and reciprocating saw, sanders, a planer, a nail gun, a compressor, cordless
batteries, a beginner's tools, hole saws, spade bits and countersinking.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# Soap, candles, salves and the home apothecary, checked first (a home-making sweep, 2026-12-12: 27 of 40 went to the
# model). Lye's safety rides on every soap answer that uses it; the remedies say what they aren't.
LYE = (" Lye is caustic: goggles, gloves and long sleeves, good air, children and pets away, lye always into water, "
       "never water into lye; lye in an eye takes 15 minutes of running water and then help.")
HERBS = (" Ask a doctor or pharmacist first when pregnant or nursing, for a child, or alongside medicines, and see one "
         "for anything that doesn't clear up.")
def _walnut_log(context) -> str:
    """What a walnut log is worth, the figures in his currency (`core.region.money`)."""
    from core.region import money

    return ("A walnut log's worth depends on its size, straightness and defects: a buyer pays by the board foot "
            "(Doyle scale) for logs about 16 in or more across the small end, 8 ft or longer, straight, with no limbs, "
            f"nails or rot showing. Ordinary sawlogs often bring roughly {money(1, ',.0f')} to {money(3, ',.0f')} a "
            f"board foot at the mill; a clear, veneer-grade log can bring much more, {money(5, ',.0f')} or above, and "
            "a small, crooked or yard tree with metal in it often nothing. Get two or three bids from mills or log "
            "buyers, never sell standing trees on one offer, and tell me the log's diameter and length to scale it.")


def _leather_price(context) -> str:
    """Pricing leather goods, pointing to her own pricing from his costs."""
    return ("Pricing leather goods: the leather by the square foot each piece uses (with waste, about a third more), "
            "thread, hardware, dye and finish, plus your hours at a wage you'd take, plus a share of tools and fees; "
            "wholesale about twice the materials and labor, retail about twice that. Hand-stitched work earns its "
            "price: say so on the tag. Check what similar handmade belts and wallets sell for at your markets and "
            "online, and ask \"what should I charge for\" a piece and I'll work it out from your costs.")


# Sewing and quilting (a sewing sweep, 2026-12-13: 33 of 40 went to the model, and how often to change the needle got
# "which job on which thing?"), checked first: the bobbin, thread breaking, skipped stitches, bunching, tension,
# needles, oiling, seam allowance and finishing, sergers, buttons, zippers, buttonholes, patterns and measuring,
# prewashing, beginners' fabric, quilting from start to binding, batting, quick projects, the rotary cutter, knits,
# leather, masks and canvas. Threading, straight seams, hems and patches stay the older rows'.
# Power tools (a power tool sweep, 2026-12-13: 32 of 40 went to the model): a circular saw's straight cut, blade and
# blade change, a miter saw and a 45, a jigsaw and a circle, a router and its feed, the drill and impact driver,
# drilling concrete, tile and straight, the angle grinder, oscillating tool and reciprocating saw, orbital and belt
# sanders, a planer, a nail gun, an air compressor's size and draining, cordless batteries, a beginner's first tools,
# hole saws, spade bits and countersinking. Checked first.
POWER_TOOLS = (
    (r"\bstraight\b[^?]*\bcircular saw\b|\bcircular saw\b[^?]*\bstraight\b|"
     r"\bcut\w* (?:a |the |my )?(?:2 ?x ?\d+|two by \w+|board|stud|plank|plywood|sheet of plywood) straight\b",  # a 2x4: sweep 508
     "A straight cut with a circular saw: clamp a straightedge (a factory edge of plywood, a level, or a track) as a "
     "fence, offset by the distance from the blade to the edge of the saw's base. Set the blade 1/4 in below the "
     "wood, support both sides so the cut doesn't pinch, keep the cord clear, and let the saw reach full speed before "
     "the cut. A homemade cutting guide (a 1/4 in base with a fence screwed on, trimmed by the saw) makes it exact."),
    (r"\bwhat (?:blade|saw blade)\b[^?]*\bplywood\b|\bblade for (?:cutting )?plywood\b",
     "A blade for plywood: fine-toothed, 60 to 80 teeth on a 10 in table or miter saw, or 40 or more (or a plywood "
     "blade) on a 7 1/4 in circular saw, for less splintering. Score the line or put painter's tape over it; the good "
     "face goes down on a circular saw (it cuts on the up stroke) and up on a table saw."),
    (r"\b(?:change|replac\w*|swap)\b[^?]*\b(?:circular |skill ?)saw blade\b|\bcircular saw\b[^?]*\b(?:new|change) blade\b",
     "Changing a circular saw blade: unplug it or pull the battery. Press the arbor lock (or wedge the blade in "
     "scrap), loosen the arbor bolt with the saw's wrench (on most saws, turn it the way the blade spins), lift the "
     "guard, and take out the outer washer and blade. The new one goes on with its teeth pointing up at the front "
     "and the arrow matching the saw's arrow; washer, bolt snug, lock released, guard checked to spring back."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:compound |sliding )?miter saw\b",
     "Using a miter saw: wood held flat against the fence and table (clamp short pieces; never hold within 6 in of "
     "the blade), let it reach full speed, lower it slowly through, and let it stop before lifting. Set angles on the "
     "miter scale (left and right) and bevel. Mark on the waste side of the line, and cut a test piece first. Safety "
     "glasses and hearing protection; long boards supported at the far end."),
    (r"\bhow (?:do|can|should) (?:i|we|you) cut a 45(?: |-)?degree angle\b|\b45 (?:degree )?angle\b",
     "Cutting a 45: on a miter saw, swing it to the 45 stop and lock it; on a circular saw, a speed square held "
     "against the board's edge guides it at 45; on a table saw, the miter gauge at 45 (or the blade tilted for a "
     "bevel). Test on scrap: two pieces should make a true 90 with a square. For trim, cut a hair long and sneak up."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?jig ?saw\b",
     "Using a jigsaw: the right blade (fine teeth for clean cuts and curves, coarse for fast, a metal blade for "
     "metal), the wood clamped with the line overhanging, the shoe flat on the wood, full speed before the blade "
     "touches, and let it cut at its pace: pushing bends the blade. For tight curves, relief cuts first. It cuts on "
     "the up stroke: good face down."),
    (r"\bcut\w*\b[^?]*\b(?:a )?circles?\b[^?]*\b(?:wood|plywood|board)\b|\bcircle in (?:wood|plywood)\b",
     "Cutting a circle in wood: small (up to about 6 in), a hole saw in a drill. Larger: draw it with a compass or a "
     "string and pencil, drill a starter hole inside the line, and cut with a jigsaw, staying on the waste side, then "
     "sand to the line. Cleanest: a router on a circle jig (a strip of plywood pinned at the center), several shallow "
     "passes, or a band saw."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:wood )?router\b(?! table)|\bfeed\b[^?]*\brouter\b|\brouter\b[^?]*\b(?:direction|which way)\b",
     "Using a router: unplugged to change bits, the bit at least 3/4 of its shank in the collet. Clamp the work, set "
     "a shallow depth (take deep cuts in passes of 1/4 in or less), full speed before touching, and feed against the "
     "bit's spin: handheld, move it left to right along an edge facing you, counterclockwise around the outside of a "
     "piece and clockwise inside. Feeding the wrong way (climb cutting) makes it grab and run. Glasses and ears on."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:drill driver|drill|cordless drill)\b(?![^?]*\b(?:press|bit|concrete|tile|metal)\b)",
     "Using a drill driver: the collar's numbers are the clutch: low for small screws (it slips before stripping "
     "them), higher for bigger ones; the drill symbol for drilling. Speed 1 for driving screws, 2 for drilling. Chuck "
     "the bit tight, hold it straight with your hand behind it, and let it do the work. A pilot hole stops wood "
     "splitting near an end."),
    (r"\b(?:difference|vs|versus)\b[^?]*\bimpact (?:driver|drill)\b|\bimpact driver\b[^?]*\b(?:or|vs|versus)\b[^?]*\bdrill\b",
     "A drill vs an impact driver: a drill has a clutch and a chuck for round bits, for drilling and careful driving. "
     "An impact driver hammers in quick bursts as it turns, so it drives long screws and lag bolts with little "
     "effort, taking 1/4 in hex bits; no clutch, so it can snap small screws or strip them. Most people own both: "
     "drill with one, drive with the other."),
    (r"\bdrill\w*\b[^?]*\b(?:into |in |through )?(?:concrete|brick|block|masonry|stone)\b(?! (?:screws?|anchors?))",
     "Drilling into concrete or brick: a hammer drill (or a rotary hammer for big holes) on hammer mode, a carbide "
     "masonry bit the size the anchor asks for, and a depth stop or tape flag. Start slowly, then full speed with "
     "steady pressure, pulling out now and then to clear dust; blow or vacuum the hole before the anchor. Glasses and "
     "a dust mask: concrete dust has silica. Hitting rebar: stop, move over."),
    (r"\bdrill\w*\b[^?]*\b(?:into |in |through )?(?:a )?(?:ceramic |porcelain |glass )?tiles?\b",
     "Drilling into tile: a diamond bit (porcelain) or a carbide tile bit (ceramic), never hammer mode. Masking tape "
     "over the spot stops it wandering; start at an angle to bite, then upright, slow speed, light pressure, keeping "
     "it wet (a spray bottle). Through the tile, switch to the masonry or wood bit for the wall behind. Not within an "
     "inch of the tile's edge."),
    (r"\bdrill\w*\b[^?]*\bstraight (?:holes?)?\b|\bstraight holes?\b[^?]*\bdrill\b",
     "Drilling a straight hole: a drill guide or a drill press for exact work; otherwise stand a speed square or a "
     "block with a squared edge beside the bit and sight from two directions at 90 degrees (or have someone watch "
     "from the side). Start with a small pilot or a center punch mark, keep the drill's body in line, and let the bit "
     "cut. A drilled block of hardwood makes a reusable guide."),
    (r"\b(?:angle )?grinder\b[^?]*\b(?:safe\w*|safety)\b|\buse (?:an |a |the )?angle grinder\b(?![^?]*\b(?:cut|metal)\b)",
     "An angle grinder safely: the guard on, always, between you and the wheel; a wheel rated at least the "
     "grinder's rpm and for the job (cut-off, grinding, flap), never a cut-off wheel for grinding on its face. A face "
     "shield over safety glasses, gloves, ears, and no loose clothes. Both hands, the side handle in; stand to one "
     "side as it starts and let it reach speed. Sparks away from anything that burns, and a fire watch after."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:an |a |the )?oscillating (?:multi[- ]?)?tool\b|\bmulti[- ]?tool\b[^?]*\bhow\b",
     "Using an oscillating tool: the blade for the job (wood, bi-metal for nails, carbide for grout, a sanding pad or "
     "a scraper), locked in. Low speed to start the cut, rock gently, and let the blade's teeth work, no forcing; for a "
     "plunge cut, rock in slowly. It's for flush cuts, door jambs, grout, notches and cutting in place: the tool for "
     "where nothing else fits."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:reciprocating saw|sawzall)\b",
     "Using a reciprocating saw: the right blade (wood with nails, metal, pruning), the shoe pressed firmly against "
     "the work so the saw doesn't buck, both hands, and full speed once it's in the cut. Check behind walls for wires "
     "and pipes first. It's for demolition and rough cuts: through nails, pipe and branches, not for neat work."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:an |a |the )?(?:random )?orbit(?:al)? sander\b",
     "Using an orbital sander: hook-and-loop paper lined up with the dust holes, the dust bag or a vacuum on. Turn it "
     "on resting on the wood, let its own weight do the work (pressing leaves swirls), move it slowly, about an inch a "
     "second, overlapping. Work up the grits without skipping more than one (80, 120, 180), and wipe the dust between. "
     "Off before lifting."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?belt sander\b",
     "Using a belt sander: it removes a lot fast, for flattening and stripping, not finishing. The belt's arrow "
     "matching the tool's, tracking set so it runs centered, the dust bag on. Start it above the wood, set it down "
     "flat, keep it moving with the grain, never tip it or stop in one spot (it gouges). Hold on: it pulls forward. "
     "Then an orbital sander to finish."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:thickness |bench ?top |hand )?planer\b(?![^?]*\bsnipe\b)",
     "Using a thickness planer: one face flat first (a jointer or a sled), that face down. Feed with the grain "
     "running downhill from the front, take 1/32 to 1/16 in a pass, flip end for end, and plane both faces evenly so "
     "it stays balanced. No boards shorter than about 12 in, no nails, no painted wood. Snipe at the ends: support the "
     "board level going in and out. Ears and dust collection: it's loud and makes a pile of chips."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:nail ?gun|brad nailer|framing nailer|finish nailer)\b",
     "Using a nail gun: glasses on, the sequential (single-shot) trigger rather than the bump trigger, which fires "
     "on any contact and causes most injuries. Keep the off hand well away from the nose and never brace behind the "
     "wood. The nose pressed flat and square, depth set on scrap, and disconnect the air or battery to clear a jam. "
     "Never point it at anyone."),
    (r"\bwhat size\b[^?]*\b(?:air )?compressor\b|\b(?:air )?compressor\b[^?]*\b(?:size|cfm|how big)\b",
     "Sizing an air compressor by the tool's air use (cfm at 90 psi), with a third more to spare: nailers and "
     "staplers need about 1 to 2 cfm (a 2 to 6 gallon pancake), an impact wrench 4 to 5, a die grinder or a sander 5 "
     "to 8 (and a 20 to 60 gallon tank), a paint sprayer 8 to 12, sandblasting more. Tank size only sets how long it "
     "runs before refilling: read the cfm."),
    (r"\bdrain\w*\b[^?]*\b(?:air )?compressor\b|\bcompressor\b[^?]*\bdrain\b|\b(?:air )?compressor\b[^?]*\bwater\b",  # water in it: sweep 420
     "Draining an air compressor, after every use: let the pressure drop (or bleed it off below about 10 psi), then "
     "open the drain valve at the tank's bottom and let the water and air hiss out, tipping it to empty. Close it. "
     "Water left in rusts the tank from inside, and a rusted tank can burst."),
    (r"\b(?:cordless (?:tool )?|lithium |tool )batter(?:y|ies)\b[^?]*\b(?:care|last|store|storage|charge|maintain)\b|\b(?:care|look after)\b[^?]*\b(?:cordless|tool) batter(?:y|ies)\b",
     "Cordless tool batteries: store them indoors, cool and dry (never in a hot truck or a freezing shed), at about "
     "half charge if they'll sit for months; let a hot battery cool before charging; don't run them flat every time. "
     "A damaged, swollen or wet battery goes to recycling, never back on the charger. Stick to one brand's batteries."),
    (r"\bwhat (?:power )?tools\b[^?]*\bbeginner\b|\bfirst (?:power )?tools\b|\bbeginner\b[^?]*\bpower tools\b",
     "A beginner's first power tools: a cordless drill and impact driver set (one battery brand), a circular saw, a "
     "random orbital sander, and a jigsaw; then a miter saw for square cuts. Plus a tape, a speed square, clamps, "
     "safety glasses and ear protection. A table saw and router come later, once the basics are second nature."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?hole saw\b",
     "Using a hole saw: the right size on its arbor, the pilot bit sticking out past the teeth. Low speed (big ones "
     "turn slowly), the pilot in first, then saw until the pilot comes through the back, and finish from the other "
     "side for a clean hole. Clear the sawdust often; pry the plug out through the slots. Hold on: it can twist hard."),
    (r"\bhow (?:do|can|should) (?:i|we|you) use (?:a |an |the )?(?:spade|paddle) bit\b",
     "Using a spade bit: its point on the center mark, start slowly until the edges bite, then full speed with the "
     "drill straight. Stop when the point pokes through and finish from the back so it doesn't blow out. It's fast "
     "and rough, for holes for wires and pipes; a Forstner bit cuts clean, flat-bottomed holes."),
    (r"\bcountersink\w*\b",
     "Countersinking a screw: a countersink bit (one with a pilot drill and a cone, sized to the screw, 6, 8 or 10) "
     "drills the pilot hole and the cone in one, so the screw's flat head sits flush. Set the stop collar for depth, "
     "or drill until the cone's edge is just a little wider than the head. Counterbore deeper for a wood plug."),
)


SEWING = (
    (r"\bwind\w*\b[^?]*\bbobbin\b",
     "Winding a bobbin: thread from the spool through the bobbin-winding guide (often a small disc on top), a few turns "
     "of thread round the empty bobbin by hand, the bobbin on its pin and pushed over to engage, then press the pedal; "
     "it stops itself when full. Push the pin back to sew. Use the same thread as on top, and only the bobbins made for "
     "your machine."),
    (r"\b(?:sewing machine|machine'?s?|top) thread\b[^?]*\bbreak\w*\b|\bthread\b[^?]*\bkeeps? (?:breaking|snapping)\b",
     "Thread that keeps breaking: rethread the top with the presser foot up (most problems), a new needle of the right "
     "size and type (a dull or burred one shreds thread), the spool turning freely (a spool cap the right size), top "
     "tension not too tight, good thread (old or cheap thread breaks), and lint cleared from the bobbin area."),
    (r"\bskip\w* stitch\w*\b",
     "A sewing machine skipping stitches: a new needle first (bent or dull is the usual cause), the right type for "
     "the fabric (ballpoint or stretch for knits, denim for heavy), put in fully up with the flat side to the back, "
     "rethreaded with the foot up, and the fabric not pulled while sewing. Still skipping: the timing may be off, a shop "
     "job."),
    (r"\bthread\b[^?]*\b(?:bunch\w*|nest\w*|loop\w*|tangl\w*)\b[^?]*\b(?:under\w*|bottom|bobbin)\b|\bbird'?s nest\b|"
     r"\bbobbin thread\b[^?]*\b(?:tangl\w*|bunch\w*|nest\w*|loop\w*|a mess|messy)\b",
     "Thread bunching underneath (a bird's nest) is almost always the top thread: it isn't in the tension discs. "
     "Rethread the top with the presser foot UP so the discs open, then sew with the foot down. Also check the bobbin "
     "goes in the right way round and hold both threads back for the first few stitches."),
    (r"\b(?:adjust|set|fix)\w*\b[^?]*\bthread tension\b|\btension\b[^?]*\b(?:sewing|stitch\w*|thread)\b",
     "Adjusting thread tension: sew a test on two layers of your fabric. Loops of top thread showing underneath: top "
     "tension too loose, turn the dial up. Bobbin thread pulled up to the top: top tension too tight, turn it down. "
     "Most machines sew right at about 4; rethread before changing anything, and leave the bobbin case's screw alone."),
    (r"\bneedle\b[^?]*\b(?:denim|jeans|canvas|leather|knit|stretch)\b|\b(?:what|which)\b[^?]*\bneedle\b[^?]*\bsew\w*\b",
     "Sewing machine needles by fabric: universal 80/12 for cottons; denim or jeans 90/14 to 110/18 for denim, canvas "
     "and heavy layers; ballpoint or stretch 75/11 to 90/14 for knits; leather (a wedge point) 90/14 to 110/18 for real "
     "leather; microtex 70/10 to 80/12 for fine wovens. Bigger number, thicker needle."),
    (r"\bhow often\b[^?]*\b(?:sewing machine )?needle\b|\b(?:change|replace)\b[^?]*\bsewing machine needle\b",
     "Changing a sewing machine needle: every 6 to 8 hours of sewing, at the start of each new project, or at once if "
     "it's bent, dull, skipping or making a popping sound going in. Needles are cheap; most machine trouble starts "
     "with a worn one."),
    (r"\boil\w*\b[^?]*\bsewing machine\b|\bsewing machine\b[^?]*\boil\w*\b",
     "Oiling a sewing machine: unplug it, take out the needle, bobbin and bobbin case, brush out the lint, then a drop "
     "of sewing machine oil only where the manual shows (often the hook race). Run it slowly a minute on scrap to "
     "spread it and catch extra oil. Many newer machines need none: check the manual first."),
    (r"\bseam allowance\b",
     "Seam allowance: whatever the pattern says, most often 5/8 in for US garment patterns, 1/2 or 3/8 in for many "
     "others, 1.5 cm in Europe, and 1/4 in for quilting. Keep it even by the guide lines on the throat plate, or a "
     "piece of tape as a guide."),
    (r"^(?![^?]*\b(?:drywall|sheetrock|mud|tape|roof|metal|concrete)\b)[^?]*\bfinish\w*\b[^?]*\bseams?\b|\bwithout a serger\b",
     "Finishing seams without a serger: a zigzag stitch along the raw edge (or an overcast stitch), pinking shears, a "
     "French seam (sewn twice, raw edges enclosed, best for light fabric), a flat-felled seam (jeans-strong), or "
     "binding the edges with bias tape. It stops fraying in the wash."),
    (r"\bwhat(?:'s| is) a serger\b|\bserger\b[^?]*\b(?:need|worth|for)\b",
     "A serger (an overlocker) sews a seam, trims the edge and wraps it in thread loops in one pass, with 3 to 5 "
     "threads, the way store-bought clothes are finished. Great for knits and seam finishing; it doesn't replace a "
     "regular machine (no topstitching or zippers). Threading is fiddly: tie new threads onto the old ones."),
    (r"\bsew\w*\b[^?]*\bbutton\b(?!hole)|\bbutton\b[^?]*\bsew\w*\b(?![^?]*hole)|\bbutton (?:fell|came|popped) off\b",
     "Sewing on a button: double thread knotted, come up from the back where it goes, through the holes 6 to 8 times "
     "with a pin across the top to leave slack, then pull the pin, wrap the thread round the stitches under the button "
     "a few times (the shank, so it buttons easily), and knot off at the back."),
    (r"\b(?:install|sew|put)\w*\b[^?]*\bzipper\b",
     "Putting in a zipper: baste the seam closed where the zipper goes and press it open, lay the zipper face down on "
     "the seam allowances centered on the seam, pin, then sew both sides and across the bottom from the right side with "
     "a zipper foot. Unpick the basting to open it. An invisible zipper has its own foot and goes in before the seam "
     "is sewn."),
    (r"\bbuttonholes?\b",
     "Sewing a buttonhole: mark its length (the button's width plus its thickness), interface the fabric behind it, "
     "and use the machine's buttonhole foot (put the button in its slider on 1-step machines). Practice on a scrap of the "
     "same layers. Open it with a seam ripper from the ends toward a pin at the middle so it doesn't cut through."),
    (r"\bread\w*\b[^?]*\b(?:sewing )?pattern\b",
     "Reading a sewing pattern: the envelope back gives fabric, yardage and notions by size; pick your size by your "
     "measurements on the size chart, not store sizes. Inside, the layout chart shows how to place pieces; match the "
     "grainline arrows to the fabric's straight grain, transfer notches and dots, and follow the step sheet in order."),
    (r"\b(?:take|measure)\w*\b[^?]*\bmeasurements?\b[^?]*\bsew\w*\b|\bmeasure\b[^?]*\bmyself\b[^?]*\b(?:sew\w*|pattern)\b",
     "Measurements for sewing: a soft tape, snug not tight, in underwear or close clothes: bust or chest at the "
     "fullest, waist at the narrowest (your natural waist), hips at the fullest (often 7 to 9 in below the waist), plus "
     "inseam and back waist length for some patterns. Write them down and pick sizes by them."),
    (r"\bpre-?wash\w*\b|\bwash\w*\b[^?]*\bfabric\b[^?]*\bbefore\b",
     "Prewashing fabric: wash and dry it the way you'll wash the finished thing, before cutting, so it shrinks and "
     "bleeds dye now, not later. Serge or zigzag the cut ends so they don't fray, and press it before cutting. Many "
     "quilters skip it for precuts; wash a dark red alone or with a color catcher."),
    (r"\b(?:what|which)\b[^?]*\bfabric\b[^?]*\bbeginners?\b|\bbeginners?\b[^?]*\bfabric\b",
     "Fabric for a beginner: a medium-weight woven cotton (quilting cotton, cotton poplin, linen-cotton or chambray) "
     "that doesn't slip or stretch and presses well. Avoid knits, silks, satins, sheers and plaids until you've sewn a few "
     "things."),
    (r"\bstart\w* quilting\b|\bquilting\b[^?]*\bbeginners?\b",
     "Starting quilting: a rotary cutter, a self-healing mat, a 6 by 24 in ruler, a sewing machine with a 1/4 in foot, "
     "and quilting cotton. Start with a simple quilt of squares or strips (a baby or lap size): cut accurately, sew 1/4 in "
     "seams, press, assemble the top, then sandwich, quilt straight lines with a walking foot, and bind it."),
    (r"\bcut\w*\b[^?]*\bfabric\b[^?]*\bquilt\b|\bcut\w*\b[^?]*\bquilt\b",
     "Cutting fabric for a quilt: press it, fold it selvage to selvage, square up one edge with the ruler, then cut strips "
     "across the width and cut squares or shapes from the strips. Rotary cutter away from you, ruler held firm, blade "
     "closed every time you set it down."),
    (r"\bfat quarter\b",
     "A fat quarter is a quarter yard of fabric cut fat: about 18 by 22 in (half a yard cut in half across the width), "
     "rather than a long 9 by 44 in strip. Handy for quilt blocks and small projects; sold singly or in bundles."),
    (r"\bquilt sandwich\b|\bbaste\w*\b[^?]*\bquilt\b",
     "A quilt sandwich: the backing face down, taped taut to the floor or a table (about 4 in bigger than the top all "
     "round), the batting smoothed on it, then the top face up. Baste the layers with safety pins every hand's width, "
     "or a basting spray, from the middle out, so nothing shifts while you quilt."),
    (r"\bbind\w*\b[^?]*\bquilt\b",
     "Binding a quilt: strips 2.25 to 2.5 in wide joined end to end into one long strip, pressed in half lengthwise. "
     "Sew it to the front edge with the raw edges together, mitering the corners (stop 1/4 in from the corner, fold up "
     "then down), then fold it to the back and hand-stitch or machine-stitch it down."),
    (r"\bmachine quilt\w*\b|\bquilt\w*\b[^?]*\b(?:regular|home|domestic) (?:sewing )?machine\b",
     "Machine quilting on a home machine: a walking foot for straight lines (it feeds all three layers evenly), start in "
     "the middle and work out, roll the quilt to fit under the arm, longer stitch (3 mm). Free-motion quilting uses a "
     "darning foot with the feed dogs down: practice on a small sandwich first."),
    (r"\bhow much fabric\b[^?]*\bquilt\b|\bquilt\b[^?]*\bhow much fabric\b",
     "Fabric for a quilt, roughly (top plus backing): a baby quilt about 1.5 yd top and 1.5 yd back; a lap or throw "
     "3 to 4 yd top and 3.5 to 4 yd back; a queen 7 to 9 yd top and 9 yd back (or wide backing), plus about 1/2 to 3/4 yd "
     "for binding. The pattern's own list wins."),
    (r"\bbatting\b(?! cage)",
     "Quilt batting: cotton for a flat, soft, traditional quilt that shrinks a little in the wash (crinkly look); "
     "cotton-poly blend (80/20) for easy all-round use; polyester for loft and light weight; wool for warmth and puff. "
     "Check how far apart it can be quilted (on the package)."),
    (r"\bpillow ?case\b",
     "A pillowcase (the burrito way): 3/4 yd for the body, 1/4 yd for the cuff, a 3 in strip for trim. Roll the body into "
     "the cuff and trim, sew, and turn it out so the seams are hidden; then sew the side and bottom with French seams. "
     "About an hour for a first one."),
    (r"\b(?:make|sew)\w*\b[^?]*\bcurtains?\b",
     "Making curtains: measure the window (width x 1.5 to 2 for fullness, length plus hems), hem the sides 1 in double, "
     "the bottom 2 to 4 in double, and make a rod pocket at the top (fold over enough for the rod plus 1/2 in, sew), or "
     "use clip rings. Line them for blackout or insulation."),
    (r"\btote bag\b",
     "A tote bag: two rectangles of canvas or heavy cotton (about 15 by 17 in), two straps 3 by 24 in folded and "
     "topstitched, sides and bottom sewn right sides together, corners boxed (pinch and sew across 2 in) for depth, top "
     "edge hemmed with the straps caught in, then topstitched round."),
    (r"\brotary cutter\b",
     "Using a rotary cutter: on a self-healing mat only, fabric pressed flat, a ruler held firmly with fingers away from "
     "the edge, blade against the ruler, cut away from you in one steady push. Close the blade every time you put it "
     "down; change it when it skips threads. It's razor sharp: cut-resistant glove on the ruler hand."),
    (r"\bsew\w*\b[^?]*\b(?:knits?|stretch|jersey)\b",
     "Sewing knit fabric: a ballpoint or stretch needle, a stretch stitch or narrow zigzag (or a serger), a walking foot "
     "helps, and don't pull the fabric as it feeds. Lower presser foot pressure if it waves. Twin needles hem knits "
     "neatly. Stabilize shoulder seams with clear elastic or tape."),
    (r"\bsew\w*\b[^?]*\bleather\b[^?]*\bmachine\b|\bleather\b[^?]*\bsewing machine\b",
     "Leather on a home sewing machine: thin leather only (up to about 2 to 3 oz), a leather needle (90/14 to 110/18), "
     "a Teflon or roller foot so it doesn't stick, long stitches (3.5 to 4 mm), and clips not pins (holes are "
     "permanent). Thick leather needs a heavy machine or hand stitching."),
    (r"\b(?:cloth |fabric )?face masks?\b",
     "A cloth face mask: two layers of tightly woven cotton about 9 by 6 in (a filter pocket if you like), pleated to "
     "about 3 in tall, with ear elastic or ties sewn into the sides, edges turned and stitched. A wire in the top seam "
     "fits the nose. Cloth masks catch droplets but aren't a respirator."),
    (r"\bsew\w*\b[^?]*\bcanvas\b",
     "Sewing canvas: a denim or jeans needle (100/16 to 110/18), heavy polyester or upholstery thread, a longer stitch "
     "(3 to 3.5 mm), clips instead of pins, and go slow through thick seams (a hump jumper under the foot helps). Very "
     "heavy canvas wants an industrial or walking-foot machine."),
)

def _firewood_saw(context) -> str:
    """A chainsaw for cutting firewood, with prices in his currency."""
    from core.region import money

    return ("A chainsaw for firewood: a mid-size gas saw of about 45 to 55 cc with an 18 to 20 in bar cuts most "
            f"homestead firewood all day (often {money(300, ',.0f')} to {money(550, ',.0f')} for a good one from a "
            "dealer who'll service it). A battery saw with a 16 in bar suits small trees, limbing and a few cords a year. "
            "Budget for chaps, a helmet with a face screen and ear muffs, gloves, files and a spare chain.")


# Chainsaws and firewood (a chainsaw sweep, 2026-12-13: 20 of 40 went to the model, and a leaning tree got plain
# felling, which misses the barber chair), checked first: a firewood saw (`_firewood_saw`), file size, crooked cuts,
# fuel mix, a chain that isn't oiling, the felling notch, chaps, a pinched bar, limbing, cleaning the carburetor, bar
# length, gas or battery, a new chain, flipping the bar, firewood lengths, a maul, a leaning tree, a dead tree and
# when to call an arborist. Sharpening, tension, starting, felling, bucking, seasoning, adjusting the carburetor
# and milling stay the older answers'.
CHAINSAW = (
    # a ninety-ninth mixed day (2026-12-16): the chainsaw and felling said as they are, each went to the model
    (r"\b(?:chain ?saws?|saw)\b[^?]*\b(?:chain|bar)\b[^?]*\b(?:smok\w*|hot|getting hot|burning)\b|\bchain\b[^?]*\bwon'?t oil\b|\bbar oil\b[^?]*\b(?:not|isn'?t|won'?t)\b",
     "A smoking chain or a hot bar means no oil reaching it: fill the bar oil (every time you fill the fuel), clean the "
     "oil hole on the bar and the groove, and check the oiler: run the saw above a light board and a line of oil should "
     "spray. A dull chain also smokes and makes dust instead of chips. Never cut dry."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bbog\w* down\b",
     "A chainsaw bogging in the cut: a dull chain first (it's pressing instead of cutting: sharpen), then too much "
     "push (let the saw's weight feed it), a clogged air filter, or the carburetor's high-speed mixture too rich. "
     "Run it at full throttle in the cut."),
    (r"\b(?:dust|sawdust|powder)\b[^?]*\binstead of (?:chips|curls)\b|\b(?:chain ?saws?|saw)\b[^?]*\b(?:making|throwing) (?:fine )?(?:dust|sawdust)\b",
     "Fine dust instead of chips means a dull chain. Sharpen it: a round file the right size for the chain, at the "
     "angle marked on the cutter (usually 30 degrees), the same number of strokes on every tooth, then take the depth "
     "gauges down a touch. Hitting dirt or a rock dulls it in a second."),
    (r"\bchain ?saws?\b[^?]*\bkick(?:ed|s)? ?back\b|\bkickback\b[^?]*\bchain ?saws?\b|^\s*(?:the |my )?saw kicked back\s*[.!?]*\s*$",
     "Kickback: the bar's upper nose touched wood and the saw flew up and back. If you're hurt, get help now. To "
     "prevent it: never cut with the tip, keep the chain brake working (test it each time), hold the saw firmly with "
     "both hands, thumb around the handle, stand to the side of the bar, never cut above shoulder height, and wear "
     "chaps, a helmet and face shield."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bidl\w* (?:too )?(?:fast|high)\b|\bchain\b[^?]*\b(?:spin\w*|turn\w*|mov\w*) (?:at|when) idl\w*\b",
     "A chain spinning at idle is dangerous: the idle is too high or the clutch is sticking. Turn the idle screw "
     "(marked T or LA) down until the chain stops, with the engine still running smoothly. If it keeps spinning, "
     "the clutch springs are broken: replace them before using the saw."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bbar\b[^?]*\b(?:burrs?|rails? worn|worn|uneven)\b",
     "A burr on the chainsaw bar: file the rails flat and square with a flat file (or a bar dresser), take off the "
     "burr on the outside, and flip the bar every time you sharpen so it wears evenly. Uneven rails make the saw cut "
     "crooked."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bchain\b[^?]*\b(?:broken|missing|chipped) (?:tooth|teeth|cutters?)\b",
     "A broken tooth on a chainsaw chain: one missing cutter is all right for light work if you file the others to "
     "match, but a cracked tie strap or drive link isn't safe. A chain with several broken teeth, or one that hit metal, "
     "should be replaced."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bleak\w* (?:bar )?oil\b",
     "A chainsaw leaking oil: some bar oil seeping when it sits is normal (store it on a piece of cardboard, or empty "
     "the oil tank for storage). A lot means a cracked oil line, a loose oil cap, or a worn seal; check the cap's "
     "gasket first."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bflood\w*\b",
     "A chainsaw that floods every time: you're choking it too long. Pull on full choke only until it pops (once or "
     "twice), then move to half choke or fast idle and pull until it runs. If flooded: choke off, throttle open, and "
     "pull several times; or pull the plug, dry it and pull the cord to clear it."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bwon'?t cut straight\b",
     "A saw that won't cut straight: the cutters are sharper on one side, or the bar rails are worn unevenly. File "
     "every tooth the same number of strokes, then file the bar rails square; if it still pulls, replace the chain."),
    (r"\bstumps?\b[^?]*\btoo (?:tall|high)\b",
     "A stump too tall: cut it down level with the ground (watch for dirt and rocks, which dull the chain in a "
     "second). Leave it a few inches high if you'll pull it with a tractor, since it gives leverage. A stump grinder "
     "takes it below ground."),
    (r"\b(?:branch|limb|tree|log|sapling)\b[^?]*\bunder (?:tension|pressure|load)\b|\bspring ?poles?\b",
     "A branch under tension (a spring pole) can whip out and kill. Work out which side is under compression and "
     "which under tension, cut small relief cuts on the compression side first, stand clear of where it will spring, "
     "and release it from a safe distance. Get an experienced cutter if it's big."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bchain\b[^?]*\bstretch\w*\b",
     "A chainsaw chain stretching: new chains stretch most in the first hour; retension often. A chain that keeps "
     "stretching is worn at the rivets or not getting oil: check the oiler. If the tensioner is maxed out, replace the "
     "chain (and the sprocket with every second chain)."),
    (r"\b(?:chain ?saws?|saw)\b[^?]*\bsprocket\b|\bsprocket\b[^?]*\b(?:chain ?saws?|saw)\b",
     "A worn chainsaw sprocket (grooves in the teeth) wears new chains out fast and makes them jump. Replace the "
     "sprocket, or the rim sprocket, every second chain; it comes off behind the clutch drum."),
    (r"\b(?:what|which)\b[^?]*\bchainsaw\b[^?]*\b(?:buy|get)\b|\bwhat size (?:of )?chainsaw\b|\b(?:how big|how much) (?:of )?(?:a )?chainsaw\b",  # size: sweep 458
     _firewood_saw),
    (r"\bfile\b[^?]*\bchain(?:saw)?\b|\bchain(?:saw)?\b[^?]*\bfile size\b",
     "The file size for a chainsaw chain is stamped on its drive links or the box, and set by its pitch: most 3/8 in "
     "low-profile chains take a 5/32 in (4.0 mm) round file, .325 in chains 3/16 in (4.8 mm), full 3/8 in chains 7/32 "
     "in (5.5 mm). Use a file guide at the angle marked on the cutters (often 30 degrees), and a flat file and depth "
     "gauge tool for the rakers."),
    (r"\bchainsaw\b[^?]*\b(?:crooked|curv\w*|pull\w* to one side)\b|\bcuts? crooked\b",
     "A chainsaw cutting crooked: the cutters on one side are duller or shorter than the other (file every cutter the "
     "same number of strokes, the same angle), one side hit a rock or dirt, or the bar is worn uneven (dress the rails "
     "flat with a file and flip it). A new chain on a worn bar still cuts crooked."),
    (r"\b(?:fuel|gas|oil) mix\b|\bmix\b[^?]*\b(?:chainsaw|two[- ]stroke|2[- ]stroke)\b",
     "A chainsaw's fuel mix: most modern saws take 50:1 (2.6 fl oz of two-stroke oil to 1 gallon of gas; 20 ml to 1 "
     "liter), but go by the manual. Fresh gas of 89 octane or more, ethanol-free if you can (or no more than 10% "
     "ethanol), mixed in a can, not the saw, and used within a month or with a stabilizer. Never straight gas: it "
     "seizes the engine."),
    (r"\bchainsaw\b[^?]*\bnot oiling\b|\bchain\b[^?]*\bnot (?:getting )?oil\w*\b|\boiler\b[^?]*\bchainsaw\b",
     "A chainsaw that isn't oiling the chain: check the bar oil tank's full, clean the oil hole on the bar and the "
     "groove (sawdust packs them), clean the oil port on the saw's body, check the oil filter in the tank, and turn "
     "the oiler adjustment up. Test: run it at speed over cardboard; a line of oil should fly off the nose. Still "
     "nothing: the oil pump or its drive worm needs replacing."),
    (r"\bfelling notch\b|\bnotch\b[^?]*\b(?:tree|fell\w*)\b|\bface cut\b",
     "A felling notch (the face cut) points where the tree falls: about a fifth to a quarter of the way into the trunk, "
     "on the side it will fall, an open-face notch of about 70 degrees or a conventional 45. The back cut comes from "
     "the other side, level with the notch's point or a little above, and stops short to leave a hinge about a tenth "
     "of the trunk's width. The hinge steers the fall: never cut through it."),
    (r"\bchainsaw chaps\b|\bchaps\b",
     "Chainsaw chaps are leg covers with layers of long, tough fibers: if the moving chain touches them, the fibers "
     "pull out and jam the sprocket in a split second, stopping the chain before it reaches your leg. Buy chaps rated "
     "to the standard (UL or EN 381), long enough to reach your boot tops, and replace them once they've been cut."),
    (r"\bpinch\w*\b[^?]*\b(?:log|bar|chainsaw|saw)\b|\b(?:log|bar|chainsaw|saw)\b[^?]*\bpinch\w*\b|\bbar\b[^?]*\bstuck\b",
     "A pinched log or stuck bar: stop the saw, never yank it. Lift or lever the log to open the cut, drive a plastic "
     "felling wedge in the kerf behind the bar, or cut the log from the other side with a second saw or a bow saw to "
     "free it (stay clear of where it drops). Next time read the tension: cut the compressed side first, a third of the "
     "way, then finish from the other."),
    (r"\blimb\w*\b[^?]*\b(?:tree|log|branch\w*)\b",
     "Limbing a fallen tree: stand on the uphill side with the trunk between you and the saw, work from the base to the "
     "top, cut branches on the far side with the bar's bottom and keep the trunk between you and the chain. Leave the "
     "branches it's resting on till last; watch for bent branches under tension, which spring. Never cut with the "
     "bar's tip, and never above shoulder height."),
    (r"\bclean\w*\b[^?]*\bcarb\w*\b",
     "Cleaning a chainsaw's carburetor: drain the fuel, take off the air filter and remove the carb, then open it and "
     "spray carb cleaner through every passage, the screen and the jets (no wire in the jets); replace the gaskets and "
     "diaphragms if they're stiff (a rebuild kit). Often the fuel filter in the tank and the fuel line are the real "
     "fault: replace them while you're in there."),
    (r"\bhow long\b[^?]*\bchainsaw bar\b|\bbar length\b|\bchainsaw\b[^?]*\bbar\b[^?]*\b(?:long|size)\b",
     "Chainsaw bar length: a bar about 2 in longer than the thickest wood you'll usually cut. 16 in suits limbing and "
     "small trees, 18 to 20 in most firewood, 24 in and up big trees on a bigger saw. A shorter bar is lighter, faster "
     "and safer: don't put a longer bar on a small saw than its manual allows."),
    (r"\b(?:gas|battery|electric)\b[^?]*\b(?:gas|battery|electric) chainsaw\b|\bchainsaw\b[^?]*\b(?:gas or battery|battery or gas)\b",
     "Gas or battery chainsaw: battery saws are quiet, start every time, need no fuel mix or carb work, and suit "
     "limbing, small trees and a few cords a year, but batteries run 20 to 40 minutes of cutting each. Gas saws have "
     "more power and run all day on a can: better for felling big trees and cutting a winter's firewood. Same safety "
     "gear for both."),
    (r"\b(?:replace|change|put on)\b[^?]*\bchain(?:saw)? chain\b|\bnew chain\b[^?]*\bchainsaw\b|\b(?:replace|change)\b[^?]*\bchainsaw chain\b",
     "Replacing a chainsaw chain: engine off, gloves on. Loosen the bar nuts and slack the tensioner, take off the "
     "side cover, lift the old chain off. Fit the new one round the sprocket and into the bar's groove with the "
     "cutters on top facing forward (toward the nose), put the cover on loosely, tension it, then tighten the nuts with "
     "the nose held up. Match the new chain's pitch, gauge and drive-link count to the bar."),
    (r"\bflip\w*\b[^?]*\bbar\b",
     "Flipping a chainsaw bar: each time you change or sharpen the chain, or every few tanks, turn the bar over so the "
     "rails wear evenly. Clean the groove and oil holes while it's off, file off any burr on the rails, and grease the "
     "nose sprocket if it has a grease hole."),
    (r"\bcut\w*\b[^?]*\bfirewood\b[^?]*\blength\b|\bhow long\b[^?]*\bfirewood\b[^?]*\bcut\b|\bfirewood length\b",
     "Cutting firewood to length: measure your stove's firebox and cut about 3 in shorter (16 in is the common length; "
     "small stoves take 12 in). Mark the log with a stick cut to length or a measuring guide on the saw, cut on a "
     "sawbuck or with the log raised so the chain stays out of the dirt, which dulls it at once."),
    (r"\bmaul\b|\bsplitting axe\b",
     "A splitting maul or axe: a 6 to 8 lb maul with a wide wedge head splits big, tough rounds (and the back drives "
     "wedges); a 3 to 5 lb splitting axe is faster and easier on straight-grained wood. A fiberglass or composite "
     "handle survives an overstrike. Let the head's weight do the work, and aim for cracks already in the round."),
    (r"\blean\w*\b[^?]*\btree\b|\btree\b[^?]*\blean\w*\b",
     "A leaning tree is dangerous to fell: a plain back cut can split it up the trunk (a barber chair) and throw the "
     "butt back at you. Small leaners: a notch on the lean side, then a bore cut through the middle leaving a hinge and "
     "a back strap, then cut the strap last from the side. Big leaners, a lean toward a building or lines, or any "
     "doubt: call an arborist. Full gear and two escape routes at 45 degrees behind."),
    (r"\bdead tree\b",
     "A dead tree is more dangerous than a live one: dead branches (widowmakers) fall without warning when you cut or "
     "hit it, and rotten wood doesn't hold a hinge, so it can fall the wrong way. Look up first; if it's near a "
     "building or lines, big, or hollow, call an arborist. Small and clear: a helmet, no wedge-pounding under dead "
     "limbs, and a quick fell with good escape routes."),
    (r"\barborist\b|\btree (?:service|surgeon|company)\b",
     "Call an arborist when a tree is near a house, lines, a road or a neighbor's property; bigger than your saw's bar "
     "or your experience; leaning, dead, hollow or split; hung up in another tree; or needs climbing. Hire a certified "
     "arborist with insurance and get a written quote. Never cut near power lines yourself: call the utility."),
)

def _beginner_welder(context) -> str:
    """A first welder's advice, with prices in his currency."""
    from core.region import money

    return ("A first welder: a small inverter MIG that also runs flux-core wire, about 140 amps on a 120 V outlet (or a "
            "dual 120/240 V one to grow into), is the easiest to learn: it welds sheet metal to about 1/4 in steel. Often "
            f"{money(200, ',.0f')} to {money(600, ',.0f')}. A stick welder is cheaper and better outdoors on dirty farm "
            "steel; TIG is for later. Add an auto-darkening helmet, leather gloves, a grinder and clamps.")


# Welding (a welding sweep, 2026-12-12: 26 of 40 went to the model, and what to wear welding got the closet), checked
# first: a first welder (`_beginner_welder`), stick, welding without gas, settings, striking an arc, porosity,
# spatter, penetration, thick steel, vertical and overhead, aluminum and stainless, helmets and shades, what to wear,
# fumes, arc eye, duty cycle, a 120 V outlet, a generator, warping, grinding a weld, practice, a trailer hitch, a
# welding table, and cutting with a torch. MIG and TIG, flux core, rods, holes, thin sheet and cast iron stay the
# older answers'.
WELDING = (
    # a ninety-fifth mixed day (2026-12-16): the forge, welding and metalwork said as they are, each went to the model
    (r"\bforge\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|can'?t|not) (?:get |getting )?(?:hot|heat\w*)\b",
     "A forge that won't get hot enough: in a coal forge, a dirty fire (clinker blocking the air: dig it out and build "
     "a fresh coked heart), too little or too much air, or the steel sitting above the hot spot instead of in it. In a "
     "gas forge, too little pressure, a wrong mix, or too big an opening losing heat; close up the doors with fire brick."),
    (r"\bcoal forge\b[^?]*\b(?:smok\w*)\b|\bforge\b[^?]*\bsmok(?:y|ing|es)\b",
     "A smoky coal forge: fresh coal smokes until it cokes. Build the fire with coke in the middle and fresh coal "
     "banked around it to cook, light it with enough air, and keep the fire compact. Use bituminous smithing coal (low "
     "sulfur); a good hood or side-draft chimney and an open door carry the smoke out."),
    (r"\b(?:knife|blade|steel)\b[^?]*\b(?:won'?t|doesn'?t) (?:hold|keep) (?:an |its |the )?edge\b[^?]*\bheat ?treat\w*\b",
     "A knife that won't hold an edge after heat treating didn't harden: test with a file (it should skate). Causes: "
     "not hot enough (check with a magnet: harden just past nonmagnetic), too slow a quench for that steel (1084 takes "
     "warm canola, W1 water or brine), or tempered too hot (blue). Normalize three times and harden again."),
    (r"\b(?:steel|blade|knife)\b[^?]*\btoo (?:hard|brittle)\b|\b(?:steel|blade|knife)\b[^?]*\bbrittle\b",
     "Steel too hard and brittle was hardened but not tempered enough. Temper right after the quench: two hour-long "
     "cycles in a kitchen oven at about 400 F for most knife steels (a light straw color), cooling between. Higher "
     "(bronze, 450 to 500 F) for tougher tools like chisels and axes; never skip it."),
    (r"\bfile\b[^?]*\bskat\w*\b[^?]*\b(?:steel|blade|knife|bar|stock|iron|metal|hole|anvil|forge|billet|hot)\b",
     "A file skating on the blade means it hardened: that's the test you want after the quench. Now temper it right "
     "away (about 400 F, two hour-long cycles) so it isn't brittle; after tempering a file will bite just a little."),
    (r"\bforge welds?\b[^?]*\b(?:won'?t|doesn'?t|didn'?t|not) (?:stick|take|hold)\b",
     "A forge weld that won't stick: not hot enough (welding heat is a bright yellow-white with sparkling sparks), "
     "scale between the pieces, or hit too hard at first. Clean the surfaces, flux with borax at red heat, get both "
     "to welding heat in a clean, reducing fire, then tap lightly first to set it before hitting hard."),
    (r"\bscale\b[^?]*\b(?:pitting|pitted|pits)\b",
     "Scale pitting steel: it was hammered into the surface. Brush the scale off with a wire brush before each blow, "
     "keep a reducing fire (less air), don't soak the steel longer than it needs, and a little water on the anvil face "
     "pops scale off with a bang. Pits come out with grinding or draw-filing."),
    (r"\banvil\b[^?]*\b(?:doesn'?t|won'?t|isn'?t|not) ring\w*\b|\banvil\b[^?]*\b(?:dead|thud\w*)\b",
     "An anvil that doesn't ring: a dead sound can mean cast iron (not good to work on), a hidden crack, or just good "
     "mounting, which deadens it on purpose. Test rebound: drop a ball bearing from 10 in; a good steel face bounces it "
     "back 70 percent or more. A quiet, well-mounted anvil with good rebound is fine."),
    (r"\bhammer\b[^?]*\bbounc\w*\b[^?]*\banvil\b",
     "A hammer bouncing off the anvil is the rebound of a good anvil: let it bounce and use it, lifting with the "
     "bounce rather than fighting it. Hold the hammer loosely, strike flat, and keep the anvil at knuckle height; a "
     "tight grip fights the rebound and tires your arm and elbow."),
    (r"\b(?:mig )?wire\b[^?]*\bbird ?nest\w*\b|\bbird ?nest\w*\b[^?]*\b(?:mig|welder|wire)\b",
     "MIG wire bird nesting (tangling at the drive rolls): too much drive roll tension, a worn or wrong-size liner or "
     "contact tip, or a kinked gun cable. Cut out the tangle, set roll tension just enough to feed, match the tip and "
     "liner to the wire size, keep the cable straight, and clear the liner. Flux-core wire needs knurled rolls."),
    (r"\btungsten\b[^?]*\b(?:contaminat\w*|dirty|balls?|balling)\b|\b(?:tig|tungsten)\b[^?]*\bdipp\w*\b",
     "A contaminated TIG tungsten: it touched the puddle or the filler. Regrind it to a point (grinding lengthwise), "
     "keep the arc short but don't touch, feed the filler into the front of the puddle, and give more post-flow gas. "
     "Wrong-color tungsten, or AC on a pointed one, makes it ball."),
    (r"\bplasma (?:cutter|cut\w*)\b[^?]*\b(?:rough|dross|ragged|uneven|beveled|slag)\b",
     "A rough plasma cut: worn consumables (tip and electrode), wrong speed (dross under the cut is too slow, sparks "
     "spraying up is too fast), or wet or dirty air. Replace the tip and electrode, adjust the speed, keep the torch "
     "square and at the right standoff, and dry the air."),
    (r"\btap\b[^?]*\bbroke\w*\b[^?]*\b(?:hole|threads?|steel|metal|block|part)\b|\bbroken tap\b[^?]*\b(?:hole|threads?|steel|metal)\b|\b(?:tap and die|tapping)\b[^?]*\bbroke\w*\b",
     "A tap broken in the hole: the hard steel won't drill. Try a tap extractor (fingers into the flutes), or nudge it "
     "out backwards with a punch in the flutes; on a small one, dissolve it in hot alum solution (aluminum parts only) "
     "or have an EDM shop burn it out. Next time: the right drill size, cutting oil, and back off every turn."),
    (r"\b(?:gas|propane) forge\b[^?]*\b(?:going out|goes out|keeps? (?:going|blowing) out|won'?t stay lit|blows? out)\b",
     "A gas forge going out: too much air or pressure blowing the flame off the burner, a regulator freezing up (the "
     "tank frosts as it empties), or wind in the shop. Light it at low pressure, warm it up before turning it up, use "
     "a bigger tank or warm it in water, and keep the forge out of drafts."),
    (r"\b(?:gas|propane) forge\b[^?]*\broar\w*\b",
     "A roaring propane forge is normal for a venturi burner; the roar gets louder with pressure. If it roars and the "
     "flame pops or burns back in the tube, the mix is too lean or the pressure too low: open the choke a little and "
     "check the jet. Wear hearing protection either way."),
    (r"^(?!.*\b(?:bbq|barbecue|grill|kitchen|salad|ice|steak|food)\b)[^?]*\btongs?\b[^?]*\b(?:won'?t|don'?t|doesn'?t|can'?t) (?:hold|grip)\b",
     "Tongs that won't hold the stock don't fit it: tongs should touch the stock along the whole jaw. Heat the jaws and "
     "forge them around the stock you're using, or make a set for that size; a ring (a tong clip) over the handles "
     "holds them closed."),
    (r"^(?!.*\b(?:plot|story|movie|book|show|ties?|ankle)\b)[^?]*\btwists?\b[^?]*\b(?:uneven|not even|lopsided|wavy)\b",
     "An uneven twist: the bar wasn't evenly hot. Heat the whole section to an even orange, mark both ends, twist "
     "in one steady motion, and cool any part twisting too fast with a little water. Square stock that's truly square "
     "twists evenest."),
    (r"\bpunch\b[^?]*\bstick\w*\b[^?]*\b(?:steel|blade|knife|bar|stock|iron|metal|hole|anvil|forge|billet|hot)\b",
     "A punch sticking in hot steel: use coal dust or a little graphite on the tip before each strike, keep the punch "
     "short and cool it often (it softens if it gets red), and punch from both sides, finishing over the pritchel or "
     "hardy hole."),
    (r"\b(?:welding )?helmet\b[^?]*\b(?:isn'?t|not|won'?t|doesn'?t|stopped) darken\w*\b",
     "A welding helmet that isn't darkening: stop welding, you'll get arc flash. Check the battery or let the solar cell "
     "charge in light, clean the sensors and lens covers, set the sensitivity higher and the shade right, and check it's "
     "switched to weld (not grind). If it still won't, replace the lens."),
    (r"\b(?:what|which)\b[^?]*\bwelder\b[^?]*\b(?:buy|get|beginner|start)\w*\b",
     _beginner_welder),
    (r"\bstick weld\w*\b[^?]*\bgood for\b|\bwhat\b[^?]*\bstick weld\w* for\b",
     "Stick welding is good for outdoor work (wind doesn't blow its shielding away), dirty, rusty or painted farm "
     "steel, thick steel, and repairs far from power with an engine-drive welder. The machine is cheap and simple. It's "
     "poor on thin sheet metal, leaves slag to chip off each pass, and takes practice to strike and hold the arc."),
    (r"\bweld\w*\b[^?]*\bwithout (?:a )?(?:gas|shielding gas|bottle)\b",
     "Welding without gas: flux-core wire in a MIG welder (switch the polarity to DCEN, electrode negative, as the "
     "door chart says) or a stick welder. Both make their own shielding from flux, so they work outdoors in a breeze, "
     "with slag to chip and more spatter than gas MIG."),
    (r"\bwire speed\b|\bweld\w*\b[^?]*\bvoltage\b[^?]*\b(?:use|set)\b|\bvoltage\b[^?]*\bweld\w*\b",
     "MIG wire speed and voltage: start from the chart inside the welder's door for your metal's thickness and wire "
     "size. Voltage sets how hot and wide the bead is; wire speed sets the amps. Tune by sound: a steady sizzle like "
     "bacon frying is right; popping and spatter means too much wire for the voltage, a hiss and long arc means too "
     "little. Rule of thumb: about 1 amp for each thousandth of an inch of steel."),
    (r"\bstrike\b[^?]*\barc\b|\barc\b[^?]*\bstrike\b",
     "Striking a stick arc: helmet down, then scratch the rod's tip across the metal like striking a match (or tap "
     "it), lift it to an arc gap about the rod's thickness, and move along at a slight drag angle. If it sticks, twist "
     "it free; don't pull straight off. Amps: roughly the rod's diameter in thousandths (1/8 in rod, 90 to 130 A)."),
    (r"\bweld\w*\b[^?]*\bporo(?:us|sity)\b|\bporo(?:us|sity)\b[^?]*\bweld\w*\b",
     "Porous welds (gas trapped as it froze): with MIG, shielding gas off, empty or too low (about 20 to 30 cubic feet "
     "an hour), a breeze or fan blowing it away, or the nozzle full of spatter; with any process, dirty, rusty, oily, "
     "painted or galvanized metal, or damp rods (store 7018 dry). Clean to bright metal and grind the porous bead out "
     "before welding over it."),
    (r"\bweld\w*\b[^?]*\bspatter\w*\b|\bspatter\w*\b[^?]*\bweld\w*\b",
     "Too much weld spatter: wire speed too high for the voltage, the gun held too far off (keep stick-out about 3/8 "
     "in), wrong polarity (gas MIG is DCEP, electrode positive; flux-core usually DCEN), dirty metal, or a long arc on "
     "stick. Flux-core always spatters more than gas MIG. Anti-spatter spray keeps it off the nozzle and the work."),
    (r"\bweld\w*\b[^?]*\bpenetrat\w*\b|\bpenetrat\w*\b[^?]*\bweld\w*\b",
     "A weld that won't penetrate (sits on top, cold lap): more heat (voltage and wire speed, or amps on stick), slower "
     "travel, the arc on the leading edge of the puddle, not riding on it, clean metal, and the right polarity. Bevel "
     "thick edges and leave a gap; a 120 V welder only penetrates so much (about 1/4 in steel with passes)."),
    (r"\bweld\w*\b[^?]*\bthick\b",
     "Welding thick steel: bevel the edges (about 30 degrees each, a V), leave a small gap at the root, and weld it in "
     "several passes: root, fill, cap, cleaning between them. Enough machine: a 120 V welder tops out near 1/4 in; "
     "thicker wants 240 V or stick. Preheat steel over about 1/2 in thick or high carbon steel, then let it cool slowly."),
    (r"\bweld\w*\b[^?]*\bvertical\w*\b|\bvertical\w*\b[^?]*\bweld\w*\b",
     "Welding a vertical joint: thicker steel goes uphill (bottom to top), heat turned down about 10 to 15%, with a "
     "small side-to-side weave or a triangle, pausing at the edges so the puddle builds a shelf. Thin sheet goes "
     "downhill, fast. 6011 and 7018 rods both work vertical. Practice on scrap first."),
    (r"\bweld\w*\b[^?]*\boverhead\b|\boverhead\b[^?]*\bweld\w*\b",
     "Welding overhead: turn the heat down a little, run short, small beads (a big puddle drips), keep a tight arc, and "
     "stand to the side, never under the joint. Full gear: leather jacket buttoned up, a leather cap under the "
     "helmet, gloves over the sleeves, nothing synthetic: falling sparks and slag burn."),
    (r"\bweld\w*\b[^?]*\balumin(?:um|ium)\b|\balumin(?:um|ium)\b[^?]*\bweld\w*\b",
     "Welding aluminum with MIG: yes, with 100% argon gas, aluminum wire (4043 or 5356), and a spool gun (or a "
     "Teflon liner and U-groove rolls, a short cable), pushing the gun. Clean with a stainless brush used only for "
     "aluminum, run hot and fast. Flux-core can't weld aluminum. TIG is better for thin aluminum."),
    (r"\bweld\w*\b[^?]*\bstainless\b|\bstainless\b[^?]*\bweld\w*\b",
     "Welding stainless steel: TIG is best; MIG works with stainless wire (308) and a tri-mix or argon-CO2 gas made for "
     "stainless; stick with 308 rods, or 309 to join stainless to mild steel. Clean with a stainless-only brush, keep "
     "heat low (it warps and discolors). The fumes have hexavalent chromium: ventilate well and wear a respirator."),
    (r"\bweld\w*\b[^?]*\bhelmet\b|\bhelmet\b[^?]*\bweld\w*\b",
     "A welding helmet: an auto-darkening one with variable shade 9 to 13, at least 2 (better 4) sensors, a quick "
     "switching speed, rated ANSI Z87.1, battery or solar with a replaceable battery, and a lens big enough to see "
     "through. Wear safety glasses under it for grinding. A cheap fixed shade 10 lens also works."),
    (r"\bshade\b[^?]*\b(?:weld\w*|lens)\b|\b(?:weld\w*|lens)\b[^?]*\bshade\b",
     "Welding lens shade: stick and MIG about 10 to 13 (higher with more amps), TIG about 8 to 13, torch cutting and "
     "brazing 3 to 6 (never an arc with those). Start darker than you think and go lighter only until you can see the "
     "puddle clearly."),
    (r"\bwear\w*\b[^?]*\bweld\w*\b|\bweld\w*\b[^?]*\b(?:wear|clothes|clothing)\b",
     "What to wear welding: flame-resistant cotton or wool or a leather jacket, long sleeves buttoned at the cuffs and "
     "collar, jeans without cuffs (they catch sparks), leather boots, leather gauntlet gloves, a cap, safety glasses "
     "under the helmet, and earplugs (sparks go in ears). Never synthetics like polyester or fleece: they melt into "
     "skin. Keep a fire extinguisher by you."),
    (r"\bweld\w*\b[^?]*\bfumes?\b|\bfumes?\b[^?]*\bweld\w*\b",
     "Welding fumes are harmful: metal oxides that can cause lung damage, manganese that harms nerves, hexavalent "
     "chromium from stainless (a cancer risk), and zinc from galvanized steel (metal fume fever: flu-like, the night "
     "after). Weld with air moving the plume away from you, keep your head out of the smoke, and indoors wear a "
     "respirator with P100 filters. Never weld near brake cleaner or other chlorinated solvents: the arc turns them into "
     "a poison gas."),
    (r"\barc eye\b|\bwelder'?s flash\b|\bflash burn\b",
     "Avoiding arc eye (a sunburn of the eye from the arc's light): helmet down before every strike, safety glasses "
     "under it, welding screens or curtains for anyone nearby, and skin covered (the arc burns skin too). It shows up "
     "hours later as gritty, burning, watering eyes; don't rub them; cool compresses and dark rest. Bad pain or a "
     "change in sight means see a doctor."),
    (r"\bduty cycle\b",
     "A welder's duty cycle: the percent of a 10-minute stretch it can weld at a given amps before it must cool. 20% at "
     "90 A means 2 minutes welding, 8 minutes resting; at lower amps it runs longer. Past it, the thermal cutout trips "
     "and the welder stops till it cools. Check it in the manual, not just the box's top number."),
    (r"\bweld\w*\b[^?]*\b(?:120|110|115)[- ]?(?:v|volt)\w*\b|\b(?:120|110|115)[- ]?(?:v|volt)\w*\b[^?]*\bweld\w*\b",
     "A welder on a 120 V outlet: small MIG, flux-core and stick welders run on a 20-amp household circuit with nothing "
     "else on it. If you need an extension cord, keep it short and heavy (12 gauge or thicker); a thin, long one "
     "starves the welder and gets hot. They weld sheet metal to about 1/4 in steel; thicker wants 240 V."),
    (r"\bweld\w*\b[^?]*\bgenerator\b|\bgenerator\b[^?]*\bweld\w*\b",
     "Welding on a generator: the generator's running watts (not its peak) must cover the welder's input (often 4,000 "
     "to 7,000 watts for a 240 V MIG or stick at full power; less for 120 V). Inverter welders want clean power: "
     "many need an inverter generator or say in the manual which ones work. Run the generator outside, never in a shop "
     "or garage (carbon monoxide). An engine-drive welder does both jobs."),
    (r"\bwarp\w*\b[^?]*\bweld\w*\b|\bweld\w*\b[^?]*\bwarp\w*\b",
     "Keeping metal from warping while welding: clamp it down, tack it at both ends and the middle first, weld in short "
     "stitches spread out (skip welding) rather than one long bead, alternate sides of a joint, use no more heat than "
     "you need, and let it cool between passes. Pre-set a joint slightly the opposite way so it pulls straight."),
    (r"\bgrind\w*\b[^?]*\bweld\w*\b|\bweld\w*\b[^?]*\bgrind\w*\b",
     "Grinding a weld flush: a flap disc (40 to 60 grit, then 80 to 120) on an angle grinder, held at a shallow angle "
     "and moving so it doesn't gouge or heat the steel blue; thin sheet needs light passes. Face shield over safety "
     "glasses, gloves, the guard on, and sparks pointed away from anything that burns."),
    (r"\bpractice\w*\b[^?]*\bweld\w*\b|\bweld\w*\b[^?]*\bpractice\w*\b|\blearn\w*\b[^?]*\bto weld\b",
     "Practicing welding: scrap 3/16 to 1/4 in steel plate, cleaned to bright metal. Run straight beads flat till they "
     "come out even, then T-joints, lap joints, butt joints, then vertical and overhead. Watch the puddle, not the arc. "
     "Cut a practice weld in half or bend it in a vise to see if it fused. A community college class speeds it up a lot."),
    (r"\bweld\w*\b[^?]*\b(?:trailer hitch|hitch)\b|\bhitch\b[^?]*\bweld\w*\b",
     "Welding a trailer hitch: a hitch holds a trailer on the road, so if it fails people can die. If you're still "
     "learning, use a bolt-on hitch made for the vehicle, or have a certified welder do it. Many vehicle frames must not "
     "be welded at all (heat-treated steel): follow the hitch maker's instructions. A welded hitch needs full "
     "penetration on clean steel, a machine with enough power, and an inspection before it pulls anything."),
    (r"\bwelding table\b|\btable\b[^?]*\bto weld on\b",
     "A welding table: a steel top (3/16 to 1/2 in plate, thicker stays flat), legs of 2 in square tube about 34 to 36 "
     "in tall, a lower shelf, and casters if it moves. Tack it up on a flat floor, check it square, weld it in stitches "
     "to keep it flat. Clamp your ground to the top. Never a wood top: it burns."),
    (r"\b(?:oxy[- ]?acetylene|cutting torch|torch)\b[^?]*\bcut\w*\b|\bcut\w*\b[^?]*\b(?:oxy[- ]?acetylene|cutting torch)\b",
     "Cutting with an oxy-acetylene torch: cylinders chained upright, flashback arrestors on both hoses, acetylene "
     "never above 15 psi, its valve opened no more than a turn and a half. Light the acetylene with a striker, add "
     "oxygen to a neutral flame, heat the edge cherry red with the preheat flames, then squeeze the cutting oxygen "
     "lever and move steadily. Shut down in the order your torch's maker gives. Clear anything that burns well back."),
)

def _river_epoxy(context) -> str:
    """How much epoxy a river table takes, worked in code (cubic inches to gallons), with a price note in his currency."""
    from core.region import money

    return ("Epoxy for a river table: the river's length x average width x depth in inches, divided by 231, gives "
            "gallons; add 10 to 15% for what soaks into the wood and the mold. A 72 x 6 x 1.5 in river is 648 cubic "
            "inches, about 2.8 gallons, so buy 3 to 3.5 gallons. Deep pour epoxy often costs about "
            f"{money(80, ',.0f')} to {money(150, ',.0f')} a gallon, so it's often the biggest cost of the table.")


# Epoxy and resin (an epoxy sweep, 2026-12-12: 37 of 40 went to the model, sealing wood before a pour got the bench
# course's oil step, which would stop the epoxy bonding, and a mold that leaks got a damp house's mold), checked
# first: a river table and its epoxy (`_river_epoxy`), deep pour and its depth, molds and the tape, sealing the wood,
# bubbles, cloudiness, curing, stickiness, temperature, color and mica, coasters and tumblers, sanding and polishing,
# finishing, fumes, a respirator, skin, leftovers, cracks, yellowing, overheating, resin and epoxy, live edge,
# knots, outdoors, pricing, jewelry, UV resin, embedding, and resin and silicone molds. Filling cracks in wood stays
# the older row's.
EPOXY = (
    (r"\briver table\b[^?]*\b(?:make|build|how)\b|\b(?:make|build)\b[^?]*\briver table\b",
     "A river table: two slab halves with their live edges facing, dried to 6 to 8% moisture, bark and loose wood "
     "removed, edges sealed with a thin coat of epoxy, set in a mold of melamine lined with sheathing tape (and "
     "silicone at the seams), clamped down so they can't float, then deep pour epoxy poured in layers to its rated "
     "depth. After a full cure (often a week), flatten with a router sled, sand to 400 or more, and finish. Ask how "
     "much epoxy it takes for the sum."),
    (r"\bhow much epoxy\b|\bepoxy\b[^?]*\bhow much\b",
     _river_epoxy),
    (r"\b(?:what|which)\b[^?]*\bepoxy\b[^?]*\b(?:river table|deep|thick|table)\b|\bdeep[- ]pour\b",
     "Deep pour epoxy is a slow-curing epoxy made for thick castings (river tables, big fills): it cures slowly so "
     "it doesn't overheat, letting you pour 1 to 2 in or more at once (read the brand's maximum). Tabletop or coating "
     "epoxy cures fast and is for layers about 1/8 in; poured thick it overheats, cracks and yellows. Use deep pour "
     "for a river table."),
    (r"\bhow thick\b[^?]*\bpour\b|\bpour\b[^?]*\bhow thick\b",
     "How thick to pour epoxy: whatever the label says, no more: tabletop/coating epoxy about 1/8 to 1/4 in a layer; "
     "deep pour 1 to 2 in (some to 4 in) a pour. Thicker pours, more heat: past the limit it can smoke, crack or "
     "yellow. Pour in layers, each after the last has firmed but not fully cured, per the label."),
    (r"\bmold\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bmold\b|\bleak\w*\b[^?]*\bmold\b",
     "A mold for epoxy: melamine-faced board (epoxy doesn't stick well to it), cut to size and screwed together, "
     "every inside surface covered in sheathing tape (Tyvek or epoxy mold tape), and every seam sealed with a bead of "
     "silicone or hot glue on the outside and inside. Set it dead level and clamp the slab down. Leaks come at the "
     "seams: seal them all, test with water first, and keep tape and a heat gun nearby to plug one."),
    (r"\btape\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\btape\b",
     "Tape that epoxy won't stick to: sheathing tape (Tyvek tape, red construction tape) or packing tape on the mold, "
     "or purpose-made epoxy mold release tape. Wax or a mold release spray over melamine helps too. Duct and painter's "
     "tape let epoxy bond."),
    (r"\bseal\w*\b[^?]*\bwood\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bseal\w*\b[^?]*\bwood\b",
     "Sealing wood before an epoxy pour: brush a thin coat of the same epoxy on every wood surface the pour will "
     "touch, let it set till tacky, then pour. It stops air leaving the wood as bubbles. Never oil or wax first: epoxy "
     "won't bond over them. The wood must be dry (6 to 8%) and free of dust and loose bark."),
    (r"\bbubbles?\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bbubbles?\b",
     "Bubbles in epoxy: seal the wood first, warm the epoxy bottles in warm water so it's thinner, mix slowly and "
     "scrape the sides, pour slowly in a thin stream, and pass a heat gun or a small torch quickly over the surface in "
     "the first 15 to 30 minutes (deep pour: the label's time). Don't hold the heat in one spot; it scorches."),
    (r"\bepoxy\b[^?]*\bcloudy\b|\bcloudy\b[^?]*\bepoxy\b",
     "Cloudy epoxy: moisture (humid room, wet wood, damp tools), mixing too fast (microbubbles), cold epoxy or a cold "
     "room, or the wrong ratio. Keep the room 70 to 80 F and humidity under 60%, warm the bottles, mix slowly for the "
     "full time, and measure exactly. A cloudy surface can be sanded and recoated."),
    (r"\bepoxy\b[^?]*\b(?:not curing|won'?t cure|isn'?t curing|soft|sticky|tacky)\b|\b(?:sticky|tacky|soft)\b[^?]*\bepoxy\b",
     "Epoxy that's sticky or won't cure: the ratio was off (it must be measured exactly, by volume or weight as the "
     "label says), it wasn't mixed long enough (scrape the sides and bottom, 3 to 5 minutes), or it was too cold. "
     "Warm the room to 75 F and wait a few days; still soft spots must be scraped out, cleaned with acetone, and "
     "re-poured. More hardener never speeds it."),
    (r"\bhow long\b[^?]*\bepoxy\b[^?]*\bcure\b|\bepoxy\b[^?]*\bcure\w*\b[^?]*\bhow long\b",
     "Epoxy cure times: tabletop epoxy is tack-free in about 12 to 24 hours, handles in 24 to 48, and fully cures in "
     "about 7 days; deep pour takes longer, often 3 to 7 days before you can demold and 2 to 3 weeks to full hardness. "
     "Warmth speeds it; cold slows it."),
    (r"\b(?:what )?temperature\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\btemperature\b",
     "Epoxy curing temperature: about 70 to 80 F (21 to 27 C) for the room, the epoxy and the wood, and steady for the "
     "first day or two. Below about 65 F it cures slowly, cloudy or soft. Don't heat a deep pour hard; it makes its own "
     "heat."),
    (r"\bcolou?r\w*\b[^?]*\b(?:epoxy|resin)\b|\bmica powder\b",
     "Coloring epoxy: mica powder (fine shimmering mineral pigment) for pearly and metallic looks, liquid epoxy "
     "pigments or alcohol inks for solid and translucent color, a little at a time: under about 6% by volume, so it "
     "still cures. Never paints or food coloring with water in them. Mix it in part A before adding the hardener."),
    (r"\b(?:resin|epoxy) coasters?\b|\bcoasters?\b[^?]*\b(?:resin|epoxy)\b",
     "Resin coasters: silicone coaster molds, a tabletop or casting epoxy, mica or ink for color, and things to embed "
     "(dried flowers, wood slices: all fully dry). Pour a thin first layer, place the objects, pour the rest, pop the "
     "bubbles, cure a day or two, demold, sand the edges, and add cork or felt feet."),
    (r"\btumblers?\b",
     "An epoxy tumbler: a stainless tumbler sanded and primed, turned slowly on a cup turner, a thin coat of "
     "food-safe-when-cured tabletop epoxy with glitter or a design, kept turning till it sets (6 to 8 hours), then a "
     "second coat. Keep epoxy off the lip and inside where mouths and drinks touch, and label them hand wash only."),
    (r"\bsand\w*\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bsand\w*\b",
     "Sanding epoxy: fully cured first (a week), then a random-orbit sander from 80 or 120 up through each grit to "
     "400, wet-sanding from 600 to 1,500 or more for a clear finish. Keep the sander moving so it doesn't heat and "
     "gum; change discs often. Wear a respirator (N95 or better): cured epoxy dust is a lung and skin irritant."),
    (r"\bpolish\w*\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\b(?:polish|shine|clear)\b",
     "Polishing epoxy to a shine: sand evenly up to 1,500 to 3,000 grit wet, then a buffing pad with a polishing "
     "compound (medium, then fine) on a polisher or drill. Or sand to 400 and flood a final thin flood coat of "
     "tabletop epoxy, or a hard finish (a hardwax oil or polyurethane) over the whole top."),
    (r"\bfinish\w*\b[^?]*\briver table\b|\briver table\b[^?]*\bfinish\w*\b",
     "Finishing a river table: flatten and sand to 400 or more, then a finish that covers wood and epoxy alike: a "
     "hardwax oil (Rubio, Osmo) for a natural look, polyurethane for toughness, or a flood coat of tabletop epoxy "
     "for a glass look. Wood and epoxy shine differently, so test on scrap."),
    (r"\bepoxy\b[^?]*\b(?:breathe|fumes|safe|toxic)\b|\b(?:breathe|fumes)\b[^?]*\bepoxy\b",
     "Is epoxy safe to breathe: liquid epoxy gives off vapors that irritate, and many people become sensitized after "
     "repeated skin or vapor contact, then react for life. Work with good airflow (a fan pulling air out), wear "
     "nitrile gloves and long sleeves, and an organic vapor respirator for big pours. Cured epoxy is inert, but "
     "sanding its dust needs a mask."),
    (r"\brespirator\b[^?]*\b(?:epoxy|resin)\b|\b(?:epoxy|resin)\b[^?]*\brespirator\b",
     "A respirator for epoxy and resin: a half-face respirator with organic vapor cartridges (with P100 pre-filters "
     "for sanding dust) that fits tightly, cartridges changed as the maker says. Airflow too: a respirator doesn't "
     "replace ventilation."),
    (r"\bepoxy\b[^?]*\bskin\b|\bskin\b[^?]*\bepoxy\b",
     "Epoxy on skin: wipe it off right away with a paper towel, then wash with soap and warm water (or a "
     "waterless hand cleaner). Never use acetone or solvents on skin: they drive it in. Repeated contact can make "
     "you allergic for life, so wear nitrile gloves. A rash or swelling means stop and see a doctor."),
    (r"\b(?:dispose|disposal|leftover|throw away)\w*\b[^?]*\b(?:epoxy|resin)\b|\b(?:epoxy|resin)\b[^?]*\b(?:dispose|leftover)\w*\b",
     "Leftover epoxy: mix small leftovers of A and B together and let them cure in a container (in a safe spot: a "
     "big lump gets hot), then cured epoxy goes in the trash. Never pour liquid epoxy down a drain. Unmixed, unwanted "
     "bottles go to household hazardous waste."),
    (r"\bepoxy\b[^?]*\bcrack\w*\b",
     "Epoxy cracking: poured too thick for its type so it overheated (a deep pour of tabletop epoxy is the usual "
     "cause), a cold or uneven cure, or the wood moving with humidity after. Use deep pour epoxy at its rated depth, "
     "keep the room steady, and use dry wood. A cracked pour can be routed out and refilled."),
    (r"\b(?:epoxy|resin)\b[^?]*\byellow\w*\b|\byellow\w*\b[^?]*\b(?:epoxy|resin)\b",
     "Epoxy yellowing: all epoxy yellows some with time and UV light; overheated pours yellow fast, and old hardener "
     "yellows in the bottle. Use a UV-stabilized epoxy, keep pieces out of direct sun, use fresh hardener, and finish "
     "with a UV-resistant topcoat."),
    (r"\bepoxy\b[^?]*\boverheat\w*\b|\boverheat\w*\b[^?]*\bepoxy\b|\bexotherm\w*\b",
     "Epoxy overheating (it gets hot, smokes, cracks or foams): the cure makes heat, and the thicker the pour or the "
     "bigger the mixed batch, the hotter. Use deep pour epoxy for thick pours, keep each layer within its rated depth, "
     "pour soon after mixing, keep the room cool (not cold), and never leave a big mixed cup sitting. A smoking cup: "
     "outside, away from anything that burns."),
    (r"\bresin\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bresin\b[^?]*\bdifference\b",
     "Resin and epoxy: epoxy is one kind of resin (two parts, mixed 1:1 or 2:1, low smell, strong). Other resins: "
     "polyester (fiberglass, strong smell, shrinks), polyurethane casting resin (fast, sensitive to moisture) and UV "
     "resin (cures under a UV light, small pieces). For crafts and tables, \"resin\" usually means epoxy."),
    (r"\blive[- ]edge\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\blive[- ]edge\b",
     "A live-edge epoxy table: the slab dried and flattened, bark and loose wood off, cracks and voids sealed with a "
     "thin epoxy coat, a mold with sheathing tape around it, deep pour epoxy in the voids or along an edge, then "
     "flattened, sanded and finished like a river table. Clamp the slab down; it floats."),
    (r"\bknots?\b[^?]*\bepoxy\b|\bepoxy\b[^?]*\bknots?\b|\bfill\w*\b[^?]*\b(?:a |the )?(?:knot ?holes?|knots)\b(?![^?]*\b(?:rope|tie|hair|muscle)\b)",  # fill: sweep 520
     "Filling knots with epoxy: clean out loose bits, tape the back if the knot goes through, warm the epoxy so it "
     "flows in, overfill a little, pop bubbles with heat, and let it cure. Black pigment or coffee grounds make it look "
     "like the knot. Sand flush once cured."),
    (r"\bepoxy\b[^?]*\b(?:outside|outdoors?|exterior)\b",
     "Epoxy outdoors: plain epoxy breaks down and yellows in sunlight, chalking in a year or two. Outside, cover it with "
     "a UV-resistant finish (marine spar varnish or a UV clear coat) and keep it out of direct sun where you can. River "
     "tables are indoor furniture."),
    (r"\bprice\w*\b[^?]*\briver table\b|\briver table\b[^?]*\bprice\w*\b",
     "Pricing a river table: slab cost, epoxy (often the biggest cost), legs, finish and the mold, plus your hours "
     "(often 30 to 60) at a wage you'd take, then compare with river tables near you: they're luxury pieces, often "
     "priced well into four figures. Take a deposit on commissions; the epoxy alone is a big outlay."),
    (r"\b(?:epoxy|resin) jewel\w*\b|\bjewel\w*\b[^?]*\b(?:epoxy|resin)\b",
     "Resin jewelry: small silicone molds or open bezels, a jewelry-grade epoxy or UV resin, a little mica or flowers "
     "inside, bubbles popped, cured, then sanded edges, a domed top coat, and findings (jump rings, bails) attached. "
     "Gloves even for small pieces; UV resin is a strong skin sensitizer."),
    (r"\buv resin\b",
     "UV resin cures in a few minutes under a UV lamp, one part, no mixing: good for small, thin pieces (jewelry, "
     "charms, doming), not thick pours (the light doesn't reach). Pour thin layers, cure each. It's a skin sensitizer: "
     "nitrile gloves, and never cure it with skin under the lamp."),
    (r"\bembed\w*\b[^?]*\b(?:resin|epoxy)\b|\b(?:resin|epoxy)\b[^?]*\bembed\w*\b",
     "Embedding objects in resin: everything fully dry (flowers pressed or dried in silica gel; wet ones rot and "
     "brown), sealed first with a thin coat of resin or spray sealer so air comes out, then pour in layers: a base "
     "layer, the object, then the rest. Weigh down things that float."),
    (r"\b(?:resin|silicone) molds?\b",
     "Making a silicone mold: a box around the master (the shape to copy) glued down, a mold release, then a "
     "two-part platinum silicone (tin-cure is cheaper but shrinks more) mixed by weight, poured slowly from one corner "
     "to push air out, cured, and the master popped out. Silicone molds release epoxy and resin without a release "
     "agent and last many pours."),
)

# 3D printing (a 3D printing sweep, 2026-12-12: 39 of 40 went to the model), checked first: bed leveling and the first
# layer, z offset, stringing, warping, temperatures, PLA and PETG, strength, drying and storing filament, infill,
# walls, layer height, supports, brims and rafts, layer shifts, under-extrusion, clogs and nozzles, e-steps,
# retraction, slicers, designing and CAD, strength, threads, fits and tolerances, smoothing, painting, food safety,
# outdoor parts, TPU, ASA and selling (licenses). Pricing a print stays core/print_shop's own answer. Auto-calibrating
# printers (a Bambu among them) level and calibrate themselves, and the answers say so.
PRINTING = (
    (r"\blevel\w*\b[^?]*\b(?:3d )?(?:printer|print)? ?bed\b|\bbed level\w*\b",
     "Leveling a 3D printer bed: on an auto-leveling printer (a Bambu, a Prusa MK4) run its calibration and keep the "
     "plate clean; it measures the bed itself. On a manual one: heat the bed, home it, and at each corner adjust the "
     "knob until a sheet of paper drags lightly under the nozzle, twice round, then the center. Then set the z offset "
     "with a first-layer test."),
    (r"\bfirst layer\b[^?]*\b(?:stick\w*|adhe\w*|lifting|peeling)\b|\b(?:stick\w*|adhe\w*)\b[^?]*\bfirst layer\b",
     "A first layer that won't stick: clean the plate with dish soap and water (fingerprints' oil is the usual cause; "
     "isopropyl alcohol between washes), use the right plate and glue stick for the filament (PETG on textured PEI, a "
     "glue stick on smooth for some), the right bed temperature (PLA about 55 to 60 C), a slower first layer, and the "
     "nozzle close enough to squish it (z offset). Drafts and a cold room lift corners; close the door or enclosure."),
    (r"\bz[- ]offset\b",
     "Z offset is the small gap between the nozzle and the bed at the first layer, set after leveling: too high and "
     "lines are round and don't stick; too low and the nozzle scrapes, lines are thin or see-through. Print a single-"
     "layer square and adjust in small steps (0.02 mm) until it's smooth and lines just merge. Auto-calibrating printers "
     "set it themselves."),
    (r"\bstringing\b(?![^?]*\b(?:beans?|peas?|guitar|bow|racket|lights?|instrument)\b)",
     "Stringing (fine hairs between parts): wet filament first (dry it), then nozzle temperature too high (lower it 5 C "
     "at a time), then retraction (a little more distance or speed), and travel moves (turn on avoid crossing walls, "
     "and wipe). PETG strings more than PLA. A quick pass with a heat gun or a lighter takes off what's left."),
    (r"\bwarp\w*\b[^?]*\bprints?\b|\bprints?\b[^?]*\bwarp\w*\b",
     "Prints warping (corners lifting): plastic shrinks as it cools. A clean plate and good first layer, a brim, the "
     "right bed temperature, no drafts (close the enclosure; it's essential for ABS and ASA), less cooling fan for "
     "the first layers, and rounded corners on big flat parts. PLA warps least."),
    (r"\b(?:what )?temp(?:erature)?\b[^?]*\bpla\b|\bpla\b[^?]*\btemp(?:erature)?\b",
     "PLA temperature: nozzle about 200 to 220 C (the spool's label gives the range), bed about 55 to 60 C, fans "
     "on. Print a temperature tower to find your spool's best: hotter flows and bonds better, cooler strings less and "
     "shows finer detail."),
    (r"\bpla\b[^?]*\bpetg\b|\bpetg\b[^?]*\bpla\b",
     "PLA or PETG: PLA is easiest, stiff, detailed and cheap, but softens in heat (a hot car, about 55 C) and is "
     "brittle; PETG is tougher, bends before breaking, handles heat and sun better and resists water, but strings "
     "more and sticks hard to smooth plates. PLA for models and indoor things; PETG for functional and outdoor parts."),
    (r"\bstrongest\b[^?]*\bfilament\b|\bfilament\b[^?]*\bstrong\w*\b",
     "The strongest filaments: for toughness, nylon and carbon-fiber nylon (need drying and a hardened nozzle), then "
     "polycarbonate, then PETG and ASA; PLA is stiff but brittle, and PLA+ a little tougher. How you print matters as "
     "much: more walls, hotter, and the part laid so layers don't carry the load."),
    (r"\bdry\w*\b[^?]*\bfilament\b|\bfilament\b[^?]*\bdry\w*\b|\bwet filament\b",
     "Drying filament: a filament dryer, or an oven on its lowest setting with a thermometer (PLA about 45 to 50 C, "
     "PETG 60 to 65 C, nylon 70 to 80 C) for 4 to 8 hours, or the printer's own bed under a box. Wet filament pops, "
     "strings and prints weak. Some printers (a Bambu AMS heater) dry it too."),
    (r"\bstor\w*\b[^?]*\bfilament\b",
     "Storing filament: sealed in bags or a box with desiccant (silica gel, recharged in the oven when it changes "
     "color), out of sun. Nylon, TPU and PETG soak up water fastest; PLA keeps longer but still goes brittle."),
    (r"\binfill\b",
     "Infill: 10 to 20% for most prints (gyroid or grid), 25 to 40% for parts that take load; past that, more walls "
     "add more strength than more infill. Decorative models can go 5 to 10%. Lightning infill saves the most "
     "filament for models that only need a top supported."),
    (r"\bhow many walls\b[^?]*\bprint\b|\bwalls?\b[^?]*\b3d prints?\b|\bperimeters?\b[^?]*\bprint\w*\b",
     "Walls (perimeters): 2 for models, 3 to 4 for functional parts, 5 or more for strong or watertight ones; walls "
     "add more strength than infill. Top and bottom layers about 4 to 5 (0.8 to 1 mm) so the top doesn't show gaps."),
    (r"\blayer height\b",
     "Layer height: 0.2 mm is the standard balance for a 0.4 mm nozzle; 0.12 to 0.16 for fine detail and smooth "
     "curves (slower); 0.24 to 0.28 for fast, rough prints. Keep it under about 75% of the nozzle's width."),
    (r"\b(?:add|use|need)\w*\b[^?]*\bsupports?\b[^?]*\bprint\w*\b|\bhow (?:do|can|should) (?:i|we) add supports\b",
     "Supports: turn them on in the slicer for overhangs past about 45 to 50 degrees and bridges too long to span; "
     "tree supports use less material and come off easier. Better still, lay the part out so it needs fewer, or "
     "paint supports only where needed. A support interface layer and a 0.2 mm gap make clean removal."),
    (r"\bremov\w*\b[^?]*\bsupports?\b",
     "Removing supports cleanly: let the print cool, then pull with pliers and flush cutters, starting where the "
     "support meets the plate. Clean up the scars with a hobby knife, file or sandpaper. A support interface, the "
     "right z gap and tree supports make it much easier next time."),
    (r"\bwhat(?:'s| is) a brim\b|\bbrim\b[^?]*\bprint\w*\b",
     "A brim is a flat skirt of lines around the base of a print, a few mm wide, that holds its edges down against "
     "warping and helps tall thin parts stand. Snap or cut it off after."),
    (r"\bwhat(?:'s| is) a raft\b|\braft\b[^?]*\bprint\w*\b",
     "A raft is a thick lattice printed under the whole part, which then sits on top of it: it helped on old, "
     "unlevel beds. With a level bed and a good plate, a brim is usually better; rafts leave a rough bottom."),
    (r"\blayer shift\w*\b|\bshift\w*\b[^?]*\blayers?\b",
     "Layer shifting: the head or bed skipped steps: the nozzle hit a curled-up part (reduce warping, z hop), a belt "
     "is loose or a pulley set screw slipped (tighten), the print is too fast or accelerating too hard, or a motor "
     "overheated. Check belts and pulleys first."),
    (r"\bunder[- ]?extru\w*\b",
     "Under-extrusion (thin, gappy lines): a partial clog, wet or tangled filament, a temperature too low for the "
     "speed, a worn extruder gear or a feed path that drags, or a flow rate set low. Do a cold pull, dry the filament, "
     "print hotter or slower, and check the extruder."),
    (r"^(?![^?]*\b(?:hose|spray|sprayer|garden|paint gun|pressure washer|caulk)\b)[^?]*(?:\bclog\w*\b[^?]*\bnozzle\b|\bnozzle\b[^?]*\bclog\w*\b)|\bcold pull\b",
     "A clogged nozzle: heat it, push filament through by hand; then a cold pull (heat to printing temperature, push "
     "filament in, cool to about 90 to 120 C for PLA, pull hard and sharp: the clog comes out on the tip), repeated "
     "till clean. A needle from below for a stubborn one, or swap the nozzle. Hot: no fingers near it."),
    (r"^(?![^?]*\b(?:hose|spray|sprayer|garden|paint gun|pressure washer)\b)[^?]*(?:\bchang\w*\b[^?]*\bnozzle\b|\bnozzle\b[^?]*\bchang\w*\b|\breplace\w*\b[^?]*\bnozzle\b)",
     "Changing a nozzle: follow your printer's guide (Bambu's hotend swaps whole, without heating, in a minute). On "
     "most others: heat to about 240 C, hold the heater block with a wrench, unscrew the nozzle with a socket, screw "
     "the new one in and tighten it hot, gently. A hardened steel nozzle for carbon fiber and glow filaments."),
    (r"\be[- ]?steps\b",
     "Calibrating e-steps (on printers that need it; auto-calibrating ones like a Bambu don't): mark the filament "
     "120 mm above the extruder, heat the nozzle, extrude 100 mm, measure what's left; new e-steps = old x 100 / "
     "what really went in. Save it. Then tune flow in the slicer."),
    (r"\bretraction\b",
     "Retraction pulls filament back a little before a travel move so it doesn't ooze and string: about 0.5 to 1 mm "
     "on a direct-drive extruder, 4 to 6 mm on a Bowden, at 30 to 45 mm/s. Tune it with a retraction test tower, "
     "changing distance in steps; dry filament and lower temperature first, since they matter more."),
    (r"^(?![^?]*\b(?:meat|bread|deli|mandoline|vegetable|food|egg|cheese|apple)\b)[^?]*\bslicer\b",
     "A slicer: the one for your printer first (Bambu Studio for a Bambu, PrusaSlicer for a Prusa); OrcaSlicer is a "
     "free favorite that runs most printers with good calibration tools; Cura is the other common free one. Start "
     "from your printer's own profiles and change one setting at a time."),
    (r"\b(?:cad|software)\b[^?]*\b3d print\w*\b|\bdesign\w*\b[^?]*\bto (?:3d )?print\b",
     "Designing things to print: Tinkercad (free, in a browser) for simple shapes; Fusion (free for personal use) or "
     "Onshape for real parts with exact sizes; FreeCAD free and open. Measure with calipers, sketch the part, extrude, "
     "and print a small test of the fit before the whole thing. Design flat bottoms and avoid overhangs past 45 "
     "degrees."),
    (r"\bprint\w*\b[^?]*\bstronger\b|\bstronger\b[^?]*\bprint\w*\b",
     "A stronger print: more walls (4 to 6) before more infill, hotter printing for better layer bonding, a tougher "
     "filament (PETG, ASA, nylon), and laying the part so layers aren't pulled apart by the load (layers are the weak "
     "direction). Fillet sharp inside corners; annealing PLA in an oven adds heat resistance."),
    (r"\bprint\w*\b[^?]*\bthreads?\b|\bthreads?\b[^?]*\b3d\b",
     "Printing threads: coarse threads print well (M8 and bigger, or modeled with a thread tool in Fusion), printed "
     "standing up, with a little clearance (about 0.2 to 0.3 mm). For small screws, print a hole and tap it, or melt "
     "in threaded brass inserts with a soldering iron; they're strongest."),
    (r"\b(?:printed|3d|print\w*)\b[^?]*\bfit together\b|\bmake (?:printed |3d )?parts fit together\b|\btolerances?\b[^?]*\b(?:parts?|prints?|3d)\b",
     "Parts that fit: leave clearance in the design: about 0.2 mm a side for a snug fit, 0.3 to 0.4 mm for sliding or "
     "loose; holes print a little small, so add 0.1 to 0.2 mm. Print a test piece of the fit first; it depends on your "
     "printer and filament."),
    (r"\bsmooth\w*\b[^?]*\b3d print\w*\b|\b3d print\w*\b[^?]*\bsmooth\w*\b",
     "Smoothing a 3D print: sand up through grits (150 to 400, wet for the fine ones), filler primer and sand again for "
     "a paint finish; or a thinner layer height to start. ABS and ASA smooth with acetone vapor (outdoors, no flames, "
     "a respirator). XTC-3D coating fills lines on any filament."),
    (r"\bpaint\w*\b[^?]*\b3d print\w*\b|\b3d print\w*\b[^?]*\bpaint\w*\b",
     "Painting a 3D print: sand, then a filler primer (spray, thin coats), sand again, then acrylic paint (brushed or "
     "airbrushed) or spray paint, and a clear coat. Wash first with dish soap so paint sticks; a mask and airflow "
     "for sprays."),
    (r"\bpla\b[^?]*\bfood[- ]safe\b|\bfood[- ]safe\b[^?]*\b(?:pla|3d print\w*|filament)\b",
     "Is PLA food safe: plain PLA itself mostly is, but a printed part isn't, really: bacteria grow in the layer lines "
     "and can't be washed out, colors and additives may not be safe, and a brass nozzle can carry lead. Fine for a "
     "cookie cutter used once and a dry scoop; not for repeated use or anything wet. Seal it with a food-safe epoxy "
     "if you must."),
    (r"\bprint\w*\b[^?]*\boutdoors?\b[^?]*\bparts?\b|\boutdoor\b[^?]*\b(?:3d )?print\w* parts?\b|\bfilament\b[^?]*\b(?:outdoors?|sun|uv)\b",
     "Printing parts for outdoors: ASA is best (UV and heat resistant), then PETG; PLA softens in sun and heat and "
     "turns brittle. More walls, and paint or a UV clear coat help any of them last."),
    (r"\btpu\b",
     "Printing TPU (flexible): slow (15 to 30 mm/s), a direct-drive extruder, little or no retraction, dry filament, "
     "about 220 to 240 C, bed 40 to 60 C. It bonds hard to PEI; a glue stick helps it come off. Great for gaskets, "
     "bumpers, feet and phone cases."),
    (r"\basa\b",
     "Printing ASA: nozzle about 240 to 260 C, bed 90 to 110 C, an enclosure (it warps badly in drafts), little or no "
     "cooling fan, and good ventilation or a filter (its fumes aren't pleasant). It's strong and UV resistant: the "
     "outdoor filament."),
    (r"\bsell\w*\b[^?]*\b3d prints?\b",
     "Selling 3D prints: your own designs are yours to sell; useful things sell (organizers, replacement parts, "
     "planters, gifts and custom names), at markets, Etsy (made by you, said honestly), and to local shops. Price from "
     "filament, machine hours, your design and finishing time, and fees. Ask me \"what should I charge for\" a print "
     "for your numbers."),
    (r"\bsell\w*\b[^?]*\bother people'?s designs\b|\bsell\b[^?]*\bdesigns?\b[^?]*\b(?:thingiverse|printables|makerworld)\b",
     "Selling prints of other people's designs: only if the license allows it. Many on Thingiverse, Printables and "
     "MakerWorld are non-commercial (CC BY-NC): no selling. Some allow it with credit (CC BY), and some designers sell "
     "commercial licenses. Characters and brands are trademarked: never without permission. Read each design's "
     "license first."),
)

# Cutting boards (a cutting board sweep, 2026-12-12: 32 of 40 went to the model and oiling one got the bench course's
# Danish-oil step), checked first: edge grain, woods to avoid and oak, thickness and size, flattening and planing end
# grain (never through a planer), a glue-up, juice grooves, handles, feet, edges, raising the grain, cracks and warps,
# cleaning, the dishwasher, sanitizing, stains, charcuterie, serving, bread and pastry boards, a butcher block,
# patterns and a checkerboard, engraving, epoxy, the time it takes, pricing and a care card. An end-grain board, the
# woods, walnut, food-safe glue, board butter, oiling how often and a board from scraps stay the older rows'.
BOARDS = (
    (r"\bedge[- ]grain\b[^?]*\bboard\b",
     "An edge-grain cutting board: rip hardwood strips about 1.5 in wide, turn them so the edge grain faces up, glue "
     "them side by side (Titebond III, clamps every 6 to 8 in, cauls to keep it flat), then plane or sand flat, cut to "
     "length, round the edges, sand to 180 or 220 and oil. Simpler than end grain and stable; a little harder on knives."),
    (r"\b(?:woods?|species)\b[^?]*\bavoid\b[^?]*\bcutting boards?\b|\bavoid\b[^?]*\bwoods?\b[^?]*\bcutting boards?\b",
     "Woods to avoid for cutting boards: open-pored woods that hold food and water (red oak, ash), softwoods (pine, "
     "cedar) that gouge and can taste, toxic or irritating woods (yew, many exotics like cocobolo, wenge and padauk "
     "for some people), spalted or punky wood, and treated or reclaimed lumber of unknown history."),
    (r"\boak\b[^?]*\bcutting boards?\b|\bcutting boards?\b[^?]*\boak\b",
     "Oak for a cutting board: not the best. Red oak's open pores run the length of the board and hold water and food; "
     "white oak's pores are plugged (tyloses), so it's acceptable, but maple, walnut and cherry are better. Oak is "
     "fine for a serving or bread board that's wiped, not cut on."),
    (r"\bhow thick\b[^?]*\b(?:cutting )?board\b",
     "Cutting board thickness: about 3/4 to 1 in for an edge-grain board, 1.25 to 2 in for end grain (thinner end "
     "grain cracks). A serving board can be 1/2 to 3/4 in. Thicker stays flat and stable; too thick is heavy to lift."),
    (r"\bwhat size\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bsize\b",
     "Cutting board sizes: small (bar or cheese) about 8x10 in; medium about 12x16 in; large about 15x20 in or more "
     "for a chef's board. Medium sells most; check that a large one still fits a sink for washing."),
    (r"\bflatten\w*\b[^?]*\bend[- ]grain\b|\bplane\w*\b[^?]*\bend[- ]grain\b|\bend[- ]grain\b[^?]*\b(?:plane|planer|flatten\w*)\b",
     "Flattening an end-grain board: never run it through a thickness planer: the knives catch end grain and blow out "
     "the far edge or throw the board, which is dangerous. Use a router sled (a router on rails over the board, "
     "a wide flattening bit, light passes), a drum sander, or a belt and random-orbit sander; chamfer the edges first so "
     "they don't chip."),
    (r"\bglue\w*\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bglue[- ]?up\b",
     "Gluing up a cutting board: strips milled flat and square, laid out for looks, Titebond III rolled on every "
     "joint, clamps alternating top and bottom every 6 to 8 in, just firm (squeezing all the glue out starves the "
     "joint), cauls to keep it flat. Scrape the squeeze-out when it's rubbery, and leave it clamped an hour, a day "
     "before machining."),
    (r"\bjuice grooves?\b",
     "Juice grooves: a core-box or round-nose bit in a router, guided by a template or a fence clamped to the board, "
     "about 3/8 in wide and deep, set in about 3/4 in from the edge, in two or three shallow passes. Stop and start "
     "with the router lifted inside the groove, and sand it smooth with sandpaper wrapped on a dowel."),
    (r"\bhandles?\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bhandles?\b",
     "Cutting board handles: routed finger grips on the ends (a cove bit set about 1/2 in deep, routed on the "
     "underside of each end) or a cut-out handle (drill both ends of a slot, jigsaw between, round over the edges). "
     "Paddle boards get a handle shaped from the board itself on the bandsaw."),
    (r"^(?![^?]*\bboard[- ]f(?:ee|oo)t\b)(?:[^?]*\bfeet\b[^?]*\b(?:cutting )?board\b|[^?]*\b(?:cutting )?board\b[^?]*\bfeet\b)",
     "Feet on a cutting board: rubber feet screwed into the underside near each corner (stainless screws, holes "
     "pre-drilled), so the board sits still, dries underneath and doesn't warp. Boards with feet are used on one side "
     "only; many buyers prefer them on end-grain boards."),
    (r"\bround\w*\b[^?]*\bedges?\b[^?]*\b(?:cutting )?board\b|\b(?:cutting )?board\b[^?]*\bround\w*\b[^?]*\bedges?\b",
     "Rounding a cutting board's edges: a roundover bit (1/4 or 3/8 in) in a router or router table, the ends first "
     "and then the long sides so the long passes clean up any tearout; on end grain, climb-cut the last bit of each "
     "end or chamfer first so the corners don't blow out. Then sand the edges smooth."),
    (r"\braise\w*\b[^?]*\bgrain\b",
     "Raising the grain: after sanding to your last grit, wipe the board with a damp cloth so the loose fibers stand "
     "up, let it dry, then sand lightly with that last grit again. Do it once or twice, so the board stays smooth "
     "after its first wash instead of going fuzzy."),
    (r"\bcutting boards?\b[^?]*\bcrack\w*\b|\bcrack\w*\b[^?]*\bcutting boards?\b",
     "A cracked cutting board: wood dried out and shrank (left by a stove, never oiled), soaked in water or the "
     "dishwasher, or glued up from wood that wasn't dry. A small crack: fill it with food-safe glue or epoxy mixed "
     "with sanding dust, sand and oil. Prevent it: oil monthly, hand wash, dry it standing on edge."),
    (r"\bwarp\w*\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bwarp\w*\b",
     "A warped cutting board: it dried unevenly (one side wet). Lay it concave side down on a damp towel for a day, "
     "or wet the concave side, then weight it flat and let it dry slowly; flatten the rest with a router sled or "
     "sander and re-oil. Prevent it: dry it on edge so both sides breathe, and oil both sides."),
    (r"\bclean\w*\b[^?]*\bcutting board\b",
     "Cleaning a wooden cutting board: hot water and dish soap, scrubbed, rinsed, wiped dry and stood on edge to dry. "
     "Never soak it or put it in the dishwasher. After raw meat, sanitize it; for smells, rub with coarse salt and "
     "half a lemon."),
    (r"\bcutting board\b[^?]*\bdishwasher\b|\bdishwasher\b[^?]*\bcutting board\b",
     "A wooden cutting board in the dishwasher: no. The heat and soaking warp and crack it and strip the oil, and the "
     "glue joints can fail. Hand wash with hot soapy water, dry it on edge, and oil it now and then. Plastic boards can "
     "go in the dishwasher."),
    (r"\bsaniti[sz]\w*\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bsaniti[sz]\w*\b|\bdisinfect\w*\b[^?]*\bcutting board\b",
     "Sanitizing a wooden cutting board: after raw meat, wash with hot soapy water, then wipe with undiluted white "
     "vinegar or a dilute bleach solution (1 tablespoon of unscented bleach in a gallon of water), leave a few "
     "minutes, rinse and dry on edge. Hydrogen peroxide (3%) works too. Many keep one board for raw meat only."),
    (r"\bstains?\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bstains?\b",
     "Stains on a cutting board: coarse salt and half a lemon scrubbed in, left 5 minutes, rinsed; or a paste of "
     "baking soda and water; deeper stains, a light sanding with 180 or 220, then re-oil. Hydrogen peroxide lightens "
     "dark spots on maple."),
    (r"\bcharcuterie\b",
     "A charcuterie board: a thinner board (1/2 to 3/4 in) in a long shape with a handle, often live edge or a "
     "contrasting wood, with a groove or a small dish recess for olives if you like, sanded smooth, food-safe oil "
     "and wax. Live edge bark should come off (it falls off later). They sell well as gifts; a slate-like dark walnut "
     "shows food well."),
    (r"\bserving board\b",
     "A serving board: like a charcuterie board, 1/2 to 3/4 in thick, any attractive food-safe hardwood, a handle "
     "for carrying, smooth edges, and mineral oil and beeswax. Since it's not cut on much, figure and grain can "
     "show off more."),
    (r"\bchopping block\b|\bbutcher block\b",
     "A chopping block (butcher block): end grain, 3 to 4 in thick or more, from hard maple, glued up like an "
     "end-grain board, flattened with a router sled or sander (never a planer), on legs or rubber feet. Soak it with "
     "mineral oil several times when new, then oil monthly. Heavy: keep it where it lives."),
    (r"\bcutting board\b[^?]*\bpatterns?\b|\bpatterns?\b[^?]*\bcutting board\b|\bcheckerboard\b",
     "A cutting board pattern: contrasting strips (maple, walnut, cherry, purpleheart) glued into a panel, crosscut "
     "into strips again, then turned, flipped or offset before the second glue-up: offset each strip one square for a "
     "checkerboard, rotate for a brick or a chaotic pattern. Plan on paper first, and mill every strip exactly the same "
     "thickness so the lines meet."),
    (r"\bengrav\w*\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bengrav\w*\b",
     "Engraving a cutting board: a laser engraver (a diode for small work), a CNC with a V-bit, or a router with a "
     "template. Engrave the back or the serving side, not where you cut, since engraving holds food. Sand lightly "
     "after and oil. Personalized boards (names, dates, a family recipe) sell well as gifts."),
    (r"\bhow long\b[^?]*\b(?:make|making)\b[^?]*\bcutting board\b|\bhow long\b[^?]*\bcutting board\b[^?]*\b(?:take|make)\b",
     "How long a cutting board takes: an edge-grain board about 3 to 5 hours of work spread over two days (glue "
     "drying); an end-grain board 6 to 10 hours over three days (two glue-ups, flattening); faster in batches of 5 or "
     "more. Track your hours on a few to price them right."),
    (r"\bbread board\b",
     "A bread board: end grain or edge grain, about 3/4 to 1 in thick, often with a crumb slot (a grid of shallow "
     "grooves over a tray) or a simple flat board with a handle. Serrated bread knives dull fast on hard boards, so "
     "edge-grain maple or walnut works well."),
    (r"\bpastry board\b",
     "A pastry board: wide and flat, edge-grain maple or a plywood-cored panel about 3/4 in thick, around 18x24 in, "
     "with a lip on the underside front edge that hooks over the counter so it doesn't slide. Smooth and lightly "
     "oiled or left bare."),
    (r"\bepoxy\b[^?]*\b(?:board|cutting board)\b|\b(?:board|cutting board)\b[^?]*\bepoxy\b",
     "Epoxy in a board: for a serving or charcuterie board, fine once fully cured (use an epoxy rated food safe when "
     "cured, cure the full time, often 7 days). Not for cutting surfaces: knives cut the epoxy and it can chip into "
     "food. Pour it in a sealed form with release tape, warm room, then flatten and sand."),
    (r"\bprice\w*\b[^?]*\bcutting board\b|\bcutting board\b[^?]*\bprice\w*\b",
     "Pricing a cutting board: wood, glue, oil and feet, plus your hours (3 to 5 for edge grain, 6 to 10 for end "
     "grain) at a wage you'd take, plus fees and packing. End grain sells for well over twice edge grain. Compare "
     "boards at your markets and online, and ask \"what should I charge for\" a board for your own numbers."),
    (r"\bcare card\b|\bcare instructions\b[^?]*\b(?:board|cutting board)\b",
     "A care card for a cutting board: hand wash with warm soapy water, never soak or put it in the dishwasher, dry "
     "it standing on edge, oil it monthly with food-grade mineral oil or board butter, sanitize after raw meat with "
     "vinegar, and the wood it's made from. Add your shop's name and how to reach you."),
)

# Making knives (a knifemaking sweep, 2026-12-12: 34 of 40 went to the model, a kydex sheath got leather's and a knife
# without a forge got a forge's), checked first: a knife from a file, steels and 1084, the quench oil, normalizing,
# decarb, testing hardness, warps and cracks, grinding and the grinds, handles (scales, pins, wood, a hidden tang),
# a guard, etching and a maker's mark, stropping, serrated edges, chips and rust, kydex, a belt grinder, stock
# removal, damascus, a kitchen knife and its thickness, pricing and selling. Hardening, tempering, a whetstone, the
# angle, an axe and a chisel stay the older rows'.
KNIVES = (
    (r"\bknife\b[^?]*\bfrom (?:an? )?(?:old )?files?\b",
     "A knife from an old file: many old files are high-carbon steel, but some are case-hardened only, so test it: "
     "it should snap with a fine gray grain. Anneal it first (heat to non-magnetic, cool slowly in ashes) so you can "
     "cut and drill it, grind the shape and bevels, then harden and temper it yourself. Grind slowly with water nearby "
     "so the edge never blues before heat treating. Eye protection and a respirator for the grinding dust."),
    (r"\b(?:what|which|best)\b[^?]*\bsteel\b[^?]*\bknife\b|\bknife steel\b",
     "Steel for a first knife: 1084 (forgiving to harden in a forge or with a torch and canola oil), then 1075 or "
     "80CrV2; 1095 and O1 hold an edge well but want a faster oil or tighter control. Stainless steels (AEB-L, 440C, "
     "CPM steels) need a kiln and foil, so send them out for heat treating. Buy known steel from a knifemaking "
     "supplier for your first blades."),
    (r"\b1084\b",
     "1084 is a simple high-carbon steel (about 0.84% carbon, with manganese): it hardens to about 60 to 62 HRC "
     "quenched from about 1,500 F (just past non-magnetic) in warm canola oil, tempers back at about 400 F, and "
     "forgives small mistakes. It isn't stainless: wipe and oil it, and it forms a patina."),
    (r"\b(?:what|which)\b[^?]*\boil\b[^?]*\bquench\w*\b|\bquench\w*\b[^?]*\boil\b",
     "Quench oil: for 1084 and other simple steels, canola oil warmed to about 120 to 130 F works well; a commercial "
     "fast quench oil (Parks 50) for 1095 and W2. Use a deep metal container with a metal lid (to smother a flare-up), "
     "enough oil to cover the blade well, quench edge-first straight down, no swirling side to side. Outdoors, gloves, "
     "face shield, and never water with oil-quenching steels."),
    (r"\bnormaliz\w*\b",
     "Normalizing steel: heat the blade evenly to just past non-magnetic and let it cool in still air to black, three "
     "times, each a little cooler. It relieves stress from forging or grinding and refines the grain, so the blade "
     "warps less and hardens evenly. Do it before hardening."),
    (r"\bdecarb\w*\b",
     "Decarb is a skin of steel that lost its carbon to the air during heating, so it won't harden: a file skates on "
     "the edge but bites the surface. Leave the blade a little thick before heat treat and grind the decarb off "
     "after, or coat it with anti-scale compound or wrap stainless foil for stainless steels."),
    (r"\btest\w*\b[^?]*\bblade\b[^?]*\bhard\b|\bhow (?:do|can|should) (?:i|we) (?:tell|know) if\b[^?]*\bhardened\b",
     "Testing a blade's hardness: after the quench, before tempering, a new file should skate off the edge without "
     "biting (test near the edge, not the spine). After tempering it should bite a little. A Rockwell tester gives the "
     "number (about 58 to 61 HRC for most knives); a brass rod flexed on the edge should roll it slightly and spring "
     "back, not chip."),
    (r"\bwarp\w*\b[^?]*\bquench\w*\b|\bquench\w*\b[^?]*\bwarp\w*\b",
     "A blade warping in the quench: uneven heating, an uneven grind (one side thinner), stress left from forging "
     "(normalize first), or going in at an angle or swirling. Straighten it right after the quench while it's still "
     "warm (in the first minute or so) or during tempering by clamping it over shims. Normalize and grind evenly "
     "next time."),
    (r"\bcrack\w*\b[^?]*\bquench\w*\b|\bquench\w*\b[^?]*\bcrack\w*\b",
     "A blade cracking in the quench: too hot (overheated past orange), too fast a quench for the steel (water on an "
     "oil-hardening steel), a sharp corner or a deep scratch at the plunge that starts it, or an edge ground too thin "
     "before heat treat. Keep the edge as thick as a dime, round inside corners, normalize, and use the right oil. A "
     "cracked blade can't be saved; temper and keep it as a lesson."),
    (r"\bgrind\w*\b[^?]*\bbevels?\b",
     "Grinding a bevel: scribe a centerline on the edge (a drill bit of the steel's thickness on a flat surface), mark "
     "the plunge, then grind each side evenly toward the line on a belt grinder with a coarse belt (36 to 60 grit), "
     "using a file guide at the plunge, then finer belts. Leave the edge as thick as a dime before heat treat. Dip in "
     "water often; eye protection and a respirator."),
    (r"\bfull flat grind\b|\bflat grind\b",
     "A full flat grind tapers the blade flat from the spine to the edge on each side: thin behind the edge, so it "
     "slices well (kitchen knives, slicers), though a little less strong at the tip than a saber grind. It's harder to "
     "grind evenly by hand than a scandi."),
    (r"\bscandi\w*\b(?: grind)?",
     "A scandi grind is a single flat bevel on each side, ground right to the edge with no secondary bevel: easy to "
     "grind and easy to sharpen on a flat stone (lay the bevel flat), strong and good for carving wood. Common on "
     "bushcraft knives."),
    (r"\bscales?\b[^?]*\bknife\b|\bknife\b[^?]*\bscales?\b|\b(?:make|attach)\w*\b[^?]*\bknife handle\b|\bmake\b[^?]*\bhandle\b[^?]*\bknife\b",
     "A knife handle (full tang, scales): two slabs of handle material drilled to match the tang's holes, the front "
     "ends finished first (they're hard to reach later), glued with slow-cure epoxy and pinned, clamped, then shaped "
     "on the grinder and by hand to fit your grip, sanded to 400 and oiled or waxed. Tape the blade first so you "
     "don't cut yourself or scratch it."),
    (r"\bpins?\b[^?]*\bknife\b|\bknife\b[^?]*\bpins\b",
     "Handle pins: brass, nickel silver or stainless rod (often 1/8 or 3/16 in) through drilled holes in the tang and "
     "both scales, set in epoxy and peened or sanded flush. They hold the scales if the epoxy ever lets go; corby "
     "bolts and mosaic pins do the same with looks."),
    (r"\bwood\b[^?]*\bknife handle\b|\bknife handle\b[^?]*\bwood\b",
     "Wood for a knife handle: dense, oily or stabilized woods that don't swell with water: stabilized burls, "
     "desert ironwood, cocobolo, African blackwood, walnut or maple (stabilized or well oiled). Micarta and G10 "
     "aren't wood but are the toughest for a working knife. Seal any wood; avoid soft and open-grained woods."),
    (r"\bhidden tang\b",
     "A hidden tang handle: a narrow tang through a drilled block (or two halves glued around it), the hole filled "
     "with slow epoxy, and a pin or a threaded end with a pommel nut to lock it. Drill the block from both ends and "
     "file the slot to fit the tang snugly; dry-fit before gluing."),
    (r"\bguard\b[^?]*\bknife\b|\bknife\b[^?]*\bguard\b",
     "A knife guard: a brass, nickel silver or steel plate with a slot cut to fit the tang tightly (drill a row of "
     "holes, then file), slid on to the shoulder, soldered or epoxied in place, then shaped. It stops your hand "
     "sliding onto the edge; on a full-tang knife, shape the scales' front into a finger choil instead."),
    (r"\betch\w*\b[^?]*\b(?:knife|blade)\b",
     "Etching a knife: a stencil and an electro-etcher (a small power unit with a pad soaked in electrolyte) for a "
     "logo, or for a whole-blade patina, ferric chloride diluted with water, the blade cleaned first, dipped and "
     "buffed in cycles. Then neutralize with baking soda and water. Gloves, eye protection and airflow; ferric "
     "chloride stains and corrodes."),
    (r"\bmaker'?s mark\b[^?]*\b(?:knife|blade)\b",
     "A maker's mark on a knife: an electro-etched logo from a stencil (cleanest, easy to repeat), or a steel stamp "
     "struck while the blade is hot and soft before heat treat. Put it on the ricasso, near the handle, where it "
     "won't be ground off."),
    (r"\b(?:use|using)\b[^?]*\bstrop\b|\bstrop(?:ping)?\b[^?]*\b(?:knife|edge|blade|razor)\b",
     "Using a strop: leather glued to a flat board, loaded with a polishing compound (green chromium oxide). Draw the "
     "edge backward, spine first, at the sharpening angle, light pressure, 10 to 20 strokes a side, alternating. It "
     "polishes and removes the burr. Never push edge-first into the leather."),
    (r"\bserrat\w*\b",
     "Sharpening a serrated knife: a tapered ceramic rod matched to each scallop, on the beveled side only, a few "
     "light strokes each, then a pass on the flat back side to take off the burr. Or leave it to a sharpening service."),
    (r"\bchip\w*\b[^?]*\bknife\b|\bknife\b[^?]*\bchip\w*\b",
     "A chipped knife: grind the whole edge back past the chip on a coarse stone (or a belt, cool and slow), keeping "
     "the angle and the edge's curve, then sharpen up through the grits. A big chip takes a lot of steel off; fix the "
     "tip's line so it isn't off center."),
    (r"\brust\w*\b[^?]*\b(?:knife|knives)\b|\b(?:knife|knives)\b[^?]*\brust\w*\b",
     "Rust on a knife: light rust comes off with oil and fine steel wool or a rust eraser; heavier with a paste of "
     "baking soda or vinegar for a short soak, then scrub, rinse, dry. Wipe it with a thin coat of food-safe oil "
     "(mineral oil or camellia) on carbon steel. Store it dry, out of a leather sheath for long storage."),
    (r"\bkydex\b",
     "A kydex sheath: heat a sheet (0.08 in for most knives) in an oven at about 325 to 350 F until floppy, fold it "
     "over the knife (wrapped in tape so it's spaced), press it hard in a foam press for a minute, then trace, cut, "
     "drill and rivet with eyelets, sand the edges. Retention is set by how deep the press molds the guard area. "
     "Gloves; the plastic is hot."),
    (r"\bbelt grinder\b",
     "A belt grinder for knives: a 2x72 in grinder is the standard (variable speed, a flat platen, a work rest); a "
     "1x30 or a 2x42 is a cheap start but slower and runs hot. Buy good ceramic belts in several grits. A dust mask "
     "or respirator, eye protection, and never grind aluminum on a belt used for steel (fire risk)."),
    (r"\bwithout a forge\b|\bstock removal\b",
     "A knife without a forge: stock removal: cut the shape from a bar of known steel (1084) with a hacksaw or angle "
     "grinder, file and grind the bevels, drill the handle holes, then harden it with a torch (two MAPP torches in a "
     "brick box) or send it to a heat treating service, temper in a kitchen oven, and fit the handle. Most knife "
     "makers start this way."),
    (r"\bdamascus\b",
     "Damascus (pattern-welded) steel: layers of two steels (1084 and 15N20 are a common pair) stacked, heated to "
     "welding heat with flux, pressed or hammered together, drawn out, cut, stacked and welded again to build "
     "layers, then forged to shape, heat treated, and etched in ferric chloride to show the pattern. It needs a forge "
     "that reaches welding heat and a press or a lot of hammer work. Start with simple steel."),
    (r"\b(?:make|build|forge|grind)\b[^?]*\bkitchen knife\b",
     "A kitchen knife: thin stock (about 3/32 in or 2 to 2.5 mm, thinner at the tip), a full flat or convex grind "
     "down to a very thin edge, a stainless or simple carbon steel heat treated harder than a field knife (60 to 62 "
     "HRC), a handle that's comfortable in a pinch grip, and enough height that your knuckles clear the board."),
    (r"\bhow thick\b[^?]*\bknife\b",
     "How thick a knife: kitchen knives about 3/32 in (2 to 2.5 mm), slicing and hunting knives 1/8 in (3 mm), "
     "bushcraft and outdoor knives 5/32 to 3/16 in (4 to 5 mm), and choppers 1/4 in. Thinner cuts better; thicker "
     "takes abuse."),
    (r"\bprice\w*\b[^?]*\bknife\b|\bknife\b[^?]*\bprice\w*\b",
     "Pricing a handmade knife: steel, handle material, pins, belts and the sheath, plus your hours (often 8 to 20 a "
     "knife at first) at a wage you'd take, then compare with makers of similar knives. Your first knives sell for "
     "less while you build a name; a sheath included and a clear steel and heat treat description earn more."),
    (r"\bsell\w*\b[^?]*\bknives\b|\bknives\b[^?]*\bsell\w*\b",
     "Selling knives you make: allowed in most places as ordinary fixed blades and folders, but rules vary: some "
     "countries, states and cities limit blade length, carrying or certain kinds (switchblades, daggers, gravity "
     "knives), and some limit selling to minors. Check your own laws and the marketplace's rules (Etsy allows "
     "kitchen and outdoor knives), and say the steel and heat treatment honestly."),
)

def _kiln_cost(context) -> str:
    """A kiln firing's power cost, worked from kilowatt-hours with an example rate in his currency (core.region.money)."""
    from core.region import money

    return ("A kiln firing's cost: the kiln's kilowatts times the hours on, times about half (elements cycle off as "
            "it climbs), times your power rate. A medium 240-volt kiln (about 10 kW) on a cone 6 glaze firing of 8 to "
            f"10 hours uses roughly 40 to 50 kWh: at {money(0.15, ',.2f')} a kWh that's about {money(6, ',.0f')} to "
            f"{money(8, ',.0f')}; a bisque a little less. Your bill has your rate; fire full loads to spread it.")


# Studio pottery (a pottery sweep, 2026-12-12: 38 of 40 went to the model), checked first: centering, throwing a
# bowl and a mug, handles, trimming, leather-hard and bone-dry, drying and its cracks, bisque, cones, earthenware and
# stoneware, glazing and its thickness and faults, making glaze, glaze food safety, loading and firing a kiln and its
# cost (`_kiln_cost`), choosing and venting a kiln, wedging, reclaim, slip, underglaze, slabs, raku, pricing, what
# sells, dishwasher-safe ware, a wheel, keeping clay moist and signing. A coil pot stays the clay sweep's row, and
# wild clay, pit firing and a warped wooden bowl theirs.
POTTERY = (
    (r"\bcenter\w*\b[^?]*\bclay\b|\bclay\b[^?]*\bcenter\w*\b",
     "Centering clay: wedge it, slap it into a cone on the wheel head's center, wet hands, wheel fast. Cone it up "
     "(squeeze the sides so it rises) and down (press the top down with the heel of one hand while the other holds "
     "the side) two or three times, elbows braced on your knees or thighs, steady pressure and slow release. It's "
     "centered when your hands feel no wobble. It takes practice: a lot of it."),
    (r"\bthrow\w*\b[^?]*\bbowl\b[^?]*\bwheel\b|\bthrow\w*\b[^?]*\b(?:a )?bowl\b",
     "Throwing a bowl: center about 1 to 1.5 lb, open it with your thumbs to a rounded floor (not flat) about 1/2 in "
     "thick, then pull the walls up and out gently in two or three pulls, shaping the curve from inside with a rib. "
     "Keep the rim a little thicker, compress the floor with a rib or sponge so it doesn't crack, and slow the wheel "
     "as it widens. Wire it off and leave it to stiffen before trimming a foot."),
    (r"\bthrow\w*\b[^?]*\bmugs?\b",
     "Throwing a mug: center about 1 lb, open to a flat floor about 1/4 to 3/8 in thick (compress it), pull the "
     "walls straight up in three or four pulls to about 1/4 in thick, collar it in slightly, and finish the rim "
     "round with a chamois. About 4 in tall and 3 in wide holds 10 to 12 oz once fired (clay shrinks about 12%)."),
    (r"\bpull\w*\b (?:a |the )?handles?\s*[?.!]*$|\bpull\w*\b[^?]*\bhandles?\b[^?]*\b(?:mugs?|cups?|pitchers?|jugs?|clay)\b",
     "Pulling a handle: a carrot of soft clay held in one hand, the other wet, stroking down with thumb and fingers "
     "to draw it long and tapering, turning it each stroke so the shape is even; a groove with the thumb adds "
     "strength and grip. Pull several, curve them over and let them stiffen to soft leather-hard before attaching."),
    (r"\battach\w*\b[^?]*\bhandles?\b[^?]*\b(?:mugs?|cups?|pitchers?|jugs?|pots?)\b",
     "Attaching a handle: both the mug and the handle at soft leather-hard. Score both joins and add slip (or "
     "vinegar), press the top on firmly, curve it, press the bottom on, and blend the joins with a finger or a tool. "
     "Then dry the mug slowly under plastic for a day or two so the handle and body dry together and don't crack."),
    (r"\btrim\w*\b (?:a |the |my )?(?:pots?|mugs?|foot ring)\s*[?.!]*$|\btrim\w*\b[^?]*\b(?:pots?|bowls?|mugs?)\b[^?]*\b(?:wheel|leather[- ]hard|clay)\b",
     "Trimming: at leather-hard, the pot upside down, centered on the wheel and held with clay coils, trim with a "
     "sharp loop tool at a medium speed: first the bottom flat, then the outer wall, then a foot ring by cutting "
     "inside it. Tap to hear: a dull thud means thick, a hollow ring thin. Match the floor to the walls' thickness."),
    (r"\bleather[- ]hard\b",
     "Leather-hard clay has dried enough to hold its shape and feel cool and firm, like leather, but still carves "
     "cleanly and joins with slip: the time to trim, attach handles, carve and burnish. Soft leather-hard bends a "
     "little; hard leather-hard is nearly dry."),
    (r"\bbone[- ]dry (?:clay|pottery|greenware|pots?)\b|\bbone[- ]dry\b[^?]*\b(?:clay|pottery|greenware)\b",
     "Bone-dry clay has given up all the water it can in air: lighter in color, room temperature (not cool) on your "
     "cheek, and fragile. Only bone-dry pots go in for the bisque firing; any water left can steam and burst them."),
    (r"^(?![^?]*\bbefore firing\b)(?:[^?]*\bhow long\b[^?]*\bpottery\b[^?]*\bdry\b|[^?]*\bdry\w*\b[^?]*\bpottery\b)",
     "Drying pottery: slowly and evenly, a few days to two weeks by size and weather: under loose plastic for the "
     "first day or two (longer for handles and big pieces), then uncovered, turned over once the rim is firm so the "
     "bottom dries too. Bone dry before firing: no longer cool to your cheek."),
    (r"\b(?:pots?|pottery|greenware|mugs?)\b[^?]*\bcrack\w*\b[^?]*\bdry\w*\b",
     "A pot cracking while drying: uneven drying (rims and handles dry first and pull), a floor thicker than the "
     "walls or not compressed (S-cracks in the bottom), joins without slip, or drying too fast in sun or a draft. "
     "Compress floors, keep walls even, slip your joins, and dry slowly under plastic. A cracked greenware pot goes "
     "back to reclaim."),
    (r"\bbisque[- ]?(?:fir\w*|ware)\b",
     "Bisque firing is the first firing, of bone-dry ware, usually to cone 04 or 06 (about 1,800 to 1,950 F): it "
     "burns out the organic matter and makes the clay hard but still porous, so it takes glaze. Pieces can touch and "
     "stack in a bisque. Go slowly at first (candling at low heat) so any water steams out without bursting."),
    (r"\bwhat cone should (?:i|we) fire\b|\bwhat cone\b[^?]*\b(?:clay|glaze|kiln|stoneware|pottery)\b",
     "What cone to fire to: your clay's and glaze's rating decides: earthenware at cone 06 to 04 (about 1,830 to "
     "1,950 F), mid-range stoneware and porcelain at cone 5 to 6 (about 2,170 to 2,230 F), high-fire at cone 10 "
     "(about 2,350 F). Cone 6 is the common middle: durable ware that most electric kilns reach. Use witness cones."),
    (r"\bearthenware\b[^?]*\bstoneware\b|\bstoneware\b[^?]*\bearthenware\b",
     "Earthenware or stoneware: earthenware fires low (cone 06 to 04), stays porous unless glazed, and is softer "
     "and chips more but shows bright color; stoneware fires hotter (cone 5 to 10), turns dense and nearly "
     "waterproof, and is stronger for daily dishes. Porcelain is stoneware's fine, white cousin."),
    (r"\bglaz\w*\b[^?]*\bpottery\b|\bhow (?:do|can|should) (?:i|we) glaze\b",
     "Glazing pottery: bisqueware clean of dust, wax resist on the foot and the bottom 1/4 in, glaze stirred well "
     "(sieved if it settled), then dipped (2 to 4 seconds), poured inside first, or brushed in two or three coats. "
     "Wipe any glaze off the foot: it melts and glues the pot to the kiln shelf. Fire to the glaze's cone."),
    (r"\bhow thick\b[^?]*\bglaze\b|\bglaze\b[^?]*\bthick\w*\b",
     "Glaze thickness: about a credit card's to two credit cards' thickness when dry for most dipped glazes; three "
     "brushed coats. Too thin looks dry and patchy; too thick runs, crawls or blisters. Check by scratching a test "
     "spot with a pin. A glaze's specific gravity (often 1.4 to 1.5) keeps dipping steady."),
    (r"\bglaze\b[^?]*\bcrawl\w*\b",
     "Glaze crawling (it pulls back into beads, leaving bare clay): dust or oil on the bisque, glaze put on too "
     "thick, or a glaze that shrinks a lot as it dries (lots of clay in it). Wipe bisque with a damp sponge and dry "
     "it before glazing, apply thinner, and don't handle bisque with greasy hands."),
    (r"\bglaze\b[^?]*\bcraz(?:e|ed|ing)\b",
     "Crazing (a web of fine cracks in the glaze): the glaze shrinks more than the clay as it cools. Not safe on "
     "food surfaces, since the cracks hold bacteria and weaken the pot. Fix it with a glaze that fits the clay "
     "(more silica, less sodium and potassium), a clay body that fits the glaze, or firing to full maturity."),
    (r"\bglaze\b[^?]*\bpin ?hol\w*\b",
     "Glaze pinholing (tiny holes in the fired glaze): gases from the clay escaping late, or dust in the glaze. A "
     "slower bisque so it burns out fully, a slower glaze firing with a short hold at peak, a slow cool, and glaze "
     "applied not too thick help. Sometimes the clay itself is the cause."),
    (r"^(?![^?]*\bash\b)[^?]*\b(?:make|mix)\b[^?]*\b(?:own )?glazes?\b",
     "Making your own glaze: a tested recipe for your cone (Glazy has thousands), weighed precisely on a gram scale, "
     "mixed with water, sieved through 80 mesh, and test-fired on tiles before a real pot. Wear a respirator with P100 "
     "filters when handling dry materials (silica is a lung hazard), wet-clean, and never use lead or barium "
     "carbonate on food surfaces."),
    (r"\bglaze\b[^?]*\bfood[- ]safe\b|\bfood[- ]safe\b[^?]*\bglaze\b",
     "Is a glaze food safe: a commercial glaze labeled food safe, fired to its full cone in your kiln, usually is. "
     "Homemade or unknown ones: no lead, no barium carbonate or other toxic metals in excess, fully melted and not "
     "crazed. Test it: a lemon slice on it overnight shouldn't change its color, and a lab leach test is the real "
     "answer for ware you sell."),
    (r"\bload\w*\b[^?]*\bkiln\b",
     "Loading a kiln: bisque pieces can touch and nest; glazed pieces can't touch each other or the walls (leave "
     "about 1/2 in), bottoms clean of glaze, on kiln-washed shelves set on posts, three posts to a shelf. Similar "
     "heights on each shelf, thick and thin spread evenly, witness cones where you can see them. Close and fire."),
    (r"\bhow long\b[^?]*\bkiln\b|\bkiln\b[^?]*\bhow long\b",
     "A kiln firing's length: a bisque to cone 04 about 8 to 12 hours; a glaze firing to cone 6 about 7 to 10 hours; "
     "then a day to cool. Don't open it above about 150 F, or the pots can crack from the shock."),
    (r"\bcost\w*\b[^?]*\bfire\b[^?]*\bkiln\b|\bkiln\b[^?]*\bcost\w*\b",
     _kiln_cost),
    (r"^(?![^?]*\bkiln[- ]dried\b)(?:[^?]*\b(?:what|which)\b[^?]*\bkiln\b[^?]*\b(?:buy|get)\b|[^?]*\bbuy\w*\b[^?]*\bkiln\b)",
     "Which kiln to buy: an electric kiln rated for the cone you'll fire (cone 10 rated if you'll do cone 6 often, "
     "so it isn't worn out), a size that fills in a week or two of work (about 7 cu ft is common), a digital "
     "controller, and a 240-volt circuit sized by an electrician. A used kiln is fine if the elements, bricks and "
     "controller check out. Allow space: 12 in from walls, on a non-flammable floor."),
    (r"\bvent\w*\b[^?]*\bkiln\b|\bkiln\b[^?]*\bvent\w*\b",
     "A kiln vent: yes for any kiln indoors or in a garage. Firings give off water, carbon monoxide, sulfur and "
     "fluorine fumes; a downdraft vent pulls them out through a duct and helps glazes too. Outside air in, never fire "
     "in a living space, and a carbon monoxide alarm nearby."),
    (r"\bwedg\w*\b[^?]*\bclay\b",
     "Wedging clay: kneading it to even its moisture and push out air bubbles (which can burst in the kiln). Ram's "
     "head: push the clay down and away with the heels of both hands, rock it back, repeat 30 to 50 times; spiral "
     "wedging turns it as you go. Cut the lump with a wire: no holes means it's ready."),
    (r"\breclaim\w*\b[^?]*\bclay\b",
     "Reclaiming clay: let scraps dry bone dry and break them small (dry clay slakes fast), soak them in a bucket of "
     "water to slurry, pour off the extra water, spread the slurry on plaster bats or canvas until it's stiff enough "
     "to wedge, then wedge well. Keep each clay body separate."),
    (r"\bwhat(?:'s| is) slip\b|\bslip\b[^?]*\b(?:pottery|clay)\b",
     "Slip is clay mixed with water to a cream: it glues pieces together (with scoring), decorates (colored slips, "
     "brushed or trailed), and smooths surfaces. Make it from your own clay so it shrinks the same."),
    (r"\bunderglaze\w*\b",
     "Underglazes are colored slips for painting designs, on greenware or bisque: two or three coats for solid "
     "color, then a clear glaze over them (most aren't food safe or glossy alone). They stay where you paint them, "
     "unlike glaze that moves as it melts."),
    (r"\bslab[- ]?(?:built|building|mugs?|pots?|roller|construction)\b|\bslabs? of clay\b",
     "Slab building: roll clay to an even thickness (about 1/4 in, with guide sticks or a slab roller), let it stiffen "
     "a little, cut shapes from paper templates, and join edges by scoring and slipping, with a thin coil pressed into "
     "the inside seams. A slab mug: a rectangle wrapped round a cylinder (a rolling pin or a PVC pipe wrapped in "
     "paper), joined, a base attached, then a pulled handle."),
    (r"\braku\b",
     "Raku firing: glazed pieces fired fast to about 1,800 F, pulled out red-hot with tongs, and put in a can of "
     "sawdust or newspaper that bursts into flame, then covered so the smoke blackens bare clay and crackles the "
     "glaze. Decorative only, never food safe or waterproof. It's outdoors work with fire: leather gloves, a face "
     "shield, natural fibers, and water nearby."),
    (r"\bprice\w*\b[^?]*\bpottery\b|\bpottery\b[^?]*\bprice\w*\b",
     "Pricing pottery: clay, glaze and firing cost per piece, plus your hours (throwing, trimming, glazing, loading) "
     "at a wage you'd take, plus losses (some pieces crack or warp), then wholesale about twice that and retail about "
     "twice again. Compare mugs and bowls at markets near you. Sets and matched pieces earn more than singles."),
    (r"\bpottery\b[^?]*\bsells?\b|\bsells?\b[^?]*\bpottery\b",
     "What pottery sells: mugs above all, then bowls, plates and small plates in sets, planters, vases, spoon rests and "
     "ornaments as small gifts. A recognizable glaze and form helps people find your work; useful, comfortable "
     "pieces at fair prices sell steadily. See what sells at your own markets."),
    (r"\b(?:dishwasher|microwave)[- ]safe\b[^?]*\b(?:pottery|ceramics?|stoneware|mugs?|glaze)\b|\b(?:pottery|ceramics?|stoneware|mugs?)\b[^?]*\b(?:dishwasher|microwave)[- ]safe\b",
     "Dishwasher-safe pottery: stoneware or porcelain fired to full maturity (cone 5 to 10) so the clay isn't porous, "
     "with a durable, well-fitted glaze that isn't crazed, and no metallic lusters or raku. Earthenware and crazed "
     "glazes soak up water and weaken. Test a few in your own dishwasher before you label them."),
    (r"\b(?:what|which)\b[^?]*\bwheel\b[^?]*\b(?:buy|get)\b|\bbuy\w*\b[^?]*\bpottery wheel\b",
     "Which pottery wheel: a quiet, smooth one with enough power for the clay you'll throw (1/3 hp for small work up "
     "to about 25 lb, 1/2 hp or more for bigger), reversible, with a removable splash pan and a smooth foot pedal. A "
     "used one in good shape is a fine start. Try a few in a class first."),
    (r"\bkeep\w*\b[^?]*\bclay\b[^?]*\b(?:moist|wet|soft)\b",
     "Keeping clay moist: sealed in thick plastic bags (squeeze the air out, double-bag) in a cool place, out of sun "
     "and frost. Work in progress goes under plastic or in a damp box (a lidded tub with a layer of wet plaster). Clay "
     "that stiffened: wrap it in a wet towel inside the bag for a day."),
    (r"\bsign\w*\b[^?]*\bpottery\b|\bpottery\b[^?]*\bsign\w*\b|\bmaker'?s mark\b[^?]*\bpottery\b",
     "Signing pottery: at leather-hard, scratch your initials or name with a needle tool on the bottom, or press a "
     "stamp of your maker's mark (a carved clay stamp or a rubber one). Add the year if you like. It shows through "
     "glaze-free bottoms clearly."),
)

# Setting up a workshop (a workshop sweep, 2026-12-12: 34 of 40 went to the model, the tools to buy first got the deals
# tool's "nothing found", and an outfeed table got a dining table's how-to), checked first: a small shop and the
# first tools, a table saw or bandsaw, dust collection and its size, cooling, wiring and outlets (an electrician for
# the panel), light, the floor, a bench's height, organizing, a lumber rack, clamps, a French cleat wall, humidity,
# a garage shop, mobile bases, fire (an ABC extinguisher), safety gear, hearing and breathing, a finishing room, shop
# jigs (router table, crosscut sled, outfeed table) and tuning a table saw and bandsaw. Heating, a first bench,
# storing lumber, rust and soundproofing's neighbors stay the older rows'.
WORKSHOP = (
    (r"\bset (?:up|out)\b[^?]*\b(?:small |first |home )?(?:wood ?shop|workshop)\b(?![^?]*\bgarage\b)",
     "A small woodshop: a solid workbench first, by a window if you can; the big tools on mobile bases along the walls "
     "so the middle stays open for work; the table saw where long boards have room in front and behind (about 8 ft "
     "each way); dust collection from the start; plenty of light and outlets; and lumber stored off the floor. Start "
     "with a few tools and add one as a project needs it."),
    (r"\b(?:tools?|what)\b[^?]*\b(?:buy|get)\b[^?]*\bfirst\b[^?]*\bwoodwork\w*\b|\bfirst\b[^?]*\btools?\b[^?]*\bwoodwork\w*\b"
     r"|\bbest first power tool\b",
     "First woodworking tools: a tape, combination square, pencil and marking knife; a good handsaw (or a circular saw "
     "with a straightedge guide); a drill/driver; a random-orbit sander; clamps (four 24 in bar clamps to start); "
     "a block plane and a few chisels with a sharpening stone; safety glasses, hearing protection and a dust mask. "
     "The best first power tool is usually a drill/driver, then a circular saw; a table saw or bandsaw comes when "
     "projects need one."),
    (r"\btable saw or (?:a )?band ?saw\b|\bband ?saw or (?:a )?table saw\b|\bdo (?:i|we) need a table saw\b",
     "Table saw or bandsaw: a table saw is the fastest, most accurate for ripping and crosscutting boards and sheet "
     "goods (most furniture shops center on one), and the most dangerous: get one with a riving knife and guard, "
     "or a flesh-sensing saw. A bandsaw is safer, cuts curves, resaws thick boards into thin and quieter, but is "
     "slower and rougher for straight cuts. Many start with a circular saw and track rail instead of either, then "
     "add the one their projects need."),
    (r"\b(?:what size|how big)\b[^?]*\bdust collector\b|\bdust collector\b[^?]*\bsize\b",
     "Sizing a dust collector: a single-stage 1 to 1.5 hp unit (600 to 800 CFM real) on a short hose for one machine at "
     "a time; a 2 to 3 hp cyclone with 5 to 6 in ducts for a table saw, planer and jointer across a shop. A fine filter "
     "(1 micron or better, or a canister) matters as much as the airflow: cheap bags blow the finest, most harmful "
     "dust back into the air."),
    (r"\bshop[- ]?vac\b[^?]*\bdust\b|\bdust\b[^?]*\bshop[- ]?vac\b",
     "A shop vac for dust: enough for hand tools (sanders, routers, a track saw) and a small benchtop saw, best with a "
     "cyclone separator in front and a HEPA filter. Not enough for a planer, jointer or a cabinet table saw: those need "
     "a dust collector's airflow. Add an air cleaner hung from the ceiling and wear a mask for the fine dust."),
    (r"\b(?:set up|setting up|install\w*)\b[^?]*\bdust collection\b|\bdust collection\b[^?]*\b(?:set ?up|system)\b",
     "Setting up dust collection: a collector sized to the shop (a shop vac with a cyclone for hand tools; a 1.5 to 3 "
     "hp collector for big machines), short runs of smooth pipe (not flexible hose) with as few bends as you can, a "
     "blast gate at each machine, and the best filter you can afford. Add a ceiling air cleaner, and still wear a "
     "mask: the finest dust is what harms lungs. Ground metal duct; plastic duct can build static."),
    (r"\b(?:cool|cooling)\b[^?]*\b(?:shop|workshop|garage)\b",
     "Cooling a shop in summer: insulate the roof and door (heat comes in there), shade the sunny side, a window or "
     "ductless mini-split air conditioner (also heats in winter, and keeps humidity and rust down), or at least fans "
     "pulling hot air out high and cooler air in low. Work early mornings in heat waves."),
    (r"\bwir(?:e|ing)\b[^?]*\b(?:shop|workshop|garage)\b|\bhow many outlets\b|\boutlets?\b[^?]*\b(?:shop|workshop)\b",
     "Wiring a workshop: a subpanel with its own circuits; outlets every 4 to 6 ft along the walls at bench height "
     "(about 48 in, above sheet goods leaning on the wall), on 20-amp circuits; GFCI protection in a garage or damp "
     "shop; a 240-volt circuit for a cabinet saw or big dust collector; lights on their own circuit; and a ceiling "
     "drop for a saw in the middle. A subpanel and new circuits need a permit and usually a licensed electrician; "
     "work only with power off at the panel."),
    (r"\blight\w*\b[^?]*\b(?:shop|workshop|garage)\b(?![^?]*\b(?:filming|videos?)\b)",
     "Lighting a workshop: bright, even and shadow-free: LED shop lights or panels (5000K daylight, high color "
     "rendering, CRI 90 or more) in rows across the ceiling, about 50 to 100 lumens per square foot, plus task lights "
     "at the bench and machines, and a raking light (low, to the side) to see scratches before finishing."),
    (r"\bfloor\b[^?]*\b(?:shop|workshop)\b|\b(?:shop|workshop)\b[^?]*\bfloor\b",
     "A workshop floor: sealed concrete is easiest to sweep and move tools on; anti-fatigue mats where you stand long "
     "(the bench, the lathe), which also save dropped chisels. A wood subfloor (sleepers and plywood) over concrete is "
     "warmer and kinder to legs but harder for rolling heavy tools. Seal concrete so finishes and oil don't stain it."),
    (r"\bhow (?:tall|high)\b[^?]*\bworkbench\b|\bworkbench\b[^?]*\bheight\b",
     "Workbench height: for hand-tool work, about where your palms rest with arms hanging (often 34 to 36 in) so you "
     "can plane with your body over the work; for assembly and power-tool work a little higher, about your wrist "
     "bones to 38 in; for carving and detail work higher still. Build it a little tall; you can shorten legs."),
    (r"\borganiz\w*\b[^?]*\b(?:shop|workshop|garage|tools)\b",
     "Organizing a workshop: work zones (cutting, assembly, finishing, sharpening), each with its tools within reach; "
     "everything on walls (a French cleat wall moves as you change), not piled on the bench; like with like in "
     "labeled bins; and the big tools on mobile bases. Clean up at the end of each day, five minutes."),
    (r"\b(?:build|make)\b[^?]*\blumber rack\b",
     "A lumber rack: 2x4 uprights bolted into wall studs every 16 to 32 in, with arms of 2x4 or steel pipe (1/2 or "
     "3/4 in black pipe in drilled holes, angled up slightly) every 12 to 16 in up the wall, so long boards rest flat "
     "and supported. Sheet goods stand on edge in a separate bin. Keep the lowest arm off the floor."),
    (r"\bstor\w*\b[^?]*\bclamps\b|\bclamp rack\b",
     "Storing clamps: on the wall near the assembly bench: bar and pipe clamps hanging from a rail or a slotted board, "
     "F-clamps on a strip of 2x4 or a cleat rack, spring clamps along a rod or a cord. Wall or a rolling cart, never "
     "in a heap: you'll have more than you think."),
    (r"\bfrench cleats?\b",
     "A French cleat wall: rip plywood (3/4 in) into strips with a 45-degree bevel on one edge and screw them to the "
     "studs every 6 to 10 in, bevel up and toward the wall. Each holder gets a matching cleat, bevel down, so it "
     "hooks on and lifts off: shelves, tool holders, clamp racks, all movable whenever you change the shop."),
    (r"\bhumidity\b[^?]*\b(?:shop|workshop|garage)\b|\b(?:shop|workshop)\b[^?]*\bhumidity\b",
     "Shop humidity: aim for 35 to 55%, close to where your finished pieces will live, so wood doesn't move after you "
     "build. A hygrometer tells you; a dehumidifier in summer (or a mini-split), a humidifier in a dry winter, and "
     "insulation to stop condensation. Bring lumber in weeks before you use it to settle."),
    (r"\b(?:shop|workshop)\b[^?]*\bgarage\b|\bgarage\b[^?]*\b(?:shop|workshop)\b",
     "A shop in a garage: everything on mobile bases so the car can come back in, tools along the walls, a fold-down "
     "or mobile workbench, a dust collector or a shop vac and air cleaner (dust gets everywhere, including the house), "
     "insulation and a door seal, and GFCI outlets. Keep finishes and solvents in a metal cabinet away from the water "
     "heater and furnace flames."),
    (r"\bsound ?proof\w*\b[^?]*\b(?:shop|workshop|garage)\b|\b(?:shop|workshop)\b[^?]*\b(?:quieter|noise)\b",
     "Soundproofing a workshop: mass and sealing stop sound: seal every gap (doors, windows, outlets) with weatherstrip "
     "and caulk, a solid-core door, insulation (mineral wool) in the walls and ceiling, and a second layer of drywall "
     "with a damping compound between. Foam panels only soften echo inside. Quieter tools help most: a dust collector "
     "in a closet, a track saw over a table saw, and keeping loud work to daytime hours."),
    (r"\bmobile base\b",
     "A mobile base: a frame of 2x4s or plywood a little bigger than the tool's footprint, with locking casters (two "
     "swivel, two fixed, or four swivel with locks), at least 3 in, rated well over the tool's weight. Keep it low "
     "and the tool centered so it doesn't tip, and lock it before you work."),
    (r"\bfire extinguisher\b|\b(?:shop|workshop)\b[^?]*\bfire\b|\bfire\b[^?]*\b(?:shop|workshop)\b",
     "Fire in the shop: an ABC fire extinguisher (at least 10 lb) by the door and another at the finishing area; a "
     "smoke or heat detector (a heat detector where dust sets smoke alarms off); oily rags laid out to dry outside or "
     "in a closed metal can of water; finishes and solvents in a metal cabinet; dust swept up, and the dust "
     "collector emptied; nothing flammable near a heater; and a clear way out."),
    (r"\bsafety gear\b|\bhearing protection\b|\brespirator\b[^?]*\bwoodwork\w*\b|\bwoodwork\w*\b[^?]*\brespirator\b",
     "Safety gear in the shop: safety glasses always; hearing protection (earmuffs or plugs rated about 25 dB or more) "
     "for saws, routers and planers, since the damage adds up; a respirator for dust (an N95, or better a half mask "
     "with P100 filters), with organic vapor cartridges for finishes and solvents; push sticks for the table saw; no "
     "gloves, loose sleeves or jewelry near spinning blades; and a first aid kit."),
    (r"\bfinishing (?:room|area|booth)\b",
     "A finishing area: clean and away from dust (finish after the shop's swept and settled, or in a separate room), "
     "good light, warm (above 65 F), with airflow out (a fan pulling air out, never across a flame or pilot light), "
     "drying racks, and a metal cabinet and a closed can for rags. Wear an organic vapor respirator for solvent "
     "finishes."),
    (r"\b(?:make|build)\b[^?]*\brouter table\b",
     "A router table: a flat top (two layers of 3/4 in MDF or plywood with laminate) on a cabinet or legs, a router "
     "plate with the router hung under it (a lift if you can), a straight fence with a dust port and two halves that "
     "adjust, and featherboards. Feed against the bit's rotation (right to left at the fence), and use a push block "
     "on small pieces."),
    (r"\bcrosscut sled\b",
     "A crosscut sled: a flat plywood base riding on two runners that fit the saw's miter slots, with a front and a "
     "rear fence. Cut through the base, then square the rear fence to the kerf using the five-cut method; a stop "
     "block and a blade guard block at the back where the blade exits. Keep hands clear of the kerf line."),
    (r"\boutfeed table\b",
     "An outfeed table: level with or a hair below the saw table, at least 3 to 4 ft long, behind the saw so a long "
     "board is supported as it leaves the blade (never reach over a running blade to catch it). Slots in line with the "
     "miter slots let a sled pass. A cabinet underneath holds blades and jigs; a folding one saves room."),
    (r"\b(?:tune|tuning|align\w*)\b[^?]*\btable saw\b|\btable saw\b[^?]*\b(?:blade )?align\w*\b",
     "Tuning a table saw (power unplugged): align the blade parallel to the miter slot (measure front and back of one "
     "tooth with a dial indicator or a combination square, adjust the trunnion bolts), set the fence parallel to "
     "the slot (or a hair wider at the back), square the blade to the table at 90 degrees and check 45, set the "
     "riving knife in line with the blade, and wax the table. A clean, sharp blade does the rest."),
    (r"\b(?:set ?up|setting up|tune|adjust)\w*\b[^?]*\bband ?saw\b",
     "Setting up a bandsaw (unplugged): the right blade for the job, tension it (the gauge or a firm flutter test), "
     "track it to the center of the upper wheel, set the guide blocks or bearings just behind the gullets and a paper's "
     "thickness from the blade, the thrust bearing just behind the blade, and the table square. Keep the upper guide "
     "about 1/4 in above the work."),
    (r"\bchang\w*\b[^?]*\bband ?saw blade\b|\bband ?saw blade\b[^?]*\bchang\w*\b",
     "Changing a bandsaw blade (unplugged): release the tension, back the guides away, open the covers and slip the "
     "blade off the wheels and out through the table slot (gloves: it's sharp and springy). Fit the new one, teeth "
     "pointing down toward the table, tension it, track it, reset the guides, close the covers and spin it by hand "
     "before you switch it on."),
    (r"\b(?:choose|pick|which|what)\b[^?]*\btable saw blade\b",
     "A table saw blade: a 40- to 50-tooth combination or general-purpose blade does most work; a 24-tooth rip blade "
     "for thick hardwood rips; a 60- to 80-tooth crosscut blade for clean crosscuts and plywood. Thin-kerf blades help "
     "an underpowered saw. Keep them clean of pitch; a dull, gummy blade burns and kicks back."),
)

_RAGS = ("Oily rags can catch fire on their own as they dry: lay them flat outside to dry, or keep them in water in a "
         "closed metal can.")


# A wood finishing sweep (2026-12-12: 37 of 40 went to the model, and staining evenly got a lesson's danger step),
# checked first: polyurethane's kinds, brush marks, coats and sanding between them, wipe-on poly, the oils (Danish,
# tung, boiled linseed, hardwax, each with `_RAGS`), shellac and French polish, lacquer and spraying, staining evenly
# and its conditioner, gel stain, darkening cherry, ebonizing, grain filler, a tacky or slow finish, fisheyes,
# rubbing out, durability, outdoor and tabletop finishes, refinishing and stripping, water rings, scratches, wax and
# food safety. Applying polyurethane, a glass-smooth finish, blotchy pine and oily rags stay the older rows'.
FINISHING = (
    # sweep 597: darkening wood without stain (it went to the model)
    (r"\b(?:darken|darker)\b[^?]*\bwood\b[^?]*\bwithout (?:a )?stain\b|\bwood\b[^?]*\bdarker\b[^?]*\bwithout (?:a )?stain\b"
     r"|\b(?:darken|age|aging|ebonize|ebonizing)\b[^?]*\bwood\b[^?]*\b(?:naturally|without stain)\b",
     "Darker wood without stain: an oil finish (boiled linseed, tung, or Danish oil) deepens and warms the color on "
     "its own, and oil-based polyurethane ambers it more. Sunlight darkens cherry and walnut over weeks (a sunny "
     "window). For gray-brown to black: steel wool soaked in white vinegar for a day or two, strained and brushed on, "
     "reacts with the tannins (oak and walnut go dark fast; wipe strong black tea on first for maple or pine). Test "
     "on a scrap; it keeps darkening as it dries."),
    # sweep 618: oil or water based stain got the polyurethane answer; stain gets its own, placed first
    (r"\b(?:oil|water)\b[^?]*\b(?:oil|water)[- ]?based\b[^?]*\bstains?\b|\bstains?\b[^?]*\boil[- ]?based\b[^?]*\bwater[- ]?based\b|\bstains?\b[^?]*\bwater[- ]?based\b[^?]*\boil[- ]?based\b",
     "Oil- or water-based stain: oil-based soaks in slowly, gives more working time and an even, warm color, and is "
     "the easier of the two for a first project; it needs mineral spirits to clean up and a day to dry before a "
     "topcoat. Water-based dries in an hour or two, smells less and cleans up with water, but dries fast enough to "
     "lap and raises the grain (wipe with a damp rag, let it dry and sand with 220 first). Either way, test on a "
     "scrap of the same wood, and put an oil-based topcoat over oil stain only once it's fully dry."),
    (r"\boil[- ]based\b[^?]*\bwater[- ]based\b|\bwater[- ]based\b[^?]*\boil[- ]based\b"
     r"|\boil (?:and|or|vs\.?|versus) water[- ]based\b|\bwater (?:and|or|vs\.?|versus) oil[- ]based\b",  # "oil and water based": sweep 597
     "Oil- or water-based polyurethane: oil-based is a little tougher, ambers to a warm glow (nice on walnut and "
     "cherry, yellow on maple and white paint), smells strongly and dries slowly (a coat a day). Water-based stays "
     "clear, barely smells, dries in a couple of hours and cleans up with water, but needs an extra coat or two. For "
     "a tabletop either works; choose by the color you want."),
    (r"\bbrush (?:marks|strokes)\b",
     "Avoiding brush marks: a good brush (natural bristle for oil-based, synthetic for water-based) or a foam brush, "
     "thin the finish about 10%, lay it on in long strokes with the grain, tip off lightly once, and leave it alone: "
     "going back over drying finish leaves the marks. Or wipe it on thin instead. Marks that dried: sand flat with 320 "
     "and recoat."),
    (r"\bhow many coats\b[^?]*\b(?:poly\w*|varnish|finish|lacquer|oil|shellac)\b",
     "How many coats: 3 for most furniture with brushed polyurethane, 4 or more on a tabletop or anything that "
     "gets wet; wipe-on coats are thinner, so 5 or 6. Oils: until the wood stops drinking it in, often 3 to 5. Sand "
     "lightly between coats."),
    (r"\bsand\w*\b[^?]*\bbetween coats\b",
     "Sanding between coats: once the coat is fully dry (hard, and sanding makes powder, not gummy balls), sand "
     "lightly with 320 to 400 just to knock off dust nibs and give the next coat grip; don't cut through to the wood, "
     "especially on edges. Wipe the dust off with a barely damp cloth or a tack cloth, then the next coat. Skip it "
     "before the final coat's done."),
    (r"\bwhat(?:'s| is) wipe[- ]on poly\w*\b",
     "Wipe-on poly is polyurethane thinned about half with mineral spirits (bought ready, or mix your own), wiped on "
     "with a lint-free cloth. Thin coats, no brush marks, few drips, easy on curves; you just need more coats (5 or 6). "
     "Sand lightly between every two coats. " + _RAGS),
    (r"\bdanish oil\b",
     "Applying Danish oil: flood it on with a cloth, keep it wet for 15 minutes, then wipe every bit off before it "
     "turns tacky; any left on the surface dries gummy. Let it dry a day, then a second and third coat, lightly sanded "
     "with 400 or wet-sanded with the oil. A warm, low-sheen finish, easy to repair, but not very water-resistant. "
     + _RAGS),
    (r"^(?![^?]*\b(?:linseed|difference|vs|versus|apply\w*)\b)[^?]*\btung oil\b",
     "Tung oil (pure) is pressed from tung nuts and cures to a soft, water-resistant finish that doesn't amber much; "
     "it's slow: a thin coat, wiped off after 20 to 30 minutes, needs 2 to 3 days to dry, and 5 or more coats to "
     "build. Fully cured in a few weeks. Many \"tung oil finish\" cans are wiping varnish, not pure tung oil; read the "
     "label. " + _RAGS),
    (r"^(?![^?]*\b(?:tung|difference|vs|versus|rags?|fire)\b)[^?]*\b(?:boiled )?linseed oil\b",
     "Applying boiled linseed oil: thin the first coat with a little mineral spirits, wipe it on, wait 15 minutes, then "
     "wipe off all of it. A day between coats (longer in cold), 3 or more. It ambers the wood and is a soft finish; "
     "good on tool handles and rustic work. Never raw linseed (it barely dries). " + _RAGS),
    (r"\bmix\w*\b[^?]*\bshellac\b|\bshellac flakes\b|\bpound cut\b",
     "Mixing shellac: flakes dissolved in denatured alcohol. A 2-pound cut is 2 lb of flakes to a gallon (about 1 oz "
     "to 4 fl oz for a small jar); stir, leave overnight, strain. Mix only what you'll use in a few months: old "
     "shellac won't harden. Thin to a 1-pound cut for a sealer coat or French polish."),
    (r"\bshellac\b",
     "Shellac is a finish made from lac bug resin, dissolved in alcohol: it dries in minutes, sticks to almost "
     "anything, and seals knots, sap, odors and silicone. Use it as a sealer coat under other finishes (dewaxed for "
     "under polyurethane), a quick finish for indoor pieces, or for French polishing. Water rings and alcohol harm "
     "it, so not for tabletops alone."),
    (r"\bfrench polish\w*\b",
     "French polishing: a pad of cotton wadding wrapped in linen, charged with thin (1-pound) shellac and a drop of "
     "oil on the face, rubbed in small circles and figure eights, many very thin coats over several sessions, until "
     "the pores fill and it shines deep. Finish with straight strokes and alcohol only to clear the oil. It takes "
     "practice; try it on scrap."),
    (r"\b(?:apply|spray|brush)\w*\b[^?]*\blacquer\b|\blacquer\b[^?]*\bwood\b",
     "Applying lacquer: mostly sprayed (aerosol cans for small pieces), several thin coats a few minutes to an hour "
     "apart; each coat melts into the last, so it builds and repairs well. Brushing lacquer exists for brushes. It's "
     "very flammable with strong fumes: outdoors or a ventilated spray area, no flames or sparks, and a respirator "
     "with organic vapor cartridges."),
    (r"\bspray\w*\b[^?]*\bfinish\b|\bhvlp\b",
     "Spraying a finish: an HVLP gun (or aerosol cans for small work), the finish thinned to the gun's spec, in a "
     "ventilated area away from flames, with a respirator with organic vapor cartridges. Hold it a hand's span away "
     "and square to the surface, move before you pull the trigger, overlap each pass by half, and several light "
     "coats beat one heavy one. Practice on cardboard."),
    (r"\b(?:stain|staining)\b[^?]*\bevenly\b|\beven\b[^?]*\bstain\b",
     "Staining evenly: sand everything to the same grit (150 or 180, not finer), remove all glue and dust, use a "
     "conditioner on blotchy woods (pine, cherry, maple, birch), stir the stain often, wipe it on generously and wipe "
     "the excess off evenly after the same few minutes everywhere. Test on a scrap of the same board first. Gel stain "
     "is easiest on tricky woods."),
    (r"\bpre[- ]?stain\b|\bwood conditioner\b|\bstain conditioner\b",
     "A pre-stain conditioner is a thin sealer (a thinned finish) you wipe on before stain, so soft, blotchy woods "
     "(pine, birch, maple, cherry) soak stain up evenly. Stain within the time on the can, usually 15 minutes to 2 "
     "hours. A 1-pound cut of shellac or a thinned glue size does the same."),
    (r"\bgel stain\b",
     "Gel stain or regular: gel sits on the surface instead of soaking in, so it's even on blotchy woods (pine, "
     "maple, cherry) and works over old finishes and fiberglass, but hides some grain. Regular liquid stain soaks in "
     "and shows the grain more, best on oak, walnut and ash. Wipe both off evenly."),
    (r"\bcherry\b[^?]*\b(?:darker|darken|age|aging)\b",
     "Darkening cherry: it darkens on its own to a deep red-brown in light, months to a year; a few days in sun "
     "jump-starts it (keep things off it so it doesn't shadow). Faster: a coat of boiled linseed oil warms it at "
     "once. Stain on cherry tends to blotch; use gel stain or a conditioner if you must."),
    (r"\bebonize\w*\b|\bebonizing\b",
     "Ebonizing wood: steel wool soaked in white vinegar for a few days (strained) reacts with tannin to turn wood "
     "gray-black. Tannin-rich woods (oak, walnut, cherry) go black; for others, wipe on strong black tea first. Apply, "
     "let it darken for an hour, repeat if you like, then seal with a clear finish. Test on scrap."),
    (r"\bhard ?wax oil\b|\bosmo\b|\brubio\b",
     "Hardwax oil (Osmo, Rubio Monocoat and others): an oil with waxes that soaks in and leaves a natural, matte, "
     "water-resistant surface that's easy to spot-repair. Apply very thin with a pad or a flat brush, work it in, "
     "wipe or buff off the excess, then a second thin coat the next day (Rubio is one coat). Too thick and it stays "
     "tacky. " + _RAGS),
    (r"\b(?:fill|filling)\b[^?]*\bgrain\b|\bgrain filler\b|\bpore filler\b",
     "Filling wood grain (for a glass-smooth finish on open-pored woods: oak, ash, walnut, mahogany): a paste grain "
     "filler, tinted to the wood, rubbed across the grain into the pores, the excess scraped off across the grain once "
     "it hazes, dried, then sanded lightly. Or slurry-fill: wet-sand the first coats of oil or shellac so the dust and "
     "finish pack the pores."),
    (r"\b(?:tacky|sticky|gummy)\b[^?]*\bfinish\b|\bfinish\b[^?]*\b(?:tacky|sticky|not drying|won'?t dry|isn'?t drying)\b|"
     r"\b(?:stain|varnish|poly|polyurethane|oil finish)\b[^?]*\b(?:is (?:still )?(?:tacky|sticky|gummy)|not drying|won'?t dry|isn'?t drying)\b",
     "A tacky finish that won't dry: too thick a coat, oil left on the surface, cold or humid air, old finish, or an "
     "oily wood (teak, rosewood, cocobolo). Warm the room and give it more days with airflow. If it's still tacky, "
     "wipe it down with mineral spirits (for oil) to take the excess off, or strip it, and next time apply thinner and "
     "wipe oils fully off. On oily woods, wipe with acetone first and seal with dewaxed shellac."),
    (r"\bfish ?eyes?\b",
     "Fisheyes (craters where finish pulls away) come from silicone or wax on the wood (furniture polish, hand cream, "
     "some lubricants). Fix: let it dry, sand flat, seal with a coat of dewaxed shellac (it seals silicone in), then "
     "recoat. Before finishing, clean old wood with mineral spirits, then naphtha."),
    (r"\brub(?:bing)? out\b",
     "Rubbing out a finish: let it cure fully (a week or more; a month for oil-based poly), level it with 600 to 1,000 "
     "wet sandpaper on a block with water and a drop of soap (or mineral oil), then rub with 0000 steel wool or a "
     "polishing compound for a satin sheen, finer compounds for gloss. Don't cut through edges."),
    (r"\bmost durable\b[^?]*\bfinish\b|\btoughest\b[^?]*\bfinish\b",
     "The most durable wood finishes: catalyzed (conversion) varnish and two-part finishes, then oil-based "
     "polyurethane, then water-based poly and lacquer; oils, wax and shellac are the least. More coats build "
     "protection. Durable also means repairable: oils and hardwax oils are softer but easy to touch up."),
    (r"\bfinish\b[^?]*\boutdoor\b|\boutdoor\b[^?]*\bfinish\b|\bexterior\b[^?]*\bfinish\b",
     "Finishing outdoor furniture: a penetrating outdoor oil or semi-transparent deck stain with UV protection, "
     "renewed every year or two; or let cedar, teak, white oak or black locust gray naturally. Spar or marine "
     "varnish (several coats) looks great but needs sanding and recoating every year or two in sun. Indoor "
     "polyurethane peels outside."),
    # "the best finish for a table" (went to the model): sweep 618
    (r"\bfinish\b[^?]*\b(?:table ?top|dining table|kitchen table|coffee table|(?:a |the |my )tables?\b(?! ?saws?\b))|\b(?:table ?top)\b[^?]*\bfinish\b",
     "A finish for a tabletop: oil-based or water-based polyurethane, 4 coats or more, for the toughest against "
     "water, heat and wear; a hardwax oil for a natural look that's easy to repair; a catalyzed finish for the most "
     "durable. Finish the underside too so it moves evenly. Avoid shellac or wax alone on a table people eat at."),
    (r"\brefinish\w*\b[^?]*\b(?:table|desk|dresser|chair|furniture|cabinet|chest|bench)\b",
     "Refinishing a table: clean it first (sometimes that's all it needs). Then strip the old finish or sand it off "
     "(sanding through veneer is the danger: go gently), sand 120 to 180, clean the dust, stain if you want, and apply "
     "a durable finish (polyurethane or hardwax oil). Repair loose joints and dents before you finish."),
    (r"\bstrip\w*\b[^?]*\b(?:finish|paint|varnish)\b",
     "Stripping old finish: a chemical stripper (citrus or benzyl alcohol types are milder; follow the label), "
     "brushed on thick, left until it bubbles, scraped off with a plastic scraper along the grain, then cleaned with "
     "the stripper's wash and steel wool. Gloves, eye protection and airflow. Old paint may contain lead: test it "
     "first, and never sand or heat lead paint."),
    (r"\bwater (?:rings?|marks?|stains?)\b|\bwhite (?:rings?|marks?)\b",
     "White water rings are moisture trapped in the finish: try a hair dryer on low over it for a few minutes, or a "
     "dry cotton cloth and an iron on low (no steam) a few seconds at a time, or rub with a little non-gel toothpaste "
     "or mayonnaise, then polish. Dark rings have gone into the wood: those need the finish removed and the spot "
     "bleached with oxalic acid."),
    (r"\bscratch\w*\b[^?]*\bwood\b|\bwood\b[^?]*\bscratch\w*\b",
     "A scratch in a wood finish: if it's only in the finish, a matching furniture marker or wax stick fills it, or "
     "rub in a walnut meat for small ones. Deeper, into the wood: color it with a marker or stain, then build up "
     "finish in the scratch with a small brush and level it. On an oil finish, lightly sand with the oil and re-oil."),
    (r"\b(?:apply|put|use)\w*\b[^?]*\bwax\b[^?]*\bwood\b|\bpaste wax\b|\bwax(?:ing)? (?:wood|furniture)\b",
     "Waxing wood: a paste wax over a finish (or on its own for a low-wear piece), a thin coat rubbed on with a cloth "
     "or 0000 steel wool, left to haze 10 to 20 minutes, then buffed hard with a clean cloth. Thin coats only. Wax "
     "alone is soft and not water-resistant; it's a polish over another finish."),
    (r"\bfood[- ]safe\b[^?]*\bfinish\b|\bfinish\b[^?]*\bfood[- ]safe\b",
     "Food-safe finishes: almost every finish is safe once fully cured (about 30 days), including polyurethane and "
     "oils. For things in contact with food and washed often (boards, spoons, bowls): mineral oil, a mineral oil and "
     "beeswax board butter, pure tung oil (fully cured), or a hardwax oil labeled food-safe. Avoid finishes that "
     "build a film that can chip into food on cutting surfaces."),
)

# A leather goods sweep (2026-12-12: 28 of 40 went to the model, and a belt and a wallet got one line of the crafts
# course), checked first: belts, wallets and small goods, leather's weight and tannage, stitching chisels, dye and
# its sealing, stamping and tooling, casing and wet molding, rivets, snaps and holes, skiving, glue, scratches,
# waterproofing, patterns, a knife's strop, a starter kit and pricing. A sheath, cutting, thread, edges and
# conditioning stay the older rows'.
LEATHERGOODS = (
    (r"\b(?:make|making)\b[^?]*\bleather belts?\b|\b(?:make|making)\b[^?]*\bbelt\b[^?]*\bleather\b",
     "A leather belt: a strap of 8 to 10 oz vegetable-tanned leather, 1.5 in wide (cut with a strap cutter or a "
     "knife on a straightedge), about 6 in longer than the waist size. Bevel, sand, dye and burnish the edges; skive "
     "the buckle end thinner where it folds; punch a slot for the buckle's tongue; fold it around the buckle and "
     "rivet or stitch it, with a keeper loop. Punch 5 holes 1 in apart, the middle one at the waist size, and round "
     "or point the tip. Seal it."),
    (r"\b(?:make|making)\b[^?]*\b(?:leather )?wallets?\b",
     "A leather wallet: 2 to 4 oz vegetable-tanned or a firm chrome-tan. A simple bifold: an outer piece about 9 x 3.75 "
     "in folded in half, and two card pockets stitched on the inside; cut from a paper pattern, bevel and burnish the "
     "pocket tops first (you can't reach them later), glue the pockets in place, mark stitch lines 1/8 in in, punch "
     "with stitching chisels and saddle-stitch around, then finish the outer edges. Make one from card stock first "
     "to check it fits cards and bills."),
    (r"\baxe (?:mask|sheath|cover)\b",
     "An axe mask: 7 to 9 oz vegetable-tanned leather. Trace the head on paper, add about 1/2 in beyond the edge "
     "and a welt (a strip of the same leather) along the bit so the edge can't cut the stitches. Fold over, glue the "
     "welt in, stitch the curve, and close it with a strap and a snap or a button stud around the poll. Wet-mold it "
     "to the head for a snug fit."),
    (r"\bleather\b[^?]*\b(?:weight|ounces?|oz)\b|\b(?:weight|ounces?|oz)\b[^?]*\bleather\b",
     "Leather's weight in ounces is its thickness: 1 oz is about 1/64 in (0.4 mm). 2 to 4 oz (about 1 to 1.6 mm) for "
     "wallets and linings, 4 to 6 oz for bags and journal covers, 6 to 8 oz for sheaths and straps, 8 to 10 oz for "
     "belts and heavy sheaths, 10 oz and up for holsters and harness. It's sold as a range (\"7/8 oz\") since hides "
     "vary."),
    (r"\bchrome[- ]tan\w*\b",
     "Chrome-tanned leather is tanned quickly with chromium salts: soft, supple, water-resistant and colored through, "
     "used for garments, bags, upholstery and gloves. It won't take stamping or tooling or wet-mold, burnishes poorly "
     "(paint its edges instead), and can't be dyed much. Vegetable-tanned is the one for tooling, carving, molding and "
     "burnished edges."),
    (r"\bstitch\w* chisels?\b|\bpricking irons?\b",
     "Stitching chisels (or pricking irons): mark the stitch line with a wing divider or groover, set the chisel's "
     "teeth on it, strike straight down with a poly or rawhide mallet on a hard surface (a granite slab or a poly "
     "board), and walk along by setting the first tooth in the last hole. A 2-prong chisel for curves. Hold it upright "
     "so the holes line up on the back."),
    (r"\beven\b[^?]*\bdye\b|\bdye\b[^?]*\b(?:even|blotch\w*|streak\w*)\b",
     "Even leather dye: clean the surface with deglazer, dampen it lightly so the dye spreads, then apply thin coats "
     "in small circles with wool daubers or a sheepskin, or dip for small pieces, or use an airbrush. Thin the dye a "
     "little for the first coat and build up; a second or third light coat beats one heavy one. Let it dry, buff off "
     "the excess, and only then seal."),
    (r"\bseal\w*\b[^?]*\bleather\b|\bleather\b[^?]*\b(?:seal\w*|top ?coat|finish(?:ing)? (?:coat|spray))\b",
     "Sealing leather after dye: let the dye dry a day, buff off loose color with a soft cloth, then a top coat: "
     "Resolene or a similar acrylic finish (thinned 50:50 with water, one or two thin coats with a sponge or "
     "dauber) or a wax finish (Tan-Kote, beeswax blends). It keeps the dye from rubbing off and protects it. Test on "
     "a scrap: some finishes darken it."),
    (r"\bstamp\w*\b[^?]*\bleather\b|\bleather\b[^?]*\bstamp\w*\b",
     "Stamping leather: vegetable-tanned only, cased (damp, back to its color but cool to the touch). Lay it on a "
     "hard, smooth surface (a granite slab), hold the stamp upright and strike it once firmly with a poly mallet; "
     "practice the pressure on scrap. For letters, a straightedge or guide line. Stamp before dyeing."),
    (r"\btool\w*\b[^?]*\bleather\b(?![^?]*\bstart)|\bcarv\w*\b[^?]*\bleather\b",
     "Tooling (carving) leather: vegetable-tanned 6 to 8 oz, cased. Transfer the design with a stylus through tracing "
     "film, cut the lines with a swivel knife held upright (about 1/3 of the thickness deep), then bevel along the "
     "cuts to lift the design, background, and add texture with stamps (pear shader, camouflage, seeder). Keep the "
     "leather damp as you go; let it dry before dye."),
    (r"\bcas(?:e|ing)\b[^?]*\bleather\b|\bleather\b[^?]*\bcas(?:e|ing)\b",
     "Casing leather is dampening vegetable-tanned leather so it takes tooling, stamping and molding: wet it with a "
     "sponge (both sides) or dip it, then let it dry until the surface returns nearly to its natural color but feels "
     "cool to the cheek. Too wet won't hold an impression; too dry won't take it. Wrap it in plastic overnight in the "
     "fridge to keep it cased evenly."),
    (r"\bwet[- ]?mold\w*\b|\b(?:mold|form)(?:ing)? leather\b",
     "Wet-molding leather: vegetable-tanned only. Soak it in warm water until bubbles stop, let it lose the surface "
     "water, wrap it around the object (a knife in plastic wrap, a form) and press the shape in with your fingers and a "
     "bone folder along the outline. Let it dry slowly in place (a day); a low oven (under 150 F) hardens it more. "
     "Stitch before molding for a sheath."),
    (r"\brivets?\b[^?]*\bleather\b|\bleather\b[^?]*\brivets?\b",
     "Setting rivets in leather: punch a hole the size of the post through both layers, push the post through from "
     "the back, pick a post length that sticks up only 1/8 in above the leather (too long and it bends), put the cap "
     "on, set the dome in the anvil's matching cup, and strike the setter straight down with a few firm blows."),
    (r"\bsnaps?\b[^?]*\bleather\b|\bleather\b[^?]*\bsnaps?\b",
     "Setting snaps on leather (line 24 is the usual): punch holes for the two parts; the cap goes through the top "
     "piece from the outside with the socket on it, set on the anvil's cup with the setter; the post goes through the "
     "bottom piece from the back with the stud on top, set on the flat side. Line the holes up first by closing the "
     "flap and marking through. Firm straight blows."),
    (r"\bpunch\w*\b[^?]*\bholes?\b[^?]*\bbelt\b|\bbelt\b[^?]*\bholes?\b",
     "Punching holes in a belt: mark a centerline, the first hole at the wearer's waist size measured from the buckle's "
     "fold, then two each way 1 in apart (5 holes). Use a round punch (about 3/16 in) or an oval punch for the "
     "tongue, on a poly board, struck with a mallet; a rotary punch works on thinner belts. Burnish the holes' edges."),
    (r"\bskiv\w*\b",
     "Skiving is thinning leather where it folds or overlaps (a belt's buckle fold, a wallet's edges). Use a very "
     "sharp skiving knife or a safety skiver, the leather flesh side up on glass or a smooth board, taking long, "
     "shallow strokes at a low angle, feathered toward the edge. A bell skiver does it by machine for production."),
    (r"\bglue\w*\b[^?]*\bleather\b|\bleather\b[^?]*\bglue\b",
     "Gluing leather: contact cement (Barge or a water-based one like Renia or Tandy's Eco-Flo) on both surfaces, "
     "roughened first with sandpaper, left to tack up (5 to 10 minutes) then pressed together with a roller or "
     "mallet; it holds edges for stitching. Keep glue off the grain side where it shows (dye won't take). For heavy "
     "loads, stitch or rivet too. Good air for the solvent kinds."),
    (r"\bscratch\w*\b[^?]*\bleather\b|\bleather\b[^?]*\bscratch\w*\b",
     "A scratch in leather: on oiled or waxed leather, rub it with your fingertip and a little leather conditioner or "
     "warm it gently with a hair dryer and rub: the oils often close it. On finished (coated) leather, a matching "
     "leather recoloring balm. A deep gouge: trim loose fibers, fill with a leather filler, then color. Test somewhere "
     "hidden first."),
    (r"\bwaterproof\w* leather\s*[?.!]*$|\bleather\b[^?]*\bwaterproof\w*\b",
     "Waterproofing leather: a beeswax-based dressing (Sno-Seal, or beeswax and oil) rubbed in warm, especially along "
     "seams and the welt, for boots and gear; mink oil or a silicone spray for lighter water resistance. Clean it "
     "first; let it soak in overnight; buff. It darkens most leather. Repeat when water stops beading."),
    (r"\bpatterns?\b[^?]*\bleather\b|\bleather\b[^?]*\bpatterns?\b",
     "Making leather patterns: draw it on paper first with the finished sizes, add stitch allowance (about 1/8 to 3/16 "
     "in from the edge), test it in card stock (fold and fit it), adjust, then transfer to poster board or plastic for "
     "a durable template. Label each piece with the leather weight and how many. Trace onto the leather with a "
     "silver pen or a stylus."),
    (r"\b(?:what|how much)\b[^?]*\b(?:price|charge)\b[^?]*\bleather\b|\bpric\w*\b[^?]*\bleather\b", _leather_price),
    (r"\bsharpen\w*\b[^?]*\b(?:leather|round|head|skiving|swivel) knife\b|\bstrop\w*\b[^?]*\bleather\b",
     "Sharpening a leather knife: hone on fine stones (1,000 then 4,000 to 8,000 grit) at its existing bevel, then "
     "strop often on leather loaded with green compound, pulling the edge away: a leather knife should slice paper "
     "with no effort. Strop every few minutes of cutting; go back to the stones only when stropping stops working. "
     "A swivel knife's blade: strop it on a jig at its angle."),
    (r"\btools?\b[^?]*\b(?:start|begin\w*|need)\b[^?]*\bleather\w*\b|\bleather\w*\b[^?]*\b(?:start\w*|beginner)\b[^?]*\btools?\b",
     "Tools to start leatherwork: a sharp utility or round knife, a steel ruler and a cutting mat, a wing divider or "
     "groover, stitching chisels (a 4-prong and a 2-prong) and a poly mallet, harness needles and waxed thread, an "
     "edge beveler, sandpaper and a wood slicker for burnishing, contact cement, a hole punch, and a granite slab or "
     "poly board to work on. Add stamps, a swivel knife, rivets and snaps as projects call for them."),
    (r"\b(?:journal|notebook|book) covers?\b",
     "A leather journal cover: 4 to 5 oz vegetable-tanned leather, cut to the open notebook's size plus about 1/2 in "
     "on each side and flaps (pockets) about 3 in wide at each end. Bevel and burnish the flap edges first, glue and "
     "stitch the flaps along top and bottom, then finish the outer edges. A wrap tie or an elastic band closes it. "
     "Slide the notebook's covers into the flaps."),
    (r"\bdog collar\b|\bpet collar\b",
     "A leather dog collar: 6 to 8 oz vegetable-tanned leather, 1 in wide for a medium dog (wider for big ones), the "
     "dog's neck size plus about 6 in. Bevel, dye, burnish and seal it; stitch or rivet a roller buckle and a D-ring "
     "for the leash at one end, punch 5 holes, and add a keeper. Check two fingers fit under it on the dog; stainless "
     "or solid brass hardware so it doesn't rust."),
    (r"\b(?:stop|keep|prevent)\w*\b[^?]*\bleather\b[^?]*\bstretch\w*\b",
     "Keeping leather from stretching: use firmer, thicker leather from the hide's back (the bend), cut straps along "
     "the backbone (lengthwise), which stretches least, glue a lining or a strip of reinforcement tape on the back of "
     "straps and handles, and pre-stretch a belt or strap by pulling it hard before cutting holes. Keep it from "
     "getting soaked: wet leather stretches."),
    (r"\btool roll\b",
     "A leather tool roll: 3 to 5 oz leather (or waxed canvas with leather trim) about 18 x 12 in, a pocket strip "
     "about 5 in tall stitched along the bottom and divided into slots sized for each tool with lines of stitching, "
     "a top flap folding down over them, and a tie strap or two near one end to wrap and tie it closed."),
)


# A joinery and furniture sweep (2026-12-12: 34 of 40 went to the model), checked first: the joints, glue and
# clamps, wood movement, furniture builds (sizes and materials are the plans' material_list and cut_list), squaring,
# chairs, steam bending, milling lumber square and the machines' safety. A mortise and tenon, a dado, a panel
# glue-up, a workbench, glue's clamp time, jointing and tearout stay the older rows' and the course's.
JOINERY = (
    # a ninety-fourth mixed day (2026-12-15): woodworking, finishing and turning troubles said as they are, each went to the model
    (r"\bdovetails?\b[^?]*\b(?:loose|gaps?|sloppy|too loose|don'?t fit|won'?t close)\b",
     "Loose dovetails: the saw cut on the wrong side of the line. Saw on the waste side, leaving the line, and pare to "
     "it. To save the piece, glue thin slivers of the same wood into the gaps (grain matching), let it dry, then flush "
     "them off; small gaps take glue and sawdust from the same board. Mark from the cut tails for a tighter fit."),
    (r"\bdovetail\w*\b",
     "Hand-cut dovetails, tails first: mark the baseline on both boards with a marking gauge set to the other board's "
     "thickness; lay out the tails (a 1:6 slope for softwood, 1:8 for hardwood) and saw down to the line on the waste "
     "side; chop the waste out with a chisel from both faces, half way each. Stand the tail board on the pin board, "
     "knife around the tails, square the marks down, saw on the waste side and chop. Pare to fit: snug by hand, a few "
     "taps to close, never forced. Practice on pine first."),
    (r"\bhalf[- ]lap\b|\blap joint\b",
     "A half-lap joint: each board cut away to half its thickness where they cross or meet, so they overlap flush: "
     "strong in glue, simple, and good for frames, a workbench's base, and crossing stretchers. Mark the width from "
     "the other board, saw the shoulders to half depth, make several kerfs between, chisel out the waste, and pare "
     "the cheek flat. A router or a dado blade does it fast."),
    (r"\bbox joints?\b|\bfinger joints?\b",
     "A box joint (finger joint): square interlocking fingers, strong from all that glue surface. On a table saw, a jig "
     "on the miter gauge with a key the width of the dado blade: cut a slot, move the board over the key, cut the "
     "next, and so on; the mating board starts offset by one finger. Test on scrap until it slides together by hand; "
     "fingers a little proud, sanded flush after."),
    (r"\brabbet\w*\b|\brebate\b",
     "A rabbet is a step cut along a board's edge or end: a recess open on two sides, for a cabinet's back panel, a "
     "drawer's corners, or a box. Cut it with a router and a rabbeting bit, a dado blade on the table saw with a "
     "sacrificial fence, two passes on the table saw, or a rabbet plane. Glue plus nails or screws make it strong."),
    (r"\bpocket[- ]?(?:hole|screw)s?\b",
     "Pocket screws: a jig drills an angled hole into one board's face so a screw pulls it tight to the other. Set the "
     "jig and the stepped bit's collar for the wood's thickness, clamp the jig, drill, then clamp the joint flat (a "
     "face clamp) and drive the self-tapping pocket screws: coarse thread for softwood and plywood, fine for hardwood. "
     "Glue adds strength. Good for face frames, cabinets and quick furniture; hide the holes underneath or behind."),
    (r"\bbiscuit (?:joiner|joint|slot|cutter)s?\b|\bbiscuits?\b[^?]*\b(?:joint|panel|wood\w*|glue)\b",
     "A biscuit joiner cuts matching half-moon slots in two edges for a compressed beech biscuit and glue; the biscuit "
     "swells and locks. Mark across the joint, set the fence for the board's center, plunge each mark, glue slots and "
     "biscuits, and clamp. It mostly aligns panels and miters; it adds little strength to an edge joint."),
    (r"\bdomino (?:joiner|tenons?|machine)s?\b|\bfestool domino\b",
     "A Domino is Festool's joiner: it cuts mortises for loose tenons (flat, rounded hardwood \"dominoes\") in both "
     "pieces, making a strong, quick mortise-and-tenon joint for frames, tables and chairs. It's costly; a router jig "
     "or hand-cut mortises and loose tenons do the same thing more slowly."),
    (r"\bbridle joint\b",
     "A bridle joint is an open mortise and tenon: one board's end slotted into a fork, the other's end cut to a "
     "tenon that fills it, both a third of the thickness. Saw both cheeks of each down to the shoulder line, chop "
     "the fork's waste, and fit it. Strong and easy for frames, table bases and gates; pin it with a dowel for more."),
    (r"\bdraw[- ]?bor\w*\b",
     "Drawboring a mortise and tenon: bore through the mortise's cheeks, assemble the joint, mark the hole's center on "
     "the tenon, take it apart and bore the tenon's hole about 1/16 to 1/8 in closer to the shoulder. Drive a "
     "tapered hardwood peg through: it pulls the shoulder tight and locks the joint without clamps or glue."),
    (r"\bstrongest\b[^?]*\bjoints?\b",
     "The strongest wood joints: a well-fit mortise and tenon (drawbored or wedged), dovetails (against pulling apart), "
     "and box joints, all from long-grain glue surface. Long grain glued to long grain is stronger than the wood "
     "itself; end grain glues poorly, so butt joints need screws, dowels or a tenon. Fit matters more than the joint."),
    # sweep 618: gluing wood together and a gouge in wood (each went to the model)
    (r"^(?![^?]*\b(?:cutting board|leather|hide|plastic|metal|glass)\b)[^?]*\b(?:how (?:do|can|should) (?:i|we|you) glue (?:two )?(?:boards?|wood|pieces?)|glu\w* (?:wood|boards?|two boards) together|glue (?:up )?boards|edge[- ]glu\w*)\b",
     "Gluing wood together: joint the edges straight and flat first (they should meet with no gap; glue won't fill "
     "one). Yellow wood glue (Titebond) on one face, a thin even coat, then clamp every 8 to 12 inches, alternating "
     "above and below the boards so they stay flat, just tight enough for a thin bead of squeeze-out all along. 30 to "
     "60 minutes in the clamps, a day before it's worked hard. Scrape the squeeze-out when it's rubbery; wiping it wet "
     "smears it into the grain, where stain won't take."),
    (r"\bgouges?\b[^?]*\b(?:wood|table|floor|furniture|board)\b|\b(?:fix|fill|repair)\w*\b[^?]*\b(?:a )?gouge\b(?![^?]*\b(?:carving|sharpen\w*|tool|chisel)\b)",
     "A gouge in wood: a shallow one can often be steamed up: a damp cloth over it and a hot iron for a few seconds "
     "swells crushed fibers back (it won't lift wood that's missing). Missing wood: on bare wood, a stainable wood "
     "filler pressed in a little proud, dried and sanded flush; on finished furniture, a wax fill stick or a "
     "hardwood-colored putty matched to the finish. A big one on a tabletop: glue in a patch of the same wood, grain "
     "lined up. Test any filler on a scrap first: most take stain lighter than the wood around them."),
    (r"\bhow many clamps\b|\bclamps?\b[^?]*\bglue[- ]?ups?\b",
     "Clamps for a glue-up: one every 6 to 10 inches along the joint, alternated above and below a panel to keep it "
     "flat, and enough to dry-fit the whole thing first. For a 4 ft panel, about 5 to 7 bar or pipe clamps. Snug, "
     "not crushing: a thin, even bead of squeeze-out means enough pressure. Cauls (straight boards clamped across) "
     "keep a panel flat."),
    (r"\bsqueeze[- ]?out\b|\b(?:excess|dried) glue\b",
     "Glue squeeze-out: let it skin over to rubbery (about 20 to 30 minutes for wood glue) and scrape or pare it off "
     "with a chisel; wiping it wet smears it into the grain, where it blocks stain. Dried, scrape or chisel it. Tape "
     "along inside corners before gluing, or wax the area, and stain will take evenly."),
    # sweep 596: deck screw length, nails or screws for framing, and what a 2x4 holds (each went to the model)
    (r"\b(?:how long|what length|what size)\b[^?]*\bdeck(?:ing)? screws?\b|\bdeck(?:ing)? screws?\b[^?]*\b(?:how long|length)\b",
     "Deck screws: long enough to go through the board and about 1 1/4 to 1 1/2 in into the joist. For 5/4 decking "
     "(1 in thick), 2 1/2 in screws; for 2x decking (1 1/2 in), 3 in. Two per joist, about 3/4 in in from each edge, "
     "coated or stainless for treated lumber (stainless near salt water or for cedar and redwood). Composite decking "
     "takes its maker's own screws."),
    (r"\b(?:nails?|screws?)\b[^?]*\b(?:or|vs\.?|versus|difference)\b[^?]*\b(?:nails?|screws?)\b[^?]*\bfram\w*\b"
     r"|\bfram\w*\b[^?]*\b(?:nails?|screws?)\b[^?]*\b(?:or|vs\.?|versus)\b[^?]*\b(?:nails?|screws?)\b"
     r"|\bdifference between\b[^?]*\b(?:nails?\b[^?]*\bscrews?|screws?\b[^?]*\bnails?)\b[^?]*\bfram\w*\b",
     "Nails or screws for framing: nails, usually. A nail bends before it breaks, so it holds against the side-to-side "
     "(shear) load walls and floors carry; ordinary screws are harder but brittle and can snap. Framers use 16d "
     "nails (3 1/2 in) through a stud's face, 8d or 10d where they toe-nail. Screws are fine where you want to take "
     "it apart, or pull boards tight, and structural screws (rated ones, like GRK or LedgerLOK) are made for it. "
     "Never drywall or deck screws for framing that carries a load. Joist hangers and straps take their own nails."),
    (r"\bhow much (?:weight|load)\b[^?]*\b2 ?x ?(?:4|6|8|10|12)s?\b|\b2 ?x ?(?:4|6|8|10|12)s?\b[^?]*\b(?:hold|support|carry)\b[^?]*\b(?:weight|pounds?|lbs?|load)\b",
     "What a 2x4 holds depends most on how it's used. Standing on end as a stud or post, a short one holds a great "
     "deal (thousands of pounds) if it's braced so it can't bow. Laid flat or on edge across a gap it holds far less, "
     "and less the longer the span: on edge it's several times stiffer than flat. So for a shelf, a loft or a roof, "
     "look up the span table for the size, species and spacing (the lumberyard or building code has them), or go a "
     "size up; a sag you can see means it's overloaded. Anything people stand under or on: follow the span tables or "
     "ask someone who builds to code."),
    (r"\b(?:what|which|best)\b[^?]*\bglue\b[^?]*\bwood\w*\b|\bwood ?glue\b[^?]*\bbest\b",
     "Glue for woodworking: yellow PVA wood glue (Titebond Original) for most indoor work; Titebond III for outdoor "
     "and cutting boards (water-resistant); hide glue for antiques and anything you may take apart (it releases with "
     "heat and moisture); epoxy for gaps, oily woods and outdoor strength; CA for quick small fixes. Clamp PVA 30 to "
     "60 minutes, no stress for a day."),
    (r"\b(?:attach\w*|fasten\w*|secur\w*)\b[^?]*\btable ?top\b|\btable ?top\b[^?]*\b(?:attach\w*|base)\b",
     "Attaching a tabletop: let it move across its width. Use figure-8 fasteners, wooden buttons in a groove in the "
     "apron, or Z-clips, or screw through slotted holes in the apron or cleats (the slot across the grain). Fix it "
     "tight only at the middle; never glue a solid top to the base or screw it tight all around: it cracks."),
    (r"\bwood movement\b|\b(?:account|allow)\w*\b[^?]*\bmovement\b",
     "Wood movement: wood swells and shrinks across its width (across the grain) with the seasons' humidity, hardly at "
     "all along its length; a 12 in wide flat-sawn board can move about 1/8 to 1/4 in. Design for it: panels float in "
     "grooves, tabletops attach with slotted holes or buttons, cleats across a top use elongated holes, and never "
     "glue a wide board cross-grain to another. Build with wood at the moisture of its home."),
    (r"\b(?:build|make)\w*\b[^?]*\bbook ?(?:shel(?:f|ves)|case)\b",
     "A bookshelf: two sides, shelves in dados (or on shelf pins for adjustable ones), a top, a kick plate, and a "
     "back of 1/4 in plywood nailed and glued into a rabbet: the back keeps it square. Keep shelf spans under about "
     "30 to 32 in in 3/4 in plywood or solid wood, or add a front edge strip, so they don't sag under books. Anchor "
     "a tall one to the wall. Say \"materials for a bookshelf\" and its size and I'll work out the boards and cuts."),
    (r"^(?![^?]*\b(?:live[- ]edge|picnic|potting|saw|router)\b)[^?]*\b(?:build|make)\w*\b[^?]*\btable\b",
     "Building a table: four legs, aprons (rails) joined to the legs with mortise and tenons (or pocket screws or "
     "dowels for a simple one), a top glued up from boards, and corner blocks for rigidity. Dining height is about 29 "
     "to 30 in, aprons 3 to 4 in deep and set back from the leg's face, the top overhanging 1 to 2 in at the ends. "
     "Attach the top so it can move (buttons or figure-8s). Say \"cut list:\" and your parts and sizes, and I'll work "
     "out the boards."),
    (r"\b(?:make|build|making|building)\b[^?]*\bdrawers?\b",
     "Making drawers: a box of four sides with a bottom of 1/4 in plywood sliding in a groove 1/2 in up from the "
     "lower edge; the corners joined with dovetails, a locking rabbet, box joints, or rabbets glued and nailed. Size "
     "it 1/2 in narrower than the opening for side-mount slides (check the slide's spec), or a hair under for wooden "
     "runners. Check it square by its diagonals before the glue sets; a false front attached after lets you line it "
     "up."),
    (r"\b(?:cabinet door|frame[- ]and[- ]panel|raised panel|shaker door)\b",
     "A frame-and-panel door: two stiles and two rails joined by stub tenons, cope-and-stick router bits, or mortise "
     "and tenon, with a groove around the inside holding a panel (flat plywood, or a solid raised panel). A solid "
     "panel floats: no glue in the groove, a bit of gap for it to swell, and space balls or a dab at the center. Glue "
     "the frame only, check the diagonals for square, and clamp it flat."),
    (r"\bsquare\w*\b[^?]*\b(?:cabinet|box|carcass|case|drawer|frame)\b",
     "Squaring a cabinet: measure both diagonals; equal means square. If they differ, clamp across the long diagonal "
     "and tighten gently until they match, and leave it clamped while the glue sets. Then fit the back (plywood "
     "glued and nailed into a rabbet) to lock it square. Start with square-cut parts and dry-fit first."),
    (r"\b(?:wobbly|loose|rickety|wobbling)\b[^?]*\bchairs?\b|\bchairs?\b[^?]*\b(?:wobbl\w*|loose|joints?)\b",
     "Fixing a loose or wobbly chair: take the loose joints apart (a rubber mallet, or work them out gently), clean off "
     "the old glue down to bare wood (it won't bond to new), and reglue with wood glue (hide glue on an antique), "
     "clamping with a band or rope clamp while it sets a day. A tenon that's gone loose: wrap it in a glued wood "
     "shaving or veneer to thicken it. Shimming with screws or nails only lasts a while."),
    (r"\bblanket chest\b|\bhope chest\b|\btoy chest\b",
     "A blanket chest: four sides joined at the corners (dovetails, box joints, or rabbets glued and screwed), a bottom "
     "in a groove or on cleats, a top on a piano hinge or two butt hinges with a lid stay. Cedar lines it against "
     "moths. Usual size about 36 to 42 in long, 18 to 20 in deep and tall. Fit the lid with a little gap, and a "
     "slow-close lid support if anyone small is around."),
    (r"\bshaker (?:oval )?box\w*\b",
     "A Shaker oval box: thin bands (about 1/16 to 1/12 in, cherry or maple) soaked or steamed, wrapped around an oval "
     "form, the overlapping \"swallowtail\" fingers fastened with copper tacks clinched on an iron pipe, then dried on "
     "shapers. The top and bottom are oval boards fit while the band is still damp and pegged with wooden pins. "
     "Buy a set of forms and band patterns to start."),
    (r"\b(?:what|which|best)\b[^?]*\bwoods?\b[^?]*\bsteam[- ]?bend\w*\b|\bsteam[- ]?bend\w*\b[^?]*\bbest\b[^?]*\bwood\b",
     "Woods for steam bending: air-dried or green straight-grained hardwoods bend best: white oak, ash, hickory, elm, "
     "beech, cherry and walnut; red oak less well. Kiln-dried wood bends poorly (the heat set the lignin). The grain "
     "must run the length of the piece with no knots or runout."),
    (r"\bsteam[- ]?bend\w*\b|\bbend\w*\b[^?]*\bwood\b[^?]*\bsteam\b",
     "Steam bending: a steam box (a plywood or PVC pipe box fed by a kettle or wallpaper steamer) at about 212 F, "
     "about 1 hour per inch of thickness. Have the bending form ready and clamps out; bend it fast (within a minute), "
     "ideally with a steel strap on the outside of the bend to stop the fibers splitting, and leave it on the form a "
     "day or more to set, then dry before gluing. Gloves: steam burns."),
    (r"\b(?:make|write)\b[^?]*\bcut(?:ting)? list\b",
     "A cut list: every part of the project, one line each, with how many, its name, and its finished thickness, "
     "width and length (the grain along the length), plus the wood. Draw the project first, add up joinery (tenons "
     "add length), and group parts by thickness to plan the boards. Say \"cut list:\" with your parts (\"4 legs 1 3/4 "
     "x 1 3/4 x 29 in, 2 aprons 3/4 x 4 x 48 in\") and I'll work out the boards and sheets to buy."),
    (r"\b(?:mill|square|flatten|dimension)\w*\b[^?]*\brough (?:lumber|boards?|sawn)\b|\bs4s\b|\bfour[- ]square\b",
     "Milling rough lumber square (four-square): cut the parts a little oversize first. Joint one face flat on the "
     "jointer, then one edge square to it; plane the other face parallel to thickness on the planer (both faces in "
     "turn so it stays balanced); rip the second edge parallel on the table saw; then crosscut to length. Let it rest "
     "a day before the final passes if it moved."),
    (r"\bsnipe\b",
     "Planer snipe (a deeper cut at a board's ends): support the board level going in and coming out (infeed and "
     "outfeed tables or rollers at the bed's height), lift the board's end slightly as it enters and leaves, feed "
     "boards butted end to end, and take light final passes. Or plan for it: leave boards a few inches long and cut "
     "the sniped ends off."),
    (r"\btable saw\b[^?]*\b(?:safe\w*|safely)\b|\b(?:safe\w*|safely)\b[^?]*\btable saw\b",
     "Using a table saw safely: the riving knife or splitter on and the blade guard when you can, the blade about "
     "1/8 in above the wood, a push stick or push block for anything near the blade (closer than 6 in), stand to the "
     "side of the blade (out of kickback's line), never freehand a cut (rip against the fence, crosscut with the miter "
     "gauge or a sled, never both together), no gloves or loose sleeves, eye and ear protection, and unplug it to "
     "change the blade."),
    (r"\b45\b[^?]*\bmiters?\b|\bmiters?\b[^?]*\b(?:perfect|tight|gap\w*)\b|"
     r"\bmiter\w*\b[^?]*\b(?:(?:are|is)n'?t|not|won'?t|don'?t) (?:clos\w*|meet\w*|lin\w* up|tight)\b|\bmiter\w*\b[^?]*\b(?:open\w*|gapp\w*) (?:up|at)\b",  # not closing: sweep 474
     "A tight 45-degree miter: check the saw's angle with a good square or a test: cut four pieces into a frame, and "
     "any gap shows double the error. A miter sled or a shooting board with a 45 guide gives the cleanest cuts. Cut "
     "opposite sides exactly the same length (a stop block), and tune with paper shims. Glue with a band clamp; "
     "splines or keys make it strong."),
)

# A lumber and sawmilling sweep (2026-12-12: 34 of 40 went to the model), checked first: sawing, drying and storing
# lumber, finding wood, figure and burls, woods by use and by danger, identifying wood, a walnut log's worth, selling
# lumber and the bugs in it. The chainsaw mill and a burl bowl stay the older rows' (widened).
LUMBER = (
    (r"\b(?:what|which) chain\b[^?]*\bmill\w*\b|\bripping chain\b|\bmilling chain\b",
     "A milling chain is a ripping chain: its cutters are filed at about 5 to 10 degrees instead of a crosscut's 25 to "
     "35, which cuts along the grain faster and smoother. Use a long bar on a big saw (70 cc or more for wide logs), "
     "keep it sharp (touch it up every tank), and run the bar oil full; a skip or semi-skip chain clears chips in "
     "wide cuts."),
    (r"\bquarter[- ]?sawn?\b[^?]*\b(?:flat|plain)[- ]?sawn?\b|\b(?:flat|plain)[- ]?sawn?\b[^?]*\bquarter[- ]?sawn?\b",
     "Quartersawn or flat-sawn: flat-sawn (plain-sawn) boards are cut straight through the log, the rings across the "
     "face in arches (cathedrals): more boards, wider and cheaper, but they cup and move more. Quartersawn boards are "
     "cut with the rings near upright to the face: straight stripes, oak's ray fleck, and far less cupping and seasonal "
     "movement, but narrower, with more waste and more work."),
    (r"\bquarter[- ]?saw\w*\b",
     "Quartersawing a log: split or saw it lengthwise into quarters through the pith, then saw each quarter into "
     "boards with each cut close to upright to the growth rings, turning the quarter after each board (or saw boards "
     "alternately from its two flat faces). On a chainsaw or band mill, mount the quarter with its corner up. It gives "
     "stable, straight-grained boards and oak's ray fleck, with narrower boards and more waste."),
    (r"\b(?:keep|stop|prevent)\b[^?]*\b(?:lumber|boards|wood|slabs?)\b[^?]*\bwarp\w*\b",
     "Keeping lumber from warping as it dries: a dead-level foundation, stickers every 12 to 16 in (closer for thin "
     "or twisty wood) lined up straight above each other, the board ends sealed, the stack in shade with air through "
     "it, and weight on top (concrete blocks or a strapped top). Dry it slowly: sun and wind on one face cup it. Wood "
     "with the pith or a lot of reaction wood will move anyway; saw it thicker."),
    (r"\bseal\w*\b[^?]*\bends?\b[^?]*\b(?:logs?|boards|lumber|slabs?)\b|\b(?:logs?|boards|lumber)\b[^?]*\bends?\b[^?]*\bseal\w*\b|\bend[- ]?grain sealer\b",
     "Sealing the ends of logs and boards: as soon as they're cut (within hours), brush on a wax emulsion end-grain "
     "sealer (Anchorseal or similar), or melted paraffin, or two coats of oil paint or wood glue in a pinch, an inch "
     "up the sides too. End grain loses water 10 to 15 times faster than the faces; sealing slows it so the ends "
     "don't split. Cut off any check already there first."),
    (r"\bend[- ]?check\w*\b|\bchecks?\b[^?]*\b(?:wood|lumber|logs?|boards)\b[^?]*\bends?\b",
     "End checking is splitting at a board's or log's ends: the end grain dries and shrinks faster than the rest, so it "
     "pulls apart. Seal the ends right after cutting, dry slowly in shade, and cut boards a few inches long so checked "
     "ends can be trimmed off. Small checks stay at the ends; a check that runs far up the board was usually there "
     "in the log."),
    (r"\bmoisture (?:content|level)?\b[^?]*\b(?:furniture|indoor|woodworking|build)\w*\b|\b(?:furniture|indoor)\b[^?]*\bmoisture\b",
     "Wood for indoor furniture should be about 6 to 8% moisture (a bit higher in humid places, a bit lower in dry "
     "ones), matching the air it will live in; air-dried wood stops at 12 to 15% outdoors, so finish it indoors for a "
     "few months, or buy it kiln-dried. Outdoor projects are fine at 12 to 15%. Check several boards mid-length with "
     "a meter, and let new wood sit in the shop a couple of weeks before cutting joints."),
    (r"\bsolar kiln\b",
     "A solar kiln: a small insulated shed (about 8 x 12 ft for 500 to 1,000 board feet) with its roof glazed with "
     "clear polycarbonate tilted toward the sun, the inside painted black, a fan or two to move air through the stack, "
     "and vents to let wet air out. Stack the lumber stickered inside. It dries 1 in boards to 6 to 8% in a month or "
     "two in summer, and the heat kills bugs. Air-dry the wood first for best results."),
    (r"\bfree (?:wood|lumber|logs?)\b|\b(?:find|get|source)\w*\b[^?]*\b(?:logs?|wood|lumber)\b[^?]*\b(?:woodworking|free|cheap|carving|turning)\b|"
     r"\bwhere\b[^?]*\b(?:get|find|buy)\b[^?]*\blogs?\b|\btree (?:services?|companies|trimmers?|crews?|arborists?)\b",
     "Finding free or cheap wood: tree services and arborists (they pay to dump logs: call, leave your number and say "
     "what sizes you want, and be ready to pick up fast), the town's yard-waste site, neighbors after storms, "
     "farmers clearing fencerows, firewood sellers (sort their pile for good pieces), Facebook Marketplace and "
     "Craigslist, and pallets (heat-treated ones, marked HT, not MB). Ask before taking; check for nails and metal; "
     "never cut on land you don't have permission for."),
    (r"\b(?:read|spot|find)\w*\b[^?]*\blogs?\b[^?]*\bfigure\b|\bfigure\b[^?]*\blogs?\b",
     "Reading a log for figure: crotches (where a trunk forks) give feather figure; bumps and swirls on the bark are "
     "burls; ripples in the bark or wavy bark can mean curl; the root flare and stump give wild grain; and spalting "
     "shows as dark lines on the end. Look at the end grain after a fresh cut. Quartersawing shows ray fleck in oak and "
     "sycamore."),
    (r"\bcrotch (?:wood|figure|grain)\b|\bwhat(?:'s| is) (?:a )?crotch\b",
     "Crotch wood comes from where a trunk forks into two: the grain twists through it, so sawn through the middle "
     "it shows a feather or flame figure. Prized for bowls, box lids and veneer, especially in walnut and cherry. It's "
     "prone to checking: seal it well and dry it slowly."),
    (r"\bwhat(?:'s| is) (?:a )?burl\b|\bburl wood\b|\bfind\w*\b[^?]*\bburls?\b|\bburls?\b[^?]*\b(?:find|look for)\b",
     "A burl is a rounded outgrowth on a trunk or root, where buds or an injury made the grain swirl into tight eyes "
     "and knots: the most prized figure for bowls and boxes. Find them on old trees along fencerows, in logging "
     "debris, at tree services and on fallen trees (maple, walnut, oak, cherry, redwood). Never cut one off a living "
     "tree without the owner's say: it can open the tree to rot."),
    (r"\b(?:toxic|poisonous|dangerous)\b[^?]*\bwoods?\b|\bwoods?\b[^?]*\b(?:toxic|poisonous)\b|\bwalnut\b[^?]*\btoxic\b",
     "Woods to be careful with: wood dust of any kind harms the lungs, so a respirator and dust collection always. "
     "More irritating or toxic: black walnut (dust irritates skin and lungs, and its shavings poison horses: never as "
     "bedding), western red cedar (asthma), many tropical woods (cocobolo, rosewoods, ebony, padauk: allergies), and "
     "spalted wood (spores). Never burn or turn poison ivy or sumac wood, oleander or yew (toxic). Finished walnut is "
     "safe to use."),
    (r"\bcedar\b[^?]*\bcutting boards?\b|\bcutting boards?\b[^?]*\bcedar\b",
     "Cedar for a cutting board: no. It's soft (knife marks deep) and aromatic, its oils can flavor food and irritate, "
     "and western red cedar's dust causes asthma in some woodworkers. Use maple, walnut, cherry or beech."),
    (r"\b(?:wood|hardest)\b[^?]*\b(?:tool )?handles?\b|\bhandles?\b[^?]*\bwood\b",
     "Wood for tool handles: hickory first (tough, shock-absorbing: axes, hammers, shovels), then white ash (lighter, "
     "springy), then hard maple or oak. Toughness matters more than hardness. Straight grain running the length of the "
     "handle, no knots, and rings upright to the head in an axe handle (end grain on edge, not flat)."),
    (r"\b(?:what|which|best)\b[^?]*\bwoods?\b[^?]*\bbowls?\b",
     "Woods for bowls: for turning, green hardwoods turn easiest: maple, cherry, walnut, ash, oak, apple and other "
     "fruitwoods, box elder (red streaks), and birch; for food, closed-grain ones (maple, cherry, walnut, beech). "
     "Burls and crotches give the best figure. Avoid softwoods (resin) and toxic or very irritating woods."),
    (r"\b(?:what|which|best)\b[^?]*\bwoods?\b[^?]*\boutdoor\b",
     "Woods for outdoor furniture: naturally rot-resistant ones: white oak (not red), black locust (the toughest), "
     "cedar and cypress (light, easy, softer), redwood, and teak if bought; or pressure-treated pine for the frame. "
     "Keep end grain off the ground, finish with an exterior oil or spar varnish, and leave gaps for water to drain."),
    (r"\boak\b[^?]*\bash\b|\bash\b[^?]*\boak\b",
     "Oak from ash: look at a clean end grain and the face. Oak has rays: thin lines running out from the center on "
     "the end, and flecks or short streaks on the face; ash has none. Red oak's end pores are open (you can blow "
     "through a thin piece), white oak's plugged. Ash's grain is straighter and paler, and it's lighter in weight."),
    (r"\bidentif\w*\b[^?]*\bwood\b|\b(?:what|which) (?:kind of )?wood is (?:this|it)\b",
     "Identifying wood: plane or cut a clean end grain and look with a 10x lens: the pores (ring-porous like oak and "
     "ash, or even like maple and cherry), rays, color and smell. Check the weight, hardness (a thumbnail dent) and "
     "the bark if you have it, and compare to a wood ID guide or the Wood Database. Sapwood and heartwood differ, and "
     "oxidized surfaces darken: always look at fresh wood."),
    (r"\bwhat (?:does|is) (?:a )?board ?f(?:oo|ee)t(?: mean)?\b|\bboard ?f(?:oo|ee)t mean\b",
     "A board foot is lumber's unit of volume: 144 cubic inches, a board 12 in long, 12 in wide and 1 in thick. "
     "Board feet = thickness (in) x width (in) x length (ft) / 12, so a 1x6 8 ft long is 4 board feet. Rough lumber is "
     "counted at its sawn thickness (4/4 is 1 in, 8/4 is 2 in). For a log, tell me its small-end diameter and length "
     "and I'll scale it."),
    (r"\bwalnut\b[^?]*\blogs?\b[^?]*\b(?:worth|value|sell|price)\w*\b|\b(?:worth|value)\b[^?]*\bwalnut\b[^?]*\blog\b", _walnut_log),
    (r"\bsell\w*\b[^?]*\b(?:lumber|boards|slabs?)\b",
     "Selling lumber: dry it first (air-dried, or kiln-dried for more money), then sell slabs, burls and figured "
     "boards to woodworkers through Facebook Marketplace, Craigslist, local woodworking clubs and turners' groups, "
     "and a sign at the road; plain boards sell slower. Price by the board foot from what local yards and other "
     "sawyers charge, more for walnut, cherry, figure and wide slabs. Label each piece with species, size and "
     "moisture content."),
    (r"\bstor\w*\b[^?]*\b(?:lumber|boards|wood|slabs?)\b",
     "Storing lumber: flat and well supported (a rack with arms every 16 to 24 in, or on stickers), off the floor, "
     "out of rain and sun, in the shop or a dry shed where the air matches where you'll use it. Long boards sag if "
     "they bridge a gap; store sheet goods flat or on edge braced. Keep the ends sealed and check now and then for "
     "bugs (fine powder)."),
    (r"\bpowder[- ]?post beetles?\b",
     "Powderpost beetles: tiny holes (pinhead size) with fine, flour-like dust spilling out are their larvae eating "
     "the sapwood of hardwoods (ash, oak, hickory, walnut). Fresh, pale dust means they're active. Kill them in "
     "lumber by kiln drying (wood held at 133 F or above at its core for about an hour), or with a borate wood "
     "treatment on bare wood; then finish it, since they don't lay eggs in finished wood. Keep infested wood away "
     "from your other stock."),
    (r"\b(?:kill|get rid of)\b[^?]*\b(?:bugs?|insects?|beetles?|larvae)\b[^?]*\b(?:wood|lumber|firewood|logs?)\b",
     "Killing bugs in wood: heat is the sure way: the wood's core held at about 133 F (56 C) for at least an hour, the "
     "standard for treating firewood and pallets, in a kiln, a solar kiln in summer, or a hot car or closed shed "
     "only if you measure the core. Freezing helps small pieces (a week at 0 F). A borate treatment on bare wood "
     "keeps beetles out. Many states forbid moving untreated firewood: buy it where you burn it."),
    (r"\bkiln[- ]?dried\b[^?]*\bair[- ]?dried\b|\bair[- ]?dried\b[^?]*\bkiln[- ]?dried\b",
     "Kiln-dried or air-dried: kiln-dried lumber is at 6 to 8%, ready for indoor furniture, and the heat killed any "
     "bugs; air-dried is at 12 to 15%, keeps a richer color (walnut especially stays warmer) and is often cheaper, but "
     "needs weeks in a heated shop before fine work. For indoor furniture, buy kiln-dried or let air-dried acclimate "
     "and check it with a meter; for outdoor work and rough building, air-dried is fine."),
)

# A woodturning, carving and finishing sweep (2026-12-12: 30 of 40 went to the model, and a spoon's and a bowl's finish
# got the cutting board's; a spoon's is the older row's), checked first: green spoons and bowls, the lathe, spalted wood, filling cracks, oils and
# their rags, coats and stain, and slabs.
WOODTURN = (
    # a ninety-fourth mixed day (2026-12-15): woodworking, finishing and turning troubles said as they are, each went to the model
    (r"^(?!.*\b(?:nails?|nail polish|polish)\b)[^?]*\blacquer\b[^?]*\b(?:turned |went |is |looks )?(?:white|cloudy|milky|hazy|blush\w*)\b",
     "Lacquer turning white or cloudy (blushing): moisture was trapped as it dried in humid air. Wait for a dry day "
     "and spray a light coat of lacquer thinner or retarder over it, which often clears it; or rub with fine steel wool "
     "and wax. Next time add retarder in humid weather and don't spray below about 65 F."),
    (r"\b(?:wood|boards?|grain|veneer|plywood)\b[^?]*\btear\w* out\b|\btear-?out\b",
     "Tear-out: the edge lifts fibers against the grain. Read the grain and plane or rout with it, take lighter "
     "passes, and use a sharp blade with a zero-clearance insert or a backer board on the exit. On a jointer feed so "
     "the grain runs downhill; on figured wood a card scraper or sanding finishes the job."),
    (r"\bboards?\b[^?]*\b(?:warped|bowed|twisted|moved)\b[^?]*\bafter (?:i )?(?:cut|ripp|rip|resaw|plan)\w*\b",
     "A board that warps after cutting had stress in it, or one face was drier than the other. Rip and resaw boards "
     "a little oversize, let them rest a day or two stickered, then joint and plane to final size. Buy wood that's dry "
     "(6 to 9 percent indoors) and let it sit in your shop a week or two first."),
    (r"\b(?:wood\w*|turned|green|walnut|maple|cherry|oak|ash|birch|burl|log|blank)\b[^?]*\bbowls?\b[^?]*\b(?:crack\w*|split\w*)\b|\bbowls?\b[^?]*\b(?:crack\w*|split\w*)\b[^?]*\b(?:wood\w*|turned|green|walnut|maple|cherry|oak|ash|birch|burl|log|blank)\b",
     "A wooden bowl cracking while drying dried too fast or had the pith in it. Rough-turn green wood to an even wall "
     "about 10 percent of the diameter, seal the end grain with wax, and dry it slowly in a paper bag with its "
     "shavings for weeks, weighing it until it stops losing weight. Always cut out the pith."),
    (r"\b(?:wood\w*|turned|green|walnut|maple|cherry|oak|ash|birch|burl|log|blank)\b[^?]*\bbowls?\b[^?]*\b(?:oval|out of round|warped)\b|\bbowls?\b[^?]*\b(?:oval|out of round)\b[^?]*\b(?:wood\w*|turned|green|walnut|maple|cherry|oak|ash|birch|burl|log|blank)\b",
     "A wooden bowl going oval is normal: green wood shrinks more around the rings than along them. That's why bowls "
     "are rough-turned, dried, then turned again round. If you like the shape, keep it; for a round bowl, rough-turn "
     "first and finish-turn once it's dry."),
    (r"\blathe\b[^?]*\b(?:vibrat\w*|shak\w*|wobbl\w*|walk\w*)\b",
     "A vibrating lathe: the blank is out of balance or too fast. Slow down until it's round, rough the blank round "
     "first, and add weight (sandbags) to the stand or bolt it down. Check the belt, bearings and that the blank's "
     "centered and tight."),
    (r"\b(?:tool|gouge|skew|chisel)\b[^?]*\b(?:catch\w*|dig\w*)\b[^?]*\blathe\b|\blathe\b[^?]*\b(?:catch\w*|dig-?ins?)\b",
     "Catches on the lathe: the edge took more than it could. Keep the bevel rubbing, the tool rest close (about 1/4 "
     "in) and at center height, and the cutting edge supported over the rest; on a skew, cut with the lower half of "
     "the edge. Stand out of the line of the blank, wear a face shield, and slow down."),
    (r"\bchisels?\b[^?]*\b(?:won'?t (?:hold|keep)|doesn'?t hold|loses?) (?:an |its |the )?edge\b|\bchisels?\b[^?]*\bdull\w* (?:fast|quickly)\b",
     "A chisel that won't hold an edge: the bevel is too low for the work (25 degrees, with a 30-degree microbevel, for "
     "chopping), the steel is soft, or it was overheated grinding (blue at the edge). Grind past any blue, keep it cool, "
     "and hone a microbevel; strop often."),
    (r"\b(?:wood|lumber|boards?|logs?)\b[^?]*\btoo (?:wet|green)\b",
     "Wood too wet to use: a moisture meter tells you (6 to 9 percent for indoor furniture). Air-dry stickered under "
     "cover about a year per inch of thickness, then bring it inside a few weeks. Green wood is fine for spoons, bowls "
     "rough-turned to dry, and chair parts made green."),
    (r"\bend grain\b[^?]*\b(?:split\w*|crack\w*|check\w*)\b",
     "End grain splitting (checking): the ends dry faster than the rest. Seal the ends of logs and boards with wax "
     "emulsion or paint as soon as they're cut, and cut off the checked part. On finished pieces, oil end grain well."),
    (r"\b(?:table ?top|table)\b[^?]*\b(?:rock\w*|wobbl\w*)\b",
     "A rocking table: set it on a flat floor first. If a leg is long, mark all four from a flat surface and trim the "
     "long one a little at a time; if it rocks only on one floor, use adjustable feet. A wobble instead means loose "
     "joints: reglue or tighten the corner bolts."),
    (r"\brouter\b[^?]*\b(?:chip\w*|splinter\w*)\b",
     "A router chipping the edge: climb cutting on the exit, a dull bit, or too deep a pass. Rout end grain first, "
     "then the long grain, to clean up blowout; take two shallower passes, use a sharp bit, and back the exit with "
     "scrap. A light climb cut first helps on figured wood."),
    (r"^(?!.*\b(?:brownies?|cookies?|cake|bread|fudge|pie|ice cream|oil)\b)[^?]*\bwalnut\b[^?]*\btoo dark\b",
     "Walnut too dark: oil finishes darken it most. Use a water-based finish, which stays light, or a blonde shellac "
     "first. Steamed walnut is more uniform but duller; sun lightens walnut over time, unlike most woods."),
    (r"\bpine\b[^?]*\b(?:stain\w*|finish\w*|oil\w*|poly\w*|varnish\w*|board|table|shelf|furniture)\b[^?]*\b(?:orange|yellow\w*)\b|\b(?:stain\w*|finish\w*)\b[^?]*\bpine\b[^?]*\b(?:orange|yellow\w*)\b",
     "Pine looking orange under stain and oil-based finishes: the oil and amber finish yellow it. Use a water-based "
     "finish, a gel stain with a grey or brown base, or a pre-stain conditioner; age makes pine more orange."),
    (r"\bhook knife\b",
     "Using a hook knife (for a spoon's bowl): hold it with the edge toward you and the blade's back along your fingers, "
     "and cut by rolling your wrist, the curve scooping across the grain from the rim toward the middle, never "
     "straight down the grain or it tears. Brace the spoon against your chest or leg, the thumb of the other hand on "
     "the knife's back for control, and keep the hand holding the spoon out of the blade's path (a cut-resistant "
     "glove on it). Small, shallow cuts; sharp knife."),
    (r"\bdr(?:y|ying)\b[^?]*\b(?:green|fresh|wet)?(?: wood)? spoons?\b|\bspoons?\b[^?]*\bdr(?:y|ying)\b",
     "Drying a green wood spoon: carve it close to its final shape while wet, then let it dry slowly for a few days "
     "to a week in a paper bag or a box of its own shavings, out of the sun and away from the stove: a spoon dried too "
     "fast checks. Then the finishing cuts (they come out crisper on dry wood) and the oil once it's fully dry."),
    (r"\bspoons?\b[^?]*\b(?:crack\w*|split\w*|check\w*)\b|\b(?:crack\w*|split\w*)\b[^?]*\bspoons?\b",
     "A spoon cracks from the pith (the branch's center: split it out, never carve a spoon with it in), from drying "
     "too fast (by a stove, in the sun), or from a knot or an old check in the blank. Split the blank through the "
     "middle, carve it green and dry it slowly in a paper bag. A hairline check can be filled with thin CA glue and "
     "sanded, but not on a spoon for hot food."),
    (r"\bfinish\w*\b[^?]*\b(?:wooden |turned |salad |serving )?bowls?\b|\bbowls?\b[^?]*\bfinish\b",
     "Finishing a wooden bowl: for food (salad, serving), food-grade mineral oil and beeswax (spoon butter), or a curing "
     "oil (raw linseed, pure tung) left to cure a week or more; any finish is food-safe once fully cured (about 30 "
     "days), but a hard film can chip from a bowl in use. For a display bowl, any finish: friction polish, wipe-on "
     "poly, lacquer or oil and wax. Never a vegetable oil (rancid). Rags with linseed or tung oil can catch fire on "
     "their own as they dry: lay them flat outside."),
    (r"\bend[- ]grain\b[^?]*\b(?:cutting )?boards?\b",
     "An end-grain cutting board: rip hardwood (maple, walnut, cherry) into strips the board's thickness plus a little, "
     "glue them edge to edge with waterproof wood glue (Titebond III), plane flat, crosscut that panel into strips "
     "1.5 to 2 in wide, turn each on its side so the end grain is up, shift alternate strips for a checkerboard, and "
     "glue again. Flatten with a router sled or a drum sander (never a planer: end grain tears out and the board can "
     "shatter), round the edges, sand to 180 to 220, and flood with mineral oil and board butter. Rubber feet keep it "
     "dry underneath."),
    (r"\bwalnut\b[^?]*\b(?:cutting boards?|safe|food)\b",
     "Walnut for cutting boards: yes, it's one of the classics: hard enough, closed-grain, and food-safe once finished "
     "with mineral oil and board butter. Its dust can irritate skin and lungs while you work it (a mask and dust "
     "collection), and someone with a serious tree-nut allergy may want to steer clear of it to be careful."),
    (r"\boften\b[^?]*\b(?:oil|wax|treat)\w*\b[^?]*\b(?:cutting )?boards?\b|\b(?:cutting )?boards?\b[^?]*\boften\b[^?]*\boil\b",
     "Oiling a cutting board: about once a month in regular use, and whenever it looks pale or dry or water stops "
     "beading; when new, every day for a week, then weekly for a month. Food-grade mineral oil flooded on, left 20 "
     "minutes, the rest wiped off, then board butter on top. Wash by hand, dry it standing on edge; never soak it or "
     "put it in the dishwasher."),
    (r"\brough[- ]turn\w*\b[^?]*\b(?:dry|drying|take|long)\b|\bhow long\b[^?]*\bbowls?\b[^?]*\bdry\b",
     "Drying a rough-turned bowl: with walls about a tenth of its diameter (1 in thick for a 10 in bowl), it dries in "
     "roughly 2 to 6 months, faster small and thin, slower dense or thick. Weigh it and write the weight on it; weigh "
     "every week or two, and it's dry when the weight stops dropping for two weigh-ins. Then turn it to its final shape "
     "(it will have gone oval) and finish it."),
    (r"\brough[- ]turn\w*\b|\bgreen (?:wood )?bowls?\b|\bturn\w*\b[^?]*\bgreen\b[^?]*\bbowls?\b",
     "Rough-turning a green bowl: mount the blank, true it up, and turn the outside and a tenon or recess for the "
     "chuck, then reverse it and hollow it, leaving the wall an even thickness about a tenth of the diameter (1 in on a "
     "10 in bowl), bottom included. Seal the end grain or the whole outside with end-grain sealer or wax, and dry it "
     "slowly in a paper bag with shavings, out of sun and drafts. After it dries (and goes oval), turn it again to its "
     "final shape."),
    (r"\bbowls?\b[^?]*\bwarp\w*\b|\bwarp\w*\b[^?]*\bbowls?\b",
     "A bowl warps because wood shrinks more around the growth rings than along them, so a green bowl always goes "
     "oval. To end with a round bowl, rough-turn it green, dry it, then turn it round again. To use the warp, turn it "
     "thin (about 1/8 to 1/4 in) and even, finish it green and let it move as it dries: a natural-edge or a twice-moved "
     "look. Even wall thickness keeps either from cracking."),
    (r"\b(?:speed|rpm)\b[^?]*\blathe\b|\blathe\b[^?]*\b(?:speed|rpm)\b",
     "Lathe speed for a bowl: a common rule is the blank's diameter in inches times its RPM between about 6,000 and "
     "9,000, so a 10 in bowl at about 600 to 900 RPM, a 6 in at 1,000 to 1,500. Start a rough or out-of-balance blank "
     "slow and speed up once it's round; if the lathe shakes, slow down. Stand out of the line of the blank when you "
     "switch on, with a face shield on."),
    (r"\bcatch(?:es)?\b[^?]*\blathe\b|\blathe\b[^?]*\bcatch(?:es)?\b|\bwhat(?:'s| is) a catch\b",
     "A catch on a lathe is the tool's edge digging in with nothing behind it: the wood grabs it and slams it down, "
     "often with a bang and a gouge in the piece. Prevent it: the bevel rubbing behind the cut, the tool rest close "
     "and the tool on it before it touches the wood, cutting at or a little above center, the flute turned the way "
     "of the cut (never flat up on a bowl gouge), and light cuts. A face shield, every time."),
    (r"\bfriction polish\b",
     "Friction polish: sand the piece to 320 or finer on the lathe, stop it, wipe on a thin coat with a cloth, then "
     "with the lathe running fast press the cloth against it so the heat sets it to a shine; a second coat the same "
     "way. Don't wrap the cloth around a finger (it can catch). It's a shellac finish: quick and glossy on pens, "
     "bowls for show and small turnings, but it wears with handling and water."),
    (r"\bspalt\w*\b[^?]*\b(?:safe|dangerous|mask|toxic|health)\b|\b(?:safe|dangerous)\b[^?]*\bspalt\w*\b",
     "Spalted wood is safe to work with precautions: the fungus's dust and spores can irritate lungs and set off "
     "allergies or asthma. Wear a real respirator (P100 or at least an N95), run dust collection, work outdoors or "
     "with air moving, and stop if you get a cough or rash. Someone with a weak immune system or lung disease should "
     "skip it. The finished, sealed piece is fine to handle."),
    (r"\bspalt\w*\b",
     "Spalted wood is wood a fungus has started to decay, leaving dark zone lines and color streaks: beautiful, and "
     "prized for bowls and boxes. Catch it early, while it's still firm; once it's soft (punky) it needs stabilizing "
     "with thin CA glue or a wood hardener before turning. Dry it to stop the fungus. Its dust needs a respirator."),
    (r"\bepoxy\b[^?]*\b(?:crack|fill|void|knot|hole)\w*\b|\b(?:fill|crack|void)\w*\b[^?]*\bepoxy\b",
     "Filling cracks with epoxy: the wood dry, the crack cleaned out; tape the underside and edges so it can't run out. "
     "Mix a slow, thin casting or deep-pour epoxy exactly by its ratio (color with a dye or mica powder if you like), "
     "pour in thin layers a little proud, and pop the bubbles with a heat gun or torch passed quickly over it. Let it "
     "cure fully (a day to three, per its sheet), then sand or plane it flush. Gloves, and air moving."),
    (r"\b(?:ca|super) ?glue\b[^?]*\b(?:crack|fill|void|hole)\w*\b|\b(?:crack|fill)\w*\b[^?]*\b(?:ca|super) ?glue\b",
     "Filling a crack with CA glue: for a hairline crack, thin CA wicks deep; for a wider one, pack it with fine "
     "sanding dust of the same wood (or coffee grounds or crushed stone for a contrast) and flood thin CA over it, "
     "a little at a time, then a mist of accelerator. Sand flush once hard. Glasses on, air moving (its fumes sting), "
     "and keep it off your fingers."),
    (r"\bglass[- ]?(?:smooth|like)\b|\bmirror (?:finish|smooth)\b|\bsmooth(?:est)? finish\b",
     "A glass-smooth finish: sand through the grits to 220 (320 on hardwood), wipe with a damp cloth to raise the "
     "grain, let it dry and sand it again lightly. Thin coats of your finish, each sanded smooth when dry with 320 to "
     "400 grit (or 0000 steel wool), dust off with a tack cloth; 3 to 6 coats. For the last, wet-sand with 600 to 1,500 "
     "grit and rub it out with polishing compound, then a coat of paste wax. Dust is the enemy: a clean, still room."),
    (r"\btung oil\b[^?]*\blinseed\b|\blinseed\b[^?]*\btung oil\b",
     "Tung oil and linseed oil both cure into the wood. Pure tung oil is more water-resistant, yellows less and "
     "stays matte, but cures slowly (2 to 3 days a coat). Boiled linseed oil cures faster (a day) thanks to added "
     "driers and gives an amber glow; raw linseed (flaxseed) has no driers but takes weeks. Many cans called \"tung oil "
     "finish\" are thinned varnish, not tung oil. Both soak rags that can catch fire."),
    (r"\b(?:apply|use|put on)\w*\b[^?]*\btung oil\b|\btung oil\b[^?]*\b(?:apply|how)\b",
     "Applying pure tung oil: the first coats thinned about half with mineral spirits or citrus solvent so they soak "
     "in; wipe or brush on, let it sit 20 to 30 minutes, wipe off every bit left on the surface, and let it cure 2 to 3 "
     "days. Sand lightly with 400 grit or 0000 steel wool between coats; 5 or more coats, less thinned each time. Lay "
     "the rags flat outside to dry: oily rags can catch fire on their own."),
    (r"\b(?:oily |oil |linseed |tung |finish\w* )rags?\b|\brags?\b[^?]*\b(?:catch fire|combust\w*|fire)\b",
     "Oily rags can catch fire by themselves: rags with linseed, tung, Danish or other drying oils heat as the oil cures, "
     "even hours later in a pile or a trash can. Lay them flat to dry outdoors, one layer, away from the house, or put "
     "them in a metal can filled with water with a tight lid, and dispose of them as your town says. Never wad them up "
     "in the shop."),
    (r"\b(?:how long|wait)\b[^?]*\b(?:between coats|recoat)\b|\bdry\b[^?]*\bbetween coats\b",
     "Time between coats, by finish (always check the can): water-based poly 2 to 4 hours; oil-based poly 12 to 24; "
     "shellac about an hour; lacquer 30 minutes to an hour; boiled linseed a day; pure tung oil 2 to 3 days. Cold or "
     "humid air slows all of them. It's ready when a light sanding makes powder, not gummy balls."),
    # sweep 520: stain too dark, and clamp marks and dents (the model's)
    (r"^(?![^?]*\b(?:walnut|brownies?|cookies?|cake|bread|toast|teeth|tooth|carpet|shirt|clothes|deck|coffee|tea|wine|blood|grease|rust|water|sweat|urine|pee|ink)\b)[^?]*?\bstain\b[^?]*\b(?:too dark|darker than|came out dark|way too dark)\b|"
     r"\b(?:lighten|lightening)\b[^?]*\b(?:the |a |my )?(?:wood )?stain\b",
     "Stain too dark: while it's still wet, wipe hard with a rag damp with mineral spirits (oil stain) or water "
     "(water-based) and much of it lifts. Dry: scrub with mineral spirits and fine steel wool, or sand back lightly "
     "(it's in the surface, so don't cut through a veneer). Next time, test on a scrap of the same board, wipe it off "
     "sooner, use a pre-stain conditioner, or thin it with clear base. A finish won't lighten it."),
    (r"\bclamp (?:marks?|dents?|stains?)\b|\b(?:dents?|dings?)\b[^?]*\b(?:in|on|out of) (?:the |my |a )?(?:wood|board|table|tabletop|top|floor|desk|project)\b|"
     r"\bsteam\w*\b[^?]*\bdents?\b",
     "A dent or clamp mark in bare wood: wet it, lay a damp cloth over it and press a hot iron on the cloth for a few "
     "seconds; the steam swells the crushed fibers back up. Repeat, let it dry, then sand. A cut or torn spot won't "
     "come back that way: it needs filler. Dark clamp stains are steel reacting with the glue and the wood's tannin "
     "(oak, walnut): oxalic acid wood bleach takes them out. Next time pad the jaws and wipe squeeze-out."),
    (r"\bblotch\w*\b|\bsplotch\w*\b",
     "Blotchy stain: pine, cherry, maple and birch soak stain unevenly. Prevent it with a pre-stain conditioner or a "
     "thin washcoat of shellac (1 lb cut) before the stain, or use a gel stain, which sits on top; test on scrap first. "
     "To fix a blotched piece, sand back to bare wood, or even it out with a gel stain or a tinted top coat over a "
     "sealed surface."),
    (r"\blive[- ]edge\b",
     "A live-edge table: a slab dried to 6 to 8% moisture (a meter tells you), then flattened (a router sled), cracks "
     "stabilized with epoxy or bow-tie butterflies, the bark taken off and the edge cleaned with a wire brush, sanded "
     "through 220, and finished (oil and wax for a soft look, hardwax oil or poly for a dining table). Attach it to the "
     "base with slotted holes or figure-8 fasteners so it can move with the seasons."),
    (r"\bflatten\w*\b[^?]*\bslabs?\b|\bslabs?\b[^?]*\bflatten\w*\b",
     "Flattening a slab: a router sled: two straight rails either side, the slab shimmed so it can't rock, and a router "
     "with a wide flattening bit on a sliding carriage, taking 1/16 to 1/8 in a pass until the face is flat; flip it "
     "and do the other side. Or hand planes and winding sticks, or a shop with a wide-belt sander. Flatten after it's "
     "dry, or it moves again."),
    (r"\bdr(?:y|ying)\b[^?]*\bslabs?\b|\bslabs?\b[^?]*\bdr(?:y|ying)\b",
     "Drying a slab: seal the ends right after it's cut (end-grain sealer or wax), then stack it flat, off the ground, "
     "with dry stickers every 12 to 16 in, in the shade with air moving and weight on top. The rule of thumb is a year "
     "per inch of thickness to air-dry (to about 12 to 15%); for furniture, bring it indoors for months or have it "
     "kiln-dried to 6 to 8%. A moisture meter says when."),
)

# A soap and candle sweep (2026-12-12: 13 of 40 went to the model, and melt-and-pour, body butter and a wax's flash
# point got another row's answer), checked first: lye's danger and a splash, a lye calculation, soda ash,
# melt-and-pour, body butter, beard oil and wax's flash point; goat milk soap's row stays HOMEMADE's.
SOAP = (
    # a fifteenth mixed sweep (2026-12-14): troubles said like things done ("I put ...", "I bought ...")
    # a hundred-and-fourth mixed day (2026-12-16): soap, candles, tallow, leather, hides and balms said as they are
    # sweep 440: soap and candles for the craft table (each went to the model)
    (r"\b(?:soap )?recipe\b[^?]*\bbeginners?\b[^?]*\bsoap\b|\bbeginners?\b[^?]*\bsoap\b[^?]*\brecipe\b|\b(?:good|easy|simple|first) (?:cold process )?soap recipe\b",
     "A first cold-process soap (a 2 lb batch, 5% superfat): 16 oz olive oil, 9 oz coconut oil, 7 oz lard or tallow (or "
     "shea), about 4.5 oz lye (sodium hydroxide) in 10 oz distilled water. Weigh everything on a scale in grams or ounces, "
     "never by volume; run any change through a lye calculator first. Mix lye into water, cool both to about 100 F, "
     "stick-blend to light trace, pour, insulate a day, unmold in 1 to 2 days, then cure 4 to 6 weeks." + LYE),
    (r"\b(?:what|which|best)\b[^?]*\bwax\b[^?]*\bcandles?\b|\bcandle wax\b[^?]*\b(?:best|which|what)\b",
     "Candle wax: soy for container candles (it burns slow and clean, holds scent well, and sells well as natural; it "
     "can frost and needs a 1 to 2 week cure). Beeswax for pillars and tapers (it burns long and bright with its own "
     "honey smell, costs more, and needs a bigger wick). Coconut-soy blends for the best scent throw and a creamy top. "
     "Paraffin throws scent strongest and is cheapest but is petroleum-based. Use wax made for the type: container, "
     "pillar or votive."),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:seized|seizing|seize\w*|set up (?:too fast|in the pot)|turned (?:solid|to cement))\b",
     "Soap seizing (the batter goes thick as oatmeal in seconds): usually a fragrance oil that speeds trace (florals "
     "and spices do), or oils and lye too hot. Stop blending, glop it into the mold fast and bang out the air; it'll "
     "look rustic but cure fine. If it set in the pot, cook it as hot process in a slow cooker until it's glossy, "
     "then mold it. Next time test a new fragrance in a small batch and soap cooler (about 100°F)." + LYE),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:oily|oil|liquid|wet) (?:pockets?|pools?|spots?|layer)\b|^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:separated|separating)\b",
     "Pockets of oil or liquid in soap: the batter separated, from false trace (thick from cool oils, not real "
     "mixing), stirring too little, or overheating. Clear liquid pockets can be lye: wear gloves, and touch a pH "
     "strip to them; a sharp sting or a pH over about 10 means it's lye-heavy. Grate it and rebatch it (cook with a "
     "little water until even, then pH test), or throw it out. Next time stick-blend to real trace." + LYE),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:sweating|beading|weeping|dew|wet on (?:the )?(?:top|outside))\b",
     "Soap sweating (little beads of water on the bars): glycerin pulling water out of humid air. It's harmless. "
     "Wipe the bars, cure them where air moves (a fan helps), and wrap or box them only once they're cured and dry. "
     "Soap cooked hot or with lots of honey or sugar sweats more."),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:rancid|smells? (?:off|bad|like old oil|like crayons)|orange spots?|brown spots?|dos)\b|\bdreaded orange spots?\b",
     "Orange spots or a rancid smell in soap (DOS): the extra, unsaponified oil went rancid. Causes: old oils, a lot of "
     "soft oils (sunflower, grapeseed, flax), too high a superfat, humid storage, or bars touching metal. Cut out "
     "small spots and use the soap; badly rancid soap is best tossed. Use fresh oils, keep the superfat about 5%, add "
     "rosemary extract to the oils, and cure and store bars cool, dry and airy."),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:won'?t|will not|isn'?t|not|never) (?:trace|tracing|coming to trace|reach(?:ing)? trace|thicken\w*)\b",
     "Soap that won't trace: a stick blender, in short bursts with stirring between, gets most recipes there in a "
     "few minutes; by hand it can take an hour. A lot of olive or other soft oil, extra water, or cool oils make it "
     "slow. Check your weights against a lye calculator: too little lye never traces. Don't mistake cool oils "
     "thickening for trace." + LYE),
    (r"\blye (?:solution|water|mix\w*)\b[^?]*\b(?:cloudy|milky|murky|white)\b|\b(?:cloudy|milky) lye\b",
     "Cloudy lye water: often it clears as the lye fully dissolves and cools. Lasting cloudiness or white bits are "
     "carbonate, from minerals in tap water or old lye that took in air; use distilled water and lye from a sealed "
     "container. Strain out undissolved bits through a stainless sieve before adding it to the oils." + LYE),
    (r"^(?!.*\b(?:dish|hand|liquid) soap\b)(?!.*\bsoap (?:dispenser|dish|opera)\b).*\bsoap\b[^?]*\b(?:too )?(?:harsh|drying|burns?|stings?|zaps?|lye[- ]heavy|irritat\w*)\b",
     "Harsh soap: it may just need its cure (4 to 6 weeks for cold process; it gets milder as it dries). Test with a pH "
     "strip on a wet lather: 8 to 10 is soap, over 10 is too much lye. Lye-heavy soap can be grated and rebatched with "
     "extra oil (run the numbers in a lye calculator), or used for laundry. Check your scale and recipe; never measure "
     "lye by volume." + LYE),
    (r"\bcandles?\b[^?]*\b(?:smoking|smokes|smoky|black smoke|soot\w*)\b",
     "A smoking candle: trim the wick to about 1/4 in before every lighting, keep it out of drafts, and blow it out "
     "rather than letting it burn down to a long wick. A candle that still smokes with a short wick has too big a "
     "wick for its size: go down a size next time."),
    (r"\bbeeswax\b[^?]*\b(?:white|bloom\w*|powdery|chalky|haze|hazy)\b",
     "White bloom on beeswax is natural and harmless, a sign of pure beeswax: some of its compounds rise to the "
     "surface in cool weather. Rub it off with a soft cloth or warm it briefly with a hair dryer, and the shine comes "
     "back."),
    (r"\bcandles?\b[^?]*\b(?:cracked|cracking|cracks)\b",
     "Cracked candles: they cooled too fast, set on a cold surface, in a draft or the fridge. Pour at the wax maker's "
     "temperature, warm the molds or jars first, and let them cool slowly at room temperature. Beeswax cracks most; "
     "a top-up pour of melted wax fills cracks and sinkholes."),
    (r"\btallow\b[^?]*\b(?:smells?|stinks?|smelly|beefy|rancid)\b",
     "Smelly tallow: render it again, wet. Melt it with an equal amount of water and a spoon of salt, simmer an hour, "
     "strain, let it set in the fridge, lift off the clean fat cake and scrape the gunk underneath. Repeat once or "
     "twice for soap or candles. Suet from around the kidneys smells least. Tallow that smells sour or like old oil "
     "has gone rancid: toss it."),
    (r"\bleather\b[^?]*\b(?:is |got |too )?(?:stiff|hard|rigid|dried out|dry)\b",
     "Stiff leather: veg-tan is stiff by nature and softens with use. Rub in a little neat's-foot oil or a leather "
     "conditioner, warmed, in thin coats a day apart, flexing it as it soaks in; don't drown it, too much oil goes "
     "limp and dark. Boots and belts soften fastest by wearing. Old leather that cracks when bent may be past saving."),
    (r"\bleather\b[^?]*\b(?:mold\w*|mildew\w*|fuzz\w*)\b",
     "Moldy leather: take it outdoors, brush off the mold, then wipe it with equal parts rubbing alcohol and water "
     "(or a little saddle soap), let it dry slowly away from heat and sun, and condition it after. Store leather where "
     "air moves, never in plastic, and keep it dry; mold comes back in a damp closet."),
    (r"\brawhide\b[^?]*\b(?:too )?(?:hard|stiff|rigid)\b",
     "Rawhide is meant to dry hard: that's what makes it rawhide. Soak it in water until it's floppy to cut, shape or "
     "lace it, and it hardens again as it dries. For soft hide you have to tan it (brain or bark tanning) and work it "
     "while it dries."),
    (r"\b(?:hide|skin|pelt)\b[^?]*\b(?:slipping|slip|losing|shedding) (?:its |the )?(?:hair|fur)\b|\bhair slip\w*\b",
     "Hair slipping on a hide: bacteria started on it, from warmth or delay before it was salted. If you wanted hair "
     "on, those spots won't hold: salt the rest heavily now and keep it cool, and next time skin, cool and salt the "
     "same day. If you're making buckskin with the hair off, slip doesn't matter; carry on."),
    (r"\b(?:hide|buckskin|deer ?skin|pelt)\b[^?]*\b(?:stiff|hard|crunchy|like cardboard)\b",
     "A tanned hide that dried stiff wasn't worked while it dried. Wet it again (brain-tanned hides take a dip with "
     "more brains or oil), wring it, then keep it moving as it dries: stretch, pull it over a post or a cable, rub "
     "it, for hours, until it's fully dry. It's soft only if it never sits still drying. Smoke it after, so it stays "
     "soft when wet."),
    (r"\blip balm\b[^?]*\b(?:grainy|gritty|lumpy|bumpy)\b|\b(?:shea|body) butter\b[^?]*\b(?:grainy|gritty|lumpy)\b",
     "Grainy lip balm or body butter: shea or mango butter cooled slowly and formed crystals. Melt it again, hold it "
     "at about 175°F for 20 minutes, then pour and cool it fast in the fridge or freezer. It's still fine to use."),
    (r"\b(?:lotion|cream|emulsion)\b[^?]*\b(?:separated|separating|split|curdl\w*|watery)\b",
     "Lotion separating: beeswax doesn't hold water and oil together. Use an emulsifying wax (about 3 to 5% of the "
     "batch), heat the water part and the oil part each to about 160°F, and blend them hot, then stir as it cools. Any "
     "lotion with water in it needs a broad-spectrum preservative or the fridge and a week's use: it grows mold and "
     "germs you can't see."),
    (r"\b(?:salve|balm|ointment)\b[^?]*\b(?:too )?(?:hard|stiff|firm|solid)\b",
     "A salve too hard: too much beeswax. Melt it again and stir in oil, about a tablespoon per ounce of salve, "
     "testing a drop on a cold spoon until it's right. About 1 part beeswax to 4 or 5 parts oil makes a soft salve."),
    (r"\blye\b[^?]*\b(?:hot|heat\w*|warm\w*|steam\w*|fum\w*|boil\w*)\b",
     "Lye getting hot in the water is normal: it can come near boiling on its own. Stir with stainless steel or "
     "heat-safe plastic, outside or by an open window, and don't breathe the fumes for the first minute. Always lye "
     "into water, never water onto lye (it can erupt). Let it cool to about 100 to 120°F before it goes into the "
     "oils. On the skin: rinse under running water for 15 minutes; in an eye: rinse and call poison control."),
    (r"\blye\b[^?]*\b(?:on|in|got|splash\w*|spill\w*)\b[^?]*\b(?:skin|hands?|arms?|eyes?|face)\b|\blye burns?\b",
     "Lye on the skin: take off anything it soaked and rinse the skin under cool running water for 15 to 20 minutes "
     "(never vinegar: it adds heat). In the eyes: rinse with running water for 15 minutes, holding the lids open, and "
     "get medical help. Get medical help too for more than a small splash, a burn that blisters, or lye swallowed "
     "(rinse the mouth, don't make them sick, call poison control or emergency services). Goggles and gloves stop "
     "nearly all of it."),
    (r"\b(?:is|how)\b[^?]*\blye\b[^?]*\b(?:dangerous|safe|bad|harmful|toxic)\b|\bdangers? of lye\b",
     "Lye (sodium hydroxide) is dangerous, but routine handled right: it burns skin and eyes on contact, and mixing it "
     "with water heats fast and gives off fumes for a minute. Goggles, gloves and long sleeves every time, children "
     "and pets out of the room, good air, always lye into water (never water onto lye), and stainless steel or "
     "heavy #2 or #5 plastic, never aluminium. Store it sealed, labeled, up high. In finished, cured soap made from a "
     "calculated recipe none is left: the lye has all turned the oils to soap."),
    (r"\b(?:calculat\w*|work out|figure out|how much)\b[^?]*\blye\b(?![^?]*\b\d)|\blye calculat\w*\b",
     "Calculating lye for soap: every oil takes its own amount of lye to become soap (its saponification value), so "
     "the recipe is worked out by weight for your exact oils, then a superfat (about 5%) is taken off so no lye is "
     "left in the bar; water is usually about 2 to 2.5 times the lye's weight. Tell me your oils and their weights "
     "(\"24 oz lard, 6 oz coconut and 2 oz castor\") and I'll work it out, or check it on a lye calculator. Change an "
     "oil, and run it again."),
    (r"\bsoda ash\b|\bwhite (?:film|powder|coating)\b[^?]*\bsoap\b",
     "Soda ash is the white, chalky film on fresh soap: lye on the surface meeting the air before it saponified. It's "
     "harmless and only looks bad. Prevent it by spraying the fresh-poured top with 99% rubbing alcohol, covering the "
     "mold, soaping a little warmer or with a bit less water. Remove it by steaming the bars, wiping them with a damp "
     "cloth, or planing the top off once they're firm."),
    (r"\bmelt[- ](?:and|&|n)[- ]pour\b",
     "Melt-and-pour soap: the lye work is already done, so it's safe for kids with help. Cut the base (glycerin, goat "
     "milk or shea) into cubes, melt it in the microwave in 30-second bursts or a double boiler, never boiling, stir "
     "in color and up to about 1 to 3% fragrance or skin-safe essential oil, pour into molds and spray the top with "
     "rubbing alcohol to pop bubbles. It sets in an hour or two and needs no cure; wrap it, since it draws moisture."),
    (r"\b(?:make|making)\b[^?]*\bbody butter\b|\bwhipped (?:body )?butter\b",
     "Body butter (no water, so no preservative needed): about 1/2 cup shea butter, 1/4 cup cocoa or mango butter and "
     "1/4 cup oil (coconut, sweet almond or jojoba). Melt gently, cool in the fridge until just firming at the edges, "
     "then whip with a hand mixer 5 to 10 minutes until fluffy; add a few drops of essential oil if you like (under "
     "1%). Keep it in a jar with clean, dry hands or a scoop; it softens in heat."),
    (r"\b(?:make|making)\b[^?]*\bbeard oil\b|\bbeard oil\b[^?]*\brecipe\b",
     "Beard oil: about 1 oz jojoba and 1 oz argan or sweet almond oil (light, quick to soak in), with up to about 10 "
     "drops of essential oil for 2 oz (cedarwood, sandalwood or a citrus, under 1%). Mix in a dark dropper bottle; a "
     "few drops worked into the beard and skin after a shower. Patch-test new oils; skip citrus oils before sun."),
    (r"\bpric\w*\b[^?]*\bsoaps?\b|"
     r"\bhow much (?:should|do|can) (?:i|we) (?:charge|sell|ask)\b[^?]*\bsoap\b",
     "Pricing handmade soap: add up a batch's oils, lye, scent, color, molds' wear and wrapping and divide by its "
     "bars, then add your time at a wage you'd take and a share of market fees and booth costs. Wholesale is about "
     "twice that cost, retail about twice wholesale, so a shop can stock you later. Check what handmade bars of your "
     "size go for at your markets and online, and price for the bar's weight and what makes it yours (your own lard "
     "or goat milk, a story). Ask \"what should I charge for my soap?\" and I'll work it out from your costs."),
    (r"\bflash ?points?\b[^?]*\b(?:wax|candles?|paraffin|beeswax|soy)\b|\b(?:wax|candles?)\b[^?]*\bflash ?points?\b",
     "A wax's flash point (where its vapor can catch fire): soy wax about 450 F, paraffin about 390 to 480 F, beeswax "
     "about 400 F; each maker's sheet gives its own, and fragrance oils lower it. Melt wax in a double boiler, never "
     "straight on the burner, with a thermometer, and stay with it; pour at the maker's temperature (usually 135 to "
     "185 F). A wax fire: lid it and turn off the heat, never water on it."),
)

HOMEMADE = (
    (r"\bhot[- ]process\b",
     "Hot-process soap: the same recipe and lye as cold process (run it through a lye calculator), but after trace "
     "it's cooked in a slow cooker on low for about 1 to 2 hours, stirred now and then, until it looks like glossy "
     "mashed potatoes and a pH strip on a cooled pinch reads about 9 to 10 (never a tongue test). Stir in scent "
     "after cooking, pack it into the mold firmly, and unmold the next day. It's usable in days, but bars are harder "
     "and last longer after 2 to 4 weeks' cure." + LYE),
    (r"\bsuperfat\w*\b",
     "Superfat is the share of oil left unsaponified on purpose: the lye calculator takes out that much lye, so the "
     "soap is milder and no lye is left over. 5% is the usual for bath soap, 0 to 2% for laundry or a pure coconut "
     "cleaning bar (coconut gets 15 to 20% to be gentle), up to 8% for a very gentle bar (softer and shorter-lived)."),
    (r"\b(?:what(?:'s| is)|reach\w*|get to|know)\b[^?]*\btrace\b|\btrace\b[^?]*\bsoap\b",
     "Trace in soap making is when the oils and lye have emulsified and begun to thicken: a drizzle from the stick "
     "blender leaves a faint line (a trace) on the surface before it sinks. Light trace (like thin custard) is for "
     "swirls and pouring; medium trace (like pudding) for adding scent and textured tops. Stick-blend in short bursts; "
     "a hand whisk alone can take an hour."),
    (r"\blye\b[^?]*\b(?:wood )?ashe?s?\b|\bashe?s?\b[^?]*\blye\b",
     "Lye from wood ash (potash lye, potassium hydroxide) makes a soft soap. Hardwood ash only, white and fully burned, "
     "in a barrel or bucket with holes in the bottom over straw and gravel; pour rainwater (soft) slowly over it and "
     "collect what drips through, brown; run it through again to strengthen it. It's strong enough when a fresh egg "
     "or a small potato floats with a quarter-sized part showing. Boil it with rendered fat, stirring for hours, until "
     "it's a thick, clear jelly. The strength varies, so check a cooled bit with a pH strip (about 9 to "
     "10) and cook in a little more fat while it reads higher. Store it in glass or plastic, never aluminum, labeled." + LYE),
    (r"\bsoap\b[^?]*\b(?:soft|mushy|won'?t harden|not hard\w*|sticky)\b|\b(?:soft|mushy)\b[^?]*\bsoap\b|"
     r"\bsoap\b[^?]*\b(?:didn'?t|did not|won'?t|hasn'?t|isn'?t) (?:set|setting|firm\w*|get hard)\b",
     "Soft soap: too much liquid or a soft-oil recipe (lots of olive, sunflower or canola), too high a superfat, lye "
     "weighed short or old lye that took up moisture, or not cured long enough. Leave it 1 to 2 more weeks in open "
     "air; a 100% olive (castile) bar can take months. Next batch: run it through the lye calculator again, weigh by "
     "the gram, and add hard fats (coconut, palm, lard, tallow, cocoa butter) to about half the oils."),
    (r"\bsoap\b[^?]*\b(?:crumbl\w*|brittle|cracked|cracking|chalky|zaps?|lye pockets?)\b|\bcrumbly soap\b|"
     r"\bsoap (?:crack|split)\b",  # "why did my soap crack": sweep 440
     "Crumbly or cracked soap usually means too much lye (weighed wrong, or a recipe not run through a calculator), "
     "under-mixing (lye pockets), or getting too hot. If it zaps the tongue or shows white crystals or liquid pockets, "
     "don't use it on skin: grate it, and rebatch it in a slow cooker with a little water and extra oil (a calculator "
     "shows how much), or throw it away. Too cool or seized batter can crumble too." + LYE),
    # sweep 468: bacon grease in soap
    (r"\b(?:bacon (?:grease|fat|drippings)|cooking grease|fryer oil|used (?:cooking )?oil)\b[^?]*\bsoap\b|\bsoap\b[^?]*\b(?:bacon (?:grease|fat)|used cooking oil)\b",
     "Bacon grease in soap: yes, it's mostly lard, but clean it first: melt it with an equal amount of water and a "
     "spoon of salt, simmer, strain through cloth, chill, and lift off the fat (repeat until the water's clear; it "
     "takes out the salt, bits and much of the smoke smell). Run the recipe through a lye calculator as lard. Even "
     "cleaned, it can smell faintly smoky, so it suits laundry or shop soap best."),
    (r"^(?![^?]*\bessential oils?\b)[^?]*(?:\b(?:what|which|best)\b[^?]*\boils?\b[^?]*\bsoap\b|\bsoap\b[^?]*\b(?:what|which|best) oils?\b|\b(?:use|put)\b[^?]*\b(?:lard|tallow)"
     r"\b[^?]*\bsoap\b)",  # lard or tallow in soap: sweep 408; essential oils are the scenting row's (sweep 468)
     "Oils for soap, by what each brings: coconut (big, bubbly lather and cleaning, keep it under 30%), olive "
     "(gentle and conditioning, a slower, softer bar), lard or tallow (a hard, creamy, long-lasting bar: the homestead's "
     "own), palm (hardness; sustainably sourced if any), castor (5% or so for a stable lather), shea or cocoa butter "
     "(5 to 15%, hardness and feel). A classic: 30% coconut, 35% olive, 30% lard or tallow, 5% castor at 5% superfat."),
    (r"\bliquid soap\b|\bsoft soap\b[^?]*\bmake\b",
     "Liquid soap is made with potassium hydroxide (KOH), not the sodium hydroxide of bars, by its own recipe through "
     "a calculator set to KOH: cooked hot-process into a paste, then diluted with distilled water (about 1 part paste "
     "to 2 to 3 of water by weight, by the recipe) and left to clear. Easier: grate a finished bar into hot water "
     "(about 1 oz to 2 cups), leave it overnight and stir; it's thicker and gloopier, but it works." + LYE),
    (r"\blaundry (?:soap|detergent)\b[^?]*\bbar soap\b|\bbar soap\b[^?]*\blaundry\b",
     "Laundry soap from bar soap: grate one bar (a laundry bar like Fels-Naptha or Zote, or your own 0 to 1% "
     "superfat coconut or lard bar) and mix it with 1 cup of washing soda and 1 cup of borax (or 2 of washing soda): 1 "
     "to 2 tablespoons a load. It works best in warm water and soft water; in hard water it can leave a film, so add "
     "a vinegar rinse now and then. HE machines take the smaller amount. Keep it labeled, away from children."),
    (r"\bessential oils?\b[^?]*\bsoap\b|\bscent\w*\b[^?]*\bsoap\b|\bsoap\b[^?]*\b(?:scent|essential oils?)\b",
     "Scenting soap with essential oils: about 3 to 5% of the oils' weight (about 0.5 to 0.8 oz per pound of oils), "
     "within each oil's safe limit (the supplier lists it; cinnamon and clove are much lower). Stir it in at light "
     "trace in cold process, after the cook in hot process. Lavender, litsea, peppermint and cedarwood hold well; "
     "citrus fades unless it's a 10-fold oil. Some oils speed trace or discolor, so read up first."),
    (r"\bcandles?\b[^?]*\btunnel\w*\b|\btunnel\w*\b[^?]*\bcandles?\b",
     "Tunneling (burning straight down, wax left on the sides): the first burn was too short, or the wick is too small "
     "for the jar. Burn it each time until the melt pool reaches the edge, about 1 hour per inch across (3 to 4 hours "
     "at most). To fix one: wrap foil round the top with a hole in the middle and burn it an hour or two until the "
     "wax melts level. Next pour, a size larger wick."),
    (r"\b(?:infus\w*)\b[^?]*\boils?\b|\boils?\b[^?]*\binfus\w*\b|\bherbal oils?\b",
     "Infusing oil with herbs: dried herbs only (fresh ones' water can grow mold and botulism in oil), about 1 part "
     "herb to 2 to 3 of oil by volume (olive, sunflower or sweet almond). Slow: a covered jar in a warm spot 4 to 6 "
     "weeks, shaken daily. Quick: a double boiler or slow cooker at 100 to 140 F for 2 to 4 hours, never frying. "
     "Strain it through cloth, label it, and keep it cool and dark; use it within about a year. Garlic or fresh herbs "
     "in oil for food go in the fridge and are used within 4 days."),
    (r"\b(?:make|making)\b (?:a |my own |homemade |some )?(?:lotion|body butter|hand cream|moisturi[sz]er)\b",
     "Lotion: a water phase (about 70% distilled water or hydrosol) and an oil phase (about 20% oils and butters plus "
     "about 5% emulsifying wax, e.g. Olivem 1000 or Emulsifying Wax NF), weighed, each heated to about 160 F, blended "
     "together with a stick blender until creamy. Because it has water, it grows mold and bacteria without a broad-"
     "spectrum preservative (about 1%, e.g. Optiphen Plus or Geogard Ultra) added under 120 F. Without one, make body "
     "butter instead: no water (shea, cocoa butter and oil whipped), which keeps months."),
    (r"\bdeodorant\b",
     "Deodorant: 3 tbsp coconut oil, 2 tbsp shea butter, 1 tbsp beeswax melted, then off the heat 3 tbsp arrowroot or "
     "cornstarch and 1 tbsp baking soda (or magnesium hydroxide if baking soda makes your skin red), a few drops of "
     "essential oil, poured into a tube or tin. Baking soda irritates many people: try a patch first, and stop at "
     "redness. It's a deodorant, not an antiperspirant: you'll still sweat."),
    (r"\btinctures?\b",
     "A tincture: chopped dried herb in a jar covered with 80 to 100 proof vodka (about 1 part herb to 5 of alcohol by "
     "weight, or fill the jar a third to half with herb and top with alcohol), sealed, shaken daily, in a dark place "
     "4 to 6 weeks; strain and bottle it in dark glass with the herb and date. It keeps years. Know the plant for "
     "sure first: many look alike, and some are poisonous. It's alcohol: not for children, the pregnant, or anyone "
     "who shouldn't drink." + HERBS),
    (r"\bbeeswax wraps?\b|\bwax wraps?\b",
     "Beeswax wraps: 100% cotton cut to size, laid on parchment on a baking sheet, sprinkled with grated beeswax (about "
     "1 to 2 tbsp for an 8 inch square, with a little pine resin and jojoba oil for cling if you have them), warmed "
     "at about 200 F for 4 to 5 minutes until melted, brushed even, and hung to cool. Wash them in cool water with "
     "mild soap; not for raw meat; refresh them in the oven when they stop clinging."),
    (r"\bshampoo bars?\b",
     "A shampoo bar is a soap bar made for hair: more castor oil (10 to 15%) for lather, coconut 25 to 30%, olive and "
     "a butter, at about a 5 to 7% superfat, by a lye calculator. A soap bar's high pH can leave hair rough: rinse "
     "after with diluted apple cider vinegar (1 to 2 tbsp a cup of water). Syndet bars (pH-balanced, with surfactants "
     "like SCI) feel more like store shampoo and need no lye." + LYE),
    (r"\btooth ?paste\b|\btooth powder\b",
     "Homemade toothpaste: about 2 tbsp baking soda, 2 tbsp coconut oil, a few drops of peppermint oil, and a pinch of "
     "xylitol to sweeten (xylitol is deadly to dogs: keep it away). It cleans, but it has no fluoride, the thing that "
     "prevents cavities, and baking soda is mildly abrasive; dentists advise a fluoride toothpaste, especially for "
     "children. Use it as an extra, or ask your dentist."),
    (r"\bbath bombs?\b",
     "Bath bombs: 1 cup baking soda, 1/2 cup citric acid, 1/2 cup cornstarch or Epsom salt, mixed dry; then 2 to 3 tbsp "
     "melted coconut oil, a few drops of essential oil and color, and just enough witch hazel spritzed in that it "
     "holds like damp sand (water sets them fizzing early). Pack it hard into molds, dry 24 hours, keep them sealed "
     "from damp. Skip skin-irritating oils, and rinse the tub after: oil makes it slick."),
    (r"\bpoultices?\b",
     "A poultice: herbs (fresh, mashed, or dried and moistened with hot water) spread warm on a cloth and laid on the "
     "skin, covered, for 15 to 30 minutes; a traditional one is plantain for a sting or splinter. Clean skin, never "
     "on an open, deep or infected wound, and stop if it reddens or itches. A red, hot, spreading area, red streaks, or "
     "a fever is an infection for a doctor, not a poultice." + HERBS),
    (r"\bherbal tea\b|\btea blends?\b|\btisanes?\b",
     "Herbal tea blends: a base herb (about half: mint, lemon balm, chamomile or rooibos), a supporting one or two "
     "(about a third: hibiscus, rose hips, nettle, lemongrass), and an accent (a pinch: ginger, cinnamon, lavender). "
     "Dried herbs, about 1 to 2 tsp a cup, steeped covered 5 to 10 minutes in just-boiled water. Keep blends in sealed "
     "jars out of light, labeled, for about a year. Know each plant for sure." + HERBS),
    (r"\b(?:dry|drying|dried)\b[^?]*\bherbs?\b|\bherbs?\b[^?]*\b(?:dry|drying)\b",
     "Drying herbs: cut them mid-morning once the dew is off, before they flower, rinse only if dirty and pat dry. Hang "
     "small bundles upside down somewhere warm, dark and airy (out of sun, which bleaches them), 1 to 3 weeks, or lay "
     "them on a screen; a dehydrator at 95 to 115 F takes hours. They're dry when leaves crumble. Strip the leaves, "
     "store them whole in sealed jars out of light, and crumble when you use them; best within a year."),
    (r"\boil lamps?\b|\b(?:olive )?oil lamps?\b|\blamp\b[^?]*\b(?:olive|vegetable|cooking) oil\b",
     "An oil lamp from a jar: a glass jar with an inch or two of olive or vegetable oil, a cotton wick (a strip of "
     "cotton cloth or cotton string) held upright by a wire bent into a little stand so only the top quarter inch "
     "sits above the oil. Olive oil won't flare if tipped: it just goes out, the safest fuel. Never use gasoline or "
     "lamp oil in an open jar. Set it on a plate, away from anything that catches, never left alone or near children."),
    (r"\brush ?lights?\b|\brushlights?\b",
     "Rush lights: soft rush (Juncus effusus) gathered in late summer, cut to about a foot and a half, peeled to leave "
     "one thin strip of green skin along the white pith, dried, then drawn through warm melted tallow or other fat and "
     "left to set. Clamped in a holder at an angle, each burns about 15 to 30 minutes with a candle's light. Over a "
     "plate or tin, never left burning alone."),
    (r"\bnatural dyes?\b|\bdye\w*\b[^?]*\b(?:with plants|plants?|naturally|onion skins?|walnut)\b",
     "Natural dyes: wool and silk take dye best (cotton needs more prep). Mordant the fiber first, usually alum at "
     "about 10 to 15% of the fiber's dry weight simmered an hour. Then simmer the dye plant (onion skins for gold, "
     "black walnut hulls for brown, which need no mordant, marigold or goldenrod for yellow, madder for red, indigo "
     "its own way) in water for an hour, strain, add the wet fiber and hold it at a simmer 1 hour, cool in the pot, "
     "rinse and dry it in the shade. Dye pots stay dye pots, never for food; good air, gloves."),
    (r"\b(?:make|making)\b[^?]*\b(?:beeswax|tallow|dipped|taper|hand[- ]dipped)\b[^?]*\bcandles?\b|\b(?:dip|dipping)\b[^?]*\bcandles?\b|"
     r"\bcandles? (?:from|out of|with) (?:beef |deer |rendered )?(?:tallow|beeswax|lard|fat)\b",  # "candles from tallow": sweep 468
     "Candles at home: beeswax (best: long-burning, clean) or rendered tallow (cheaper, smokier, softer, best mixed "
     "with a little beeswax). Melt it in a double boiler or a tall can in water, never straight on a burner (wax over "
     "about 300 F can catch fire; never put water on burning wax: lid it). Dipped tapers: a cotton wick dipped, "
     "pulled out, let cool 30 seconds, dipped again, 20 to 30 times, until thick; a straight one is pulled straight. "
     "Poured: wick tabbed to a jar's bottom, wax poured at about 150 to 160 F. Size the wick to the candle (ask \"what "
     "wick size?\")."),
    (r"\bsoap molds?\b",
     "Soap molds: a sturdy cardboard box or wooden box lined with freezer paper (shiny side up), a silicone loaf or "
     "baking mold, or a cut milk carton or yogurt cup. Not aluminum (lye eats it), and nothing you'll use for food "
     "again. A wooden loaf mold, about 3.5 by 10 inches by 3 inches deep, holds a 2 lb batch of oils."),
    (r"\bfire cider\b",
     "Fire cider is a folk tonic: in a quart jar, about a cup of grated horseradish, chopped onion, garlic, ginger and "
     "a sliced hot pepper with a lemon, covered with raw apple cider vinegar (a plastic lid or parchment under a metal "
     "one), shaken daily in a cool dark place 3 to 4 weeks, strained, and sweetened with honey. A spoonful in water. "
     "There's little evidence it prevents colds, and it's strong on the stomach; honey isn't for babies under a year."
     + HERBS),
)

# (what his words ask, the answer), checked in order; each needs its subject
# Clay, baskets, ink and brooms (a crafts sweep, 2026-12-12: 29 of 40 went to the model); checked first. A fire for
# pots goes by the burn rules where he is (`_PITFIRE`); lime and black walnut carry their own care.
_PITFIRE = (" Fire it only where and when burning is allowed (check for a burn ban), cleared 10 ft around, with water "
            "and a shovel at hand, and never in wind.")
CLAY = (
    (r"\bfind\w*\b[^?]*\bclay\b",
     "Finding clay: look where the ground is cut: creek and pond banks, road cuts, a ditch or a hole you dig, usually "
     "below the topsoil. Clay is smooth and sticky when wet and hard when dry. Test it: wet a lump, roll a coil about "
     "as thick as a pencil and bend it round a finger. If it bends without cracking it's plastic enough to make pots; "
     "if it cracks, it has too much sand or silt. Dig only on your own land or with the owner's say-so."),
    (r"\b(?:process|clean|prepare|refine)\w*\b[^?]*\b(?:wild |raw |dug )?clay\b",
     "Processing wild clay: dry it completely and break it into small pieces, then drop them into a bucket of water "
     "(dry clay slakes down fast). Stir it into a thin slip and pour it through a window screen or a 30 to 60 mesh "
     "sieve to take out stones, roots and sand. Let it settle a day or two and pour off the clear water. Spread the "
     "thick slip on a cotton sheet or a plaster slab until it's stiff enough to hold a shape without sticking, then "
     "knead (wedge) it to push out air. Make a few test tiles and fire them before trusting a batch."),
    (r"\bpinch ?pots?\b",
     "A pinch pot: roll a ball of clay about the size of an orange, push your thumb into the middle to within about "
     "1/4 in of the bottom, then pinch the wall between thumb and fingers while you turn the ball, a little at a time, "
     "working up from the bottom. Keep the walls an even 1/4 in or so; thin spots crack and thick ones blow apart in "
     "the fire. Smooth it with a damp finger and let it dry slowly under loose plastic."),
    (r"\bcoil(?:ed)? ?pots?\b|\bcoil\w*\b[^?]*\bpot\b",
     "A coil pot: press out a flat base about 1/4 in thick. Roll coils from pencil to finger thickness on a smooth "
     "board, score (scratch) the top of the base and the coil, wet it with a little slip (clay thinned with water), "
     "and lay the coil on. Stack the next ones the same way, and smooth each join inside with a finger or a tool so "
     "it can't split along the coil. Lean the coils out to widen it and in to narrow it. Keep the walls even, and dry "
     "it slowly."),
    (r"\bgrog\b",
     "Grog is clay that's already been fired and crushed into grit. Mixed into a clay body, usually 10 to 20 percent, "
     "it opens it up so it dries more evenly, shrinks less and stands the shock of an open fire better. For pit "
     "firing, sand, crushed shell or crushed old pottery do the same job."),
    (r"\b(?:dry|drying|dried)\b[^?]*\b(?:pottery|pots?|clay)\b[^?]*\bfir\w*\b|\bhow long\b[^?]*\b(?:pottery|clay)\b[^?]*\bdry\b",
     "Drying before firing: until it's bone dry, which for small pots is usually 1 to 2 weeks, longer for thick or "
     "big ones and in damp weather. Dry it slowly at first under loose plastic so the rim doesn't dry ahead of the "
     "base. Bone dry is lighter in color and feels room temperature, not cool, against your cheek; cool still means "
     "water inside. Any water left turns to steam in the fire and blows the pot apart."),
    (r"\b(?:pit|barrel|trench)\b[^?]*\b(?:kiln|fir(?:e|ing))\b[^?]*\bhot\b|\bhow hot\b[^?]*\b(?:pit|barrel)\b",
     "A pit fire usually reaches about 1,100 to 1,800 F (600 to 1,000 C), hotter where the wood is thickest. That "
     "fires earthenware: hard and lasting, but still porous, so it won't hold water well and can't melt a glaze. A "
     "proper glaze needs a kiln."),
    (r"\b(?:build|make|dig)\w*\b[^?]*\b(?:pit (?:kiln|fire)|barrel kiln)\b|\bpit[- ]?fir\w*\b[^?]*\bpo(?:ts?|ttery)\b|\bfire\b[^?]*\bpo(?:ts?|ttery)\b[^?]*\b(?:in a pit|outdoors|without a kiln)\b",
     "A pit kiln: dig a pit 1 to 2 ft deep and a little wider than your pots. Warm the bone-dry pots first by "
     "setting them near a small fire for an hour or more, turning them. Lay a bed of sawdust or dry leaves, set the "
     "pots in, pack sawdust around and in them, and build a fire of small dry wood over the top, adding bigger wood "
     "as it catches. Let it burn down for several hours (cover it with sheet metal and soil to fire it slowly "
     "overnight), and let it cool completely before uncovering: cold air on hot pots cracks them." + _PITFIRE),
    (r"\b(?:fire|firing|bake|baking)\b[^?]*\b(?:pottery|pots?|clay)\b[^?]*\b(?:wood ?stove|fireplace|oven)\b",
     "A wood stove can fire small, thin pieces: bone dry, warmed beside the stove for an hour first, then set in the "
     "ashes at the edge and the fire built up slowly. But a pot that bursts can crack the stove's glass or its "
     "fire brick, and a kitchen oven tops out around 500 F, which only dries clay; it doesn't fire it. A pit or a "
     "barrel kiln outdoors is the safer way (ask \"how do I build a pit kiln?\")."),
    (r"\b(?:pot|pots|pottery|clay)\b[^?]*\b(?:crack|cracked|crack\w*|broke|broken|explode\w*|blew up|burst)\b",
     "Pots crack or burst in a fire for a few reasons: water still inside (it wasn't bone dry, so steam blew it "
     "apart), heating too fast (warm them beside the fire first), air trapped in the clay (knead it well), walls of "
     "uneven thickness, or clay with no grog or sand to stand the shock. Cracks that appear later usually come from "
     "cooling too fast in a draft. Let the fire cool on its own before uncovering."),
    (r"\b(?:wild clay|pit[- ]fired|homemade|unglazed)\b[^?]*\b(?:food[- ]safe|safe (?:for|to) (?:food|eat|drink|cook))\b",
     "Pit-fired wild clay is fine for dry things, plants and decoration, but treat it as not food safe for wet food "
     "or drink. It's fired low and stays porous, so food soaks into it and bacteria with it, and wild clay can hold "
     "minerals nobody has tested. For dishes, use a tested food-safe glaze fired in a kiln, and never a lead glaze or "
     "an old glaze of unknown makeup."),
    (r"\b(?:ash|wood ash)\b[^?]*\bglaze\b|\bglaze\b[^?]*\b(?:wood )?ash\b",
     "An ash glaze: sieve hardwood ash and wash it (soak it in water, let it settle, pour off the water, a few times), "
     "then mix it about half and half by weight with clay, and thin it with water like cream. It needs stoneware "
     "heat, around 2,300 F (cone 10), so it won't melt in a pit fire. Wet wood ash is caustic like lye: gloves, "
     "goggles and a dust mask. Ash glazes run, so test them on tiles, and have a pottery test a glaze before using it "
     "on dishes."),
    (r"\b(?:harvest|cut|gather)\w*\b[^?]*\bwillow\b|\bwhen\b[^?]*\bwillow\b[^?]*\bbaskets?\b",
     "Willow for baskets is cut in winter, from leaf fall until before the buds break (roughly November to February "
     "in the north). Take one-year rods, the straight shoots from a stump or a coppiced plant, cut close to the "
     "base. Use them green, or dry them to store and soak them before weaving: about a day per foot of length, "
     "then wrap them in a wet cloth overnight to mellow."),
    (r"\bvines?\b[^?]*\bbaskets?\b|\bbaskets?\b[^?]*\bvines?\b",
     "A vine basket: grapevine, honeysuckle, wisteria and Virginia creeper all weave well; check you know the vine, "
     "and leave the hairy one (poison ivy) alone and wear gloves. Cut them in fall or winter, use them fresh or soak "
     "dried ones until they bend, and boil them if you want to strip the bark. Lay a few thick stakes in a cross for "
     "the base, then weave the thinner vines over and under, turning the stakes up for the sides and tucking the "
     "ends in at the rim."),
    (r"\bpine needles?\b[^?]*\bbaskets?\b|\bbaskets?\b[^?]*\bpine needles?\b",
     "A pine needle basket: gather long, dry, brown needles (longleaf or ponderosa, 8 in or more), wash them and soak "
     "them in warm water 15 to 30 minutes. Start with a small wooden disk or a tight coil, then keep a bundle of "
     "needles about pencil thick fed into a coil, stitching each round to the one before with raffia or strong "
     "thread on a blunt needle. Add needles to the bundle as they run out, and stitch closer for a tighter basket."),
    (r"\bcattails?\b[^?]*\bbaskets?\b|\bbaskets?\b[^?]*\bcattails?\b",
     "A cattail basket: cut the leaves in late summer or fall as the tips start to brown, and dry them completely in "
     "the shade (green ones shrink and loosen the weave). Before weaving, dampen them by wrapping them in a wet towel "
     "for an hour or so. Plait them flat, over and under, for the base, then turn the strips up for the sides and "
     "fold the ends inside the rim. Gather them from clean water, away from roads and runoff."),
    (r"\b(?:walnut|black walnut)\b[^?]*\bink\b|\bink\b[^?]*\bwalnuts?\b",
     "Walnut ink: put black walnut hulls (the green or blackened husks) in an old pot with water to cover and simmer "
     "them for a few hours, until it's dark brown. Strain it through a cloth and simmer it down to the darkness you "
     "want. Add a splash of vinegar and a pinch of salt to keep it from molding, and a little gum arabic to thicken "
     "it. It stains hands and counters for days: gloves, and a pot you keep for crafts."),
    (r"\b(?:drawing|art|artist'?s?|willow|vine)\b[^?]*\bcharcoal\b|\bcharcoal\b[^?]*\b(?:drawing|sticks?|art)\b",
     "Drawing charcoal: peel straight willow or grapevine twigs about pencil thick, cut them to fit a metal tin, and "
     "pack them in tight. Poke one small hole in the lid. Set the tin in a fire's coals: smoke comes out of the "
     "hole, and when it stops (30 minutes to an hour) it's done. Let the tin cool completely before opening it; "
     "opened hot, the charcoal catches fire." + _PITFIRE),
    (r"\bmilk paint\b",
     "Milk paint: warm a quart of skim milk, stir in about 1/4 cup of vinegar or lemon juice and let it curdle, then "
     "strain the curds and rinse them. Mix the curds with about a tablespoon of hydrated lime to make casein, then "
     "stir in a powdered earth pigment and water until it's like thin cream. Use it the same day. Hydrated lime is "
     "caustic: gloves and goggles, and keep it off your skin. Powdered milk paint from a store is the easy way."),
    (r"\b(?:natural|homemade|earth|plant)\b[^?]*\bpaints?\b",
     "Natural paint is a pigment plus a binder. Pigments: earth colors (ochre, red and yellow clays, ground "
     "charcoal) ground fine and sieved. Binders: egg yolk (egg tempera, for small paintings), linseed oil (oil "
     "paint), milk curd with lime (milk paint, ask \"how do I make milk paint?\") or slaked lime (limewash, for "
     "walls). Test a patch first, and don't sand or burn old paint you haven't tested for lead."),
    (r"\bgrow\w*\b[^?]*\bbroom ?corn\b",
     "Broomcorn is a sorghum and grows like one: plant after the last frost once the soil is 60 F or warmer, 1 in "
     "deep, 3 to 6 in apart in rows 30 to 36 in apart. It wants heat and sun and little else. Cut the brush while "
     "it's still green, as the seeds go from milky to firm, with 6 to 8 in of stalk, dry it flat in the shade for 2 "
     "to 3 weeks, and comb the seeds off. Ask \"how do I make a broom?\" for the next step."),
    (r"\b(?:make|making|tie|tying)\b[^?]*\bbrooms?\b|\bbroom ?corn\b[^?]*\bbrooms?\b",
     "A broom: soak dried broomcorn (or another stiff straw) in warm water for an hour so it bends. Hold the handle "
     "in a broom vise or loop a cord from your foot round it for tension, and tie the stalks on in layers around the "
     "handle, wrapping each layer tight with strong twine. Flatten it and stitch through it with a broom needle in 2 "
     "to 4 rows to hold the shape, let it dry, then trim the end straight."),
    (r"\bburl\b",
     "A bowl from a burl: rough it out while green with a chainsaw or an adze, or on a lathe, leaving the walls about "
     "a tenth of the bowl's width thick. Dry it slowly in a paper bag with its own shavings, weighing it each week, "
     "until it stops losing weight (weeks to months), then turn or carve it to its final shape. Burls hide bark, "
     "cracks and sometimes nails: check it first, and on a lathe use a slow speed, a face shield, and stand out of "
     "line with the work."),
    (r"\bcorn ?husk\b[^?]*\bdolls?\b",
     "A corn husk doll: soak dried husks in warm water for about 10 minutes so they bend. Fold a few husks over a "
     "small ball of husk for the head and tie them under it for the neck. Roll a husk into a tube and push it "
     "through below the neck for the arms, tie the waist below them, and let the rest fall as a skirt, or split and "
     "tie it into legs. Traditionally they're left without a face."),
    (r"\bclay\b[^?]*\bsoap dish\b|\bsoap dish\b[^?]*\bclay\b",
     "A clay soap dish: roll a slab 1/4 to 3/8 in thick, cut it to shape, and turn the edges up. Press ridges into "
     "the floor or poke drain holes so the soap sits out of the water. Dry it slowly and fire it; air-dry clay melts "
     "back to mud when wet, so it has to be fired. An unglazed one soaks up water, so a glaze fired in a kiln lasts "
     "longer."),
)

# Hides, leather and fiber, checked first (a hide and leather sweep, 2026-12-12: 29 of 40 went to the model). Brains
# from deer can carry chronic wasting disease: gloves, and no brains from a CWD area or a sick-looking animal.
# fleece to yarn to cloth (a fiber sweep, 2026-12-12: 29 of 40 went to the model); checked first. A dye pot is a dye
# pot from then on, never back to the kitchen (`_DYEPOT`).
_DYEPOT = "Keep the dye pots, spoons and buckets for dyeing only, never back to cooking, and dye outdoors or with a window open."
FIBER = (
    (r"\bskirt\w*\b[^?]*\bfleece\b|\bfleece\b[^?]*\bskirt\w*\b",
     "Skirting a fleece: spread it cut side down on a slatted table or a clean tarp, and pull off the edges: the dung "
     "tags, belly wool, leg and neck wool full of hay or burrs, and any short second cuts. Shake it so short bits fall "
     "through. A good fleece loses a fifth to a third of its weight to skirting. Then wash it (ask \"how do I wash raw "
     "wool?\") or store it."),
    (r"\b(?:use|using)\b[^?]*\bhand ?carders\b|\bhand ?carders?\b",
     "Using hand carders: sit with one carder on your knee, teeth up, and spread a thin layer of washed locks across "
     "it. Draw the other lightly across it, teeth facing the opposite way, without the teeth meeting, 3 or 4 times, "
     "until the fibers lie parallel. Transfer the wool to one carder by stroking backwards, then roll it off into a "
     "rolag (a loose tube) to spin. Thin layers and a light touch; pressing hard tears the fiber."),
    (r"\bmake\w*\b[^?]*\bdrop spindle\b",
     "Making a drop spindle: a dowel about 3/8 in by 10 to 12 in, a whorl (a wooden toy wheel, a CD with a rubber "
     "grommet, or a wooden disk 2 to 3 in) pushed tight about 2 in from one end, and a small cup hook screwed into the "
     "top. Sand the shaft smooth so it doesn't snag. A heavier whorl spins thicker yarn; a lighter one, fine yarn."),
    (r"\bspinning wheel\b|\bspin\w*\b[^?]*\bon a wheel\b",
     "Spinning on a wheel: first treadle with no fiber until the wheel turns steadily one way at a slow, even pace. "
     "Tie a leader yarn to the bobbin and thread it through the orifice. Overlap your fiber with the leader, treadle, "
     "and let the twist run up into the fiber as you draft it out with your front hand, feeding it in as it twists. "
     "Too much pull-in: loosen the tension; not enough: tighten. Practice treadling and drafting separately first."),
    (r"\bply\w*\b[^?]*\byarn\b|\bplying\b|\bnavajo ply\b",
     "Plying yarn: spin two bobbins of singles the same way (usually clockwise, Z), then twist them together in the "
     "opposite direction (counterclockwise, S) on the wheel or spindle. Hold the two strands apart with a finger "
     "between them so they feed evenly. You've added enough when a length let hang relaxed doesn't twist on itself. "
     "Plied yarn is stronger and more even."),
    (r"\bset\w*\b[^?]*\btwist\b|\bfinish\w*\b[^?]*\b(?:handspun|yarn)\b",
     "Setting the twist: wind the yarn into a skein, tie it loosely in three or four places, soak it in warm water "
     "with a drop of wool wash for 20 minutes, squeeze out the water (don't wring), then hang it to dry with a light "
     "weight (a full water bottle) for most yarns. The twist relaxes and evens out; it won't kink once knit."),
    (r"\bwhat(?:'s| is| are)\b[^?]*\bmordants?\b|\bmordants?\b[^?]*\b(?:mean|for|why)\b",
     "A mordant is a metal salt that binds dye to fiber so it doesn't wash out. Alum (potassium aluminum sulfate) is "
     "the safe, common one for wool; iron darkens colors (saddens them) and is used in a pinch; copper and chrome are "
     "toxic and best avoided at home. Some dyes, like walnut hulls and indigo, need none. Mordant before dyeing."),
    (r"\balum\b[^?]*\bmordant\w*\b|\bmordant\w*\b[^?]*\balum\b",
     "Alum as a mordant: about 10 to 15% of the dry wool's weight (100 g wool, 10 to 15 g alum), with a little cream "
     "of tartar (about 6%) to soften the wool. Dissolve it in hot water, add it to a pot of water, put in wet wool, "
     "and bring slowly to about 180 F; hold an hour without boiling, then let it cool in the pot. Rinse, and dye it "
     "now or dry it for later. Wear gloves. " + _DYEPOT),
    (r"\bonion (?:skins?|peels?)\b",
     "Dyeing with onion skins: yellow onion skins give gold to orange to rust; red onion skins, greens and browns "
     "with iron. Use about as much skins as wool by weight. Simmer the skins in water an hour, strain, add wet, "
     "alum-mordanted wool, and hold just below a simmer an hour; let it cool in the bath. Rinse in water of the same "
     "temperature (a sudden change felts wool). " + _DYEPOT),
    (r"\bwalnut hulls?\b[^?]*\bdye\w*\b|\bdye\w*\b[^?]*\bwalnut(?: hulls?)?\b",
     "Dyeing with black walnut hulls: soak the green or black hulls in water a few days (or simmer an hour), strain, "
     "and simmer wool in it an hour; no mordant needed. It gives tans to deep browns, darker with iron. Wear gloves: "
     "the juice stains skin for weeks. " + _DYEPOT),
    (r"\bindigo\b|\bwoad\b",
     "Dyeing with indigo: indigo won't dissolve in water, so it's made into a vat: dissolved with an alkali and a "
     "reducing agent (lime and fructose is the gentlest) until the liquid turns yellow-green with a coppery skin. "
     "Dip wet wool in slowly without splashing, hold a few minutes, lift it out: it turns from green to blue in the "
     "air. Repeat dips for darker blue. Lime and lye are caustic: gloves, goggles, and keep children away. " + _DYEPOT),
    (r"\bneedle ?felt\w*\b",
     "Needle felting: a barbed felting needle tangles wool fibers dry. Over a foam pad, roll a little wool roving into "
     "a loose shape and stab it straight in and out, turning it, until it firms up; add wool to build shapes, and use "
     "a finer needle for details. The needles are very sharp and break if bent: stab straight, watch your fingers, "
     "and use finger guards. Not for small children."),
    (r"\bfelted soap\b|\bfelt\w*\b[^?]*\bsoap\b",
     "A felted soap: wrap a bar of soap in thin layers of wool roving, crossing directions each layer, slip it into a "
     "nylon stocking, wet it in hot water, and rub it in your hands, gently at first, then harder, until the wool "
     "shrinks tight around the bar (10 to 15 minutes). Rinse and dry. It's soap and washcloth in one, and the felt "
     "shrinks as the soap's used."),
    (r"\bwarp\w*\b[^?]*\bloom\b|\bloom\b[^?]*\bwarp\w*\b",
     "Warping a loom: the warp is the lengthwise threads, put on first and kept under tension. For a frame loom, tie "
     "the yarn at one end and wrap it back and forth around the top and bottom (or the notches or nails), evenly "
     "spaced and evenly tight, and tie off. A rigid heddle loom is warped with a warping peg: loops pulled through "
     "the heddle's slots, then wound onto the back beam with paper between. Strong, smooth yarn for warp."),
    (r"\b(?:make|build)\w*\b[^?]*\bframe loom\b|\bframe loom\b",
     "A simple frame loom: four pieces of wood (or an old picture frame) about 12 by 16 in, screwed square, with a row "
     "of small nails or notches every 1/4 in along the top and bottom. Warp it around the nails, weave the weft over "
     "and under with your fingers or a tapestry needle, and beat each row down with a fork. Wall hangings, mug rugs "
     "and small pieces."),
    (r"\brigid heddle\b",
     "A rigid heddle loom is a simple loom where one bar (the heddle) of slots and holes lifts and lowers alternate "
     "warp threads, making the shed for the weft to pass. Quick to warp, portable, good for scarves, towels and "
     "fabric up to its width. A good first floor-free loom before a multi-shaft one."),
    (r"\bweav\w*\b[^?]*\bon (?:a )?loom\b|\b(?:use|using) (?:a )?loom\b",
     "Weaving on a loom: with the warp on, open the shed (lift alternate threads with the heddle or a stick), pass the "
     "weft through on a shuttle, leaving it at a slight angle (so the edges don't pull in), close the shed and beat "
     "the row down. Change the shed and pass it back. Keep the edges (selvedges) straight by not pulling the weft "
     "tight at the turn. Start with plain weave."),
    (r"\bwillow basket\b|\bbasket\w*\b[^?]*\bwillow\b",
     "A willow basket: cut one-year willow rods in winter when the leaves are off, dry them for storage, then soak "
     "them a few days (a day per foot of rod) before weaving. Start a round base with a slath (crossed rods tied with "
     "weavers), weave out to size, then insert stakes, bend them up and weave the sides with randing or waling. Finish "
     "with a border of the stakes laid down. A bodkin and sharp knife help."),
    (r"\b(?:ret|retting)\b[^?]*\bflax\b|\bflax\b[^?]*\b(?:linen|ret\w*|process\w*|scutch\w*|break\w*)\b",
     "Flax to linen: pull the plants roots and all when the lower stems turn yellow. Ret them: lay them on grass for "
     "2 to 6 weeks (dew retting) turning them, or soak in water 1 to 2 weeks, until the fibers separate from the woody "
     "core. Dry them, then break (crush the stalks), scutch (scrape off the woody bits) and heckle (comb) them. The "
     "long fibers are line flax to spin wet; the short ones, tow. Water retting smells strongly: not in a drinking "
     "source."),
    (r"\bcast(?:ing)? on\b",
     "Casting on (the long-tail cast-on, the most used): leave a tail about three times the width you want, make a "
     "slip knot on the needle, then hold the tail over your thumb and the yarn over your index finger. Bring the "
     "needle up through the thumb loop, over and around the finger yarn, back through the thumb loop, and let the "
     "thumb loop drop; snug it. Repeat for each stitch. Keep them loose enough to slide."),
    (r"\bbraid\w*\b[^?]*\brugs?\b|\brugs?\b[^?]*\bbraid\w*\b",
     "A braided rug: cut wool or cotton fabric into strips 1 1/2 to 3 in wide, fold the raw edges in, and braid three "
     "strips into a long braid. Coil it flat into an oval or circle and lace or sew the coils together with strong "
     "thread from the back, keeping it flat (don't pull too tight, or it cups). Wool wears longest."),
    (r"\b(?:store|keep|storing)\b[^?]*\b(?:raw )?fleeces?\b|\b(?:raw )?fleeces?\b[^?]*\b(?:store|keep|moths?)\b",
     "Storing raw fleece: skirt it, make sure it's fully dry, and keep it in cloth or paper bags or cardboard boxes, "
     "never sealed plastic (it sweats and molds). Cool, dry, and off the floor. Moths love it: cedar or lavender, and "
     "check it often. Raw fleece is best washed within a year; the lanolin hardens and gets hard to scour."),
    (r"\bsell\w*\b[^?]*\b(?:wool|fleeces?|roving|yarn)\b",
     "Selling wool: raw fleeces sell best skirted, clean (sheep coated to keep hay out), and to hand spinners: fiber "
     "festivals, spinning guilds and online. Washed roving or yarn sells for more but is your time. Coarse wool sells "
     "to wool pools for little, or goes into garden mulch and felted goods. Label the breed, weight and staple "
     "length."),
)

LEATHER = (
    (r"\bsmok\w*\b[^?]*\b(?:hide|buckskin|brain[- ]?tan\w*)\b",
     "Smoking a brain-tanned hide: sew it into a tube or bag, hang it with its open end over a smoldering fire of "
     "rotten (punky) wood, with smoke and no flame, for about 30 minutes to an hour per side until it turns golden "
     "brown. The smoke keeps it soft after it gets wet. Watch it the whole time: a flame ruins it."),
    (r"\bbrain[- ]?tan\w*\b(?![^?]*\bsmok\w*\b)",
     "Brain tanning: flesh the hide, then scrape off the hair and the grain layer (wet-scrape on a beam, or dry-scrape "
     "a stretched rawhide). Soak it in a warm solution of the animal's brains (about one brain per hide, mashed into "
     "warm water) or egg yolks, wring it, and repeat until it's soaked through. Then soften it by stretching and "
     "working it constantly as it dries, and smoke it so it stays soft after getting wet. Gloves: deer brains can carry "
     "chronic wasting disease; don't use them from a CWD area or a sick animal (eggs work too)."),
    (r"\bflesh\w*\b[^?]*\b(?:hide|pelt|skin)s?\b",
     "Fleshing a hide: drape it over a fleshing beam (a smooth log or pipe leaned against your hip) flesh side up, "
     "and push a dull fleshing knife or drawknife away from you to scrape off every bit of fat, meat and membrane, "
     "working from the neck to the tail. Keep it damp. Anything left on rots or blocks the tan. Gloves."),
    (r"\bsalt\w*\b[^?]*\b(?:hide|pelt|skin)s?\b",
     "Salting a hide to keep it until tanning: flesh it first, lay it flat flesh side up, and rub in plenty of fine, "
     "non-iodized salt, about a pound per pound of hide, to every edge. Fold it flesh to flesh, let it drain on a "
     "slope for a day, resalt, and let it dry somewhere cool and shaded. Salted dry, it keeps for months."),
    (r"\b(?:make|making)\b[^?]*\brawhide\b|\brawhide\b[^?]*\b(?:make|made)\b",
     "Rawhide: flesh the hide and take the hair off (scrape it, or soak it in wood-ash water or lime a few days until "
     "it slips), lace it into a frame or stake it out taut, and let it dry hard. That's it: untanned and stiff, it's "
     "for drum heads, lacing, chair seats and bindings; soaked, it softens to shape and shrinks tight as it dries."),
    (r"\brawhide\b[^?]*\bleather\b|\bleather\b[^?]*\brawhide\b",
     "Rawhide is skin that's only cleaned and dried: hard, stiff, and it rots if it stays wet. Leather has been tanned "
     "(with bark tannins, brains and smoke, or chemicals), which changes the fibres so it stays flexible and resists "
     "rot. Rawhide shrinks tight when it dries, which is why it's used for lashing."),
    (r"\bsoft\w*\b[^?]*\b(?:tanned )?(?:hide|pelt|skin|leather)\b|\bbreak\w*\b[^?]*\bhide\b",
     "Softening a tanned hide: work it constantly while it dries from damp: pull it over the edge of a board or a "
     "steel cable, stretch it in every direction, and rub it, for hours, until it's dry and soft. If it dries stiff, "
     "dampen it and work it again. A little oil (neatsfoot) helps a bark-tanned hide."),
    (r"\btan\w*\b[^?]*\b(?:cow ?hide|cattle hide|steer hide|cowhide)\b",
     "Tanning a cowhide: it's big and heavy, so a tanning kit (alum or a commercial tan) or bark tanning. Salt it right "
     "after skinning, flesh it on a beam, soak it in the tanning solution in a big plastic tub for the days the kit "
     "says, stirring daily, then rinse, oil the flesh side, and work it soft as it dries. A hair-on hide makes a rug; "
     "many people send a cowhide to a tannery."),
    (r"\btan\w*\b[^?]*\bsheep ?skins?\b|\bsheep ?skins?\b[^?]*\btan\w*\b",
     "Tanning a sheepskin with the wool on: salt it soon after skinning, then wash it in cool water with a wool "
     "detergent, flesh it, and soak it in an alum and salt or commercial tanning solution for several days. Rinse, "
     "oil the skin side, then stretch and work it soft as it dries; card or brush the wool. Hot water felts the wool."),
    (r"\bbuckskin\b",
     "Buckskin is a brain-tanned (or egg-tanned) and smoked deer hide with the hair and the grain layer scraped off: "
     "soft, breathable and washable. The steps: flesh, dehair and scrape the grain, soak in brains, wring, soften by "
     "working until dry, then smoke. It takes a long day or two per hide."),
    (r"\bsew\w*\b[^?]*\bleather\b|\bsaddle stitch\w*\b|\bleather\b[^?]*\bstitch\w*\b",
     "Sewing leather by hand (the saddle stitch): mark a line, punch the holes with stitching chisels or an awl, then "
     "use one waxed thread with a blunt harness needle on each end. Pass both needles through each hole from opposite "
     "sides, pulling them snug each time, and backstitch two holes at the end. It's stronger than a machine stitch, "
     "because one broken thread won't unravel the seam."),
    (r"\bthread\b[^?]*\bleather\b|\bleather\b[^?]*\bthread\b",
     "Thread for leather: waxed polyester thread (strong and rot-proof) or waxed linen (traditional, a bit softer), "
     "0.8 to 1 mm for wallets and small goods, 1 to 1.2 mm for belts, sheaths and bags. Artificial sinew works for "
     "rougher work. Never cotton: it rots."),
    (r"\b(?:punch\w*|make)\b[^?]*\bholes?\b[^?]*\bleather\b",
     "Punching holes in leather: stitching chisels (diamond prongs) struck with a mallet on a poly or rubber board for "
     "stitch holes in a straight row, a rotary punch for belt holes and small work, a drive punch for larger ones, "
     "or an awl. Mark the stitch line with a wing divider first, about 1/8 to 3/16 inch from the edge."),
    (r"\bcut\w*\b[^?]*\bleather\b",
     "Cutting leather: a very sharp utility knife or round knife against a steel straightedge on a cutting mat, in "
     "several light passes rather than one hard one; a strap cutter for belts and straps; heavy shears only for thin "
     "leather. Trace your pattern on the grain (top) side, and keep the knife stropped."),
    (r"\bdy\w*\b[^?]*\bleather\b|\bleather dye\b",
     "Dyeing leather: only vegetable-tanned leather takes dye well. Clean it with a deglazer, dampen it slightly, "
     "then apply spirit or water-based dye with a wool dauber or sponge in circles, several thin coats for even "
     "color. Let it dry, buff it, then seal it with a top coat (Resolene or wax). Gloves and air."),
    (r"\bedges?\b[^?]*\bleather\b|\bleather\b[^?]*\bedges?\b|\bburnish\w*\b",
     "Finishing leather edges: bevel the corners with an edge beveler, sand them smooth, dampen the edge (or add gum "
     "tragacanth or beeswax), and burnish it hard with a wooden slicker or canvas until it's glassy. Dye before or "
     "after, then wax."),
    (r"\bknife sheath\b|\bsheath\b[^?]*\b(?:make|knife)\b",
     "Making a knife sheath: 7 to 9 oz vegetable-tanned leather. Trace the knife with room for the stitching and a "
     "welt (a strip along the edge so the blade can't cut the stitches), cut it out, glue the welt in, punch and "
     "saddle-stitch, then wet-mold it around the knife (wrapped in plastic) and let it dry. Dye, finish and add a "
     "belt loop."),
    (r"\bmoccasins?\b",
     "Making moccasins: trace your foot on paper for a pattern (a one-piece wraparound pattern is simplest, or a "
     "sole with a vamp on top), cut it from soft buckskin or 3 to 4 oz leather, and sew it inside out with a "
     "whipstitch or a running stitch in sinew or waxed thread, then turn it right side out. Add a thicker sole "
     "for outdoor wear."),
    (r"\b(?:fix|repair)\w*\b[^?]*\b(?:tear|rip|hole)\b[^?]*\bleather\b|\bleather\b[^?]*\b(?:tear|rip)\b",
     "Fixing a tear in leather: trim loose fibres, glue a thin backing patch of leather or canvas inside with contact "
     "cement, press the torn edges together onto it, and stitch if it carries load. For a surface scuff or small "
     "tear on upholstery, a flexible leather filler and color-matched dye."),
    (r"\bstretch\w*\b[^?]*\bleather\b|\bleather\b[^?]*\bstretch\w*\b",
     "Stretching leather (shoes, a belt, a tight strap): dampen it with water or a leather stretch spray, then wear "
     "it or fit it over a stretcher until it dries in shape. Gentle and slow: too much water and heat cracks it. "
     "Condition it after."),
    (r"\b(?:best|what)\b[^?]*\bleather\b[^?]*\bwallet\b|\bwallet\b[^?]*\bleather\b",
     "Leather for a wallet: 2 to 4 oz (about 1 to 1.6 mm), vegetable-tanned if you'll tool or dye it, or chrome-tanned "
     "or a firm goatskin for something soft and thin. Thinner leather keeps it from getting bulky with the layers."),
    (r"\bveg(?:etable|gie)?[- ]tan\w*\b",
     "Vegetable-tanned leather is tanned slowly with plant tannins (oak, chestnut, mimosa bark): firm, takes tooling, "
     "molding, dye and burnishing, and darkens beautifully with age. Chrome-tanned is softer, more water-resistant and "
     "cheaper, for garments and upholstery, but can't be tooled or wet-molded."),
    (r"\bsinew\b",
     "Making sinew thread: take the long back strap tendons (along the spine) or leg tendons from a deer, scrape them "
     "clean, dry them hard, then pound them gently until they split into fibres. Peel off thin strands, wet them in "
     "your mouth or water, and twist them into thread. Sinew shrinks and glues itself as it dries."),
    (r"\bglue\b[^?]*\b(?:hide|hides|skin)\b|\bhide glue\b",
     "Hide glue: simmer hide scraps or rawhide (fleshed and dehaired) in water just below boiling for hours until it "
     "dissolves, strain it, and let it gel; dry it into flakes to keep. Warm it in a double boiler to use. It's "
     "strong, sands well, and comes apart with heat and steam."),
    (r"\bleather (?:pouch|bag)\b|\b(?:pouch|bag)\b[^?]*\bleather\b",
     "A leather pouch: cut a circle of soft leather, punch holes every inch around the edge, and run a leather lace "
     "through them for a drawstring. Or a flap pouch: one piece folded with a flap, saddle-stitched along the sides, "
     "and a button or toggle."),
    (r"\bsaddle\b[^?]*\b(?:care|clean\w*|condition\w*|oil\w*)\b|\b(?:care|clean\w*|condition\w*|oil\w*)\b[^?]*\bsaddle\b",
     "Caring for a leather saddle: wipe off dirt and sweat after riding, clean it with glycerin saddle soap and a "
     "barely damp sponge, let it dry away from heat, then condition it lightly (neatsfoot oil or a conditioner) a few "
     "times a year, more on new or dry leather. Store it covered on a saddle rack in a dry, ventilated room."),
    (r"\bstor\w*\b[^?]*\b(?:hide|pelt|skin|fur)s?\b",
     "Storing a hide: raw, salt it well and keep it dry and cool, or freeze it rolled in a bag. Tanned, roll it hair "
     "in (never fold), in a breathable cloth bag, somewhere cool and dry, with cedar against moths. Check it yearly."),
    (r"\bcard\w*\b[^?]*\bwool\b",
     "Carding wool: wash it first. With hand cards, put a thin layer of locks on one card's teeth, then brush lightly "
     "across it with the other card, the handles in opposite directions, several times until the fibres lie parallel "
     "and airy; then roll it off into a rolag for spinning. A drum carder does more at once."),
)

RULES = (
    # annealing (a metalwork sweep, 2026-12-11: it went to the model), first
    (r"\banneal\w*\b",
     "Annealing makes steel (or copper, brass) as soft as it can be, to file, drill, bend or work it easily, and "
     "takes away the stress of forging. For carbon steel: heat it evenly to non-magnetic (a magnet stops sticking, "
     "a bright red) and let it cool as slowly as you can, buried in wood ash, vermiculite or dry sand, or in a "
     "forge left to die overnight. Copper and brass are the opposite: heat and quench, and they're soft."),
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
    # sweep 603: working out materials' cost for one piece (it went to the model)
    (r"\b(?:figure|work out|calculate|add up|know)\b[^?]*\b(?:cost of (?:my |the )?materials?|material costs?|materials? cost)\b",
     "Materials' cost for one piece: list everything that goes into it. Wood by the board foot (thickness in inches x "
     "width x length in feet / 12, times the price a board foot), plus about 20 to 30% for waste and defects; glue, "
     "screws and hardware by what the piece uses; finish and sandpaper by the share of a can or pack one piece takes "
     "(a quart that finishes 10 boards is a tenth each). Add packaging if you ship. Write it on the piece's card and "
     "update it when prices change; it's the first line of the price, before your hours and the shop's share."),
    # woodworking-type work only: food, soap and a quilt have their own (the review)
    (r"^(?!.*\b(?:quilts?|jam|jelly|bread|soap|candles?|eggs?|honey)\b).*\bprice\b[^?]*\b(?:woodwork\w*|wood ?work|crafts?|"
     r"furniture|carvings?|pottery|turnings?|wooden \w+|cutting boards?|boards?|bowls?|spoons?|cups?|mugs?|knives?)\b|"
     r"^(?!.*\b(?:quilts?|jam|jelly|bread|soap|candles?|eggs?|honey|tax|fees?|shipping)\b).*\b(?:charge|ask) for (?:a |my |our )?"
     r"(?:hand ?carved |handmade |wooden |turned )?(?:spoons?|bowls?|cutting boards?|boards?|cups?|mugs?|knives?|carvings?)\b"  # sweep 441
     r"|^(?!.*\b(?:quilts?|jam|jelly|bread|soap|candles?|eggs?|honey|tax|fees?|shipping)\b).*\b(?:charge|ask) for (?:a |my |our |the )?"
     r"custom (?:tables?|benches?|desks?|cabinets?|shel(?:f|ves)|furniture|pieces?|orders?|builds?)\b"
     r"|\bcharge\b[^?]*\b(?:per hour|an hour|by the hour|hourly)\b[^?]*\b(?:woodwork\w*|carpentry|furniture|crafts?|custom work)\b",  # sweep 603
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
    (r"\bneed\w*\b[^?]*\bforge\b|\bforge\b[^?]*\b(?:need|build|make|made|parts|for)\b|\b(?:build|make)\w*\b[^?]*\bforge\b",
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


# Mending and making (a mending sweep, 2026-12-11: 31 of 40 went to the model), checked first, each as narrow as its
# route; safety in the answer (lye's)
MEND_TWO = (  # a sewing and mending sweep, 2026-12-13: the questions a mending basket raises that the rows missed;
    # a bird feeder (a mixed sweep, 2026-12-14); a fleece washed, a bow saw and a shelf made (a third); a bench (a fourth);
    # a chicken tractor (a fifth)
    # a thirty-ninth mixed sweep, 2026-12-15: needlework, soap, candles, carving and felting troubles
    # a seventy-second mixed sweep, 2026-12-15: clothes, boots and mending said as they are
    # an eightieth mixed day (2026-12-15): wool and fiber, said as they are
    (r"\b(?:fleece|wool|roving)\b[^?]*\b(?:full of|has|covered in|lots of) (?:hay|straw|seeds?|burrs?|vm|vegetable matter|chaff|stickers)\b",
     "Hay and seeds in a fleece (vegetable matter): pick out the worst by hand while skirting, before washing, "
     "since washing won't take it out. Shake the fleece over a slatted or wire skirting table: a lot falls out "
     "when it's dry. After washing, combing or a flick carder on the locks gets out more than carding does. "
     "Badly matted, seedy parts go to mulch. Next year, feed hay low, from a feeder that keeps it off their "
     "backs, and a sheep coat keeps a fleece clean."),
    (r"^(?![^?]*\b(?:sweaters?|socks?|hats?|mittens?|blankets?|scarf|scarves|shirts?)\b)[^?]*?\b(?:fleece|wool|roving|locks)\b[^?]*\bfelted\b",
     "A fleece that felted in the wash was agitated or shocked: moved around, hit by a sudden change in water "
     "temperature, or wrung while wet, warm and soapy. Badly felted wool can't be undone; lightly felted locks "
     "can sometimes be teased apart and flicked or carded open, and the rest makes felt, stuffing or mulch. "
     "Next time wash in mesh bags, lower it in and leave it still, keep every soak and rinse at the same heat "
     "(about 140 F), lift it out instead of pouring water over it, and press it, never wring."),
    (r"\b(?:wool|fleece|locks)\b[^?]*\b(?:greasy|sticky|still (?:greasy|oily|waxy)|gummy|tacky)\b",
     "Wool still greasy or sticky after washing: the water cooled too much (lanolin melts out only in hot "
     "water, about 140 F, and sets back on the wool as it cools), there wasn't enough soap or scour, or the "
     "batch was too big. Wash it again in hot water with more soap and a smaller batch, and lift it out before "
     "the water cools. Fine wools like Merino carry the most grease and often need three washes. A little left "
     "in is fine for spinning."),
    (r"\bsecond cuts?\b",
     "Second cuts are short bits made when the shearer goes over the same spot twice, and they make little "
     "lumps in the yarn. Shake the fleece out on a skirting table, cut side up, and many fall out; pick out the"
     " rest, and comb rather than card if there are a lot. To avoid them, the shearer makes each blow once, "
     "close to the skin, and never goes back over it."),
    (r"\b(?:fleece|wool|locks?)\b[^?]*\b(?:has a break|break in it|is tender|snaps|breaks when (?:i )?pull\w*)\b",
     "A break in a fleece is a weak spot in every lock at the same place, left by stress, illness, poor feed or"
     " lambing months earlier: tug a lock at both ends and it snaps there. It can still be used: pull the locks"
     " apart at the break and spin the longer pieces, or card it for soft woolen yarn or felt, but it won't "
     "make strong smooth yarn. Steady feed and health all year prevent it."),
    (r"\byarn\b[^?]*\b(?:keeps? )?(?:breaking|breaks|snapping|drifts? apart|pulls? apart)\b",
     "Yarn breaking while spinning: too little twist for its thickness, the wheel pulling it on too hard, or "
     "drafting thinner than the fiber can hold. Ease the brake or tension until it pulls on gently, treadle a "
     "little faster or draft slower so more twist goes in before it winds on, and keep the yarn from thinning "
     "out. When it breaks, lay the fluffy end over the fiber in your hand and let the twist run in to join "
     "them."),
    (r"\bspinning wheel\b[^?]*\b(?:squeak\w*|creak\w*|noisy|clunk\w*|knock\w*)\b",
     "A squeaking spinning wheel needs oil where things turn: a drop of light machine oil, or the oil its maker"
     " gives, on the axle and crank, the footman's joints, the treadle hinges and the flyer's bearings, every "
     "spinning session. Wipe off the extra so it doesn't reach the yarn. A knock or clunk can be a loose joint "
     "or fitting: tighten it."),
    (r"\bdrive band\b[^?]*\b(?:slip\w*|loose|keeps? (?:coming|falling|jumping) off)\b",
     "A drive band slipping is too loose: tighten the tension (the knob or the mother-of-all) a little at a "
     "time, since too tight makes treadling hard. A stretched cotton band can be retied shorter, and a worn one"
     " replaced. A band that keeps jumping off may be twisted, or the wheel and whorl out of line: check the "
     "drive wheel runs true."),
    (r"\byarn\b[^?]*\b(?:overspun|over-spun|too much twist|kinky|kinking)\b|\boverspun\b",
     "Overspun yarn kinks back on itself: too much twist for how fast you're drafting. Treadle slower or draft "
     "faster, move the band to a bigger whorl (a slower ratio), or add a little take-up so it winds on sooner. "
     "Already spun, plying it the other way uses up much of the extra twist, and setting it (soaking it and "
     "hanging it to dry with a light weight) calms it."),
    (r"^(?![^?]*\b(?:pattern|needles?|hook)\b)[^?]*?\byarn\b[^?]*\b(?:too thick|lumpy|uneven|bumpy|slubby)\b",
     "Thick, lumpy yarn is normal when you're learning, and practice evens it out. Draft a smaller amount of "
     "fiber at a time and pull it out evenly before the twist reaches it; well-carded or combed fiber, split "
     "into thin strips and pulled out a little first (predrafted), makes it easier. Treadle slowly and "
     "steadily. Lumpy yarn still knits up fine, and some spinners make it on purpose."),
    (r"^(?![^?]*\b(?:shirts?|clothes|whites|jeans|laundry|towels?)\b)[^?]*?\bdye\w*\b[^?]*\b(?:bled|bleeds|bleeding|ran|runs|washed out)\b",
     "Dye bleeding in the wash wasn't fully set or wasn't rinsed out. With acid dyes on wool, the dye bath "
     "should be nearly clear before you finish (add a splash more vinegar and hold the heat longer if it "
     "isn't); then let it cool in the pot and rinse in water of the same temperature until it runs clear. "
     "Natural dyes need a mordant to stay. To save a bled skein, simmer it again in water with a little vinegar"
     " for 30 minutes, then cool and rinse. Wash dyed wool cool, on its own, with a wool wash."),
    (r"\b(?:wool|yarn|fleece|roving|fib(?:er|re))\b[^?]*\b(?:won'?t|doesn'?t|didn'?t|not) (?:take|taking|absorb\w*|hold\w*) (?:the )?(?:dye|colou?r)\b",
     "Wool that won't take dye: usually grease or soap left in it (scour it again in hot water), not enough "
     "acid (vinegar or citric acid) in the bath for acid dyes, or water that never got hot enough, which needs "
     "to be near a simmer (about 185 F). Cotton and other plant fibers won't take acid dyes at all, and natural"
     " dyes need a mordant first, alum being the usual one."),
    (r"\b(?:alpaca|llama)\b[^?]*\b(?:fleece|fiber|wool)\b[^?]*\b(?:dusty|dirty|sandy|full of dirt)\b",
     "Alpaca fleece is dusty because alpacas roll in dirt. Shake it out well over a screen or skirting table "
     "before washing: much falls out dry. Alpaca has little grease, so it washes in warm rather than hot water "
     "with a gentle soap, two or three soaks without agitating it; or spin it unwashed after a good shake and "
     "wash the yarn. Fewer bare dirt patches in their pen keep the next fleece cleaner."),
    (r"\broving\b[^?]*\b(?:compacted|squashed|packed|hard to draft|won'?t draft)\b",
     "Compacted roving: hold it at each end and give it a gentle snap and shake, or split it lengthwise into "
     "thin strips and pull each out a little longer (predraft) so the fibers slide apart. A few hours in the "
     "open air lets it fluff up, and steam held over it helps. Roving that has actually felted won't open: card"
     " it again."),
    (r"\b(?:drum )?carders?\b[^?]*\b(?:clogged|jammed|packed|full|stuck|wrapped)\b",
     "A clogged carder: pull the fiber off with the doffer or a stiff brush, then clean the teeth with a "
     "flicker or carding brush, brushing the way the teeth lean. Feed fiber in thin, open bits (tease the locks"
     " first), not too much at once, and keep second cuts and hay out; packed fiber wraps the small drum. Keep "
     "the carding cloth dry and never oil the teeth."),
    (r"\b(?:drop )?spindle\b[^?]*\b(?:keeps? )?(?:falling|drops|dropping|falls|wobbl\w*)\b",
     "A drop spindle falling means the yarn parted from too little twist: give it more spin before letting the "
     "twist travel up, draft a little thicker, and try park and draft (spin it, catch it between your knees, "
     "draft, then let it go) until it's easier. One that wobbles needs its whorl straight and the leader tied "
     "snug at the hook. Practice over a bed or a rug."),
    (r"\b(?:skein|hank)s?\b[^?]*\b(?:tangled|knotted|a mess|snarled)\b",
     "A tangled skein: don't pull on the knot. Put it back over a swift, the back of a chair or your knees, "
     "find the ends and the ties, and work from a loose end, passing the ball through the loops rather than "
     "pulling yarn through them. Wind it into a ball slowly. Next time, tie each skein loosely in 3 or 4 places"
     " with a figure eight before washing or dyeing it."),
    (r"\blanolin\b[^?]*\b(?:hands?|skin|fingers|all over)\b",
     "Lanolin on your hands is harmless for most people and good for the skin; it's why shearers' hands are "
     "soft. Hot water and dish soap take it off; wash before touching clean wool. Gloves while skirting raw "
     "fleece keep the dirt and dung off too. A rash or itch from it means a wool-fat allergy: wear gloves."),
    (r"\bcotted\b|\b(?:fleece|wool)\b[^?]*\bmatted (?:on|near) the (?:sheep|skin)\b",
     "A cotted fleece felted on the sheep, matted near the skin from grease, rain and rubbing, or poor health. "
     "Lightly cotted locks can be teased open by hand and flicked or carded; a badly cotted fleece won't open "
     "and is best for felting, rugs or mulch. Shearing on time, and a coat for fine-wooled sheep, prevent it."),
    (r"\bseams?\b[^?]*\b(?:is |are )?(?:coming apart|coming undone|split\w*|ripp\w*|open\w* up|unravel\w*)\b",
     "A seam coming apart: turn the garment inside out, pin the seam back along its old stitch line, and sew "
     "over it by machine or with a backstitch by hand, starting about 1/2 in into the good stitching on each "
     "end so it locks. Use thread that matches the fabric's weight (heavy-duty for jeans and canvas). A seam "
     "that splits again in the same spot is under strain: stitch it twice, or zigzag the raw edge too."),
    (r"\b(?:work |rubber |muck )?boots?\b[^?]*\b(?:smell\w*|stink\w*|reek\w*)\b|\bsmelly (?:work )?boots\b",
     "Smelly boots: they need to dry out fully between wearings. Pull the insoles and let both dry, stuffed "
     "with newspaper or by a boot dryer (not on a stove or heater, which cracks leather). Sprinkle baking soda "
     "inside overnight, or spray with rubbing alcohol or a vinegar mix, and wear wool socks, which hold less "
     "smell. Replace insoles when they're worn. Rotate two pairs if you can."),
    (r"\b(?:wool )?(?:socks?|sweaters?|mittens?|hats?)\b[^?]*\b(?:is |are )?felting\b",
     "Wool felting: heat, agitation and soap together lock the fibers. Wash wool by hand in cool water with a "
     "wool wash, squeeze (don't wring or rub), and dry flat; or use the wool cycle cold and never the dryer. "
     "Felting can't be undone, but a little shrinking can sometimes be eased: soak it in lukewarm water with "
     "hair conditioner, gently stretch it, and dry flat. Wool socks wear-felt at the heel too: darn them early."),
    (r"\b(?:snap|press stud|popper)s?\b[^?]*\b(?:came off|fell off|pulled out|broke|won'?t (?:snap|close|stay))\b",
     "A snap that came off: sew-on snaps go back with doubled thread, four or five stitches through each hole. "
     "Pronged or rivet snaps (on jeans, jackets and workwear) need a new snap set and a snap setter or snap "
     "pliers; reinforce the spot with a small patch of fabric inside first, since the old hole tore. A snap "
     "that won't close: squeeze the socket half slightly with pliers so it grips."),
    (r"\bpatch(?:es)?\b[^?]*\b(?:is |are )?(?:peeling|coming off|falling off|lifting)\b",
     "A patch peeling off: iron-on patches lift with washing. Sew it down: a whip stitch or a tight zigzag all "
     "around the edge, or a running stitch just inside it. For an iron-on that's mostly stuck, re-press it with"
     " a hot iron through a cloth for 30 seconds, then stitch the edge anyway. Wash patched clothes inside out "
     "on cool."),
    (r"\b(?:shoe ?laces?|boot ?laces?|laces?)\b[^?]*\b(?:broke|snapped|busted|frayed)\b",
     "A broken shoelace: tie the two pieces together with a square knot below the bottom eyelet, or skip the "
     "top eyelets for today. Paracord makes a tough boot lace: cut it to length and melt the ends with a "
     "lighter so they don't fray. Frayed lace tips (aglets) can be redone with tape wrapped tight or a bit of "
     "glue twisted to a point."),
    (r"^(?![^?]*\b(?:skin|arm|hand|finger|vein|syringe|shot|iv|injection)\b)[^?]*\bneedle\b[^?]*\b(?:keeps? )?(?:break\w*|snap\w*|broke)\b",
     "A sewing machine needle that keeps breaking: the right size and type for the fabric (a fine needle on denim or "
     "many layers snaps; use 90/14 to 110/18 and a denim or jeans needle), the needle pushed fully up with the flat "
     "side to the back, never pulling the fabric through (let the feed dogs move it), the presser foot screwed tight "
     "and straight, and slowing down over thick seams and pins. Pull pins before the needle reaches them. Wear eye "
     "protection if pieces keep flying."),
    (r"^(?![^?]*\bembroider\w*)[^?]*\b(?:fabric|seam|stitch\w*|material|cloth)\b[^?]*\bpucker\w*\b",
     "Fabric puckering along a seam: loosen the top tension a little, use a new fine needle (70/10 or 80/12) for "
     "light fabric, a slightly longer stitch, thread no heavier than the fabric needs, and let the feed dogs pull the "
     "fabric instead of pushing or pulling it yourself. On slippery or thin fabric, sew over tissue paper or a tear-"
     "away stabilizer and tear it off after. Press the seam flat with steam: small puckers often press out."),
    (r"\bseams?\b[^?]*\b(?:wavy|stretch\w*(?: out)?|rippl\w*)\b",
     "A wavy seam usually means the fabric stretched as it was sewn, most often on knits or on the bias. Lighten the "
     "presser foot pressure if your machine has a dial, use a walking foot, a ballpoint needle and a slightly longer "
     "stitch, don't pull the fabric through, and on knits use a narrow zigzag or stretch stitch. Steam pressing can "
     "shrink a wave back; stay-stitching or a strip of tape in the seam stops it next time."),
    (r"\b(?:knitting|knit|cast[- ]on)\b[^?]*\b(?:too tight|tight)\b",
     "Knitting that's too tight: knit on the thick part of the needle shaft, not the tips, and slide each new stitch "
     "back onto the full needle before the next; relax your grip on the yarn so it flows; and if your fabric is still "
     "stiff, go up a needle size or two. For a cast-on that's too tight, cast on over two needles held together or "
     "with a needle a size bigger. Check gauge with a swatch before a fitted project."),
    (r"\bdropped (?:a |my )?stitch\w*\b|\bstitch\w* (?:fell|slipped) off\b",
     "A dropped stitch in knitting: catch the loop with a safety pin or locking marker straight away so it doesn't "
     "run. To ladder it back up, use a crochet hook from the front: put the hook through the loop, catch the "
     "horizontal bar above it, pull the bar through, and repeat up each rung until you reach the needle, then put the "
     "stitch back on untwisted. On purl rows, turn the work and do it from the knit side."),
    (r"\byarn\b[^?]*\bsplit\w*\b",
     "Yarn that keeps splitting: use needles or a hook with blunter, rounder tips (sharp lace tips split loosely plied"
     " yarn), knit a little slower and keep the tip under the whole strand, and loosen your tension so you aren't "
     "stabbing into tight stitches. Some yarns (loosely plied cotton, single-ply) split more than others; a smooth, "
     "tightly plied yarn is easier while you learn."),
    (r"\b(?:scarf|knitting|knitted|stockinette)\b[^?]*\b(?:curl\w*|roll\w*)\b",
     "A knitted scarf curling is stockinette doing what it does: knit on one side and purl on the other always rolls. "
     "Blocking helps only a little. The real fix is an edge that lies flat: three to five stitches of garter (knit "
     "every row) or seed stitch along each side and at both ends, or knit the whole scarf in garter, rib or seed "
     "stitch. On a finished one, pick up and knit a garter border, or sew a backing ribbon."),
    (r"\bcrochet\w*\b[^?]*\b(?:curv\w*|curl\w*|cupp\w*|ruffl\w*|wavy|rippl\w*)\b",
     "Crochet curving or cupping usually means the stitch count is changing: count each row (the turning chain counts "
     "as a stitch in some patterns and not in others; follow yours), and check you're working into the last stitch and"
     " not the turning chain. A round piece that cups needs more increases; one that ruffles has too many. Tight "
     "chains pull the bottom in: chain with a bigger hook. Blocking flattens what's left."),
    (r"\bquilt\w*\b[^?]*\b(?:corners?|points?|seams?)\b[^?]*\b(?:don'?t|do not|aren'?t|won'?t) (?:match|line up|meet)\b",
     "Quilt corners that don't meet: an exact quarter-inch seam (a quarter-inch foot or a strip of tape on the bed as "
     "a guide; sew a test and measure), cutting accurately with a rotary cutter and a ruler, pressing seams in "
     "opposite directions so they nest, and pinning right at each seam where they should meet. Sew slowly over those "
     "points. Square up blocks to size before joining them."),
    (r"\b(?:fabric|cloth|seam allowances?|material|hem)\b[^?]*\bfray\w*\b",
     "Fabric fraying at the cut edges: finish them before or right after sewing, with a zigzag or overcast stitch over"
     " the edge, pinking shears, a serger, a French seam for light fabric, or a narrow double-turned hem. A fabric "
     "glue or seam sealant stops a small spot. Prewash fabric that frays badly with the edges zigzagged first."),
    (r"\bsoap\b[^?]*\b(?:white (?:powder|film|coat\w*|stuff|layer)|soda ash)\b",
     "White powder on top of soap is soda ash: lye meeting air before the soap set. It's harmless. Steam it off with a"
     " clothes steamer, plane it off, or wash the bar under hot water. To stop it, spray the fresh top with rubbing "
     "alcohol, cover the mold, soap at a slightly warmer temperature, or use a little less water. Gloves for handling "
     "fresh bars."),
    (r"\bcandle\w*\b[^?]*\b(?:sinkholes?|holes?|sunk|sinking|craters?|cracks?)\b",
     "Sinkholes in a homemade candle come from wax shrinking as it cools. Poke a couple of holes near the wick while "
     "it's still soft and do a second pour of the same wax a few degrees hotter to fill them, warm the jars or mold "
     "before pouring, pour at the temperature the wax maker gives, and let it cool slowly away from drafts."),
    (r"\bcandle\b[^?]*\b(?:won'?t|doesn'?t|will not|keeps?) (?:stay lit|stay burning|going out|stay on)\b|\bcandle\b[^?]*\bkeeps? (?:going out|drowning)\b|\bcandle\b[^?]*\bwick\b[^?]*\b(?:is )?too (?:small|thin|short)\b",
     "A candle that won't stay lit usually has a wick too small for the wax, so it drowns in its own pool: trim the "
     "wick to a quarter inch, pour off a little of the melted wax, and for homemade candles go up a wick size. A wick "
     "that's curled under, damp, or primed poorly also goes out. Never leave a burning candle unattended."),
    (r"\b(?:carv\w*|whittl\w*)\b[^?]*\b(?:split|crack\w*)\b",  # a spoon's crack is the woodturning sweep's row
     "A carving splitting: green wood cracks as it dries, usually from the ends and the pith. Cut blanks so the pith "
     "(the center of the log) is removed, seal the end grain with wax, glue or paint while it's being worked, dry "
     "roughed-out pieces slowly in a paper bag, and carve thin walls evenly. A small crack can be filled with wood "
     "glue and sawdust or a butterfly key. Cut away from yourself and wear a carving glove."),
    (r"^(?![^?]*\b(?:soil|garden|yard|ground|dirt|lawn|beds?|field)\b)[^?]*\bclay\b[^?]*\b(?:too )?(?:sticky|wet|mushy|soft)\b",
     "Clay that's too sticky is too wet. Wedge it on a dry plaster bat, canvas or bare wood board, or spread it out to"
     " dry a little in the air, turning it, until it no longer sticks to your hands, then wedge again to even it out. "
     "Keep throwing water to a minimum and sponge off the slurry. Dust from dry clay is harmful to breathe: clean with"
     " a wet sponge, never by sweeping."),
    (r"\b(?:felt|wool|roving)\b[^?]*\b(?:won'?t|isn'?t|doesn'?t|not) (?:felt\w*|shrink\w*|matt?\w*)\b",
     "Wool that won't felt: check it's animal fiber (superwash wool and acrylic never felt), and give it the three "
     "things felting needs: hot water, soap, and lots of agitation. For wet felting, rub longer and harder, then roll "
     "and throw it; for a knitted piece, a hot wash with jeans or a tennis ball in a top-loader. Light-colored wool "
     "sometimes takes longer."),
    (r"\bpaint\w*\b[^?]*\b(?:crack\w*|crackl\w*|craz\w*)\b",
     "Paint cracking as it dries usually means it went on too thick, over a coat that wasn't dry, or over a glossy or "
     "dusty surface. Sand the cracked area smooth, wipe the dust off, prime, and paint thin coats with full drying "
     "time between them. For acrylic on canvas, avoid very thick layers or add a medium; for walls, check the humidity"
     " and temperature on the can. Wear a mask while sanding old paint (lead in homes before 1978)."),
    (r"\bembroider\w*\b[^?]*\bpucker\w*\b|\bpucker\w*\b[^?]*\bembroider\w*\b",
     "Embroidery puckering: keep the fabric drum-tight in the hoop (re-tighten as you go), don't pull stitches tight, "
     "use a stabilizer behind thin or stretchy fabric, and don't carry thread far across the back. On a finished "
     "piece, dampen it and press it face down on a towel; most small puckers relax."),
    (r"\b(?:make|build|making|building)\b[^?]*\bchicken tractors?\b",
     "A chicken tractor (a bottomless pen you move each day to fresh grass): a frame about 10 ft by 6 ft for 4 to 6 "
     "hens or up to about 12 broilers, of 2x3s or 2x4s (or PVC for a light one), 2 to 3 ft tall, covered in hardware "
     "cloth (chicken wire keeps chickens in but doesn't keep raccoons out), with a roofed, shaded end holding a roost "
     "and a nest box, and a door to get at them. Wheels on one end and handles on the other so one person can move "
     "it. Move it daily before the grass is scratched bare, and on uneven ground check the edges so nothing digs "
     "under. Light enough to move means it can blow over: stake it in wind."),
    (r"\b(?:make|build|making|building)\b[^?]*\b(?:simple |wooden |garden |outdoor |porch |2x4 )?bench\b(?![^?]*\b(?:grinder|vise|vice|top|press|course)\b)(?!\s*(?:grinder|vise|vice|top|press))",
     "A simple bench from 2x lumber: a seat of two 2x6 boards about 4 ft long, and two legs at each end of 2x4 "
     "about 17 in (seat height about 18 in), each pair joined by a 2x4 crosspiece under the seat and another near "
     "the floor. Glue and screw (3 in exterior screws, two at each joint, holes pre-drilled near ends so they don't "
     "split), keep it square, and add a long stretcher between the two lower crosspieces so it doesn't rack. Cedar "
     "or treated lumber outside, a coat of oil or stain, and the edges sanded so nobody gets a splinter."),
    (r"\b(?:clean|wash|scour)\w*\b[^?]*\b(?:fleece|raw wool)\b",
     "Washing a raw fleece: skirt it first (pull off the dung tags, the matted edges and the worst of the hay). Then "
     "small batches in mesh bags in very hot water, about 140 F, with plenty of dish soap or a wool scour, soaked 20 "
     "minutes without moving it (agitation felts it). Lift it out, refill with water at the same heat, and soak again; "
     "two washes and two rinses, the temperature never dropping suddenly. Press the water out, never wring, and dry it "
     "spread on a screen out of direct sun."),
    (r"\b(?:make|build|making)\b[^?]*\bbow ?saw\b",
     "Making a bow saw (a frame saw): two uprights about 2 ft long and a crossbar, from straight-grained hardwood "
     "like ash or oak, the crossbar fitted loosely into a shallow mortise in each upright. The blade (a store-bought "
     "bow saw or frame saw blade) pins through slots at the bottom ends; at the top, a doubled cord with a stick "
     "twisted through it (a Spanish windlass) pulls the tops together and tensions the blade. Twist until the blade "
     "rings when plucked, and rest the stick against the crossbar."),
    (r"\b(?:make|build|making|put up|hang)\b[^?]*\b(?:simple |wall |wooden )?shel(?:f|ves)\b",
     "A simple wall shelf: a board (1x8 or 1x10 pine) cut to length, and two metal brackets or wood cleats. Find the "
     "studs with a stud finder (usually 16 inches apart), mark a level line, and screw the brackets into the studs "
     "with 2 1/2 inch screws; where there's no stud, use anchors rated for the weight. Set the board on and screw up "
     "through the brackets. Sand and finish it first. Keep the span between brackets under about 32 inches for books."),
    (r"\b(?:make|build|making|building)\b[^?]*\bbird ?feeders?\b",
     "A simple bird feeder: the easiest is a tray: a scrap board about 12 by 12 inches with thin strips around the "
     "edge and a few holes drilled for drainage, hung by wire from four corners or set on a post. A hopper feeder "
     "adds a roof and a box of seed with a gap at the bottom. Quick ones: a plastic bottle with holes and dowel perches, "
     "or a pine cone rolled in peanut butter and seed. Hang it 5 to 10 ft from cover so cats can't ambush, clean it "
     "every couple of weeks, and black oil sunflower seed feeds the most kinds. Where bears are about, take it in "
     "spring to fall."),
    (r"\bthread\w*\b[^?]*\bneedle\b(?![^?]*\bmachine\b)",
     "Threading a needle: cut the thread at an angle with sharp scissors (never bite or tear it), wet or flatten the "
     "tip, and hold the needle up against a light or a white background as you push the thread through. A wire needle "
     "threader makes it easy. Use about an arm's length (18 to 24 in); longer tangles. Double it and knot the ends for "
     "buttons; leave it single for fine work."),
    (r"\b(?:tie|make)\b[^?]*\bknot\b[^?]*\bthread\b|\bknot (?:in|at) the end of (?:the |my )?thread\b",
     "A knot at the end of thread (the quilter's knot): hold the needle, lay the thread's end along it, wrap the thread "
     "around the needle 3 times, pinch the wraps between thumb and finger, and pull the needle up through them, holding "
     "the pinch, all the way to the end. It makes a neat knot that doesn't pull through. Or wrap the end once around a "
     "fingertip, roll it off with your thumb and pull it tight."),
    (r"\bbackstitch\w*\b",
     "The backstitch: the strongest hand stitch, and it looks like a machine's. Come up a stitch length (about 1/8 in) "
     "ahead of where the line starts, go back down at the start, come up a stitch length ahead of the last one, and go "
     "back down into the end of the previous stitch; repeat. Use it for seams that take strain; a running stitch "
     "(ask \"how do I sew a straight stitch by hand?\") is for quick, light work."),
    (r"^(?![^?]*\b(?:leather|machine|canvas|sail)\b)[^?]*?(?:\b(?:straight|running) stitch\w*\b[^?]*\bhand\b|\bsew\w*\b[^?]*\bby hand\b)",
     "A straight (running) stitch by hand: knot the thread, come up from the back, then weave the needle in and out "
     "along the line, stitches and gaps even, about 1/8 to 1/4 in, loading a few on the needle at a time. Mark the line "
     "in chalk to keep it straight, and finish with two small stitches over each other on the back. It's quick but not "
     "strong: for a seam that takes strain use the backstitch."),
    (r"\bsew\w*\b[^?]*\bpatch(?:es)? (?:on|onto|to)\b|\b(?:embroidered|iron-on|sew-on|decorative) patch(?:es)?\b",
     "Sewing on a patch: pin or glue-stick it in place, then whipstitch around the edge with thread matching the patch "
     "border, small stitches about 1/8 in apart, catching just the patch's edge and the fabric. Keep a hand inside a "
     "sleeve or pocket so you don't sew it shut. Iron-on patches peel in the wash unless you stitch them too. Leather: a "
     "leather needle and strong thread, or a shoe repair shop."),
    (r"\btak\w* in\b[^?]*\b(?:shirt|dress|blouse|pants|jeans|waist|sides?)\b",
     "Taking in a shirt: put it on inside out and pin the side seams, the same amount each side, from the underarm "
     "tapering out to the hem (or wherever it should stay loose). Chalk the line, take it off, and sew the new seam, "
     "blending smoothly into the old one at each end. Try it on before you cut: then trim to about 1/2 in and zigzag or "
     "overcast the edge. A little more shape in back: two darts."),
    (r"\b(?:mend|fix|repair|patch)\w*\b[^?]*\b(?:tear|rip|hole)\w*\b[^?]*\b(?:canvas|tarp|duck cloth)\b|\bcanvas\b[^?]*\b(?:tear|rip|hole)\w*\b",
     "Mending canvas: cut a canvas patch 1 in bigger than the tear all round, round its corners, and set it on the "
     "inside (both sides for a big one). Sew around it with a heavy needle and polyester or waxed thread, using a "
     "sailmaker's palm or thimble, with a second row near the tear. For gear that must shed water, glue the patch on "
     "with a flexible urethane sealer instead, or seal the stitch holes after."),
    (r"^(?![^?]*\b(?:hole|tear|rip)\w*\b)[^?]*?(?:\b(?:repair|fix|patch|mend)\w*\b[^?]*\btents?\b|\btents?\b[^?]*\b(?:leak\w*|broken pole)\b)|"
     r"\brain ?fly\b[^?]*\b(?:torn|ripped|tore|has a (?:hole|tear))\b",
     # a hole or tear keeps the mending sweep's own row
     "Repairing a tent: a small hole or tear, clean it with rubbing alcohol and put a round-cornered repair patch "
     "(adhesive repair tape) on both sides; seams that leak, seam sealer on the dry tent (silicone sealer for silnylon, "
     "urethane for coated nylon); torn mesh, a mesh patch; a cracked pole, slide the repair sleeve that came with it "
     "over the break and tape it; a zipper that won't close, squeeze the slider's back end gently with pliers or fit a "
     "new slider. Let sealer cure a day before packing."),
    (r"\b(?:hole|fix|repair|mend)\w*\b[^?]*\bpockets?\b|\bpockets?\b[^?]*\bhole\b",
     "A hole in a pocket: turn it inside out. Near the bottom, sew straight across just above the hole (twice, or "
     "zigzag) and trim below: the pocket is a little shorter. Bigger or along the side: sew a patch of pocket fabric or "
     "plain cotton over it, edges turned under. Worn all over: cut a new pocket bag from the old one as a pattern."),
    (r"\bshorten\w*\b[^?]*\bsleeves?\b|\bsleeves?\b[^?]*\b(?:too long|shorter|shorten\w*)\b",
     "Shortening sleeves: a plain sleeve (T-shirt, sweatshirt, a knit) is hemmed like pants: try it on, mark, cut "
     "leaving a hem allowance, fold and stitch (a stretch or zigzag stitch on knits). A shirt with cuffs: unpick the "
     "cuff, cut off the extra length from the sleeve, make the pleats again and sew the cuff back on; for an inch or "
     "less, a tuck sewn inside above the cuff. Suit and coat sleeves with working buttonholes: a tailor."),
    (r"\bthread\b[^?]*\b(?:jeans|denim)\b|\b(?:jeans|denim)\b[^?]*\bthread\b",
     "Thread for jeans: all-purpose polyester for the seams, and heavier topstitching or jeans thread (gold or tan) "
     "for the stitching that shows, in the top only with regular thread in the bobbin, and a longer stitch (3 to 3.5 "
     "mm). Needle: a denim needle, 90/14 to 100/16, bigger for topstitching thread or thick seams; go slow over the "
     "humps."),
    (r"\bblind (?:hem|stitch)\w*\b|\binvisible hem\b",
     "A blind hem: by hand, fold the hem up and press it, then slip stitch: catch just 1 or 2 threads of the outside "
     "fabric, then run the needle 1/4 to 1/2 in inside the fold, and repeat, keeping the thread loose so it doesn't "
     "pucker. By machine, a blind hem foot and stitch: fold the hem back under so only its edge sticks out, and the "
     "stitch bites the fold every few stitches. Use thread matching the outside."),
    (r"\b(?:repair|fix|patch|mend)\w*\b[^?]*\b(?:down|puffy|puffer) (?:jacket|coat|vest|sleeping bag)s?\b|\b(?:down|puffer) (?:jacket|coat)\b[^?]*\b(?:hole|tear|rip|leak\w*|feathers)\b",
     "Repairing a down jacket: push any down poking out back inside (never pull it out: that opens the hole), clean "
     "the spot with rubbing alcohol, and put a round-cornered nylon repair patch (adhesive repair tape) over it, "
     "rubbing it down hard; a bigger tear, a patch on the inside too. A feather poking out of the seams: pull it back "
     "in from the inside. Wash it with a down wash and tumble it dry on low with dryer balls to fluff it."),
    (r"\b(?:patch|reinforce|fix|repair|mend)\w*\b[^?]*\bknees?\b|\bknees?\b[^?]*\b(?:patch\w*|worn|holes?)\b",
     "Patching the knees of work pants: cut a patch of heavy canvas or denim 1 in bigger than the worn place all "
     "round, round the corners, and sew it on the inside (neater) or the outside (tougher), edges turned under, "
     "around with a zigzag or two rows of straight stitches; open the inseam if the leg is too narrow for the machine. "
     "Iron-on patches peel off knees: sew them. Best of all, patch the knees before they wear through."),
)


MEND_HOW = (
    # a twenty-third mixed sweep (2026-12-14): mending said as it is
    (r"\belastic\b[^?]*\b(?:shot|gone|stretched out|worn out|dead|loose)\b|\breplac\w*\b[^?]*\belastic\b",
     "Worn-out elastic in a waistband: snip a couple of stitches inside the casing, pin new elastic (the same width) "
     "to the old, and pull the old out so it draws the new through. Size it snug round your waist less an inch or "
     "two, overlap the ends an inch and zigzag them, then stitch the opening shut. A sewn-in waistband: sew new "
     "elastic inside, stretching it as you go."),
    (r"\b(?:work |leather )?gloves\b[^?]*\b(?:worn through|have holes?|holes? in)\b",
     "Work gloves worn through: leather ones patch well, a scrap of leather glued (contact cement) and stitched over "
     "the hole with waxed thread or a glover's needle; a worn fingertip can be cut off and a new tip sewn on. Rub in "
     "a leather conditioner to keep them soft. Cheap cloth or coated gloves aren't worth it: replace them."),
    # sweep 532: putting on a patch or badge, not mending a hole (the model's)
    (r"^(?![^?]*\b(?:hole|tear|torn|rip\w*|tire|tube|drywall|roof|pool)\b)[^?]*\b(?:sew|iron|stitch|put|attach)\w*\b(?: on)? (?:a |an |the |my )?(?:iron-on |embroidered )?(?:patch|patches|badge)\b",
     "Putting on a patch: an iron-on one goes face up on the spot, a thin cloth over it, the iron at cotton heat with "
     "no steam, pressed hard (not slid) for 30 to 45 seconds, then turned over and pressed from inside; let it cool "
     "before you touch the edge. Iron-ons peel in the wash, so a few stitches round the edge keep it. To sew one on: "
     "pin it, then whip stitch or a small running stitch just inside the border with thread to match the edge, through "
     "the patch and one layer of the garment only (keep a hand inside a sleeve or leg)."),
    (r"\b(?:fix|patch|repair|mend)\w*\b[^?]*\b(?:hole|tear|rip)\w*\b[^?]*\b(?:jeans|pants|trousers|overalls|jacket|coat|"
     r"shirt|work ?gloves?|gloves?|coveralls)\b|\b(?:patch\w*)\b[^?]*\b(?:jeans|jacket|coat|work ?gloves?|gloves?)\b"
     r"|\b(?:jeans|pants|overalls|coveralls)\b[^?]*\b(?:ripped|tore|torn|has a hole|have a hole|wore through)\b",  # an eighth mixed sweep
     "Patching clothes: trim loose threads, then cut a patch of sturdy matching fabric (denim for jeans, canvas for work "
     "clothes) an inch bigger than the hole all round. Inside the garment for a neat look, outside for a tough one. Pin "
     "it, then stitch around the edge, and on a machine run rows of straight stitches back and forth across the worn "
     "area to reinforce it. An iron-on patch, stitched round its edge too, is the quick way. Gloves: leather patches "
     "sewn with waxed thread and a glover's needle."),
    (r"\bdarn\w*\b|\b(?:fix|mend|patch|repair)\w*\b[^?]*\bhole\w*\b[^?]*\b(?:socks?|sweaters?|wool)\b|"
     r"\bholes? in (?:my |the |a )?(?:socks?|sweaters?)\b|\b(?:socks?|sweaters?)\b[^?]*\b(?:has|have|got) (?:a |big |little )?holes?\b",
     "Darning a sock or sweater: wool yarn like the garment's and a blunt darning needle, with a darning egg (or a "
     "lightbulb or orange) inside. Run lines of stitches across the hole, catching good fabric beyond it, then weave "
     "lines the other way over and under them, like a little loom, until it's filled. Keep it loose so it doesn't "
     "pucker."),
    (r"\bhem\w*\b[^?]*\b(?:pants|jeans|trousers|skirt|dress|curtains?)\b|\b(?:shorten\w*)\b[^?]*\b(?:pants|jeans|trousers)\b|"
     r"\b(?:pants|jeans|trousers) (?:are|is) too long\b|\bhem\b[^?]*\b(?:came (?:down|out|undone)|fell (?:down|out)|is coming (?:down|out|undone))\b",
     "Hemming pants: put them on with the shoes you'll wear, and pin the length you want. Off, measure that all round, "
     "cut leaving 1 1/2 in, fold up 1/2 in and press, then fold up 1 in more and press. Stitch near the inner fold by "
     "machine, or by hand with a blind hem stitch so it doesn't show. For jeans, keep the original hem by folding it up, "
     "stitching right below it, and folding the extra inside."),
    (r"\bzippers?\b[^?]*\b(?:fix\w*|broken|stuck|split\w*|off (?:the )?track|replace\w*|separat\w*|came off|come off|comes off|off one side)\b|\b(?:fix\w*|replace\w*)\b[^?]*\bzippers?\b",
     "A zipper: stuck, rub graphite pencil, soap or wax on the teeth and work it gently. Splitting open behind the "
     "slider: the slider is worn, so squeeze its back end slightly with pliers, or fit a new slider (kits are cheap). Off one side: pry the bottom stop off with pliers, feed both rows of teeth back into the slider from the bottom, zip it up and down, and crimp a new stop on (or a few tight stitches across the bottom). "
     "Missing teeth or a torn tape: replace it. Unpick the old one with a seam ripper, pin the new one where it was, "
     "and stitch it in with a zipper foot, close to the teeth. Jackets and boots: a tailor or shoe shop does it cheap."),
    (r"\bthread\w*\b[^?]*\bsewing machine\b|\bsewing machine\b[^?]*\bthread\w*\b",
     "Threading a sewing machine: presser foot up (it opens the tension discs), needle at its highest. Spool on the pin, "
     "then follow the numbered path on the machine: the top guide, down and up through the tension channel, through "
     "the take-up lever's eye, down to the needle, threading it front to back. Wind and drop in the bobbin by the "
     "manual, then hold the top thread and turn the wheel toward you to bring the bobbin thread up."),
    (r"\bsewing machine\b[^?]*\b(?:jam\w*|bunch\w*|nest\w*|skip\w*|break\w*|tangl\w*|loops?)\b",
     "A sewing machine jamming or bunching underneath: nearly always the top thread, not the bobbin. Rethread the top "
     "with the presser foot up so the thread seats in the tension discs. Then: a new needle of the right size for the "
     "fabric (a dull or bent one skips and jams), the bobbin in the right way, lint cleaned from under the plate, and "
     "hold both threads back for the first few stitches."),
    (r"\b(?:sew\w*)\b[^?]*\bstraight (?:seam|line)\b|\bstraight seam\b",
     "Sewing a straight seam: line the fabric's edge up with the seam guide on the throat plate (5/8 in is usual), not "
     "the needle. Let the machine feed the fabric, with your hands guiding, not pulling. Go slow, backstitch a few "
     "stitches at each end to lock it, and press the seam open after."),
    (r"\b(?:fix|repair|mend|sew)\w*\b[^?]*\b(?:ripped|split|torn|open|burst) seam\b|\bseam\b[^?]*\b(?:ripped|split|came apart|open)\b",
     "A ripped seam: turn it inside out, pin the two sides back together along the old stitch line, and sew over it by "
     "machine, starting and ending half an inch into good stitching. By hand, a backstitch or ladder stitch with "
     "doubled thread. A seam that keeps splitting is too tight: let it out or add a gusset."),
    (r"\bwaterproof\w*\b[^?]*\b(?:boots?|shoes?)\b",
     "Waterproofing boots: clean and dry them first. Smooth leather, a wax (Sno-Seal, beeswax blends) warmed in with a "
     "hairdryer and worked into the seams and welt; oiled leather, the maker's oil; suede and fabric boots, a spray "
     "made for them. Let it soak in overnight. Redo it when water stops beading. Wax darkens light leather."),
    (r"\bwaterproof\w*\b[^?]*\b(?:jacket|coat|rain ?gear|gore[- ]?tex)\b|\b(?:re-?proof\w*)\b|"
     r"\b(?:jacket|coat|rain ?gear)\b[^?]*\b(?:isn'?t|is not|not|no longer) waterproof\b",
     "Re-waterproofing a jacket: wash it first with a tech wash (regular detergent strips the coating), then a "
     "wash-in or spray-on DWR treatment, and a low tumble dry or warm iron to set it: heat brings an old finish back "
     "too. Waxed cotton gets rewaxed by rubbing in bar wax and warming it with a hairdryer."),
    (r"\b(?:fix|patch|repair|mend)\w*\b[^?]*\b(?:hole|tear|rip)\w*\b[^?]*\btent\b|\btent\b[^?]*\b(?:hole|tear|rip)\w*\b",
     "Fixing a hole in a tent: clean and dry the spot, then a repair tape for the fabric (Tenacious Tape and the like), "
     "rounded at the corners, on both sides if you can. A bigger tear: seam grip or a tent repair kit's patch glued on. "
     "Mesh gets a mesh patch. Seal the seams with seam sealer while you're at it."),
    (r"\b(?:repair\w*|fix\w*|resol\w*|re-?sol\w*)\b[^?]*\b(?:boots?|shoes?)\b|\b(?:boots?)\b[^?]*\b(?:sole|resol\w*)\b|"
     r"\b(?:boots?|shoes?) (?:is |are )?leak\w*\b|\bsoles?\b[^?]*\bcoming (?:off|loose|apart|unglued)\b",
     "Repairing boots: a sole coming loose, a contact cement or shoe adhesive (Shoe Goo, Barge) on both clean surfaces, "
     "clamped overnight. Stitching undone: waxed thread and two needles through the old holes. Worn-through soles on "
     "welted boots (stitched round the edge, like work boots) can be resoled by a cobbler, often for a third of new "
     "boots' price; glued boots usually can't."),
    (r"\b(?:clean\w*|condition\w*)\b[^?]*\bleather\b|\bleather\b[^?]*\b(?:clean\w*|condition\w*)\b|"
     r"\bleather\b[^?]*\b(?:is |are )?(?:cracking|cracked|dried out|drying out)\b",
     "Cleaning and conditioning leather: brush off dirt, then wipe with a damp cloth and a little saddle soap, worked "
     "into a lather and wiped off. Let it dry slowly away from heat. Then a thin coat of conditioner (neatsfoot oil, "
     "mink oil, or a leather balm), rubbed in and buffed after an hour. Test on a hidden spot first; oil darkens it. Not "
     "too often: dried-out leather cracks, but over-oiled goes limp."),
    (r"\bsharpen\w*\b[^?]*\bscissors\b|\bscissors\b[^?]*\bsharpen\w*\b",
     "Sharpening scissors: open them and run each blade's bevel (the angled edge only, never the flat inside) along a "
     "whetstone or a fine file, a few strokes from the pivot toward the tip at the same angle. Then close them a few "
     "times to knock off the burr. In a pinch, cutting folded aluminum foil a few times touches them up."),
    (r"\bcrochet\w*\b",
     "Crocheting a granny square: a size H (5 mm) hook and worsted yarn. Chain 4 and join into a ring. Round 1: chain "
     "3 (counts as a stitch), 2 double crochet into the ring, chain 2; then (3 double crochet, chain 2) three more "
     "times, and join. Each round: in each corner chain-space work 3 dc, chain 2, 3 dc, and 3 dc in the spaces along "
     "the sides. A video for the first square helps more than words."),
    (r"\brag rugs?\b",
     "A rag rug, the easy way: cut old sheets or clothes into strips 1 to 2 in wide, join them end to end, and braid "
     "three strips into a long braid. Coil it flat and lace or stitch each round to the one before with heavy thread, "
     "keeping it flat (ease the curves). Or crochet the strips with a big hook, or weave them on a frame."),
    (r"\b(?:snag\w*|pull\w*|pulled thread)\b[^?]*\b(?:sweater|knit\w*)\b",
     "A snag in a sweater: never cut it. Gently stretch the fabric around it to ease the extra yarn back into the "
     "stitches, then push the loop to the inside with a crochet hook or a needle threader, and knot it there if it's "
     "long."),
    # sweep 578: shrinking clothes on purpose (the model's); shrinking back stays the row after
    (r"\bhow (?:do|can|should) (?:i|we|you) shrink\b(?![^?]*\bback\b)[^?]*\b(?:shirts?|t-?shirts?|tees?|jeans|pants|"
     r"hoodies?|sweatshirts?|cotton|clothes|a dress)\b",
     "Shrinking clothes on purpose: cotton shrinks most. Wash it in hot water and dry it on high heat, checking after "
     "each round, since most of the shrink comes the first time (a few percent for pre-shrunk cotton, far more for "
     "untreated). Jeans the same. Polyester and other synthetics barely shrink; wool felts and shrinks fast and "
     "unevenly in hot water, so go slowly with it. It won't fully come back once it's gone too far."),
    (r"\b(?:unshrink\w*|shrunk|shrank)\b[^?]*\b(?:sweater|wool)\b|\b(?:sweater|wool \w+)\b[^?]*\b(?:shrunk|shrank)\b|\b(?:shrink|stretch)\w*\b[^?]*\b(?:sweater|wool)\b[^?]*\bback\b",
     "Unshrinking a wool sweater: soak it 30 minutes in lukewarm water with a good squirt of hair conditioner or baby "
     "shampoo (it relaxes the fibers). Don't rinse: press the water out in a towel, then gently stretch it to size and "
     "lay it flat to dry, pinned or weighted. Felted wool won't fully come back."),
    (r"\b(?:fix|repair|sew|mend)\w*\b[^?]*\b(?:backpack|bag|pack)\b[^?]*\bstraps?\b|\bstraps?\b[^?]*\b(?:torn|ripped|broke)\b",
     "Fixing a torn backpack strap: heavy upholstery or nylon thread and a strong needle (or a sewing awl). Stitch the "
     "strap back on through all layers in a box with an X through it, the way it was made, over a backing patch of "
     "webbing or canvas if the fabric's torn. Melt cut nylon ends with a lighter so they don't fray."),
    (r"\b(?:make|sew)\w*\b[^?]*\bcanvas tarp\b|\bcanvas tarp\b",
     "A canvas tarp: heavy cotton canvas (10 to 12 oz) or duck, hemmed all round with a double fold, and grommets every "
     "2 ft set with a grommet kit, with corner patches for strength. Waterproof it with a canvas waterproofing or a wax "
     "and linseed mix rubbed in, warmed and dried well. Bought poly tarps are cheaper; canvas breathes and lasts."),
    (r"\b(?:sew|make)\w*\b[^?]*\bfeed sack\b|\bfeed sack (?:bags?|totes?)\b",
     "A tote from a feed sack: wash it, cut off the bottom stitching, turn it inside out, and fold the bottom over 1 in "
     "twice and sew it closed. Box the bottom corners (flatten each corner into a triangle and stitch across about 2 in "
     "from the point). Fold the top inside and stitch, and sew on handles cut from the leftover or webbing. A walking "
     "foot and a longer stitch keep the woven plastic from bunching."),
    (r"\b(?:make|making)\b[^?]*\b(?:lye |cold process |homemade )?soap\b(?![^?]*\bwithout lye\b)",
     "Making soap (cold process): lye (sodium hydroxide) is dangerous: goggles, gloves and long sleeves, good air, kids "
     "and pets away, and always pour lye into water, never water into lye. Use a lye calculator for your oils (olive, "
     "coconut and lard or tallow are classic), weigh everything by the gram, mix the cooled lye solution into the "
     "melted oils, stick-blend to trace, pour into a mold, and cure the bars 4 to 6 weeks. Melt-and-pour skips the lye."),
    (r"\b(?:make|making)\b[^?]*\blip balm\b",
     "Lip balm: equal parts by weight beeswax, a solid butter (shea or cocoa) and a liquid oil (olive, coconut or "
     "sweet almond). Melt together gently in a double boiler, add a drop of vitamin E, pour into tubes or tins, and let "
     "it set. More beeswax makes it firmer. Keep flavors to food-safe ones."),
    (r"\b(?:make|making)\b[^?]*\b(?:salve|balm|ointment)\b",
     "A salve: infuse dried herbs (calendula, plantain, comfrey for the skin's outside) in olive oil, gently warm for a "
     "few hours or sitting 4 to 6 weeks, then strain. Melt in about 1 oz of beeswax per cup of oil, test a spoonful "
     "cooled in the freezer for firmness, and pour into tins. Dried herbs only (fresh ones can grow mold). It's for "
     "scrapes and dry skin; deep or infected wounds need a doctor."),
    (r"\bcordage\b|\b(?:make|making|twist\w*)\b[^?]*\b(?:rope|string|twine)\b[^?]*\b(?:plants?|bark|grass|fibers?|nettle|yucca)\b",
     "Making cordage from plants: strip long fibers from dried stinging nettle, dogbane, milkweed, yucca leaves or the "
     "inner bark of basswood or cedar. Take a bundle, twist it until it kinks at the middle, then reverse wrap: hold the "
     "kink and twist each half away from you, then lay one over the other toward you, over and over, adding fibers as "
     "they thin. It makes strong two-ply cord."),
)


# The wood shop (a woodworking sweep, 2026-12-11: 29 of 40 went to the model), checked before `RULES` (whose spoon
# carving took "spoon butter"), so each is as narrow as its route
WOOD_HOW = (
    (r"\b(?:spoon butter|board butter|wood butter|beeswax (?:wood )?(?:finish|polish)|beeswax and (?:mineral )?oil)\b",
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
    (r"\b(?:finish|oil)\b[^?]*\b(?:on|for) (?:a |my |the )?wooden (?:spoons?|utensils?|spatulas?)\b|"  # a woodturning sweep (2026-12-12)
     r"\b(?:finish|oil|seal)\w*\b (?:a |my |the )?(?:wooden |wood )?(?:spoons?|utensils?|spatulas?|kuksa|bowls? for food)\b",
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
    (r"^(?![^?]*\b(?:screw|nail)\w*\b)[^?]*\b(?:stop|keep|prevent)\w*\b (?:my |the )?(?:wood|logs?|lumber|boards?|slabs?|rounds?|cookies)\b[^?]*\b(?:crack\w*|"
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
    (r"^(?![^?]*\b(?:sharpen\w*|whet ?stones?|water ?stones?|stones?|hon(?:e|ing)|knife|knives|chisels?|edge)\b)"
     r"(?:[^?]*\bwhat grit\b|[^?]*\bwhich grit\b|[^?]*\bgrit (?:sandpaper|should i|to use)\b)",  # sharpening grits: sweep 434
     "Which grit: 60 to 80 to shape or remove deep marks; 100 to 120 for general smoothing; 150 to 180 before stain "
     "(finer and stain can't soak in evenly); 220 before a clear finish; 320 to 400 lightly between finish coats. Never "
     "skip more than one step."),
    (r"\b(?:apply|applying|put on|brush on|wipe on)\b (?:a |the )?(?:oil[- ]based |water[- ]based )?(?:polyurethane|poly|varnish)\b",
     "Applying polyurethane: a clean, dust-free room. Stir it, never shake it (bubbles). Thin the first coat about 10% "
     "or wipe it on; then brush with the grain in long, light strokes and don't go back over drying finish. Let each coat "
     "dry, sand lightly with 320, wipe the dust, and repeat for 3 coats. It's hard to the touch in a day but fully "
     "cured in about 30 days. Oil-based: good airflow and a respirator with organic vapor cartridges, no flames, and "
     "oily rags laid flat to dry outside or kept in water in a closed metal can (they can catch fire)."),
    (r"\b(?:fix|stop|prevent|avoid)\w*\b (?:the )?tear[- ]?out\b|\btear[- ]?out\b|\b(?:router|planer|jointer|saw|bit)\b[^?]*"
     r"\btearing (?:out|up|chunks)\b",  # said as it is (a nineteenth mixed sweep, 2026-12-14)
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
    (r"\bmill\w*\b (?:a |my |the )?(?:logs?|trees?)\b (?:(?:in)?to (?:lumber|boards|slabs)|with a chainsaw)\b|\bmill\w* (?:lumber|boards|slabs) with a chainsaw\b|\bchainsaw mill\b|\balaskan mill\b",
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


# Woodworking, a third round (a woodworking sweep, 2026-12-13: 18 of 40 went to the model): a finish's drying time,
# clamp time, nail holes, a crack, drying green wood, hardwood and softwood, flattening with a plane, board feet,
# stripping an old finish, cutting plywood, splitting at a screw and joints without screws. After `RULES`, so the
# older answers stay theirs.
WOOD_THREE = (
    (r"\bhow long\b[^?]*\bpoly(?:urethane)?\b[^?]*\b(?:dry|cure)\b",
     "Polyurethane's drying time: oil-based is dry to the touch in 6 to 8 hours and ready to recoat in about 24; "
     "water-based dries in 1 to 2 hours and recoats in 2 to 4. Both take far longer to cure hard: about 7 days for light "
     "use and 30 days before heavy use or a rug on a floor. Cold and humid air slow it; read the can."),
    (r"\bhow long\b[^?]*\b(?:wood )?glue\b[^?]*\bclamp\w*\b|\bclamp\w*\b[^?]*\bhow long\b[^?]*\bglue\b",
     "Clamping wood glue: 30 to 60 minutes in the clamps for ordinary yellow (PVA) glue, longer when it's cold; no "
     "stress on the joint for 24 hours. Polyurethane glue needs 1 to 2 hours clamped, epoxy by its label. Don't "
     "over-tighten: firm, even pressure with a thin bead of squeeze-out is right."),
    # sweep 549: a gap in a joint (the model's)
    (r"^(?![^?]*\b(?:teeth|tooth|knee|hip|shoulder|elbow|tile|grout|drywall|siding|door|window|floor(?:ing)?|deck|caulk)\b)"
     r"(?:[^?]*\b(?:fix|fill|hide|close)\w*\b[^?]*\bgaps?\b[^?]*\b(?:joints?|miters?|mitres?|dovetails?|tenons?|glue ?lines?|seams?|wood)\b|[^?]*\bgaps?\b[^?]*\bin (?:my |the |a )?(?:joints?|miters?|mitres?|dovetails?|glue ?lines?)\b)",
     "A gap in a joint: a hairline gap takes glue and fine sawdust from the same board, packed in and sanded once "
     "dry (it'll match under finish better than filler). A wider one takes a thin sliver of the same wood glued in "
     "with the grain, then planed or sanded flush; a gappy miter can be closed by burnishing the corner with a "
     "screwdriver shank. Filler from a tube is for paint-grade work. Next time: a sharper saw, a test fit before "
     "glue, and a tighter cut, shaved down to fit."),
    (r"\bfill\w*\b[^?]*\bnail holes?\b",
     "Filling nail holes in wood: set the nail just below the surface with a nail set, press in wood filler (stainable "
     "for a stained piece) with a putty knife, slightly proud, let it dry and sand it flush. On finished wood, a wax "
     "filler stick in a matching color, rubbed in and buffed."),
    (r"\b(?:fix|repair|fill)\w*\b[^?]*\bcrack\w*\b[^?]*\bwood\b|\bwood\b[^?]*\bcrack\w*\b[^?]*\b(?:fix|repair|fill)\b",
     "Fixing a crack in wood: a hairline one, thin CA glue or wood glue worked in and clamped. A wider one, epoxy "
     "(tinted, or clear) or a mix of glue and fine sanding dust from the same wood, slightly overfilled and sanded flush. "
     "A crack that keeps moving: a butterfly key (a bowtie inlay) across it."),
    (r"\bdr(?:y|ying)\b[^?]*\bgreen (?:wood|lumber|boards?)\b|\bgreen (?:wood|lumber)\b[^?]*\bdr(?:y|ying)\b",
     "Drying green wood: seal the ends right away (wax or end-grain sealer) so they don't split, then sticker the "
     "boards (stack them with even dry sticks between, every 16 to 24 in) off the ground, out of sun and rain, with air "
     "moving, and weight on top. Roughly a year per inch of thickness outdoors, then weeks indoors before building; a "
     "moisture meter says when (about 6 to 8 percent for indoor furniture)."),
    (r"\b(?:difference|differ)\w*\b[^?]*\bhardwood\b[^?]*\bsoftwood\b|\bhardwood (?:vs\.?|or|and) softwood\b",
     "Hardwood and softwood: hardwood comes from broad-leaved trees that drop their leaves (oak, maple, walnut, cherry), "
     "softwood from conifers (pine, fir, cedar, spruce). Most hardwoods are harder and pricier, for furniture and "
     "floors; softwoods are cheaper and lighter, for framing and outdoor builds. It's botany, not hardness: balsa is a "
     "hardwood."),
    (r"\bflatten\w*\b[^?]*\bboards?\b[^?]*\bhand ?plane\b|\bhand ?plane\b[^?]*\bflatten\w*\b",
     "Flattening a board with a hand plane: find the high spots with a straightedge and winding sticks. Plane across "
     "the grain or diagonally with a jack or scrub plane to knock them down, then with the grain to smooth, checking "
     "corner to corner. Pencil scribbles show where the plane has cut. Then the other face parallel."),
    (r"\bboard[- ]f(?:ee|oo)t\b",
     "Board feet: thickness in inches times width in inches times length in inches, divided by 144 (or with length in "
     "feet, divided by 12). A board 1 in thick, 6 in wide and 8 ft long is 1 x 6 x 8 / 12 = 4 board feet. Rough lumber "
     "is measured at its rough thickness (a 4/4 board is 1 in)."),
    (r"\b(?:remov|strip)\w*\b[^?]*\b(?:old )?(?:finish|varnish|paint|stain)\b[^?]*\bwood\b|\bstrip\w*\b[^?]*\bfurniture\b"
     r"|^\s*(?:hey mia,? )?how (?:do|can) (?:i|we) (?:remove|get off|take off) (?:the )?old (?:varnish|finish|polyurethane|shellac|lacquer)"
     r"(?: from (?:a |the |my )?(?:table|chair|dresser|desk|furniture))?\s*[?.!]*\s*$",  # old varnish said alone: sweep 597
     "Removing an old finish: a chemical stripper (gel clings best) brushed on thick, left as the label says, then the "
     "softened finish scraped off with a plastic scraper and the corners cleaned with steel wool; neutralize as the "
     "label says, let it dry, then sand. Outdoors or with good airflow, with gloves and eye protection. Old paint may "
     "contain lead: test it before sanding or scraping."),
    (r"\b(?:cut|cutting)\b[^?]*\bplywood\b",
     "Cutting plywood without splintering: the good face down for a circular saw (up for a table saw), a sharp "
     "fine-tooth blade, painter's tape or a scored knife line along the cut, and the sheet supported on both sides so the "
     "cut can't pinch or the offcut drop. A clamped straightedge for a straight line."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\bwood\b[^?]*\bsplit\w*\b[^?]*\b(?:screw|nail)\w*\b|\bsplit\w*\b[^?]*\bwhen (?:i |you )?(?:screw|nail)\w*\b",
     "Keeping wood from splitting at a screw: drill a pilot hole (about the screw's core width; wider in hardwood), "
     "plus a clearance hole the screw's full width through the top piece. Stay 3/4 in or more from an end, and don't "
     "overdrive. For nails, blunt the tip with a hammer tap, or drill a pilot near the end."),
    (r"\b(?:wood )?joints?\b[^?]*\bwithout (?:screws|nails|metal|fasteners|hardware)\b",
     "Joints without screws: glue alone holds a long-grain edge joint (a tabletop's boards); for frames, a mortise and "
     "tenon (pegged through for strength); for boxes and drawers, dovetails or box joints; for shelves, a dado. Dowels, "
     "biscuits and loose tenons are quicker ways to align and strengthen a glued joint."),
)


WOOD_FOUR = (  # a hundred-and-thirteenth mixed day (2026-12-16): the wood shop's troubles said as they are, last
    (r"\b(?:wood|board|boards|lumber|plank|planks|panel|top|tabletop)\b[^?]*\b(?:is |are |keeps? )?(?:warping|warped|twisting|twisted|bowing|bowed)\b",
     "Warping is wood moving with moisture: the wet side swells. Let lumber sit in the shop a week or two, stacked "
     "flat with sticks between boards so air reaches both faces, and weigh the top. Mill it in stages (rough, rest a "
     "day, then final size), finish both sides of a piece the same, and leave room for a top to move: fasteners in "
     "slots, never glued across the grain. A warped board can often be flattened by wetting the hollow side and "
     "clamping or weighting it flat to dry, or by planing it flat if it's thick enough."),
    (r"\b(?:wood|board|boards|log|logs|lumber|end grain|ends?)\b[^?]*\b(?:is |are |keeps? )?(?:splitting|checking|cracking at the ends?)\b",
     "Wood splitting at the ends is checking: the end grain dries faster than the rest. Seal the ends of logs and "
     "rough lumber right away with a wax end sealer (Anchorseal) or old latex paint, and dry it slowly in the shade "
     "with air around it. Split ends get trimmed off; small checks in a finished piece can be filled with epoxy or "
     "a glue-and-sawdust mix. Splitting at a screw or nail means it needs a pilot hole."),
    (r"\b(?:finish|poly|polyurethane|lacquer|varnish|clear coat|shellac)\b[^?]*\b(?:is |went |turned |looks )?(?:cloudy|milky|hazy|white|foggy)\b",
     "A cloudy or milky finish: moisture trapped as it dried (blushing), from humid air or sprayed in the cold. On "
     "lacquer or shellac, a light pass of lacquer retarder or a hair dryer on low often clears it; on polyurethane, "
     "let it cure, sand it smooth with 320 grit and recoat on a dry day. Water-based finish over a stain that wasn't "
     "dry also clouds: give oil stain a full day first."),
    (r"\bbowls?\b[^?]*\b(?:cracked|cracking|split|splitting)\b[^?]*\b(?:drying|dried|while it dried)\b|\bbowls?\b[^?]*\b(?:cracked|split) while drying\b",
     "A turned bowl cracking as it dried: green wood dried too fast. Rough-turn it to a wall about 10% of its "
     "diameter, even all over, seal the end grain, and dry it slowly in a paper bag with its own shavings (turn the "
     "bag inside out every few days) or in a cool spot out of the sun for a few months, weighing it until it stops "
     "losing weight. Then turn it to final shape. Cut the pith out of the blank: it nearly always cracks."),
    (r"^(?!.*\b(?:knife|knives|mower|razor|skates?|scissors|axe|machete|hatchet|chisel|plane iron|wiper)\b).*\b(?:table saw |circular saw |miter saw |saw )?blade\b[^?]*\b(?:is |seems |getting )?dull\b",
     "A dull saw blade burns the wood, needs more push, chips the edges and makes the motor labor. First clean it: "
     "pitch build-up acts like dullness (soak it in a blade cleaner or simple green, then scrub the teeth). If it "
     "still burns, have a carbide blade sharpened at a saw shop (much cheaper than new, several times over its "
     "life) or replace it. Unplug the saw before you change it."),
    (r"\b(?:plane|planer|jointer|router|wood|grain|board)\b[^?]*\b(?:is |keeps? )?(?:tearing out|tear ?out|chipping out|ripping out) (?:the )?(?:grain|wood|edges?)?\b|\btear ?out\b",
     "Tearout comes from cutting against the grain, where fibers lift ahead of the blade instead of being cut. Read "
     "the grain and plane or feed so the fibers run downhill away from you, flip the board if it tears, and take "
     "lighter passes. On a hand plane: a sharp iron, the chip breaker set close (about 1/32 in), a tight mouth, and "
     "skew the plane. On a jointer or planer: sharp knives and a slower feed. Figured wood tears either way: finish "
     "it with a card scraper or sanding."),
    (r"\b(?:sap|pitch|resin|knots?|tannins?)\b[^?]*\b(?:bleeding|bleeds?|coming|showing|seeping) (?:through|out|thru)\b",
     "Sap and knots bleeding through paint: seal them first with a shellac-based primer (BIN or Zinsser's shellac "
     "primer is made for it), two coats over the knots, then prime and paint. Oil primer helps less, and latex alone "
     "won't stop it. Wipe weeping sap off with mineral spirits first; kiln-dried lumber, where the sap is set, "
     "bleeds least."),
)


MEND_THREE = (  # a hundred-and-thirty-first mixed day (2026-12-17): mending said as it is; the overalls row
    # first, the rest last, so older rows stand
    (r"\b(?:overalls?|bib)\b[^?]*\b(?:strap|buckle|button|clasp)\b[^?]*\b(?:broke|broken|came off|fell off|snapped|lost)\b|"
     r"\b(?:overalls?|bib)\b[^?]*\b(?:broke|broken)\b",
     "An overalls strap or buckle: the buckle hooks onto a button riveted or sewn to the bib. A lost or broken one "
     "is replaced from an overall buckle kit (a fabric store or online): the no-sew kind clamps through, the sewn "
     "kind goes on with heavy thread doubled, many stitches through a patch on the back. A torn strap: fold the end "
     "under and stitch a box with an X through it."),
    (r"\b(?:lost|missing|popped|came off|fell off|need to sew on|sew on)\b[^?]*\bbuttons?\b|\bbuttons?\b[^?]*\b(?:came off|"
     r"fell off|popped off|missing|lost)\b",
     "Sewing on a button: doubled thread knotted at the end, a few small stitches where it goes, then up and down "
     "through the holes six to eight times over a pin or matchstick laid on top (it leaves room for the cloth "
     "under it). Pull the pin, wind the thread around the stitches under the button a few times to make a shank, "
     "and finish with knots on the back. Spare buttons are often sewn inside the shirt's seam or the hem."),
    (r"\bzipper\b[^?]*\b(?:broke|broken|split|separat\w*|won'?t close|teeth|pull came off|came apart|busted)\b",
     "A broken zipper: if the teeth split apart behind the slider, the slider is worn: squeeze its two plates a "
     "little tighter with pliers, a bit at a time, and test. A pull that came off: a key ring or a paper clip works. "
     "A slider off the track or missing teeth near the bottom: a zipper repair kit with new sliders and stops fixes "
     "many; a tooth missing in the middle or a torn tape means a new zipper, sewn in or taken to a tailor."),
    (r"\b(?:holes?|torn|worn through|ripped)\b[^?]*\b(?:work )?gloves?\b|\b(?:work )?gloves?\b[^?]*\b(?:holes?|torn|"
     r"worn through|ripped)\b",
     "A hole in work gloves: leather ones are worth patching: a leather patch over the hole, glued with contact "
     "cement and stitched around with heavy waxed thread, or a split seam stitched closed with a glover's needle. "
     "Rub them with leather conditioner and they last longer. Cheap cloth or coated gloves aren't worth it: a "
     "hole near the fingers is the time to replace them."),
    (r"\b(?:boots?|shoes?|work boots)\b[^?]*\b(?:falling apart|coming apart|sole (?:is )?(?:coming|came|peeling) (?:off|loose)|"
     r"split|torn|separat\w*)\b",
     "Boots coming apart: a sole peeling off the upper is fixed with a shoe adhesive (Shoe Goo, Barge cement): clean "
     "and rough both sides, coat them, let it get tacky, press hard and clamp or tape it a day. Split stitching: a "
     "cobbler restitches it cheaply, or an awl and waxed thread. Good leather boots with a worn sole can be resoled "
     "by a cobbler; molded soles on cheap boots usually can't."),
    (r"\b(?:pilling|pills|fuzz balls|bobbles)\b",
     "Pilling (the little balls of fiber): a fabric shaver or sweater comb takes them off, or a disposable razor "
     "drawn lightly over the fabric laid flat. To slow it: wash inside out on a gentle cycle, with like fabrics (not "
     "with towels and jeans), and hang to dry. Flannel and fleece pill most in the dryer."),
)


WOOD_FIVE = (  # a hundred-and-fifty-fifth mixed day (2026-12-17): the wood shop said as it is; the
    # first two rows go first (a gappy joint isn't the how-to, a pocket hole isn't a garment's), the rest last
    (r"\bdovetails?\b[^?]*\b(?:gaps?|gappy|sloppy|don'?t fit|won'?t close)\b|\bgaps? in (?:the |my )?dovetails?\b",
     "Gappy dovetails: small gaps take a sliver of the same wood, glued and tapped in on the angle, then pared flush "
     "once dry; hairline gaps fill with glue and fine sanding dust from that board. Next set: saw on the waste side "
     "of the line, leave the line, transfer the tails with a knife (not a pencil), chop the baseline from both faces, "
     "and pare to a test fit rather than sawing to fit."),
    (r"\bpocket[- ]?(?:hole )?screws?\b[^?]*\b(?:poking|coming|sticking|blew|blowing) (?:through|out)\b|\bpocket holes?\b[^?]*"
     r"\b(?:through|split\w*|blew out)\b",
     "Pocket screws poking through: the jig's depth or the screw length doesn't match the board. Set the jig and the "
     "drill bit's stop collar for the actual thickness (3/4 in stock with a 3/4 in setting, 1 1/4 in screws), and use "
     "a 1 in screw in 1/2 in stock. Coarse threads for softwood and plywood, fine for hardwood. A tip already through: "
     "back it out and grind or snip it flush, or use a shorter screw."),
    (r"\bscrews?\b[^?]*\b(?:stripped|strips|spinning|spins|won'?t (?:tighten|bite|hold))\b|\bstripped (?:the )?(?:screw )?"
     r"holes?\b",
     "A stripped screw hole in wood: glue in a few wooden toothpicks or a sliver of wood (or a dowel for a big one), "
     "snap them off flush, let it dry, and drive the screw again. A slightly longer or thicker screw works in a "
     "pinch. Next time drill a pilot hole and stop driving when it seats; set a drill's clutch low."),
    (r"\b(?:black|blue|gray|grey|dark) (?:stains?|marks?|lines?|streaks?)\b[^?]*\b(?:clamps?|steel|iron|nails?|screws?)\b|\b(?:clamps?)\b[^?]*\b(?:black|"
     r"stain\w*)\b",
     "Black stains from a clamp: iron meeting tannin in the wood (oak, walnut, cherry) and glue's water. Lighten them "
     "with oxalic acid (wood bleach): dissolve it in warm water, brush it on, let it dry, repeat, then rinse with "
     "water and let it dry before sanding (wear gloves and a mask for the dust). Next time put wax paper or tape on "
     "the clamp bars."),
    (r"\bdust collector\b[^?]*\b(?:lost|losing|no|weak|poor|not much) (?:suction|pull|air)\b|\bdust collector\b[^?]*\b(?:won'?t|"
     r"doesn'?t|isn'?t) (?:pick|suck|pull)\w*\b",
     "A dust collector losing suction: in order, a full bag or bin (empty it at two thirds), a clogged filter (shake, "
     "brush or blow it out from the clean side; a caked one needs replacing), a clog in the hose or a blast gate "
     "(feel along it; a wad at an elbow is common), blast gates left open on other machines, and leaky joints. A "
     "long run of flex hose robs suction: keep it short."),
    (r"\b(?:circular |table |miter |hand ?)?saw(?: blade)?\b[^?]*\b(?:wander\w*|drift\w*|won'?t cut straight|cuts? crooked)\b",
     "A saw cut wandering: a dull or gummed blade, the wrong blade (a rip blade for along the grain), feeding too "
     "fast or twisting the saw, or a fence or guide that isn't parallel. Clamp a straightedge as a guide for a "
     "circular saw, keep the base flat on the board, and let the blade do the work. On a table saw, check that the "
     "fence is parallel to the blade (or a hair open at the back) and use a splitter."),
    (r"\bcutting boards?\b[^?]*\b(?:smells?|stinks?|odor|musty|rancid|sour)\b",
     "A smelly cutting board: scrub it with coarse salt and half a lemon, or a paste of baking soda and water, rinse, "
     "and stand it on edge to dry. A sour, rancid smell is the oil: never use olive or vegetable oil, which goes "
     "rancid; use mineral oil or board butter. Deep knife grooves hold food: sand them out and re-oil. Never soak it "
     "or run it through the dishwasher."),
)


SOAP_TWO = (  # a hundred-and-sixty-first mixed day (2026-12-18): soap, candles and salves said as they are; the bath bomb
    # rows first (a bath bomb crumbling isn't told the recipe), the rest last
    (r"\bbath bombs?\b[^?]*\b(?:crumbl\w*|falling apart|fell apart|won'?t hold|cracking|cracked)\b",
     "Bath bombs crumbling: the mix is too dry. It should hold together like damp sand when squeezed: spritz it with "
     "witch hazel or alcohol a little at a time while mixing (water starts the fizz), pack the molds hard and overfill "
     "them, and leave them in the molds an hour or two. A spoon of cornstarch or a little melted cocoa butter or oil "
     "helps them hold."),
    (r"\bbath bombs?\b[^?]*\b(?:aren'?t|not|won'?t|don'?t|didn'?t|barely) (?:fizz\w*)\b|\bbath bombs?\b[^?]*\bno fizz\b",
     "Bath bombs not fizzing: the citric acid reacted already, from too much water while mixing or humid storage. Keep "
     "the ratio at 2 parts baking soda to 1 citric acid, add liquid only by spritzing, and store them sealed in plastic "
     "wrap or a jar with a desiccant pack. Old ones still soften water."),
    (r"\bmelt[- ]and[- ]pour\b[^?]*\b(?:bubbles?|foam\w*)\b|\bbubbles?\b[^?]*\bmelt[- ]and[- ]pour\b",
     "Bubbles on melt-and-pour soap: spritz the top with rubbing alcohol (99 or 91 percent) right after pouring, and "
     "again between layers so they stick. Melt it gently (short bursts in the microwave or a double boiler, never "
     "boiling), stir slowly rather than whisking, and pour at about 130 to 140 F."),
    (r"\bsoap\b[^?]*\b(?:zap\w*|stings?|burn\w*) (?:my |the |your )?(?:tongue|skin)\b|\bsoap\b[^?]*\blye[- ]heavy\b",
     "Soap that zaps your tongue is lye-heavy: don't use it on skin. Check the recipe and your weights in a lye "
     "calculator first; if it was only young, wait out the full 4 to 6 week cure and test again. Still zapping: "
     "rebatch it, grated, with a little more oil (about 5 percent of the batch's oil weight) melted in, or use it to "
     "clean the floor. Wear gloves handling it."),
    (r"\bsoap\b[^?]*\b(?:smells? like nothing|has no (?:smell|scent)|lost (?:its|the) (?:smell|scent)|scent (?:faded|is gone|disappeared))\b",
     "Soap that lost its scent: lye eats some fragrances, especially citrus essential oils, and the scent fades over "
     "the cure. Use 3 to 5 percent essential oil or a fragrance oil made for cold process soap (check its usage rate), "
     "add it at light trace, anchor citrus with clay or a base note (patchouli, litsea), and cure the bars wrapped "
     "loosely, out of the sun."),
    (r"\bsoap\b[^?]*\b(?:won'?t|doesn'?t|can'?t) (?:come|get it|pop|release)\w* (?:out|loose|free)\b|\bstuck in (?:the )?mold\b",
     "Soap stuck in the mold: give it time, 2 or 3 days more for a soft recipe. Then put the mold in the freezer for an "
     "hour or two and it releases easier. Next time line wooden or plastic molds with freezer paper, add a little "
     "sodium lactate (1 tsp per pound of oils) to firm it, or use more hard oils (coconut, palm or lard)."),
    (r"\b(?:candle )?wicks?\b[^?]*\bmushroom\w*\b",
     "A mushrooming wick (a carbon knob on the tip): the wick is too big for the candle, or it's burned too long at "
     "once. Trim it to 1/4 in before every lighting (break off the mushroom), burn it no more than 3 or 4 hours at a "
     "time, and try a size smaller wick in the next batch. Fragrance and dye overloads make it worse."),
    # sweep 394: candle fragrance load and soy against paraffin (the model's)
    (r"\bhow much (?:fragrance|scent|essential) oil\b[^?]*\b(?:wax|candles?)\b|\bfragrance load\b|\b(?:fragrance|scent) oil\b[^?]*\bper "
     r"(?:pound|lb|ounce)\b",
     "Fragrance in candles: about 6 to 10% of the wax's weight, 1 to 1.6 oz of fragrance oil per pound of wax (most "
     "soy waxes top out at 10 to 12%; check the wax's maker). More doesn't mean stronger: it sweats out, smokes and "
     "can be a fire risk. Add it at about 185 F, stir gently for 2 minutes so it binds, then pour. Use oils made for "
     "candles, and let the candle cure a week or two before judging the throw."),
    (r"\bsoy\b[^?]*\b(?:or|vs\.?|versus|against|better than)\b[^?]*\bparaffin\b|\bparaffin\b[^?]*\b(?:or|vs\.?|versus|against|better than)\b[^?]*\bsoy\b",
     "Soy or paraffin: soy burns cooler and slower, cleans up with soap and water and is plant-based, but it frosts and "
     "throws scent more softly. Paraffin gives a strong scent throw and smooth tops, is cheap and forgiving, and is "
     "made from petroleum. Many candle makers use a soy blend (soy with some coconut or paraffin) for the best of each. "
     "Beeswax burns longest and brightest with a light honey smell, but costs most."),
    (r"\bcandles?\b[^?]*\b(?:frost\w*|white (?:bloom|crystals|film|spots))\b",
     "Frosting on a candle (white crystals on the surface): soy wax does it naturally and it's only looks. Less of it: "
     "pour cooler (about 135 F for soy), warm the jars first, cool them slowly away from drafts, and don't over-stir. "
     "A heat gun or hair dryer passed over the top smooths it once."),
    (r"\bcandles?\b[^?]*\b(?:pull\w*|pulled) away from (?:the )?(?:jar|glass|sides?|container)\b|\bwet spots?\b[^?]*\bcandles?\b|\bcandles?\b[^?]*\bwet spots?\b",
     "A candle pulling away from the jar (wet spots): wax shrinks as it cools. Warm the jars before pouring (an oven "
     "on its lowest setting or a heat gun), pour a little cooler, cool them slowly away from drafts, and make sure the "
     "jars are clean and dry. It doesn't change how it burns."),
    (r"\bcandles?\b[^?]*\b(?:smells? (?:weak|faint)|no (?:smell|scent|throw)|weak (?:smell|scent|throw)|doesn'?t smell)\b",
     "A candle with a weak smell: add the fragrance at the right heat (about 185 F for soy), stir 2 minutes so it "
     "binds, use 6 to 10 percent fragrance oil by weight (within the wax's limit), and let it cure: soy candles need 1 "
     "to 2 weeks before the scent comes out. A wick too small also gives a weak throw: the melt pool should reach the "
     "edges within 2 or 3 hours."),
    (r"\b(?:candle )?wax\b[^?]*\b(?:crack\w*|split\w*)\b|\bcandles?\b[^?]*\bcrack\w*\b",
     "Wax cracking as it sets: it cooled too fast. Pour at the wax's pouring temperature (not hotter), cool candles "
     "at room temperature away from drafts and never in the fridge, and warm the jars or molds first. A crack in a "
     "pillar fills with a second pour a little hotter than the first."),
    (r"\bbeeswax candles?\b[^?]*\b(?:drip\w*|run\w*|tunnel\w*)\b",
     "A beeswax candle dripping: the wick is too big, or it's in a draft. Trim the wick to 1/4 in, keep it out of "
     "moving air, and set it upright. Beeswax wants a cotton square-braid wick sized for the diameter, often a size "
     "bigger than paraffin but smaller than soy; drips usually mean one size too large."),
    (r"\bsalves?\b[^?]*\b(?:too )?(?:greasy|oily|soft|runny)\b",
     "A salve too greasy or soft: too little beeswax. Melt it again and add beeswax, about a teaspoon per ounce, "
     "testing a spoonful in the freezer until it's as firm as you want. The usual start is 1 part beeswax to 4 or 5 "
     "parts oil by weight; a little arrowroot powder makes it feel less greasy."),
)
WOOD_SIX = (  # a hundred-and-seventy-seventh mixed day (2026-12-18): the wood shop asked about; last of all
    (r"^(?![^?]*\b(?:skin|arm|hand|leg|face|finger)\b)[^?]*?(?:\bburn(?:ing)? (?:marks?|spots?|lines?)\b[^?]*\b(?:saw|"
     r"router|table saw|bit|blade|wood|board|maple|cherry)\b|\b(?:table saw|saw|router|blade|bit)\b[^?]*\bburn(?:ing|s)?\b"
     r"[^?]*\b(?:wood|edge|board|cut|maple|cherry)\b)",
     "Burn marks from a saw: a dull or pitch-coated blade (clean it with a blade cleaner or simple green, sharpen or "
     "replace it), feeding too slowly or stopping mid-cut, the fence toed in toward the back of the blade so the wood "
     "binds (set it parallel or a hair open at the back), or a crosscut blade used for ripping (use a 24-tooth rip "
     "blade). Cherry and maple burn easiest. Wax on the top and fence helps the board slide. Take the marks off with "
     "a card scraper or a hand plane; sanding takes long and rounds the edge. A router: a sharp bit, a steady feed, "
     "and a last light pass."),
    (r"\bmineral oil\b[^?]*\b(?:cure|dry|set)\w*\b|\b(?:cure|dry)\w*\b[^?]*\bmineral oil\b",
     "Mineral oil never cures: it's a non-drying oil that stays liquid in the wood, which is why it's food safe and "
     "why a board needs it again every few weeks. Flood it on, let it soak 20 minutes to a few hours, wipe off what's "
     "left, and the board can be used once it's dry to the touch, usually the next day. Board butter (oil and "
     "beeswax) is the same, with a little more water resistance. Oils that cure harden in the wood: pure tung oil and "
     "raw or polymerized linseed, dry to the touch in a day or two and fully cured in about 30 days."),
    (r"\b(?:bowls?|blanks?|platters?|vases?)\b[^?]*\b(?:crack\w*|split\w*|check\w*)\b",
     "A turned bowl cracking: wet wood dried too fast, or the pith left in it. Next time cut the pith out, rough-turn "
     "green wood to walls about 10% of the bowl's diameter, seal the end grain, and dry it slowly (a paper bag with "
     "its shavings, out of sun and drafts, weighed each week until the weight stops dropping, often 2 to 4 months), "
     "then turn it to final. A small crack in this one can be filled: thin CA glue or epoxy with fine sanding dust or "
     "a colored powder wicked in, or butterfly keys across it. A crack that goes through the bottom is firewood or "
     "decoration, never for food."),
    (r"\b(?:square|flatten|joint|straighten)\w*\b[^?]*\bwithout a jointer\b|\bno jointer\b|"
     r"\bhow (?:do|can|should) (?:i|we) square (?:up )?(?:a |the |my |rough )?(?:board|lumber|stock|plank)s?\b",  # squaring a board: sweep 474
     "Squaring a board with no jointer: flatten one face with a planer sled (a flat board under it, with shims or hot "
     "glue under the high spots so it doesn't rock), plane it, then flip and plane the other face. For an edge, screw "
     "a straight board to it as a guide and run that against the table saw fence, or use a router with a straight "
     "edge clamped on. A hand plane does it all slower. Then rip the second edge parallel and crosscut the ends "
     "square."),
    (r"\b(?:is|are)\b[^?]*\b(?:cherry|walnut|maple|oak|beech|birch|pine|cedar|olive|teak|mahogany)\b[^?]*\bfood[- ]safe\b|"
     r"\b(?:cherry|walnut|maple|oak|cedar|pine)\b[^?]*\b(?:safe|ok)\b[^?]*\b(?:for|on) (?:food|cutting boards?|"
     r"spoons?|bowls?)\b",
     "Food-safe woods: cherry, hard maple, walnut, beech, birch and olive are the usual for boards, spoons and bowls, "
     "close-grained and hard. Red oak is safe but open-grained, so it holds food and water. Skip cedar, pine (soft, "
     "resinous) and most exotics with a known toxicity (some rosewoods and cocobolo irritate the skin and lungs). The "
     "finish matters too: mineral oil, board butter, or a cured oil. On the farm, wilted wild cherry leaves are a "
     "poison to livestock; the wood is fine."),
    (r"\b(?:spoons?|boards?|bowls?|wood)\b[^?]*\b(?:fuzzy|rough|furry|grain raised|raised grain)\b[^?]*\b(?:wash\w*|wet)\b|"
     r"\b(?:raised grain|grain raising)\b",
     "Fuzzy after washing is raised grain: water swells the cut fibers. Fix it once and it mostly stays fixed: wet "
     "the piece, let it dry, then sand lightly with 320 or rub it with a brown paper bag or a smooth stick to "
     "burnish it, and oil it again. On a new piece, do that (whisker it) once or twice before the last sanding and "
     "the first oil."),
    (r"\b(?:dry\w*|season\w*)\b[^?]*\b(?:bowl blanks?|turning blanks?|green bowls?|blanks?)\b",
     "Drying a bowl blank: either rough-turn it green to walls about 10% of its diameter and dry that slowly (a "
     "paper bag with its own shavings, or buried in them, out of sun and drafts, weighed weekly until the weight "
     "stops dropping, usually 2 to 4 months), or seal a whole blank's end grain with a wax sealer (Anchorseal) and "
     "wait about a year per inch of thickness. Cut the pith out first or it cracks from there. Then turn it to final "
     "and finish."),
    (r"\b(?:best|what|which)\b[^?]*\bglue\b[^?]*\b(?:cutting boards?|butcher block|boards?)\b",
     "Glue for a cutting board: Titebond III, which is waterproof and approved for indirect food contact once cured; "
     "Titebond II works too. Glue the faces fresh from the planer, a thin even coat on both, clamped until a little "
     "squeeze-out beads (not starved, not crushed), and wait 24 hours before planing or using it. Epoxy is "
     "unnecessary for ordinary woods; oily exotics like teak take a wipe of acetone first."),
    (r"\b(?:sharpen\w*|hon\w*|burnish\w*|tune)\b[^?]*\b(?:card )?scrapers?\b",
     "Sharpening a card scraper: file the edges straight and square (the file held flat, the scraper in a vise), hone "
     "the edge and both faces flat on a stone to take the file marks off, then draw a burnisher (or a hard screwdriver "
     "shank) along each face a few times to push the steel out, and along the edge at about 5 to 10 degrees to turn "
     "the hook. Light pressure turns a better hook than heavy. It should take shavings, not dust; when it dulls, "
     "flatten the hook and turn it again, then re-file after several times."),
)



def craft_rule(context, words: str = "") -> Optional[str]:
    """Pure logic but for his country. The craft or trade's first steps his words ask about (`WOOD_SIX`, the wood shop
    asked about, sweep 177, last of all: mineral oil's cure, a cracked bowl, no jointer, food-safe woods, raised grain,
    a bowl blank, the glue for a board, a card scraper and a saw's burn marks; `MEND_THREE`, mending said as
    it is, sweep 131: its overalls buckle first, ahead of the backpack strap, and its lost button, broken zipper, holed
    work gloves, boots coming apart and pilling last of all, so older answers stand; `MEND_TWO`, a mending
    basket's questions and a bird feeder, first; `MEND_HOW`, `WOOD_HOW`, then
    `RULES`: an answer, or a function of his context for one with money in it), or None. `POWER_TOOLS` (saws, drills, grinders,
    sanders, nailers, compressors, batteries and bits) first, then `SEWING` (the machine, garments and quilting), then `CHAINSAW` (saws, chains,
    felling, limbing, firewood and arborists), then `WELDING` (machines,
    settings, faults, positions, metals, gear and fumes), then `EPOXY` (river tables,
    molds, pours, curing, finishing and epoxy safety), then `PRINTING` (3D printing's
    setup, filament, fixes, design and selling), then `BOARDS` (making,
    finishing, caring for and selling cutting boards), then `KNIVES` (steel, heat
    treating, grinding, handles, sheaths and selling), then `POTTERY` (throwing,
    drying, glazing and firing), then `WORKSHOP` (setting up a
    shop, its tools, dust, power, safety and jigs), then `FINISHING` (polyurethane, oils with `_RAGS`, shellac, lacquer, stain, fixes,
    refinishing and food safety), then `LEATHERGOODS` (belts,
    wallets and small goods, dye, stamping and tooling, hardware, glue and care, pricing: `_leather_price`),
    then `JOINERY` (the joints,
    glue and clamps, wood movement, furniture builds, squaring, chairs, steam bending, milling and the saw's safety)
    first, then `LUMBER` (sawing, drying
    and storing lumber, finding wood, figure and burls, woods by use and danger, a walnut log's worth in his currency:
    `_walnut_log`) first, then `WOODTURN` (green spoons
    and bowls, the lathe, spalted wood, filling cracks, oils and their rags, coats, stain and slabs) first, then
    `SOAP` (lye's danger and a
    splash, a lye calculation, soda ash, melt-and-pour, body butter, beard oil, pricing soap, a wax's flash point) is
    checked first, then `CLAY` (clay, pots, baskets, ink, paint
    and brooms), then `FIBER` (fleece to
    cloth) is checked first, then `LEATHER` (hides, leather and fiber), then `HOMEMADE` (soap, candles, salves and the home apothecary); `WOOD_THREE`,
    a third round of woodworking, is checked next, and `WOOD_FOUR` (the wood shop's troubles said as they are:
    warping, splitting, a cloudy finish, a drying bowl cracking, a dull blade, tearout, sap through paint) last,
    filling only what the older rows don't answer; then `WOOD_FIVE[2:]` (a stripped screw, a clamp's black stain, a dust
    collector losing suction, a saw cut wandering, a smelly cutting board: sweep 155), with its gappy dovetails and
    pocket screws poking through ahead of everything; then `SOAP_TWO[3:]` (lye-heavy soap, soap that lost its scent
    or won't leave the mold, a mushrooming wick, frosting, a candle pulling from the jar, a weak smell, cracking wax, a
    dripping beeswax candle, a greasy salve: sweep 161), its bath bombs crumbling or not fizzing and bubbles on melt-and-pour
    soap first of all."""
    said = str(words or "")
    for pattern, answer in SOAP_TWO[:3] + WOOD_FIVE[:2] + MEND_THREE[:1] + MEND_TWO + POWER_TOOLS + SEWING + CHAINSAW + WELDING + EPOXY + PRINTING + BOARDS + KNIVES + POTTERY + WORKSHOP + FINISHING + LEATHERGOODS + JOINERY + LUMBER + WOODTURN + SOAP + CLAY + FIBER + LEATHER + HOMEMADE + MEND_HOW + WOOD_HOW + RULES + WOOD_THREE + WOOD_FOUR + MEND_THREE[1:] + WOOD_FIVE[2:] + SOAP_TWO[3:] + WOOD_SIX:  # soap, candles and salves, mending, the wood shop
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
