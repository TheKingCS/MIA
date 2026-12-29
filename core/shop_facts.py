"""
core.shop_facts
=================

The workshop's and the job site's reference facts, in code (a shop sweep, 2026-12-02: each went to the model):

- **Pilot holes** (`pilot_hole`): for wood screws by gauge (#6 to #12) and lag screws by diameter (1/4 to 1/2 in), in
  softwood and hardwood, from the usual charts (`SCREW_PILOTS`, `LAG_PILOTS`).
- **A joist's span** (`span_for`): the floor joist spans core/build_calcs uses (`JOIST_SPANS`, kept below the weakest
  common species in the IRC's table), with the code-and-span-table note.
- **Concrete and masonry** (`CONCRETE`, checked before `RULES`; a concrete and masonry sweep, 2026-12-12): mixing,
  the mix and mortar ratios, rebar, footings and the frost line, finishing, when to walk on it, cracking and control
  joints, cold weather, crack and floor repair, block, mortar, repointing, stone walls, pavers, sealing, staining,
  bagged brands and yield, cement against concrete, forms, countertops, hydraulic cement, a wet block wall, a shed
  pad and a hot tub pad. Wet concrete and lime burn skin; footings and structural walls go by the local code.
- **Natural building** (`NATURAL`, after `CONCRETE`; a natural building sweep, 2026-12-12): log cabins (drying,
  wood, notching, chinking, peeling, hewing), cob, straw bale, earthbag, adobe, rammed earth, cordwood and
  earth-sheltered houses, lime and earthen plaster, timber frames and pegging, sod roofs, shakes, thatch, pole barn
  posts, a rocket mass heater (a CO alarm and the inspector's or insurer's okay), a cob oven, earthen floors, wattle
  and daub. A house to live in goes through the building department.
- **Outbuildings' troubles** (the top of `OUTDOOR`; a thirty-seventh mixed sweep, 2026-12-14): loose, rotting,
  popping or splintering deck boards, a rotting shed floor, a shed or barn door, sagging woven wire, a clogged
  culvert, a leaning retaining wall, a rusting barn roof, a coop door, torn greenhouse plastic, wobbly porch steps.
- **Roofs and siding** (`ROOF`, after `NATURAL`; a roofing and siding sweep, 2026-12-12): metal roofing screws and
  metal over shingles, shingling, squares, pitch, drip edge, ice and water shield, underlayment, flashing, a leaking
  skylight, ridge and soffit vents, gutters, fascia, vinyl, board and batten and T1-11 siding, house wrap, painting
  siding (lead before 1978), shed and lean-to roofs, rafters, walking on metal. Roof answers carry `_FALL` (a
  harness and anchor), ladder answers `_LADDER`.
- **Rules of thumb** (`shop_rule`, `RULES`): stud spacing, framing nails, deck screws (and treated lumber's
  fasteners), a screw's length, a drain's slope, a sheet's weight, sandpaper grits; and metal and mending (2026-12-11): welding,
  MIG against stick, cutting and drilling metal, (a metalwork sweep, 2026-12-11) flux-core, a 120 V welder,
  striking an arc, holes in a weld, a helmet's shade, galvanized (zinc fumes), thin sheet, cast iron, MIG gas and
  settings, undercut, cleaning before welding (never brake cleaner), a welding blanket, grinder discs, a cutting torch,
  a plasma cutter, a broken bolt, sharpening a drill bit, (a thirty-first mixed sweep, 2026-12-14) a drifting
  bandsaw blade, a sticking welding rod, a shop vac, a spitting sprayer, jointer ridges, lathe chatter, clogging
  sandpaper, a hot extension cord, tools kept from rust, bending steel, tapping threads, a stripped screw, a rusted bolt, a tarp, a rope
  splice, a leaking hose; and building, fencing and the lane (2026-12-11): a post in concrete, woven wire, an H
  brace, an electric fence, concrete by hand, a slab, a shed's foundation, framing, rafters, a metal roof, insulating a
  shed, drywall, a flapper, PEX, power to a shed, a deck, a level floor, stairs, a retaining wall, a gate, a pole barn,
  a gravel drive, a pothole, a culvert, a chicken run. A building sweep two (2026-12-11, the first rows): testing,
  sizing and grounding an electric fence, building a gate, squaring a foundation, a brick path, a hoop house, a compost
  bin, a rain barrel stand, a muddy drive, grading for drainage, a French drain, a pond, a woodshed, a goat shelter.
  A fencing and pasture sweep (2026-12-11, the first rows): corner posts, barbed wire's tension, high-tensile,
  T-posts at corners, driving and pulling them, cattle panels, hanging a gate, deer fences, a dog digging under, a
  washed-out drive (a muddy paddock joins the muddy-drive row, a dragging gate the sagging-gate row).

Usual trade figures, said as such; local code has the last word. Read only.
An outdoor building sweep (2026-12-13) puts `OUTDOOR` first: a deck's ledger, its wood, staining and sealing, a
rotten board, stairs and railings, leveling for a patio, a shed and its floor, a pergola, a walkway, a fire pit, a
carport, downspouts, a dry well, standing water, a ramp, a porch roof and screening a porch.
"""

from __future__ import annotations

import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

# wood screws: gauge -> (softwood, hardwood) pilot bit
SCREW_PILOTS = {6: ("5/64", "3/32"), 8: ("3/32", "7/64"), 10: ("7/64", "1/8"), 12: ("1/8", "9/64"), 14: ("9/64", "5/32")}
# lag screws: diameter -> (softwood, hardwood) pilot bit for the threaded part (the shank's hole is the lag's own size)
LAG_PILOTS = {"1/4": ("5/32", "3/16"), "5/16": ("3/16", "7/32"), "3/8": ("1/4", "9/32"), "1/2": ("5/16", "3/8")}


_NOT_WOOD_SCREW = re.compile(r"\bmachine screws?\b|\b\d{1,2}-\d{2}\b|\b1/4-20\b|\btap\b|\bbolts?\b|\bdrywall screws?\b|"
                             r"\bself[- ]tapping\b|\bsheet metal\b|\bconcrete\b|\bmasonry\b|\btapcons?\b|\b(?:flag)?stone\b|"
                             r"\bbrick\b|\bblock\b|\bmetal\b|\bsteel\b", re.I)


def pilot_hole(context, words: str = "") -> str:
    """For "what size pilot hole for a #8 screw?" or "what drill bit for a 1/4 inch lag screw?": the bit in softwood
    and hardwood (`SCREW_PILOTS`, `LAG_PILOTS`), lags by the whole word only ("flagstone" isn't one); a machine screw,
    a bolt, a drywall or masonry screw said as needing something else, never a wood screw's pilot (the review,
    2026-12-02); the chart when the size isn't one of them."""
    said = str(words or "").lower()
    lag = re.search(r"\b(1/4|5/16|3/8|1/2)\s*(?:\"|in(?:ch)?)?\s*(?:x\s*\d[\d/ ]*\s*(?:\"|in(?:ch)?)?\s*)?lags?\b", said)
    if lag or re.search(r"\blag(?:s| screws?| bolts?)?\b", said):
        size = lag.group(1) if lag else None
        if size in LAG_PILOTS:
            soft, hard = LAG_PILOTS[size]
            return (f"A {size} in lag screw: a {soft} in pilot in softwood, {hard} in hardwood, as deep as the threads "
                    f"go; through the piece being fastened, a {size} in clearance hole for the shank. A washer under the "
                    "head, and drive it with a wrench or impact on low so it doesn't strip.")
        return ("Lag screw pilots (softwood / hardwood): 1/4 in: 5/32 / 3/16; 5/16: 3/16 / 7/32; 3/8: 1/4 / 9/32; "
                "1/2: 5/16 / 3/8. The piece being fastened gets a clearance hole the lag's own size.")
    if _NOT_WOOD_SCREW.search(said):
        return ("That isn't a wood screw's pilot: a machine screw takes a tap drill for its thread (8-32 a #29 bit, "
                "10-24 a #25, 1/4-20 a #7), a bolt a clearance hole about 1/16 in over its size, a drywall screw no "
                "pilot at all, and a masonry screw the carbide bit its box names.")
    gauge = re.search(r"#\s*(\d{1,2})\b|\bno\.?\s*(\d{1,2})\b|\b(\d{1,2})\s*(?:gauge|ga)\b", said)
    number = int(next(g for g in gauge.groups() if g)) if gauge else None
    if number in SCREW_PILOTS:
        soft, hard = SCREW_PILOTS[number]
        return (f"A #{number} wood screw: a {soft} in pilot in softwood, {hard} in hardwood (and a countersink for a "
                "flat head). Near an end or in brittle wood, go up a size; self-drilling construction screws need none "
                "in softwood.")
    return ("Wood screw pilots (softwood / hardwood): #6: 5/64 / 3/32; #8: 3/32 / 7/64; #10: 7/64 / 1/8; #12: 1/8 / "
            "9/64; #14: 9/64 / 5/32. Hold the bit against the screw: it should hide the shank, not the threads.")


def span_for(context, words: str = "") -> str:
    """For "how far can a 2x8 span?": the floor joist span core/build_calcs uses for the size (16 in on center, 40 psf
    live load, below the weakest common species), with its code note; every size when none is named; a header, beam,
    rafter, deck joist or 24 in spacing pointed to its own table with no number, and a 2x4 or a beam's "12x8" never
    read as a joist (the review, 2026-12-02)."""
    from core.build_calcs import CODE_NOTE, JOIST_SPANS

    said = str(words or "").lower()
    other = re.search(r"\b(header|beam|girder|rafter|ridge|deck joist|deck|ledger|lintel|purlin|truss)s?\b", said)
    if other or re.search(r"\b24\s*(?:in(?:ch(?:es)?)?|\")?\s*(?:o\.?c\.?|on cent(?:er|re))\b", said):
        what = {"deck": "a deck joist", "deck joist": "a deck joist"}.get(other.group(1), f"a {other.group(1)}") if other \
            else "a joist at 24 in on center"
        return (f"{what[0].upper() + what[1:]} has its own span table (the IRC's tables for headers and beams, rafters, "
                "and deck joists and beams are each different from a floor's), by its load, species and grade, so I "
                f"won't give a floor joist's number for it. {CODE_NOTE}")
    found = re.search(r"(?<![\d.])2\s*x\s*(4|6|8|10|12)\b", said)
    if found and found.group(1) == "4":
        return "A 2x4 isn't sized as a floor joist: the smallest the floor table has is a 2x6. " + CODE_NOTE
    size = f"2x{found.group(1)}" if found else None
    spans = dict(JOIST_SPANS)
    feet = lambda value: f"{int(value)} ft" + (f" {round((value % 1) * 12)} in" if value % 1 else "")  # noqa: E731
    if size:
        lead = f"A {size} floor joist at 16 in on center spans about {feet(spans[size])} (40 psf live load)."
    else:
        lead = ("Floor joists at 16 in on center (40 psf live load): " + ", ".join(f"{name} about {feet(span)}"
                                                                             for name, span in JOIST_SPANS) + ".")
    return (f"{lead} That's kept below the weakest common species; Douglas fir and better grades span more, 24 in "
            f"spacing less, and a deck, a rafter or a header is its own table. {CODE_NOTE}")


# (what his words ask, the answer), checked in order; each row asks for its own subject, so a grinder's grit, a
# machine screw's length or a bag of mud's weight is never the wood shop's (the review, 2026-12-02)
_NOT_WOOD = r"(?![^?]*\b(?:grinder|grinding|concrete|sharpen\w*|chisel|knife|knives|blade|car|auto|paint(?:ed)? car|headlight|flap|steel|metal|aluminum|lawn|sandbox|sealer|glass|stone|tile|whetstone|wet sand\w*)\b)"
# Concrete and masonry, checked first (a concrete and masonry sweep, 2026-12-12: 34 of 40 went to the model). Wet
# concrete and mortar burn skin (lime): gloves, long sleeves and eye protection. Structural work (footings, walls over
# about 3 ft, a slab under a building) goes by the local code and its inspector.
CONCRETE = (
    (r"\bhow (?:do|can|should) (?:i|we|you) mix concrete\b|\bmix\w*\b[^?]*\bconcrete\b[^?]*\b(?:by hand|wheelbarrow|mixer)\b",
     "Mixing concrete: a wheelbarrow or mixing tub with a hoe, or a drum mixer. Bagged mix: pour in most of the water "
     "the bag names first (about 3 quarts for an 80 lb bag), add the dry mix, and work it until evenly wet with no dry "
     "pockets, like thick oatmeal that holds its shape; add water only a little at a time. Too wet is weak and "
     "cracks. Gloves, eye protection and long sleeves: wet concrete burns skin. Use it within about an hour."),
    (r"\bratio\b[^?]*\bconcrete\b|\bconcrete\b[^?]*\b(?:ratio|mix ratio|proportions?)\b",
     "A concrete mix from scratch: 1 part Portland cement, 2 parts sand, 3 parts gravel by volume (1:2:3), with about "
     "half as much water as cement by weight (a 0.5 water-cement ratio), mixed to a thick, workable paste. For "
     "footings and slabs, about 1:2:4 is common too. Less water is stronger. For small jobs, bagged mix is easier "
     "and consistent."),
    (r"\brebar\b|\bwire mesh\b[^?]*\b(?:slab|concrete)\b|\breinforc\w*\b[^?]*\b(?:slab|concrete)\b",
     "Reinforcing a slab: rebar (#3 or #4 on a grid about 18 to 24 inches) or welded wire mesh, held up in the middle "
     "of the slab's thickness on chairs or bricks (lying on the ground it does nothing). It holds cracks tight rather "
     "than stopping them. A small walkway can skip it with control joints; a driveway, a shed floor, or anything "
     "carrying weight should have it. Fiber mix adds a little crack resistance."),
    (r"\bhow (?:deep|wide|thick|big)\b[^?]*\bfootings?\b|\bfootings?\b[^?]*\b(?:pour|how|deep|depth|size|wide)\w*\b|\b(?:pour|dig)\w*\b[^?]*\bfootings?\b",
     "Footings: dug below the frost line (your county's building office sets the depth: from about 12 inches in the "
     "South to 48 or more in the north), on undisturbed soil, typically twice as wide as the wall or post they carry "
     "and as deep as the wall is wide (a 16 inch wide, 8 inch thick footing under an 8 inch block wall), with rebar "
     "and the inspector's check before the pour where a permit applies. Pour them level, and let them cure several "
     "days before building on them."),
    (r"\bfrost (?:line|depth)\b",
     "The frost line is how deep the ground freezes in your area in winter. Footings and posts go below it, or frost "
     "heave lifts and cracks them. It runs from near zero in the Deep South to 4 to 5 ft in the far north; your "
     "county's building department sets the local figure (it's in the code)."),
    (r"\bfinish\w*\b[^?]*\bconcrete\b|\bconcrete\b[^?]*\bfinish\w*\b|\bbroom finish\b|\btrowel\w*\b[^?]*\bconcrete\b",
     "Finishing concrete: screed it level with a straight board in a sawing motion, then float it with a bull float "
     "to push the stones down. Wait until the bleed water on top is gone (it holds a thumbprint about 1/4 inch deep), "
     "then edge the sides, cut control joints with a groover, and float it again. Trowel it smooth for indoors, or "
     "drag a broom across for a non-slip outdoor finish. Never trowel while water's on top: it weakens the surface."),
    (r"\bwalk\w*\b[^?]*\b(?:on )?(?:new |fresh )?concrete\b|\bdrive\w*\b[^?]*\b(?:on )?(?:new |fresh )?concrete\b",
     "New concrete: walk on it after about 24 to 48 hours, light use after a week, a car after about 7 days (a heavy "
     "truck or equipment after 28, when it's near full strength). Keep it damp the first week (mist it or cover it "
     "with plastic) so it cures strong, and keep it from freezing."),
    (r"\b(?:keep|stop|prevent)\w*\b[^?]*\bconcrete\b[^?]*\bcrack\w*\b|\bcontrol joints?\b|\bexpansion joints?\b",
     "Keeping concrete from cracking (it always cracks some): a firm, compacted gravel base; not too much water in the "
     "mix; rebar or mesh in the middle; control joints cut a quarter of the thickness deep, spaced no more than 2 to 3 "
     "times the slab's thickness in feet (every 8 to 12 ft for a 4 inch slab) so it cracks there neatly; and a slow, "
     "damp cure for a week. Expansion joints (a foam strip) go where it meets a wall or another slab."),
    (r"\bconcrete\b[^?]*\b(?:cold|winter|freez\w*)\b|\b(?:cold|winter)\b[^?]*\bpour\w*\b[^?]*\bconcrete\b",
     "Pouring concrete in cold weather: it must not freeze for the first several days until it reaches about 500 psi "
     "(about 2 days). Don't pour on frozen ground. Use warm water and an accelerator or a high-early mix, then cover "
     "it with insulated blankets or straw under plastic for 3 to 7 days. Below about 40 F it barely gains strength, "
     "and below 25 F it's best to wait, or tent and heat it (vent any heater's fumes)."),
    (r"\b(?:fix|repair|fill|patch|seal)\w*\b[^?]*\bcrack\w*\b[^?]*\bconcrete\b|\bconcrete\b[^?]*\bcrack\w*\b[^?]*\b(?:fix|repair|fill)\w*\b|"
     r"\b(?:concrete|slab|patio|sidewalk|driveway)\b (?:is |keeps )?(?:cracking|cracked)\b(?![^?]*\b(?:wide|inch|growing|bulg\w*|lean\w*)\b)|"
     r"\b(?:patch|repair|resurface)\w*\b[^?]*\bconcrete (?:floor|slab|step|steps|driveway|walk)\b",
     "Fixing concrete cracks: clean out the crack with a wire brush and a vacuum. Thin cracks under 1/4 inch: a "
     "concrete crack sealant or caulk (polyurethane flexes). Wider: undercut it slightly, wet it, and pack in a "
     "vinyl patching compound or mortar, trowel it smooth. Spalled or worn areas: a bonding agent, then a "
     "resurfacer spread thin. A crack that keeps widening, or one side higher than the other, is the ground moving "
     "under it: that's a foundation question for a pro."),
    (r"\bwaterproof\w*\b[^?]*\b(?:block|basement|foundation|concrete) walls?\b|\b(?:block|basement) walls?\b[^?]*\b(?:leak\w*|wet|damp|waterproof\w*)\b",
     "Waterproofing a block wall: first move the water away outside: gutters and downspouts carried 6 to 10 ft out, "
     "the soil sloped away from the house 6 inches over 10 ft. Inside, plug leaks with hydraulic cement and roll on "
     "two coats of a masonry waterproofing paint. The lasting fix is outside: dig down, damp-proof membrane, and a "
     "drain tile; or an inside drain and sump. Persistent water or a bowing wall is for a foundation contractor."),
    (r"\b(?:lay|laying|stack|build)\w*\b[^?]*\b(?:concrete |cinder )?blocks?\b(?![^?]*\bretaining\b)|\bblock wall\b(?![^?]*\b(?:waterproof|seal|leak)\w*\b)",
     "Laying concrete block: on a level footing, snap a chalk line and lay the corners first, checked level, plumb and "
     "square, then string a line between them for each course. Mortar (3/8 inch joints) on the footing and the "
     "block's face shells, each block pressed into place and tapped level, the joints staggered half a block. Strike "
     "the joints when thumbprint-hard. Fill the cores with rebar and concrete where the code calls for it."),
    (r"\bmix\w*\b[^?]*\bmortar\b|\bmortar\b[^?]*\b(?:ratio|mix|proportions?)\b",
     "Mortar: Type N (1 part Portland cement, 1 lime, 6 sand) for most above-ground walls and repointing old brick; "
     "Type S (1:1/2:4.5) for below grade, retaining walls and block foundations. Bagged mortar mix is easiest. Mix "
     "it to a creamy paste like peanut butter that holds on a tilted trowel, small batches you'll use within about "
     "90 minutes. Gloves: lime burns."),
    (r"\brepoint\w*\b|\btuck ?point\w*\b|\bmortar\b[^?]*\b(?:is |keeps )?(?:falling out|crumbling|coming out|loose)\b",
     "Repointing brick: rake out the old, crumbling mortar about 3/4 inch deep (2 to 2.5 times the joint's height) "
     "with a joint raker or grinder (dust mask and goggles), brush and dampen the joints, then pack in new mortar in "
     "layers with a pointing trowel and tool it to match. For old, soft brick use a soft lime mortar (Type N or "
     "O), never harder than the brick, or the brick cracks instead of the joint."),
    (r"\b(?:build|lay|stack)\w*\b[^?]*\b(?:dry[- ]stack\w* )?stone walls?\b|\bdry[- ]stack\w*\b",
     "A dry-stacked stone wall: a trench 6 to 12 inches deep filled with compacted gravel, the wall about half as wide "
     "at the base as it is tall, leaning back into the bank a little (an inch per foot of height). Big stones at the "
     "bottom, each one on two below (\"one over two, two over one\"), long ones (through-stones) across the wall every "
     "few feet, small stones packed into the middle, flat caps on top. Under about 3 ft without engineering."),
    (r"\b(?:lay|install|put down)\w*\b[^?]*\bpavers?\b|\b(?:base|under)\b[^?]*\bpavers?\b|\bpaver (?:patio|base)\b",
     "Laying pavers: dig out about 7 to 9 inches for a patio (more for a driveway), sloped away from the house 1/4 "
     "inch per foot. Put down 4 to 6 inches of crushed gravel base (3/4 inch minus) in 2 inch layers, each compacted "
     "with a plate compactor, then an inch of screeded concrete sand. Set the pavers in a pattern, edge restraints "
     "around, compact them, then sweep polymeric sand into the joints and mist it."),
    (r"\bseal\w*\b[^?]*\bconcrete\b(?![^?]*\bcrack)|\bconcrete sealer\b",
     "Sealing concrete: wait at least 28 days after the pour. Clean it well (a pressure washer, then let it dry 24 "
     "hours). A penetrating sealer (silane or siloxane) for driveways and walks, invisible and lasting years; an "
     "acrylic sealer for a sheen on patios. Two thin coats with a roller or sprayer, not puddled. Reseal every 2 to "
     "5 years."),
    (r"\bstain\w*\b[^?]*\bconcrete\b|\bconcrete stain\b",
     "Staining concrete: clean and etch it (or a pressure wash) so it takes the stain; acid stain reacts with the "
     "concrete for mottled, natural colors (rinse and neutralize after), water-based stain gives even, wider colors. "
     "Test a hidden spot, apply it in thin coats with a sprayer, let it dry, then seal it. Gloves, goggles and air "
     "with acid stain."),
    (r"\bquikrete\b[^?]*\bsakrete\b|\bsakrete\b[^?]*\bquikrete\b",
     "Quikrete and Sakrete are two brands of the same kinds of bagged mixes (concrete, mortar, sand mix, fast-setting "
     "post mix), made to the same standards; the color of the bag tells the mix, not the brand. Pick by the product "
     "(a 4000 psi or 5000 psi concrete for slabs, fast-setting for posts) and what your store carries."),
    (r"\b(?:how much|how many)\b[^?]*\bbag\b[^?]*\bconcrete\b[^?]*\bcover\w*\b|\bbag of concrete\b[^?]*\b(?:cover|yield|make)\w*\b",
     "A bag of concrete's yield: an 80 lb bag makes about 0.6 cubic foot, a 60 lb about 0.45, a 40 lb about 0.3. At "
     "4 inches thick, an 80 lb bag covers about 2 square feet. A cubic yard is about 45 bags of 80 lb, so past about "
     "a yard, a ready-mix truck is cheaper and easier. Ask \"how much concrete for a 10 by 10 slab?\" for the sums."),
    (r"\bdifference\b[^?]*\bcement\b[^?]*\bconcrete\b|\bcement\b[^?]*\b(?:vs\.?|or|versus)\b[^?]*\bconcrete\b",
     "Cement is the powder (Portland cement) that hardens with water; concrete is cement mixed with sand, gravel and "
     "water, the strong building material. Mortar is cement, lime and sand without gravel, the glue between bricks "
     "and blocks. So a \"cement sidewalk\" is really concrete."),
    (r"\b(?:build|make|set)\w*\b[^?]*\bconcrete forms?\b|\bforms? for (?:a |the )?(?:slab|concrete|pad|footing)\b|\bform\w* (?:a )?(?:slab|pad)\b",
     "Concrete forms: 2 by 4s for a 4 inch slab (2 by 6s for thicker), set on edge along string lines, staked every 3 "
     "to 4 ft from outside, with the top edges level (or sloped 1/8 to 1/4 inch per foot to drain). Screws, not nails, "
     "so they come apart. Check the corners square by the 3-4-5 rule. Oil the inside faces so they release, and brace "
     "them well: wet concrete pushes hard."),
    (r"\bconcrete counter ?tops?\b",
     "A concrete countertop: a form of melamine board built upside down (the bottom of the form becomes the top), "
     "seams caulked; a countertop mix (high-strength with fibers) poured 1.5 to 2 inches thick with mesh or rebar in "
     "the middle; vibrated by tapping the form to remove bubbles; cured damp under plastic for a week; then flipped, "
     "polished and sealed with a food-safe sealer. It's heavy: about 25 lb a square foot."),
    (r"\bhydraulic cement\b",
     "Hydraulic cement sets in 3 to 5 minutes, even against running water, and expands as it sets: for plugging active "
     "leaks and holes in basement walls and around pipes. Chisel the hole wider at the back than the front, mix "
     "small amounts (it sets fast), push it in and hold it a few minutes. It's a patch, not a cure for a wet wall."),
    (r"\blevel\w*\b[^?]*\b(?:ground|site|pad)\b[^?]*\bshed\b|\bshed\b[^?]*\blevel\w*\b|\bgravel pad\b|\bshed (?:base|foundation|pad)\b",
     "A shed pad: mark it a foot bigger all round than the shed, strip the sod and topsoil, and level it by digging the "
     "high side (not filling the low with loose dirt). Treated 4 by 6 timbers or landscape timbers for a frame, "
     "landscape fabric, then 4 to 6 inches of crushed gravel (3/4 inch minus) in layers, each compacted, raked "
     "level. Gravel drains, so the floor stays dry; concrete blocks or skids on top for the shed."),
    (r"\b(?:concrete )?pad\b[^?]*\bhot tub\b|\bhot tub\b[^?]*\b(?:pad|slab|base)\b",
     "A hot tub's pad: a filled tub weighs 3,000 to 6,000 lb or more, so a 4 to 6 inch concrete slab with rebar or "
     "mesh on 4 inches of compacted gravel, level, a little bigger than the tub (check its manual's spec). Pavers on "
     "a compacted base or a rated prefab pad can work for smaller tubs. A deck needs an engineer's check. Plan the "
     "electric (a GFCI disconnect, usually 240 V) with an electrician before the pour."),
)

# Natural building, checked after `CONCRETE` (a natural building sweep, 2026-12-12: 34 of 40 went to the model, two
# more got the wrong answer). A house to live in still goes through the local building department; several of these
# (cob, straw bale, earthbag, rammed earth) are allowed by permit or appendix in some places and not others.
NATURAL = (
    (r"\b(?:build|building)\b[^?]*\blog (?:cabin|home|house)\b",
     "A log cabin, in outline: a permit and plan first (logs settle, so doors, windows and stairs need settling "
     "gaps). A foundation of concrete piers or a stem wall that keeps the bottom log 18 inches off the ground. Sill "
     "logs, then each course notched over the one below (saddle notches are the simplest), alternating butt and top "
     "ends to keep it level, with a gasket or chinking between; window and door openings cut after, framed with "
     "slotted bucks. A wide roof overhang keeps rain off the logs. Logs peeled and dried, or let it settle a year "
     "before finishing inside."),
    (r"\b(?:how long|dry|season)\w*\b[^?]*\blogs?\b[^?]*\b(?:cabin|build\w*)\b|\blogs?\b[^?]*\bdry\b[^?]*\bbefore\b",
     "Logs for a cabin: peel them and let them dry 6 to 12 months stacked off the ground on stickers under a roof, "
     "or build green and let the walls settle (green logs shrink about 6 percent in height, so plan for an inch or "
     "more per 8 ft of wall). Standing dead trees (killed by beetles or fire, still sound) are already dry."),
    (r"\b(?:best|what)\b[^?]*\b(?:wood|trees?|logs?)\b[^?]*\blog (?:cabin|home|house)\b",
     "Woods for a log cabin: straight, slowly tapering softwoods: Eastern white pine, lodgepole pine, Douglas fir, "
     "Western red cedar and spruce. Cedar and larch resist rot best. Hardwoods work but are heavy, twist as they dry "
     "and are hard to notch. Whatever you have locally that's straight, 8 to 14 inches across, and cut in winter."),
    (r"\bnotch\w*\b[^?]*\blogs?\b|\bsaddle notch\w*\b|\blog notch\w*\b",
     "Notching logs: the saddle notch is the simplest. Roll the log into place over the one below, scribe the "
     "lower log's outline onto it with a scriber or compass, roll it back, and cut out the scribed hollow on the "
     "underside with a chainsaw and axe or gouge so it sits down snugly. Cutting it on the underside sheds water. "
     "Dovetail and Scandinavian full-scribe notches are tighter but slower."),
    (r"\bchink\w*\b",
     "Chinking a log cabin: fill the gaps between logs. Traditionally wood strips or stones with a mortar of lime, "
     "sand and a little cement (or clay and straw); today a flexible acrylic log chinking over a foam backer rod, "
     "applied once the logs have dried and settled, so it moves with them. Keep it under a wide overhang."),
    (r"\bpeel\w*\b[^?]*\blogs?\b|\bdebark\w*\b",
     "Peeling logs: easiest in spring and early summer when the sap is running and the bark slips off; use a "
     "drawknife (or a bark spud) with the log at waist height on sawhorses. Peel every bit, or insects and rot get in "
     "under it. Winter-cut logs peel harder: a drawknife or a power debarker on a grinder."),
    (r"\bcob\b[^?]*\b(?:mix|ratio|recipe|make|making)\b|\b(?:mix|make|making)\w*\b[^?]*\bcob\b(?![^?]*\b(?:house|oven|wall)\b)",
     "Cob: clay subsoil, sand and straw. Typically about 1 part clay soil to 2 or 3 parts sharp sand, enough water to "
     "make it plastic, and long straw mixed in last, trodden together on a tarp. Test with small bricks first: if "
     "they crack, add sand; if they crumble, add clay. A good mix holds a squeezed ball with no cracks."),
    (r"\b(?:build|building)\b[^?]*\bcob (?:house|home|walls?|cottage)\b",
     "A cob house: a stone or rubble-trench foundation keeping the cob at least 18 inches above the ground, and a "
     "wide roof overhang (\"good boots and a good hat\"). Build walls 18 to 24 inches thick in layers (\"lifts\") of "
     "about a foot a day, each trodden and thumbed into the one below, set window and door frames as you go, then a "
     "breathable lime or earthen plaster, never cement or plastic paint (they trap water). Allowed by permit in "
     "some places."),
    (r"\bplaster\w*\b[^?]*\bstraw ?bales?\b|\bstraw ?bale\b[^?]*\bplaster\w*\b",
     "Plastering straw bale walls: trim and fill the bale faces, then three coats of clay or lime plaster: a scratch "
     "coat worked well into the straw, a brown coat to true it up, and a thin finish coat, each kept damp while it "
     "cures. Lime outside for weather; clay is fine inside. Never cement stucco or a vapour barrier: the bales must "
     "breathe or they rot."),
    (r"\bstraw ?bale\b[^?]*\b(?:house|home|walls?|build\w*)\b(?![^?]*\bplaster)",
     "A straw bale house: dry, tight bales of wheat, rice or rye straw (not hay), stacked like bricks on a raised "
     "foundation with a moisture break, pinned and compressed under a top plate (load-bearing) or set inside a post "
     "and beam frame (infill, simpler to permit). Keep the bales dry above all, through building and after: a wide "
     "overhang and a breathable lime or clay plaster both sides. The IRC has an appendix for it."),
    (r"\b(?:make|mix|what is)\w*\b[^?]*\blime plaster\b|\blime plaster\b",
     "Lime plaster: hydrated or slaked lime putty mixed with sharp sand, about 1 part lime to 2.5 to 3 parts sand, "
     "with a little fiber (hair or straw) in the first coats. It hardens slowly by taking carbon dioxide from the "
     "air, stays breathable, and resists rain. Keep it damp and out of sun and frost for days while it cures. Lime "
     "is caustic: gloves, long sleeves, goggles, and rinse skin right away."),
    (r"\b(?:make|mix)\w*\b[^?]*\b(?:earthen|clay|mud) plaster\b|\b(?:earthen|clay) plaster\b",
     "Earthen (clay) plaster: clay soil, sand and chopped straw or manure. Screen the clay, soak it, then mix about 1 "
     "part clay to 2 to 3 parts sand and a handful of chopped straw; test patches show whether it cracks (more sand) "
     "or dusts off (more clay). Trowel it on in two or three coats over a damp wall. Best indoors or under a deep "
     "overhang; a lime wash or linseed oil helps outside."),
    (r"\bearth ?bags?\b",
     "An earthbag building: woven polypropylene bags filled with damp subsoil (some clay), laid in courses with two "
     "strands of barbed wire between rows to stop them slipping, each course tamped flat. Domes and round walls are "
     "strongest; openings use forms or bucks. The bags break down in sunlight, so plaster them soon. Allowed by "
     "permit in some places; an engineer for anything big or in earthquake country."),
    (r"\brammed earth\b",
     "Rammed earth: damp subsoil (often with about 5 to 10 percent cement for strength) packed in 6 to 8 inch layers "
     "into sturdy wall forms and pounded hard with a tamper or pneumatic rammer, then the forms come off: walls 12 to "
     "24 inches thick with great thermal mass. Needs a solid foundation, a roof overhang, and an engineer's design "
     "where codes apply."),
    (r"\badobe\b",
     "Adobe bricks: clay soil with enough sand to keep it from cracking (about 1 part clay to 2 or 3 sand), and "
     "chopped straw, mixed wet, pressed into wooden forms (often 10 by 14 by 4 inches) on flat ground, the form lifted "
     "off, the bricks dried a few days flat then on edge for weeks. Laid with a mud mortar of the same mix on a stone "
     "or concrete foundation, then plastered. Best in dry climates."),
    (r"\bpeg\w*\b[^?]*\btimber[- ]?frames?\b|\bdraw[- ]?bor\w*\b|\btrunnels?\b|\btreenails?\b",
     "Pegging a timber frame: draw-boring. Bore the hole through the mortise's cheeks, fit the tenon, mark the hole "
     "on it, take it out and bore its hole about 1/8 inch closer to the shoulder, then drive a tapered, dry, riven "
     "oak peg (often 1 inch) through: the offset pulls the joint tight. Pegs split with the grain, not sawn."),
    (r"\b(?:build|building|raise|raising)\b[^?]*\btimber[- ]?frames?\b|\btimber[- ]?fram(?:e|ing)\b(?![^?]*\b(?:peg|pin)\w*\b)",
     "A timber frame: big posts and beams joined with mortise and tenon joints held by wooden pegs, the walls then "
     "infilled or wrapped. Lay out each piece from a plan, cut the joints on sawhorses (a chisel, a slick, a boring "
     "machine or drill, a saw), test-fit bents (cross-sections of the frame) on the ground, then raise them with a "
     "crew or gin pole and peg them. Use green oak or Douglas fir, or dried pine. An engineer's check for snow and "
     "wind; never stand under a bent being raised."),
    (r"\bmortise and tenon\b(?![^?]*\bcut\w*\b)|\bwhat is a mortise\b",
     "A mortise and tenon: a rectangular hole (the mortise) in one piece and a matching tongue (the tenon) on the end "
     "of the other, fitted together and pinned or glued. The tenon is usually a third of the stock's thickness. It's "
     "the strongest common wood joint, from chairs to timber frames."),
    (r"\bcordwood\b",
     "Cordwood masonry: short, debarked, very dry log rounds (12 to 24 inches long, cedar is best) laid like stacked "
     "firewood in a wall of mortar, with sawdust and lime insulation in the middle between two mortar beads. Dry "
     "wood matters most (wet wood shrinks and leaves gaps). A post frame carries the roof; corners can be stacked "
     "log ends. A wide overhang."),
    (r"\b(?:sod|living|green) roofs?\b",
     "A living (sod) roof: a stout roof built for the wet weight (soil weighs 100 lb or more per square foot when "
     "soaked; an engineer's check), a slope between about 2:12 and 6:12, a fully waterproof membrane (EPDM or pond "
     "liner) with a root barrier, a drainage layer, then 4 to 6 inches of soil or sod held by a timber edge with "
     "drain gaps. Sedum or local grasses. Plan for leaks to be hard to find."),
    (r"\b(?:make|split|rive)\w*\b[^?]*\b(?:wooden |wood |cedar )?(?:shingles|shakes)\b",
     "Making shakes and shingles: straight, knot-free cedar, oak or chestnut cut into 16 to 24 inch bolts, split into "
     "blocks, then rived into thin boards with a froe and mallet, working from the middle out; shingles are shaved "
     "smooth and tapered with a drawknife on a shaving horse, shakes left rough. Laid in courses with a third or less "
     "of each exposed, on spaced battens so they dry."),
    (r"\bhow deep\b[^?]*\bpole barn posts?\b|\bpole barn posts?\b[^?]*\bdeep\b",
     "Pole barn posts: usually 4 ft deep, or below the frost line if that's deeper, in 18 to 24 inch holes, on a "
     "concrete footing pad or collar, with ground-contact treated posts (UC4B) or posts set on concrete piers with "
     "brackets. The engineered plan for your snow and wind loads gives the depth; follow it."),
    (r"\bearth[- ]?sheltered\b|\bbermed (?:house|home)\b|\bunderground (?:house|home)\b",
     "An earth-sheltered house: earth bermed against walls or over the roof for steady temperatures. It needs an "
     "engineer: the soil pushes hard on walls (reinforced concrete or block), and the roof carries tons. Waterproof "
     "membranes and drainage outside every buried wall, sloping away, plus good ventilation and egress windows. The "
     "exposed side faces south."),
    (r"\brocket mass heater\b",
     "A rocket mass heater: a rocket stove's very hot burn (a J-shaped insulated feed and burn tunnel and an "
     "insulated heat riser inside a steel barrel) whose exhaust runs through a long duct buried in a cob or masonry "
     "bench, which soaks up the heat and gives it back for many hours. Indoors it's a solid-fuel heater: the duct "
     "and its chimney must be airtight and properly sized, with a CO alarm in the room, and an inspector's or your "
     "insurer's okay (many don't cover them). Ernie and Erica Wisner's books give tested dimensions."),
    (r"\bcob (?:oven|pizza oven)\b|\b(?:build|make)\w*\b[^?]*\b(?:clay|earth|mud) oven\b",
     "A cob oven: a stand or plinth at working height, an insulating layer (glass bottles in sawdust, or perlite) "
     "under a firebrick hearth, a dome of damp sand shaped as the form, covered with 3 to 4 inches of cob, then an "
     "insulating layer of straw-clay, then plaster. Cut the door (about 63 percent of the dome's height), dig out "
     "the sand, dry it with small fires over a week, and keep it under a roof."),
    (r"\b(?:make|pour|lay|seal|finish)\w*\b[^?]*\b(?:earthen|earth|dirt|adobe) floors?\b|\b(?:earthen|earth) floors?\b",
     "An earthen floor: a compacted gravel base (and a vapour barrier and insulation if you like), then 2 to 4 inches "
     "of a stiff clay, sand and chopped straw mix in one or two layers, troweled flat and left to dry slowly (weeks). "
     "Seal it with several coats of boiled or raw linseed oil thinned with citrus solvent, each soaking in (oily "
     "rags can catch fire: lay them flat outside to dry), then a hard wax. It's soft until the oil cures."),
    (r"\bwattle and daub\b",
     "Wattle and daub: a woven lattice of flexible sticks (hazel, willow) between upright stakes in a frame (the "
     "wattle), daubed both sides with a sticky mix of clay, sand, straw and dung, pressed in and smoothed, then "
     "lime-washed. Used inside timber frames for centuries; it needs a roof overhang to keep it dry."),
    (r"\bthatch\w*\b",
     "A thatched roof: water reed, long straw or local grasses, dried and bundled, laid on a steep roof (45 degrees or "
     "more so water runs off quickly) in overlapping courses from the eaves up, each fixed to the battens with spars "
     "or crooks and beaten tight with a leggett, a foot or more thick. A skilled craft that lasts 20 to 60 years. It "
     "burns readily: spark arrestors on any chimney, and check your insurer and code."),
    (r"\bhew\w*\b[^?]*\b(?:logs?|beams?|timbers?)\b",
     "Hewing a log: snap chalk lines for the beam's faces on the log (dogged up on cribbing), score it with an axe "
     "every few inches down to the line, knock off the chunks between the cuts (juggling), then hew to the line with a "
     "broad axe, its flat side toward the face. Steel-toe boots and shins out of the swing; stand on the log or to "
     "the side so a glance misses your feet."),
)

# Fencing (a fencing sweep, 2026-12-13: 23 of 40 went to the model), checked first: building a fence, concrete or
# gravel, barbed wire, split rail and privacy fences, keeping hens in, a leaning or rotted post, treated posts' life and
# the best wood, cattle and hog panels, a temporary fence, a slope, rabbits, and the property line. Fencing for an
# animal (goats, sheep, horses, pigs, netting) stays core/animal_facts'.
# Decks, sheds and outdoor building (an outdoor building sweep, 2026-12-13: 23 of 40 went to the model): a deck's ledger,
# its wood, staining and sealing, a rotten board, stairs and railings, leveling for a patio, building a shed and its
# floor, a pergola, a walkway, a fire pit, a carport, downspouts, a dry well, standing water, a ramp, a porch roof and
# screening a porch. Checked first.
OUTDOOR = (
    # a thirty-seventh mixed sweep (2026-12-14): decks, sheds, barns and outbuildings' troubles said as they are
    (r"\bdeck ?boards?\b[^?]*\b(?:loose|wobbl\w*|lifting|moving|bouncy|rocking)\b",
     "Loose deck boards: drive each one down with exterior deck screws (two per joist, about 3/4 in in from each "
     "edge), not more nails, since nails work back out. A board that's cupped or split: replace it. If the board "
     "flexes between joists or the joist under it is soft (a screwdriver sinks in), that joist needs sistering or "
     "replacing first."),
    (r"\bdeck\b[^?]*\b(?:rott\w*|soft spots?|spongy)\b",
     "A rotting deck: push a screwdriver into the boards, joists, beams and posts, especially where water sits and "
     "where the ledger meets the house. Soft boards: replace them. Soft joists, beams, posts or the ledger, or the "
     "deck bounces or pulls away from the house: stay off it and get it inspected, since a deck failing at the "
     "ledger collapses all at once. Keep it sealed, the boards spaced for drainage, and leaves swept off."),
    (r"\bdeck\b[^?]*\b(?:nails?|screws?)\b[^?]*\b(?:popp\w*|sticking up|backing out|coming up|working (?:up|out))\b|"
     r"\b(?:popped|popping|raised) (?:deck )?nails\b[^?]*\bdeck\b",
     "Deck nails popping up: the wood swells and shrinks with the weather and works smooth nails out. Pull each one "
     "(a cat's paw) and drive an exterior deck screw beside it into the joist; hammering them back in only lasts a "
     "season. Fill the old hole or leave it. Coated or stainless screws, and a sealer to slow the movement."),
    (r"\bdeck\b[^?]*\b(?:splinter\w*|rough|slivers?|cracking)\b",
     "A splintering deck: dry weathered wood. Sand the rough boards (a pole sander or orbital sander, 60 to 80 grit, "
     "with the grain), pull out the bad splinters, and seal it with a penetrating deck stain or water repellent, "
     "which keeps them down. Boards splintering badly or split along their length: flip them over or replace them."),
    (r"\b(?:shed|barn|coop) floor\b[^?]*\b(?:rott\w*|soft|spongy|giving way|sagging)\b",
     "A rotting shed floor: find the wet first, usually the floor sitting on the ground, a roof or door leak, or no "
     "air under it. Cut out the soft plywood between joists and screw in new exterior or treated plywood on blocking. "
     "Soft joists: sister treated ones alongside. Then get it off the ground (blocks or gravel under the skids, "
     "a few inches of air), and a drip edge and gutters so water runs away."),
    (r"\b(?:shed|outbuilding|garage) doors?\b[^?]*\b(?:won'?t|doesn'?t|will not) (?:close|shut|latch|open)\b|"
     r"\b(?:shed|outbuilding) doors?\b[^?]*\b(?:sticks?|sticking|dragg\w*|sagg\w*)\b",
     "A shed door that won't close: usually the shed racked or settled, or the hinges sagged. Tighten or replace the "
     "hinge screws with longer ones into the frame. Check it's level: shim under the low corner of the floor. A "
     "dragging door: a diagonal brace on the door from the bottom hinge corner up to the latch side holds it "
     "square, and plane the edge that rubs. For a sliding door, see the track."),
    (r"\b(?:barn |sliding )?doors?\b[^?]*\boff (?:the |its )?(?:track|rail|rollers?)\b|\b(?:doors?|sliders?|gates?|it)\b[^?]*\b(?:came|jumped|fell) off (?:the |its )?track\b",
     "A barn door off its track: get help, they're heavy. Lift it back onto the track with the rollers seated, "
     "then find why it came off: a missing end stop, a bent track, worn rollers, or the floor guide at the bottom "
     "gone or loose, which lets it swing out. Fit an anti-jump block or the floor guide, tighten the track's bolts "
     "into solid wood, and clean and grease the rollers."),
    (r"\bwoven wire\b[^?]*\b(?:sag\w*|loose|slack|bowing)\b|\b(?:field|sheep|goat|horse|wire) fence\b[^?]*\b(?:sag\w*|slack)\b|"
     r"^(?![^?]*\b(?:privacy|picket|wood(?:en)?|vinyl|split rail|board|chain ?link)\b)[^?]*?\btighten\w*\b[^?]*\b(?:sagging|saggy|loose|slack) "
     r"(?:wire )?fence\b",  # wire fence, and tightening a sagging one: sweep 507
     "Sagging woven wire: tighten from a solid, braced corner. Unstaple a section, pull it with a stretcher bar and "
     "come-along, and staple it back, angled with the wire not across it. Kinks between posts tighten with crimps "
     "(a tightener tool on the line wires). Sagging at one corner means the brace moved: re-set it first. Tie the "
     "bottom down between posts where animals push under."),
    (r"\bculverts?\b[^?]*\b(?:clogg\w*|blocked|plugged|full|backing up|overflow\w*)\b",
     "A clogged culvert: clear it in dry weather. Rake debris out of both ends, then push a long pole or flush it "
     "with a hose or a pump from the high end; a plumber's snake or a chain pulled through for packed mud. Never "
     "go in or reach into a culvert with water running, it can pin you. Then a trash rack or rocks at the inlet "
     "and clear it after each storm."),
    (r"\bretaining walls?\b[^?]*\b(?:lean\w*|bulg\w*|tilt\w*|bowing|falling|cracking|moving)\b",
     "A leaning retaining wall: it's losing to the soil behind it, usually from water pressure (no drainage or a "
     "clogged drain) or too little setback for its height. Keep people, vehicles and anything heavy off the ground "
     "above it and out from in front of it. A small garden wall can be taken down and rebuilt with gravel and a "
     "drain behind. Over about 3 ft, holding up a drive or a building, or moving fast: an engineer, soon."),
    (r"\b(?:barn|shed|metal) roof\b[^?]*\b(?:rust\w*|corrod\w*)\b|\brust(?:ed|y) (?:metal |barn )?roof\b",
     "A rusting metal roof: wire brush or grind the rust to sound metal, wash it, then a rust-inhibiting metal "
     "primer and a roof coating or paint made for metal roofs. Replace the screws whose washers have cracked (a size "
     "up if the holes are loose). Rusted through: a patch of the same metal with sealant, or replace those panels. "
     "Roof work is high: a harness, or a roofer."),
    (r"\b(?:chicken |hen |coop |pop ?)doors?\b[^?]*\b(?:stuck|sticks?|won'?t (?:open|close|slide))\b|\bcoop door\b[^?]*\bstuck\b",
     "A stuck coop door: a sliding one is usually swelled wood or debris in its track: clean the track, sand or plane "
     "the edges, and rub on candle wax or dry graphite (never oil, it gathers dust). Hinged doors sag: longer "
     "screws in the hinges. An automatic door: the track clear, the string not tangled, and the battery and its light "
     "sensor clean. A predator gets in an unclosed door the one night it sticks: check it at dusk."),
    (r"\b(?:greenhouse|hoop ?house|high tunnel|poly ?tunnel)\b[^?]*\b(?:plastic|poly|film|cover)\b[^?]*\b(?:torn|tear|ripped|holes?)\b|"
     r"\b(?:torn|ripped) (?:greenhouse|hoop house) (?:plastic|poly|film)\b",
     "Torn greenhouse plastic: patch it the same day before wind makes it worse. Clean and dry both sides, then "
     "greenhouse repair tape (UV-proof, not duct tape) on both sides of the tear, an inch or two past it. Round off "
     "the patch's corners so they don't lift. A long tear or brittle old film: replace it on a calm, mild day so it "
     "stretches tight, and pad any sharp edges on the frame it rubs."),
    (r"\b(?:porch|deck|outside|front|back) (?:steps?|stairs)\b[^?]*\b(?:wobbl\w*|loose|shaky|rocking|sagging)\b",
     "Wobbly porch steps: find what moves. Loose treads: screw them to the stringers. Stringers loose at the top: "
     "lag or bolt them to the deck or a ledger with joist hangers. Sinking or soft at the bottom: the stringers "
     "should sit on a concrete pad or treated blocking, not dirt, and a soft stringer is rot: replace it. Until "
     "then, use another door: a step giving way is a bad fall."),
    (r"\bledger\b[^?]*\b(?:attach\w*|house|bolt\w*|flash\w*)\b|\b(?:attach\w*|bolt\w*)\b[^?]*\bledger\b",
     "A deck's ledger is where most decks fail: never nail it. Take off the siding where it goes, flash behind and "
     "over it (Z-flashing or self-adhered membrane, lapped so water runs out), and fasten it to the house's rim joist "
     "with 1/2 in through-bolts or structural ledger screws (LedgerLOK, FastenMaster) in a staggered pattern, top and "
     "bottom, every 16 in or as the screw maker's table says. Never into brick veneer or a cantilever: build a "
     "free-standing deck instead. Most places need a permit and an inspection."),
    (r"\bwhat (?:wood|lumber|boards?|decking)\b[^?]*\bdeck\b|\bbest (?:wood|decking|boards?) for (?:a )?deck\b",
     "Deck wood: pressure-treated pine for the frame (rated ground-contact for posts and anything within 6 in of the "
     "ground), always. For the boards: treated pine (cheapest, needs sealing), cedar or redwood (naturally resistant, "
     "softer), tropical hardwood like ipe (very hard and long-lasting, costly, pre-drill), or composite (no sealing, "
     "costs more, gets hot in sun). Hot-dip galvanized or stainless fasteners with treated wood."),
    (r"\b(?:stain|seal)\w*\b[^?]*\bdeck\b|\bdeck\b[^?]*\b(?:stain|seal)\w*\b",
     "Staining or sealing a deck: new treated wood waits until a sprinkle of water soaks in (often a few months). "
     "Clean it with a deck cleaner (oxygen bleach), rinse, and let it dry 2 days. Two thin coats of a penetrating "
     "semi-transparent stain or a clear water-repellent sealer, a few boards at a time along their length, in the shade, "
     "between 50 and 90 F. Reseal when water stops beading: usually every 1 to 3 years (sooner on the sunny side, "
     "solid stains last longer)."),
    (r"\b(?:rott\w*|rot|soft|broken|cracked|split)\b[^?]*\bdeck boards?\b|\breplac\w*\b[^?]*\bdeck boards?\b",
     "Replacing a rotten deck board: check the joist under it with a screwdriver too: if it's soft, sister a new "
     "treated joist beside it. Pull the old board's screws or nails, lift it out, cut the new one to length (treated "
     "or matching), seal the cut ends, and fasten it with two deck screws per joist, the same gap as its neighbors."),
    (r"\b(?:build\w*|make|cut|lay out)\b[^?]*\bdeck (?:stairs|steps)\b|\bstair stringers?\b",
     "Deck stairs: measure the total rise (deck top to the ground where the stairs land, on a level pad). Divide by "
     "about 7: that many risers, each equal and at most 7 3/4 in (US code; your code may differ), with treads at least "
     "10 in deep. Cut stringers from 2x12 treated lumber, one every 16 in (12 in for composite), hung from the deck with "
     "hangers or a rim, landing on concrete or pavers. A handrail where there are four or more risers."),
    (r"\bdeck\b[^?]*\b(?:railing|guard ?rail|rail)\b[^?]*\b(?:high|height|tall)\b|\bhow (?:high|tall)\b[^?]*\bdeck (?:railing|guard ?rail|rail)s?\b|\b(?:railing|guard ?rail)\b[^?]*\b(?:high|height|tall)\b[^?]*\bdeck\b",
     "A deck railing (guard): in the US the residential code wants one when the deck is more than 30 in above the "
     "ground, at least 36 in high (42 in on commercial buildings and in some towns), with no gap a 4 in ball could pass "
     "through. Posts bolted through the rim, never just screwed. Other countries' codes differ (often 900 mm to 1.1 m): "
     "check yours."),
    (r"\blevel\w*\b[^?]*\b(?:ground|yard|area|dirt)\b[^?]*\b(?:patio|pavers?|pool)\b",
     "Leveling ground for a patio: stake it out and run a string line with a line level, sloped about 1/4 in "
     "per foot away from the house for a patio. Strip the sod and topsoil to firm subsoil, cut the high side down "
     "(don't build up the low side with loose dirt), then add the gravel base in 2 in layers, each compacted with a "
     "plate compactor, to your string line. A long straightedge and a level finish it."),
    (r"\bhow (?:do|can|should) (?:i|we|you) (?:build|make|frame) (?:a |my |the )?(?:storage |garden |small )?shed\b(?! (?:floor|roof|foundation|door))",
     "Building a shed, in order: check the permit rules and setbacks; a level foundation (a gravel pad with skids, "
     "blocks, or a slab); a floor frame of treated 2x6s at 16 in with 3/4 in plywood; walls framed on the floor and "
     "tipped up, with a header over the door; rafters or trusses, sheathing, drip edge, underlayment and roofing; "
     "siding, trim, door and paint. Plans from a book, an extension service or a kit save mistakes."),
    (r"\b(?:build\w*|frame|make)\b[^?]*\bshed (?:floor|base)\b|\bshed floor\b",
     "A shed floor: treated 2x6 joists (2x4 for a small shed) at 16 in on center, nailed into a rim with 16d galvanized "
     "nails, square (equal diagonals), on treated 4x4 or 4x6 skids over a gravel pad or on concrete blocks, leveled. "
     "Then 3/4 in tongue-and-groove plywood or OSB, glued and screwed. Keep wood off the soil and let air move under it."),
    (r"\b(?:build\w*|make|put up)\b[^?]*\bpergola\b",
     "Building a pergola: 6x6 treated or cedar posts set below the frost line in concrete (or on surface brackets "
     "bolted to footings), plumbed and braced. Two pairs of beams (2x8 or 2x10) bolted to the posts, rafters (2x6 or "
     "2x8) across them every 12 to 24 in, with the ends cut decoratively, and diagonal knee braces at each post against "
     "wind sway. A pergola on a deck needs the deck framing checked; a big one, a permit."),
    (r"\b(?:build\w*|make)\b[^?]*\b(?:walkway|garden path)\b(?![^?]*\b(?:brick|pavers?|concrete)\b)",
     "A walkway: mark it out (3 ft wide for one, 4 to 5 ft for two side by side), dig out 4 to 6 in, edge it, put down "
     "landscape fabric, then 3 to 4 in of compacted crushed gravel. Top it with pea gravel or decomposed granite (easy), "
     "flagstone set in stone dust, or pavers on an inch of sand. Slope it slightly so water runs off the side."),
    (r"\b(?:build\w*|make)\b[^?]*\bfire ?pit\b",
     "A fire pit: check your local burn rules first. At least 10 ft (25 ft is safer) from the house, trees, fences and "
     "overhanging branches, on bare ground away from dry grass. Dig a ring 6 in deep and about 3 to 4 ft across, lay "
     "gravel for drainage, and build up retaining-wall blocks (fire brick or a steel ring inside: ordinary concrete "
     "blocks and river rocks can crack or burst from heat). Keep water or an extinguisher by it."),
    (r"\b(?:build\w*|put up|make)\b[^?]*\bcarport\b",
     "A carport: a kit (metal, anchored to concrete or ground anchors) is the simplest. A wooden one: 6x6 posts on "
     "footings below the frost line, a doubled beam, rafters sized for your snow load, roofing, and anchors against "
     "wind uplift. Most places need a permit, and setbacks from the property line apply. Size: about 12 by 20 ft for "
     "one car, 20 by 20 for two."),
    (r"\bdownspout\b[^?]*\b(?:extension|extend\w*|away)\b|\bextend\w*\b[^?]*\bdownspouts?\b|\bdownspouts?\b[^?]*\b(?:flood\w*|drown\w*|wash\w* out)\b",
     "Extending a downspout: the water should land 4 to 6 ft from the foundation (10 ft is better on clay). A 4 ft "
     "aluminum extension slips over the elbow and is screwed on; a flip-up hinge kind folds out of the way for mowing. "
     "Or bury 4 in solid pipe sloped away to a pop-up emitter, a dry well or a rain garden."),
    (r"\b(?:build\w*|dig|make)\b[^?]*\bdry well\b",
     "A dry well: call before you dig (811 in the US) and keep it at least 10 ft from the house and away from a septic "
     "field and well. Dig a hole about 3 to 4 ft wide and deep (more on clay; test that the soil drains: water in the "
     "hole should drop an inch an hour or more), line it with landscape fabric, set a plastic dry well tank or fill it "
     "with clean stone, run the downspout to it in solid pipe sloped 1/4 in per foot, and cover with fabric and soil."),
    (r"\bstanding water\b[^?]*\b(?:yard|lawn|garden)\b|\b(?:yard|lawn)\b[^?]*\b(?:soggy|floods?|flooding|puddl\w*|standing water)\b|\bgarden\b[^?]*\bflood\w*\b[^?]*\bwhen it rains\b",
     "Standing water in a yard: find where it comes from. Downspouts emptying close by: extend them. A low spot: fill "
     "and regrade it with topsoil so the ground slopes away from the house (6 in over the first 10 ft). Compacted or "
     "clay soil: core aerate and top-dress with compost. Water that keeps coming: a French drain or a dry well, or a "
     "rain garden with wet-loving plants. Water against the foundation comes first."),
    (r"\b(?:build\w*|make)\b(?![^?]*\b(?:trailer|truck|loading|skate\w*|boat)\b)[^?]*\bramps?\b",
     "A ramp: a slope of 1 in rise for every 12 in of run at most (a wheelchair needs that; gentler is easier), at "
     "least 36 in wide, a level landing 5 ft long at the top, bottom and every 30 ft, handrails on both sides when it "
     "rises more than 6 in, and edges that stop a wheel rolling off. Frame it like a deck on footings, with a "
     "non-slip surface."),
    (r"\b(?:build\w*|add|put)\b[^?]*\b(?:porch|deck) (?:roof|cover)\b|\broof over (?:a |the |my )?(?:porch|deck|patio)\b",
     "A porch roof: it ties into the house, so get a permit and often an engineer's or builder's plan. A ledger "
     "bolted to the house framing and flashed, posts on footings below the frost line, a beam sized for the span and "
     "your snow load, rafters with hurricane ties, a pitch of at least 3 in 12 for shingles (metal roofing can go "
     "lower), and flashing where it meets the wall."),
    (r"\bscreen\w*\b[^?]*\b(?:porch|deck|patio)\b|\bscreened[- ]in porch\b",
     "Screening in a porch: frame the openings with 2x4s between the posts (a kick plate low down keeps feet out of "
     "the screen), then fiberglass screen stapled along the frame, pulled tight, with the staples covered by screen "
     "molding or a spline system (Screen Tight) for easy repairs. A screen door that swings out. Pet-resistant screen "
     "where dogs or cats go."),
)


FENCING = (
    (r"^\s*(?:hey mia,? )?how (?:do|can|should) (?:i|we) (?:build|put up|make) a fence\s*[?.!]*\s*$",
     "Building a fence, in order: decide what it keeps in or out (that picks the type and height), find the property "
     "line (a survey if in doubt) and call the utility locate line before digging; set and brace the corners and ends "
     "first (H braces for wire), string a line between them, set line posts along it, then hang the wire, rails or "
     "boards, then the gates. Ask about a type (woven wire, high tensile, split rail, privacy, electric) for its own "
     "steps."),
    (r"\bconcrete or gravel\b|\bgravel or concrete\b|\b(?:concrete|gravel)\b[^?]*\b(?:better|vs|versus)\b[^?]*\bposts?\b",
     "Concrete or gravel for fence posts: gravel (or tamped soil) lets water drain, so wooden posts rot slower, and "
     "they're easy to replace; tamp it every few inches. Concrete holds better in loose or sandy soil and for gate and "
     "corner posts, but a wood post in a concrete cup can rot at the top of the concrete: put gravel under it and slope "
     "the top away. Metal posts are fine in concrete."),
    (r"\b(?:stretch|tighten|string|put up|install)\w*\b[^?]*\bbarbed wire\b|"
     r"\bbarbed wire\b[^?]*\b(?:is |are )?(?:loose|sagging|slack|saggy)\b",
     "Stretching barbed wire: braced corners first, a wire stretcher or come-along with a grip, heavy leather gloves, "
     "long sleeves and eye protection. Tie off at one corner, roll the wire out along the line (never off the spool by "
     "hand), stretch to snug (no sag, not twanging), wrap it round the far post and tie it off, then staple or clip it "
     "to line posts, bottom strand first. Stand to the side while stretching: a snapped wire whips."),
    (r"\bsplit[- ]rail\b",
     "A split rail fence: posts with mortised holes (two or three rails) every 8 to 10 ft, about 2 ft in the ground. Set "
     "the first post, slide the rails' tapered ends in, set the next post over them, and work along, tamping each hole. "
     "Rail ends overlap in the mortises. It marks a line and keeps horses or cattle back, but not small animals: add "
     "welded wire to the inside for dogs or hens."),
    (r"\bprivacy fence\b",
     "A privacy fence: 4x4 posts (6x6 for gates) every 6 to 8 ft, about 2 ft deep and set in concrete or tamped gravel, "
     "with two or three 2x4 rails between them and boards (pickets) nailed or screwed to the rails, a small gap for "
     "swelling. Check the height your town allows (often 6 ft in back yards) and whether the good side must face out."),
    (r"\b(?:keep|stop)\b[^?]*\b(?:chickens?|hens?)\b[^?]*\b(?:in|inside)\b[^?]*\bfence\b|\b(?:chickens?|hens?)\b[^?]*\b(?:fly|flying|get) (?:over|out)\b",
     "Keeping hens in a fence: 4 to 6 ft of welded wire or poultry netting, and clip one wing's flight feathers (it "
     "doesn't hurt) so light breeds can't fly over. Heavy breeds rarely fly. A covered run stops flyers and hawks; "
     "electric poultry netting keeps hens in and foxes out. Bury or skirt the bottom against diggers."),
    (r"\b(?:fix|straighten|repair)\w*\b[^?]*\bleaning\b[^?]*\bpost\b|\bleaning (?:fence )?post\b",
     "Fixing a leaning fence post: dig beside it on the leaning side, push it plumb, and brace it while you tamp gravel "
     "or pour concrete in. If it's rotted at the ground, replace it, or bolt a metal post mender (a steel spike driven "
     "beside it) on. A whole fence leaning means the line posts are too shallow or a brace failed."),
    (r"\b(?:replace|change)\w*\b[^?]*\brott\w*\b[^?]*\bpost\b|\brott\w* (?:fence )?post\b|"
     r"\b(?:fence )?posts? (?:is |are |has |have )?rott(?:ed|ing|en)\b",
     "Replacing a rotted fence post: take off or loosen the wire or rails, dig out or jack out the stub (a high-lift jack "
     "and chain pulls it; break up old concrete with a bar), set the new post as deep as the others in gravel or "
     "concrete, plumb and in line, and refasten. Use ground-contact rated posts (UC4A or better)."),
    (r"\bhow long\b[^?]*\b(?:treated )?(?:fence )?posts?\b[^?]*\blast\b",
     "Treated fence posts: ground-contact rated posts (UC4A, or UC4B for heavy use) often last 15 to 25 years; ones rated "
     "only for above ground rot in a few. Untreated pine lasts 2 to 5. Gravel at the base helps; cut ends need a brush-on "
     "preservative."),
    (r"\b(?:what|which)\b[^?]*\bwood\b[^?]*\bfence posts?\b|\bbest\b[^?]*\bfence posts?\b",
     "The best wood for fence posts: black locust and osage orange last 25 years or more untreated (the old farm "
     "posts), then white oak heartwood and cedar or redwood heartwood (10 to 20). Otherwise pressure-treated pine rated "
     "for ground contact. Peel the bark and set them in gravel."),
    (r"\b(?:cattle|livestock|stock) panel\w*\b[^?]*\bfence\b|\bfence\b[^?]*\b(?:cattle|livestock|stock) panels?\b",
     "A cattle panel fence: 16 ft by 50 in welded rod panels, wired or clipped to T-posts about every 8 ft (or wood "
     "posts), overlapping one square at the ends. Strong, quick and movable: good for pens, small paddocks and goats "
     "(hog panels, with smaller squares at the bottom, keep kids and piglets in). No stretching or bracing needed."),
    (r"\b(?:hog|cattle) panel\b[^?]*\btrellis\b|\btrellis\b[^?]*\b(?:hog|cattle) panel\b",
     "A hog or cattle panel trellis (an arch): two T-posts or rebar stakes at each corner of the span (about 5 to 6 ft "
     "wide), bend the 16 ft panel into an arch between them and wire its ends to the stakes. Plant climbers (beans, "
     "cucumbers, squash, gourds) along both sides. Gloves: the cut ends are sharp."),
    (r"\btemporary fenc\w*\b|\bportable fenc\w*\b",
     "A temporary fence: electric polywire or polytape on step-in posts with a portable charger (solar), or electric "
     "netting for sheep, goats and poultry, or cattle panels on T-posts. Animals must be trained to electric first (a "
     "small pen with a strong fence behind the hot wire). Check the voltage with a tester every day."),
    (r"\bfenc\w*\b[^?]*\b(?:slope|hill|hillside|uneven ground)\b",
     "A fence on a slope: wire fences follow the ground (contour), and the posts at the bottom of a dip need tying down "
     "(the wire pulls them up). Board and panel fences step down in level sections (racking for small slopes). Set "
     "posts plumb, not square to the slope, and brace both ends of each change in direction."),
    (r"\bfenc\w*\b[^?]*\brabbits?\b|\brabbits?\b[^?]*\b(?:out of|from)\b[^?]*\bgarden\b",
     "Fencing rabbits out of a garden: chicken wire or 1 in mesh about 2 to 3 ft tall, with the bottom 6 in bent outward "
     "into an L and buried or pinned, so they can't dig under. Gates closed and gaps under them blocked. A low electric "
     "strand at about 4 in works too."),
    (r"\bproperty line\b[^?]*\bfence\b|\bfence\b[^?]*\bproperty line\b",
     "How close to a property line a fence can go is set by your town or county (some allow on the line, many ask a few "
     "inches to feet back, and HOAs have rules): call the zoning or building office. Find the line by a survey or its "
     "corner pins, not an old fence. Built a little inside it, the fence is yours to reach and keep."),
)

# Roofs and siding, checked after `NATURAL` (a roofing and siding sweep, 2026-12-12: 33 of 40 went to the model). Falls
# from roofs and ladders kill: every answer that puts him on a roof or a ladder says how to stay on it.
_FALL = ("Roof work is the commonest fatal fall at home: on anything steeper than about 4:12, a harness tied to a roof "
         "anchor; a dry roof, soft-soled shoes, and someone on the ground.")
_LADDER = ("A ladder at 1 ft out for every 4 ft up, 3 ft above the edge, on firm level ground, three points of contact, "
           "and never reaching past your belt buckle.")
ROOF = (
    (r"\bscrews?\b[^?]*\bmetal roof\w*\b|\bmetal roof\w*\b[^?]*\bscrews?\b",
     "Metal roofing screws: #9 or #10 hex-head self-tapping screws with a bonded EPDM rubber washer, painted to "
     "match, 1 to 1.5 inches long into wood (long enough to bite at least an inch into the purlin or deck). On "
     "exposed-fastener panels, screw through the flat beside the rib, about every 2 ft along each purlin, snug "
     "until the washer just bulges (too tight splits it and leaks)."),
    (r"\bmetal roof\w*\b[^?]*\bover\b[^?]*\bshingles?\b",
     "Metal over shingles: allowed by most codes over one layer of flat, sound shingles (check yours). Lay a "
     "synthetic underlayment over them, then either screw panels to 1 by 4 purlins every 2 ft (they let it breathe "
     "and level a wavy roof) or straight through to the deck for standing seam as the maker says. Re-flash every "
     "wall, chimney and pipe for the new roof. " + _FALL),
    (r"\b(?:shingl\w*|reroof\w*) (?:a |the |my )?roof\b|\b(?:install|lay|put on)\w*\b[^?]*\b(?:asphalt |architectural )?shingles\b",
     "Shingling a roof: drip edge on the eaves, ice and water shield along the eaves (and valleys), underlayment "
     "over the rest lapped down-slope, drip edge on the rakes over it. A starter strip at the eave, then courses "
     "from the bottom up, each row's tabs offset as the bundle says, 4 nails a shingle (6 in high wind) just below "
     "the sealant line, chalk lines every few courses to keep them straight. Flashing at walls and pipes, ridge "
     "caps last. " + _FALL),
    (r"\b(?:bundles?\b[^?]*\bsquare|roofing square|square of (?:shingles|roofing))\b",
     "A roofing square is 100 square feet of roof. Most three-tab and architectural shingles come 3 bundles to a "
     "square (heavy designer ones 4 or 5). Measure each roof plane, add them, divide by 100, and add about 10 to "
     "15 percent for waste, starter, ridge and hips."),
    (r"\b(?:what is|measure\w*|find)\b[^?]*\b(?:roof )?pitch\b|\broof pitch\b",
     "Roof pitch is the rise in inches for every 12 inches across: a 4:12 roof rises 4 inches per foot. To measure "
     "it, hold a level 12 inches out from the roof (from inside on a rafter is safest) and measure straight up to "
     "the roof at the 12 inch mark, or use a phone app against the rafter. Under 2:12 needs a membrane, not "
     "shingles; 3:12 or 4:12 is the least for shingles."),
    (r"\bdrip edge\b",
     "Drip edge is the L-shaped metal strip at a roof's edges that sends water off past the fascia. It goes under "
     "the underlayment along the eaves and over it along the rakes (the sloped sides), nailed every 12 to 16 "
     "inches, laps of 2 inches, and most codes require it."),
    (r"\bice and water (?:shield|barrier)\b",
     "Ice and water shield is a self-sticking rubberized membrane for the places water backs up: along the eaves "
     "(from the edge to at least 24 inches inside the warm wall, in snow country), in valleys, and around "
     "chimneys, skylights and pipes. It seals around nails. Peel and stick it on a clean, dry deck, over the eave "
     "drip edge."),
    (r"\b(?:roofing felt|tar paper|synthetic underlayment|roof underlayment)\b|\b(?:install|lay)\w*\b[^?]*\bunderlayment\b",
     "Roof underlayment: synthetic (woven polypropylene) is lighter, stronger, and stays put in wind and sun for "
     "weeks; #15 or #30 felt is cheaper and tears more easily. Roll it out level from the eave up, each course "
     "lapped over the one below (2 to 4 inches, 6 at ends, as printed on it), fastened with cap nails as the maker "
     "says. " + _FALL),
    (r"\bflash\w*\b[^?]*\bchimney\b|\bchimney\b[^?]*\bflash\w*\b",
     "Flashing a chimney: step flashing woven in with each shingle course up the sides, a one-piece apron at the "
     "bottom, a cricket (a small peaked saddle) behind a chimney wider than 30 inches, then counter-flashing "
     "set into a sawn mortar joint and sealed over the step flashing, so water can't get behind. Ice and water "
     "shield underneath first. " + _FALL),
    (r"\bflash\w*\b[^?]*\b(?:vent|plumbing|stack|roof) (?:pipe|stack|boot)\b|\b(?:pipe|vent) boot\b",
     "Flashing a vent pipe: a pipe boot (a flashing with a rubber collar) slid over the pipe, its top flange "
     "tucked under the shingles above and its bottom flange over the shingles below, nailed in the top corners "
     "only and sealed. Cracked rubber collars are a common leak: a new boot or a slip-on collar fixes it."),
    (r"\bskylight\w*\b[^?]*\bleak\w*\b|\bleak\w*\b[^?]*\bskylight\w*\b",
     "A leaking skylight: first see whether it's condensation (drips on cold mornings, from the glass) or a real "
     "leak (in rain). For a leak: check the flashing and the shingles around it, the seal around the glass, and "
     "debris piled up above it; reseal small gaps with roofing sealant, and replace the flashing kit if it's rusted "
     "or bent. Old skylights often leak at the glass: replacing the unit with a new flashing kit is the lasting "
     "fix. " + _FALL),
    (r"\bridge vents?\b",
     "A ridge vent: cut a slot along the ridge, about 1 inch each side of the peak (stopping 6 inches short of each "
     "end), with a circular saw set just through the sheathing, then nail the ridge vent over it and cap shingles "
     "on top. It needs soffit vents at the eaves to draw air in, about as much open area as the ridge. " + _FALL),
    (r"\bgutters?\b[^?]*\b(?:install|hang|put up|slope|pitch|fall)\w*\b|\b(?:install|hang|put up)\w*\b[^?]*\bgutters?\b|\bslope\b[^?]*\bgutters?\b",
     "Gutters: slope them about 1/4 inch for every 10 ft toward the downspout (runs over 40 ft slope both ways to "
     "a downspout at each end). Snap a chalk line on the fascia, hang them with hidden hangers screwed into the "
     "rafter tails every 2 ft (18 inches in snow country), seal the joints and end caps, and carry each "
     "downspout 6 to 10 ft away from the house. " + _LADDER),
    (r"\bclean\w*\b[^?]*\bgutters?\b",
     "Cleaning gutters safely: from a ladder, not the roof. " + _LADDER + " Gloves (sharp metal and screws), a "
     "scoop and a bucket hooked to the ladder, then flush with a hose to check the downspouts run. Stay well "
     "clear of the power line to the house. Gutter guards cut the job down."),
    (r"\bsoffit vents?\b|\b(?:install|vent)\w*\b[^?]*\bsoffits?\b",
     "Soffit vents: continuous vented soffit panels, or cut-in round or rectangular vents between rafters. Cut the "
     "opening from below, screw the vent in, and inside the attic fit a baffle (a rafter vent) in each bay so "
     "insulation doesn't block the air going up under the roof deck. Pair them with a ridge vent. " + _LADDER),
    (r"\bfascia\b",
     "Fixing rotted fascia: take the gutter down, pry off the rotted board, check the rafter tails behind it (cut "
     "out and sister soft ones), and replace it with primed wood or PVC trim, scarf-jointed at 45 degrees where "
     "lengths meet, nailed into each rafter tail. Prime and paint every cut. Then the drip edge and the gutter go "
     "back on. " + _LADDER),
    (r"\b(?:install|put up|hang)\w*\b[^?]*\bvinyl siding\b",
     "Installing vinyl siding: house wrap over the sheathing, a starter strip level at the bottom, J-channel around "
     "windows and doors, corner posts, then panels from the bottom up, each locked into the one below. Nail in the "
     "center of the slots, every 16 inches, leaving 1/32 inch loose (a dime's thickness) so it can slide as it "
     "expands, and leave 1/4 inch gaps at ends (3/8 in cold weather). Never nail it tight."),
    (r"\b(?:fix|repair|patch)\w*\b[^?]*\bvinyl siding\b|\bvinyl siding\b[^?]*\b(?:hole|crack)\w*\b|\bsiding (?:has|got) (?:a )?(?:hole|crack)s?\b",
     "Fixing vinyl siding: a small hole can take color-matched caulk. For a bigger one, unlock the panel with a "
     "zip tool, pull the nails from the one above, cut out the damaged piece, and slide a new piece in, nailed "
     "loosely in the slots, then lock the one above back down with the zip tool."),
    (r"\bboard and batten\b",
     "Board and batten siding: house wrap, then wide boards (1 by 10 or 1 by 12) on end with about a 1/2 inch gap, "
     "each nailed once down its middle into horizontal nailers or blocking every 2 ft, then narrow battens (1 by 2 "
     "or 1 by 3) over each gap, nailed through the gap only, so the boards can move. Use rough-sawn cedar or "
     "treated wood and stainless or galvanized nails."),
    (r"\b(?:replace|fix|repair)\w*\b[^?]*\brott\w*\b[^?]*\bsiding\b|\brott\w*\b[^?]*\bsiding\b",
     "Replacing rotted siding: cut out the bad boards between studs (a multi-tool or circular saw set to the "
     "siding's depth), check the sheathing and framing behind and fix the water source (flashing, caulk, a "
     "gutter), patch the house wrap, then fit new primed boards to match, nailed into the studs, the seams "
     "staggered, every cut end primed, and paint."),
    (r"\bhouse ?wrap\b",
     "House wrap is a weather barrier over the sheathing under siding: it stops rain and wind but lets water vapor "
     "out. Roll it on from the bottom up, each course lapping 6 inches over the one below and 6 to 12 inches at "
     "ends, staple or cap-nail it, tape the seams, and flash windows and doors with it (the top flap over the "
     "window's flashing, so water runs outside)."),
    (r"\bt[- ]?1[- ]?11\b",
     "T1-11 siding: 4 by 8 grooved plywood sheets put up vertically over house wrap (or as both sheathing and "
     "siding on sheds), the edges landing on studs, 1/8 inch gaps between sheets, the shiplap edges overlapping, "
     "nailed every 6 inches at edges and 12 in the field with galvanized siding nails, a Z-flashing over "
     "horizontal joints. Keep the bottom 6 to 8 inches above the ground, and prime and paint or stain every edge."),
    (r"\bpaint\w*\b[^?]*\b(?:wood |cedar )?siding\b",
     "Painting wood siding: wash it and let it dry 2 days, scrape and sand loose paint, replace rot, prime bare "
     "wood (an oil or stain-blocking primer on cedar), caulk gaps (not the drip gaps under boards), then two coats "
     "of 100 percent acrylic exterior paint, top down, between about 50 and 90 F with no rain coming. Old paint "
     "on a house built before 1978 may hold lead: test it, and wet-scrape with a drop cloth. " + _LADDER),
    (r"\broof\b[^?]*\bshed\b|\bshed roof\b|\blean[- ]?to (?:roof|shed)?\b",
     "A shed or lean-to roof: rafters (2 by 6 for most small sheds) from a higher wall plate to a lower one (or a "
     "ledger bolted to the building for a lean-to, with flashing over it), with birdsmouth cuts where they sit on "
     "the plates, 16 or 24 inches on center, hurricane ties at each. At least 3:12 slope for shingles (1:12 or 2:12 "
     "for some metal panels). Then 1/2 inch plywood or OSB, drip edge, underlayment and roofing. " + _FALL),
    (r"\b(?:build|cut|lay out)\w*\b[^?]*\brafters?\b|\bbirds ?mouth\b",
     "Cutting rafters: lay out one pattern rafter with a speed square at the roof's pitch: the plumb cut at the "
     "ridge, then the birdsmouth (a notch where it sits on the wall plate: a level seat cut as wide as the plate "
     "and a plumb heel cut, no deeper than a third of the rafter's depth), then the tail. Test it on both walls, "
     "then trace and cut the rest from it. Set them crown up, opposite each other at the ridge board."),
    (r"\b(?:safe|walk\w*)\b[^?]*\bmetal roof\w*\b",
     "Walking on a metal roof: avoid it when you can. It's very slippery wet, frosty or dusty, and the panels dent "
     "between purlins: step only over the purlins or on the flat beside the ribs, in soft rubber-soled shoes. "
     + _FALL + " On a steep roof, stay off and use a lift or a roofer."),
)

RULES = (
    # wiring a barn (an electrical sweep, 2026-12-13: it went to the model); power run to one stays the shed row's
    # a nineteenth mixed sweep (2026-12-14): shop troubles said as they are, each went to the model
    # a thirty-first mixed sweep (2026-12-14): shop and tool troubles said as they are, each went to the model
    # a fifty-fifth mixed sweep, 2026-12-15: workshop troubles said as they are
    (r"\bcircular saw\b[^?]*\b(?:cut\w* crooked|wander\w*|won'?t cut straight|bind\w*|kick\w* back)\b",
     "A circular saw cutting crooked: clamp a straightedge (a factory plywood edge or a level) as a guide and "
     "run the saw's base along it, and watch the blade, not the line on the base. Check the blade is square to "
     "the base with a square (the bevel set at 0 can drift) and that it's sharp and straight. Support the board"
     " on both sides of the cut so the kerf doesn't close and pinch the blade: a pinch is what kicks it back. "
     "Stand to one side of the saw, never behind it."),
    (r"\b(?:hand |block |jack |smoothing )?plane\b[^?]*\b(?:chatter\w*|skipp\w*|tear\w* out|tearing out|digging in|digs in)\b",
     "A hand plane chattering: the iron is dull or not bedded firmly. Sharpen and hone it, then check the cap "
     "iron (chip breaker) sits tight to the iron with no gap for shavings, about 1/32 in back from the edge. "
     "Tighten the lever cap a little, set a finer cut, and close the mouth if it adjusts. Plane with the grain,"
     " skewed a little; tear-out means going against the grain, so turn the board around."),
    (r"\b(?:impact driver|drill)\b[^?]*\bstripp\w* (?:the )?screws?\b|\b(?:bit|driver bit)\b[^?]*\b(?:cam\w* out|keeps? slipping out)\b",
     "An impact driver stripping screw heads: the bit is the wrong size or worn (a #2 Phillips fits most deck "
     "and wood screws, and a worn bit slips), so use a fresh one, or square or Torx screws, which hardly strip."
     " Push straight in line with the screw, start slow and let the impacts do the work. Pre-drill hardwood and"
     " near the ends. For a head already stripped, a rubber band between the bit and the head, then a screw "
     "extractor."),
    (r"\bscrews?\b[^?]*\b(?:strip\w* out|keep spinning|won'?t (?:tighten|bite|hold))\b|\bscrew holes?\b[^?]*\bstripped\b",
     "A screw spinning in a stripped hole: glue in a couple of wooden toothpicks or a sliver of wood (or a "
     "hardwood dowel for a big hole), let it dry, trim flush and drive the screw again. Or move the screw over,"
     " use a longer or thicker one, or set the driver's clutch lower so it stops before stripping. In "
     "particleboard, a dowel glued in or an insert holds better."),
    (r"\b(?:bench )?vi[cs]e\b[^?]*\b(?:won'?t hold|doesn'?t hold|slips?|slipping|won'?t (?:tighten|clamp|close))\b",
     "A vise that won't hold: clean and oil the screw and the slide (sawdust and rust stop it closing fully), "
     "check the jaws meet flat and square (a worn or tilted jaw grips only one edge), and fit or renew the "
     "wooden or soft jaw liners for a better grip. A cast iron vise with a cracked body is done: never strike "
     "it to tighten. A piece longer than the jaws needs support at the far end."),
    (r"\bmiter saw\b[^?]*\b(?:not square|aren'?t square|isn'?t square|out of square|crooked)\b|\bmiter saw cuts\b[^?]*\boff\b",
     "Miter saw cuts not square: unplug it, lower the blade and check it with a reliable square against the "
     "fence (the miter at 0) and against the table (the bevel at 0). Adjust the detent or the fence and the "
     "bevel stop as its manual says. A five-cut test on a scrap board shows a tiny error. Let the blade reach "
     "full speed and lower it slowly, the board tight to the fence; a dull blade also wanders."),
    (r"\bband ?saw\b[^?]*\b(?:drift\w*|wander\w*|pull\w* (?:to one side|left|right)|won'?t cut straight|cuts? crooked)\b",
     "A bandsaw blade drifting: a dull or wrongly tensioned blade is the usual cause, so try a sharp one tensioned to "
     "the saw's scale first. Then track it centered on the upper wheel, set the guides and thrust bearings just "
     "clear of it, and the fence square to the table. What drift is left: cut a line freehand on scrap, note the "
     "angle you had to feed at, and set the fence to that. A blade with more set on one side (it hit something) won't "
     "come right: replace it."),
    (r"\b(?:welder|welding rods?|electrodes?)\b[^?]*\b(?:stick\w*|freez\w*)\b(?! out)",
     "A welding rod sticking: too little amperage is the usual cause, so turn it up 10 to 15 amps (about 1 amp per "
     "thousandth of the rod's diameter: 1/8 in rod about 90 to 130). Strike it like a match and lift it to an arc "
     "gap about the rod's diameter. Keep rods dry (7018 especially, in a rod oven or sealed can), and the ground "
     "clamp on clean bare metal near the work. Stuck: let go of the trigger or rock the holder to snap it free, and "
     "never pull it out with a bare hand, it's hot."),
    (r"\bshop ?vac\b[^?]*\b(?:los\w* (?:its )?suction|no suction|weak suction|won'?t (?:suck|pick up)|isn'?t (?:sucking|picking up))\b|"
     r"\b(?:weak|no|lost) suction\b[^?]*\bshop ?vac\b",
     "A shop vac losing suction: the filter, nearly always: knock it out outside or wash it (a washable one, dried "
     "fully), and a bag or a cyclone ahead of it for fine dust. Then the tank full, a clog in the hose (drop a "
     "marble or push a broom handle through), a cracked hose or a loose fitting, and the lid's gasket seated. Wet "
     "pickup shuts it off by its float: empty it, and swap to a dry filter after."),
    (r"\b(?:paint |hvlp |airless )?(?:sprayer|spray gun)\b[^?]*\b(?:spit\w*|sputter\w*|blotch\w*|uneven|orange peel|clog\w*)\b",
     "A paint sprayer spitting: the paint too thick (thin it as the maker says, checking with its viscosity cup), a "
     "clogged or worn tip (clean it, turn a reversible tip round to blow it out), or air getting in: the pickup "
     "tube not deep enough in the paint, a loose fluid nozzle, or a dried-up packing. Strain the paint, keep the "
     "gun 6 to 12 in away and moving before you pull the trigger, and clean it the moment you're done."),
    (r"\bjointer\b[^?]*\b(?:ridges?|lines?|tracks?|scallop\w*|marks?|snipe|taper\w*)\b",
     "A jointer leaving ridges: a nick in one knife leaves a raised line on every board, so shift one knife sideways a "
     "little (on straight knives) or turn that carbide insert. Ripples across the board are feeding too fast. Snipe "
     "at the end is the outfeed table set below the knives: set it level with them at their top (a straightedge "
     "on the outfeed table should just touch a knife as you rock it). Dull knives tear and burn: hone or replace."),
    (r"\blathe\b[^?]*\b(?:chatter\w*|vibrat\w*|shak\w*|catch\w*|dig\w* in)\b",
     "A lathe chattering: a dull tool, too much overhang past the tool rest (move the rest in close, within about 1/4 "
     "in of the wood), or a thin piece flexing (support it, a steady rest, or lighter cuts). Tighten the tool rest, "
     "banjo and tailstock, ride the bevel, and drop the speed for anything out of balance. A catch (a dig in) means "
     "the edge met the wood above center or without bevel support: stop, stand to the side when you start a piece."),
    (r"\b(?:sandpaper|sanding (?:disc|discs|belt|belts|paper))\b[^?]*\b(?:clog\w*|load\w* up|gum\w* up|fill\w* up)\b",
     "Sandpaper clogging: sanding a finish that isn't fully dry (wait, it should powder), resinous wood like pine, or "
     "too fine a grit too early. Use stearated (no-load) paper for finishes, a crepe rubber cleaning stick on discs "
     "and belts while they spin, and dust collection or a vacuum. Light pressure; let the paper cut. Once it's glazed, "
     "change it: a clogged disc burns the wood."),
    (r"\bextension cords?\b[^?]*\b(?:hot|warm|melt\w*|burn\w*|smok\w*)\b",
     "An extension cord getting hot: unplug it now. It's too thin for the load (a saw or a heater wants a 12 gauge "
     "cord, a 16 gauge one is for lamps), too long, coiled up (uncoil it fully), or damaged inside. Feel the plug "
     "end too: a hot plug is a loose or worn contact. Throw away a cord that's melted, scorched or cracked, and run "
     "a heater or a big tool straight from the wall. Smoke or a burning smell from it: get out and call your "
     "emergency number if it doesn't stop once unplugged."),
    (r"\b(?:drill )?bits?\b[^?]*\b(?:slipping|slips|spinning in the chuck|keeps? slipping)\b|\bchuck\b[^?]*\bslip\w*\b",
     "A drill bit slipping in the chuck: tighten a keyless chuck hard with the drill in its lowest gear (or hold the "
     "collar and pulse the trigger), tighten a keyed chuck at all three holes, and make sure the bit is seated deep "
     "and centered. A round shank in a big bit or hard material slips anyway: a bit with flats or a hex shank grips. "
     "Bits that keep loosening on an old drill can be a worn chuck: they're replaceable."),
    (r"\b(?:saw|blade)\b[^?]*\b(?:burning|burns|scorching)\b[^?]*\b(?:wood|boards?|cuts?|edges?)\b",
     "A saw burning the wood: a dull or pitch-caked blade (clean it with blade cleaner or simple green, or sharpen or "
     "replace it), feeding too slowly or stopping mid-cut, a fence or blade out of parallel (the back of the blade "
     "rubbing), or the wrong blade (a crosscut blade ripping thick hardwood). Cherry and maple burn easily: feed "
     "steadily, and a light pass on the jointer or a sanding takes the marks off."),
    (r"\bglue[- ]?(?:joint|line|up)s?\b[^?]*\b(?:failed|broke|came apart|let go|popped|cracked)\b",
     "A glue joint that let go: look at the surfaces. Bare wood with little glue on it is a starved joint (too much "
     "clamp pressure, or too little glue: a thin film should squeeze out in beads). Glue in a dry skin is open time "
     "passed before clamping. Glue on oily woods (teak, rosewood) or over finish won't hold: wipe with acetone first. "
     "Too cold (under about 50 F) and PVA won't bond. Scrape both faces clean to bare wood, re-glue and clamp for an "
     "hour, a day before stress."),
    (r"\bband ?saw blades?\b[^?]*\b(?:breaking|breaks|snapping|snaps|keeps? breaking)\b",
     "A bandsaw blade that keeps breaking: too much tension (set it to the gauge or the flutter test, and release it "
     "when the saw's done for the day), guides set too tight or the thrust bearing touching all the time, curves too "
     "tight for the blade's width, forcing the feed, or a blade too thick for the wheels. A break at the weld is a "
     "poor weld: return it."),
    (r"\bwelds?\b[^?]*\b(?:cracking|cracked|cracks|keep cracking)\b",
     "Welds cracking: a crack down the middle as it cools is usually too fast a cool on thick or high-carbon steel "
     "(preheat it, about 300 to 400 F for cast or thick stock, and let it cool slowly in sand or a blanket), too small "
     "a bead for the joint, or a concave bead: fill the crater at the end. Dirty, painted or galvanized metal cracks "
     "and pits too: grind to bright metal. Cast iron needs nickel rod and peening."),
    (r"\bwelder\b[^?]*\b(?:sputter\w*|popping|spatter\w*|keeps? cutting out)\b",
     "A sputtering welder: the ground clamp first (clean, bright metal, close to the weld); then for MIG the wire "
     "speed and voltage matched to each other and the stick-out about 3/8 in, a clean tip of the right size, the gas "
     "on (15 to 25 cfh, no draft), and flux core run electrode negative. For stick, damp rods (store them dry, 7018 "
     "especially) and too long an arc."),
    # sweep 348: "the table saw kicked back" (the model's)
    (r"\b(?:table saw|blade)\b[^?]*\b(?:binding|binds|pinching|pinches|stalls?|grab\w*|kick(?:ed|s|ing)? ?back|kickbacks?)\b",
     "A table saw binding is the warning before a kickback: stop feeding, turn the saw off and let the blade stop "
     "before you back the board out. Then: use the riving knife or splitter, every cut; check the fence is parallel "
     "to the blade or opening slightly at the back; a board with tension in it (it closes on the blade) needs a wedge "
     "in the kerf or ripping oversize. Never freehand without the fence or a miter gauge, and stand to the side."),
    (r"\bepoxy\b[^?]*\b(?:didn'?t|did not|won'?t|isn'?t|not) (?:cure|set|harden)\w*\b|\bepoxy\b[^?]*\b(?:sticky|tacky|soft|gummy)\b",
     "Epoxy that didn't cure: almost always the ratio or the mix. Measure by volume or weight as its label says (not "
     "by eye), stir 2 to 3 minutes scraping the sides and bottom, and pour into a second cup to stir again. Cold slows "
     "or stops it (keep it and the work above about 70 F). Scrape off what's soft, wipe with acetone, and pour again; "
     "tacky in spots only means poorly mixed: a fresh coat over it after a light sanding."),
    (r"\bair (?:hose|line|fitting|coupler)s?\b[^?]*\b(?:leak\w*|hissing)\b",
     "A leaking air hose: find it with soapy water (it bubbles). At a fitting, wrap the male threads with thread "
     "tape (3 or 4 turns, with the threads) and tighten; a coupler that leaks when connected needs its O-ring or the "
     "coupler replaced; a split near the end, cut the hose back and fit a new end with a crimp or barb fitting. A "
     "hose cracked along its length: replace it."),
    (r"\bvise\b[^?]*\b(?:loose|wobbl\w*|moves?|slipping)\b",
     "A loose vise: tighten the mounting bolts first (through-bolts with washers, not lag screws, into a solid bench "
     "top). Play in the jaw is the screw and nut: clean and grease the screw, and tighten or shim the guide bars if it "
     "has them. A swivel base that turns: tighten its lock handles, and clean grease off the swivel face."),
    (r"\bswirl(?:s| marks)?\b|\bsanding\b[^?]*\b(?:marks|scratches)\b",
     "Swirl marks from sanding: from skipping grits, or the sander pushed down or moved too fast. Go back one grit "
     "below the scratches and work up every grit (80, 120, 150, 180) with no skipping, let the sander's weight do it, "
     "move slowly, and vacuum between grits so loose grit doesn't scratch. Wipe with mineral spirits to see them "
     "before you finish; a final hand sanding with the grain at the last grit hides them."),
    (r"\b(?:board|plank|panel|top|wood|lumber|boards)\b[^?]*\b(?:cupped|cupping|bowed|warped)\b",
     "A cupped board: let it sit to the shop's humidity first, a week or two, stickered so air reaches both faces. "
     "Then, for a slightly cupped one: dampen the hollow face and lay it hollow-side down in the sun or with weight "
     "on it for a day. To flatten for good: rip it in two along the cup and re-glue, or joint and plane it flat (it "
     "comes out thinner). Finish both faces the same so it doesn't cup again."),
    (r"\b(?:polyurethane|poly|finish|varnish)\b[^?]*\b(?:bubbles|bubbly|bubbling)\b",
     "Bubbles in polyurethane: stir it, never shake it; brush it on in long strokes and don't go back over it once "
     "it's laying flat; thin the first coat a little (about 10 percent mineral spirits for oil, water for water-based) "
     "and don't work it in heat or sun. Dried bubbles: sand them flat with 320 once it's cured, wipe off the dust, and "
     "put on a thin coat."),
    (r"\bnail ?guns?\b[^?]*\b(?:jam\w*|stuck)\b|\b(?:brad|finish) nailer\b[^?]*\b(?:jam\w*|stuck)\b",
     "A nail gun that keeps jamming: disconnect the air (or take out the battery) before you clear it. Then: the "
     "right nails for the gun (gauge, length, collation angle), a few drops of air tool oil each day for pneumatics, "
     "the pressure in its range (often 70 to 120 psi), and a worn driver blade or bumper. Nails bent in hard knots jam "
     "it too: shoot beside them."),
    (r"\bgrinder\b[^?]*\b(?:vibrat\w*|shak\w*|wobbl\w*)\b",
     "A grinder vibrating: turn it off and unplug it now, a wheel can burst. Check the wheel for cracks (a ring test: "
     "tap it lightly, a dull thud means cracked: throw it out), that it's rated for the grinder's speed and seated with "
     "its blotters and flanges, and dress a bench wheel true with a dressing tool. A new wheel still shaking: a bent "
     "shaft or worn bearings."),
    (r"\b(?:print|prints|first layer|filament)\b[^?]*\b(?:won'?t|doesn'?t|isn'?t|not) (?:stick\w*|adher\w*)\b",
     "A print that won't stick to the bed: clean the plate with dish soap and water or isopropyl alcohol (fingerprints "
     "are the usual cause), level the bed and set the nozzle closer on the first layer (it should squish slightly), "
     "the right bed temperature (PLA about 55 to 60 C, PETG 70 to 80), slow the first layer, and add a brim. A glue "
     "stick helps on glass or worn plates."),
    (r"\b(?:too cold|cold)\b[^?]*\b(?:to glue|for (?:wood )?glue|glue up)\b|\bglue\b[^?]*\btoo cold\b|\b(?:wood )?glue\b[^?]*"
     r"\b(?:temperature|temp|how cold)\b|\b(?:wood )?glue\b[^?]*\b(?:below \d+(?: degrees)?|won'?t (?:cure|set|dry)\b[^?]*\bcold)\b|"
     r"\bglue(?: up)? in (?:a |the |my )?cold (?:shop|garage|workshop|basement)\b",  # sweep 448: "glue up in a cold shop"; sweep 356: "how cold is too
     # cold for wood glue", "wood glue temperature"; sweep 420: "glue below 50 degrees", "glue won't cure in the cold"
     "Most wood glue needs about 50 F or warmer (the wood, the glue and the air), and stays weak below that: check "
     "its label's minimum. Warm the glue and the boards inside first, glue up in a warm room or under a heat lamp, and "
     "clamp longer, overnight. Epoxy cures down to about 50 F too, slowly; for cold work use one made for it or a "
     "polyurethane glue."),
    # the shop in the cold (sweep 356: each went to the model): finishing, a finish that won't dry, wood moved indoors,
    # and a cold shop warmed safely
    (r"\b(?:finish|stain|varnish|polyurethane|poly|(?:tung|linseed|danish|finishing) oil|lacquer|shellac)\b[^?]*\b(?:cold|"
     r"winter|freezing|temperature)\b|\b(?:cold|winter)\b[^?]*\b(?:apply|put on|spray)\b[^?]*\b(?:finish|stain|varnish|"
     r"poly\w*|lacquer)\b",
     "Most finishes want the wood, the finish and the air at 60 to 70 F, and at least 50 F through the drying: in the "
     "cold, oil and oil-based poly stay tacky for days, water-based finishes can turn cloudy or fail to film, and "
     "lacquer blushes white. Warm the finish and the piece inside overnight, finish in a heated room, and keep it warm "
     "until it's dry to the touch. Never warm a finish near an open flame, and keep solvent fumes away from a heater."),
    (r"\b(?:finish|stain|varnish|polyurethane|poly|paint|(?:tung|linseed|danish|finishing) oil|lacquer)\b[^?]*\b(?:won'?t dry|"
     r"isn'?t drying|not drying|still "
     r"(?:tacky|sticky|wet)|tacky|sticky|gummy)\b",
     "A finish that won't dry: usually cold, humid air, a coat put on too thick, or an oil stain that wasn't wiped off. "
     "Move it somewhere warm (65 to 75 F) and dry with air moving, and give it a few days. Still tacky after a week: "
     "wipe the surface with mineral spirits on a rag (naphtha for a wax-free wipe), let it dry, and next time put on "
     "thin coats and wipe stain off fully. Some exotic oily woods (teak, rosewood) keep oil finishes from drying: "
     "wipe them with acetone first."),
    (r"\b(?:wood|boards?|lumber|slab|top|piece)\b[^?]*\b(?:cracked|split|checked|moved|warped)\b[^?]*\b(?:inside|indoors|in "
     r"the house|brought (?:it )?in)\b|\bhow long\b[^?]*\b(?:acclimat\w*|sit)\b[^?]*\b(?:wood|lumber|boards?|shop)\b|\b"
     r"acclimat\w*\b[^?]*\b(?:wood|lumber|boards?)\b|\b(?:wood|lumber|boards?)\b[^?]*\bacclimat\w*\b",
     "Wood moved from a cold, damp shop into a warm, dry house loses moisture fast, and the outside shrinks before the "
     "inside: that's what cracks and warps it. Let lumber sit where it'll be worked a week or two (a month for thick "
     "slabs), stickered so air reaches every face, until a moisture meter reads about 6 to 8% for indoor furniture. "
     "Seal the end grain of a slab with wax or end sealer, and finish all faces of a piece alike so it moves evenly."),
    (r"\b(?:my |the |our )?(?:shop|workshop|garage shop|wood ?shop)\b(?! door)[^?]*\b(?:is |'s )?(?:\d{1,2} degrees|freezing|too "
     r"cold|so cold|cold)\b|\b(?:heat|warm)(?: up)? (?:the |my |our )?(?:shop|workshop|wood ?shop|garage(?! door)(?: shop)?)\b|\bkeep (?:the |my |our )?(?:wood ?)?(?:shop|workshop) "
     r"warm\b",
     "Heating a shop safely: sawdust and finish fumes are the danger. Best is a sealed-combustion or vented heater "
     "(it draws its air from outside), or an electric heater on its own circuit; a ceiling-mounted electric unit keeps "
     "dust off the elements. Never an open-flame or unvented propane or kerosene heater while you're spraying finish "
     "or making dust, never one left on overnight, and keep a carbon monoxide alarm and a fire extinguisher by the "
     "door. Glue and finish want 50 to 70 F, so warm the room an hour or two before you start."),
    (r"\bchisels?\b[^?]*\b(?:dull|blunt|won'?t cut)\b",
     "A dull chisel: flatten the back on a coarse stone first (just the first inch), then hone the bevel at about 25 "
     "to 30 degrees on 1000 then 6000 grit (a honing guide keeps the angle), until a burr forms along the whole edge, "
     "and take the burr off on the finest stone and a leather strop. A few strokes on the strop between cuts keeps "
     "it sharp."),
    (r"\b(?:outlet|lights?)\b[^?]*\b(?:barn|stall|coop|stable)\b|\b(?:barn|stall|coop|stable)\b[^?]*\b(?:outlet|wir\w*)\b",
     "Wiring a barn: outlets GFCI-protected, in weatherproof (in-use) covers, wire in conduit or out of reach of "
     "animals and rodents (they chew it), and boxes sealed against dust (dust and cobwebs in barns start fires). Lights "
     "in sealed fixtures, no heat lamps on extension cords. A barn on its own building needs its own subpanel or "
     "disconnect, fed by a buried line: permit and electrician."),
    # welding and metalwork, a second round (a metalwork sweep, 2026-12-11: each went to the model), first
    (r"\bwhat(?:'s| is)\b[^?]*\bflux[- ]?core(?: welding| wire)?\b|\bflux[- ]?core\b[^?]*\b(?:work|how|good|need gas)\b",
     "Flux-core welding is MIG without a gas bottle: the wire is hollow and full of flux that makes its own "
     "shielding as it burns, so it works outdoors in a breeze and on slightly dirty steel. It spatters more and "
     "leaves slag to chip off each pass, and gives off a lot of fumes. Set the gun's polarity to DCEN (most "
     "welders say which inside the door), push or drag at about 10 to 15 degrees, and keep the wire's stick-out "
     "about 1/2 inch."),
    (r"\b(?:110|115|120) ?v?(?:olt)?\b[^?]*\bwelders?\b|\bwelders?\b[^?]*\b(?:110|115|120) ?v(?:olt)?\b|"
     r"\b(?:weld|welding) (?:on|from|with) (?:a )?(?:regular|household|house) (?:outlet|plug|current)\b",
     "A 120 V welder: yes, for steel up to about 3/16 in in one pass (1/4 in with a bevel and two passes): "
     "gates, brackets, trailers' light repairs. Run it on a 20 A circuit by itself (most want 20 A; a 15 A one "
     "trips), with no extension cord or a short 12 gauge one, and keep to its duty cycle (at full power often "
     "20%: 2 minutes welding in 10). Thicker steel wants 240 V."),
    (r"\b(?:strike|start|light)\b[^?]*\b(?:an? )?arc\b|\brods? (?:keeps? )?stick(?:ing|s)?\b",
     "Striking an arc with stick: like striking a match, drag the rod's tip across the steel and lift it to about "
     "the rod's own thickness (1/8 in) the moment it lights, or tap it straight down and lift. If it sticks, "
     "twist it free with the stinger (never your hand on a hot rod) and turn the amps up a little. Hold the arc "
     "short, tilt the rod 10 to 15 degrees toward travel, and move steady enough that the bead is about twice the "
     "rod's width."),
    (r"\b(?:holes?|bubbles?|pin ?holes?|porosity|porous)\b[^?]*\bwelds?\b|\bwelds?\b[^?]*\b(?:holes?|bubbles?|"
     r"pin ?holes?|porosity|porous)\b|\bwhat(?:'s| is) porosity\b",
     "Holes in a weld (porosity) are gas trapped as it froze. With MIG: shielding gas off, empty, too low (about 20 "
     "to 30 cubic feet an hour), or blown away by a breeze or fan, or a dirty nozzle. With any welder: rust, paint, "
     "oil, galvanizing or damp on the steel, or a damp rod (7018 must stay dry). Grind back to bright metal and "
     "fix the cause; grind out porous welds on anything that bears load."),
    (r"\b(?:shade|lens|dark)\b[^?]*\b(?:welding )?(?:helmet|hood|mask|glasses|goggles)\b|\b(?:welding )?(?:helmet|"
     r"hood)\b[^?]*\bshade\b|\bauto[- ]?dark\w*\b",
     "Welding helmet shade: 10 to 13 for arc welding (about 10 for light MIG and stick under 100 A, 11 to 12 for "
     "most farm welding, 13 for high amps), 5 for gas cutting, 3 to 5 for brazing, never sunglasses. An "
     "auto-darkening helmet set to 9 to 13 is the usual buy; check its battery and lenses. Cover all your skin too: "
     "an arc burns like a sunburn in minutes, and anyone watching needs a shade as well."),
    (r"\b(?:weld\w*|cut\w*|grind\w*|heat\w*)\b[^?]*\bgalvani[sz]ed\b|\bgalvani[sz]ed\b[^?]*\b(?:weld\w*|cut\w*|grind\w*)\b",
     "Welding galvanized steel: grind the zinc coating off about an inch back from the weld first, outside or with "
     "strong ventilation and a fume respirator. Burning zinc gives off fumes that cause metal fume fever (a day of "
     "flu-like sickness), and repeated or heavy doses do real harm. Never weld it in a closed shop. Paint the bare "
     "area afterward with cold-galvanizing paint."),
    (r"\bweld\w*\b[^?]*\b(?:thin|sheet metal|body panels?|auto body|exhaust|18 gauge|20 gauge)\b",
     "Welding thin sheet metal: MIG with thin wire (0.023 to 0.025 in) and gas, low settings, and a series of "
     "short tack welds or stitches spaced out around the piece rather than one long bead, letting it cool between "
     "so it doesn't warp or blow through. A copper or aluminum backing bar behind the seam helps. Stick welding "
     "thin sheet is very hard; flux-core works with care."),
    (r"^(?![^?]*\b(?:skillets?|pans?|pots?|dutch ovens?|griddles?|cookware)\b)(?:[^?]*\bweld\w*\b[^?]*\bcast iron\b|"
     r"[^?]*\bcast iron\b[^?]*\bweld\w*\b)",
     "Welding cast iron is hard because it cracks as it cools. Drill a small hole at each end of a crack to stop "
     "it spreading, grind a V along it, preheat the whole piece slowly to about 500 to 1,200 F, weld short 1 inch "
     "runs with nickel rod (Ni-55 or Ni-99), peen each while hot, then cool it very slowly (buried in sand or "
     "wrapped). For many parts, brazing is easier and strong enough. A cast iron part under pressure or carrying "
     "a load is a job for a welding shop."),
    (r"\b(?:what|which)\b[^?]*\bgas\b[^?]*\bmig\b|\bmig\b[^?]*\b(?:what|which|need)\b[^?]*\bgas\b|\bshielding gas\b",
     "MIG gas: C25 (75% argon, 25% carbon dioxide) for mild steel, the usual choice with the smoothest welds; "
     "pure carbon dioxide is cheaper and deeper but spatters more. Pure argon for aluminum, and a tri-mix or 98/2 "
     "argon for stainless. Flow about 20 to 30 cubic feet an hour; chain the bottle upright."),
    (r"\b(?:set|setting|settings|adjust|tune)\b[^?]*\b(?:mig|welder)\b|\bmig\b[^?]*\b(?:settings?|wire speed|voltage)\b",
     "Setting a MIG welder: start with the chart inside its door for your metal thickness and wire size, then "
     "tune by sound and look. A steady crackle like bacon frying is right. Popping and spatter with a tall, narrow "
     "bead means too much wire speed for the voltage; a hissing, flat, wide bead that burns through means too much "
     "voltage. Keep the wire sticking out about 3/8 in and practice on scrap of the same thickness."),
    (r"\bundercut\w*\b|\bwhat(?:'s| is)\b[^?]*\b(?:cold lap|lack of fusion)\b",
     "Undercut is a groove melted into the steel along the edge of a weld and left unfilled; it weakens the joint. "
     "It comes from too much heat, too long an arc, too fast travel or the wrong angle. Turn the amps down a "
     "little, hold a shorter arc, slow down and pause slightly at each edge of the weave to fill it. Fill an "
     "undercut with another small pass."),
    (r"\b(?:clean|prep\w*|ready)\b[^?]*\b(?:metal|steel)\b[^?]*\bweld\w*\b|\bbefore welding\b",
     "Cleaning metal before welding: grind or wire-wheel to bright, shiny metal about an inch either side of the "
     "joint, front and back, taking off rust, mill scale, paint and galvanizing; then wipe off oil with acetone. "
     "Never use brake cleaner (chlorinated kinds turn into phosgene gas under an arc). Clean where the ground "
     "clamp goes too."),
    (r"\bwelding blankets?\b|\bwelding curtains?\b",
     "A welding blanket is a fire-resistant sheet (fiberglass or carbon felt) that catches sparks and slag and "
     "shields what's nearby: lay it over the floor, a tire, wiring or anything that burns near the work, or hang "
     "it as a screen. Sparks can fly 35 ft and smoulder for hours, so clear the area, keep an extinguisher by, and "
     "check around for an hour after."),
    (r"\b(?:what|which)\b[^?]*\b(?:grinding|grinder|cut[- ]off|flap) (?:discs?|wheels?)\b|\b(?:discs?|wheels?)\b[^?]*"
     r"\bangle grinder\b",
     "Angle grinder discs: a thin cut-off wheel (1/16 in or less) for cutting, never for grinding on its side; a "
     "thick grinding wheel for heavy stock removal; a flap disc (40 to 80 grit) for smoothing welds and edges; a "
     "wire wheel or cup for rust and paint. Match its speed rating to the grinder, keep the guard on, wear a face "
     "shield, and throw away any disc that's chipped or was dropped."),
    (r"\b(?:use|using|light|run)\b[^?]*\b(?:cutting|oxy[- ]?acetylene|acetylene|oxy) torch\b|\bcutting torch\b",
     "An oxy-acetylene cutting torch: bottles chained upright, regulators about 5 psi acetylene (never above 15) "
     "and 25 to 40 psi oxygen for the tip, and flashback arrestors. Open the acetylene a little and light it with "
     "a striker, add oxygen to a neutral flame, heat the edge cherry red, then press the cutting lever and move "
     "steadily. Shut off oxygen first, then acetylene. Shade 5 goggles, no oil or grease near oxygen, nothing "
     "flammable within 35 ft. Take a class before using one."),
    (r"\bwhat(?:'s| is)\b[^?]*\bplasma cutters?\b|\bplasma cutters?\b[^?]*\b(?:work|worth|need)\b",
     "A plasma cutter blows compressed air through a narrow electric arc hot enough to melt steel, so it cuts any "
     "metal that conducts (steel, stainless, aluminum) fast and clean, with little heat warping. A 120/240 V unit "
     "cuts about 1/4 to 1/2 in. It needs a compressor with dry air, a shade 5 to 8 lens, gloves and a ground clamp "
     "on clean metal; it costs more than a torch but needs no gas bottles."),
    (r"\b(?:broken|snapped|sheared)\b[^?]*\b(?:bolts?|screws?|studs?)\b|\b(?:bolts?|studs?)\b[^?]*\b(?:broke|snapped|"
     r"sheared)\b|\b(?:screw|bolt) extractors?\b|\beasy[- ]?outs?\b",
     "A broken bolt: soak it in penetrating oil, then if a stub sticks out grip it with locking pliers or file "
     "flats on it, or weld a nut onto it (the heat helps free it). If it's flush, center-punch it dead center, "
     "drill a small pilot hole, then use a left-hand drill bit (it often spins it out) and an extractor, gently. "
     "Never force an extractor: a snapped one is hardened and very hard to drill. Last resort, drill it out to the "
     "tap drill size and re-tap the threads."),
    (r"\bsharpen\w*\b[^?]*\bdrill bits?\b",
     "Sharpening a drill bit: on a bench grinder, hold the cutting edge level against the wheel at about 59 "
     "degrees to the bit's axis (half of the usual 118 degree point), and swing the back of the bit down as you "
     "rotate it a little, so the edge has relief behind it. Do each lip the same length and angle, dipping it in "
     "water to keep it cool and blue-free. A cheap sharpening jig makes it far easier."),
    (r"\b(?:keep|stop|prevent)\b[^?]*\btools?\b[^?]*\b(?:rust\w*)\b|\btools?\b (?:are|keep|keeps) rusting\b",
     "Keeping tools from rusting: store them dry, never in a damp shed or on a concrete floor, and wipe them clean "
     "and dry after use. A light coat of oil, paste wax or a rust inhibitor on bare steel, a few silica gel or "
     "VCI (vapor corrosion inhibitor) packets in the toolbox, and a dehumidifier in a damp shop all help."),
    (r"\bbend\w*\b[^?]*\b(?:steel|metal|rebar|flat bar|iron|pipe)\b",
     "Bending steel without a bender: clamp it in a sturdy vise right at the bend line and bend it with a long "
     "pipe slipped over it as a lever, or around a pipe or round form clamped to the bench for a curve. Heat with a "
     "torch to red at the bend for thick stock (then let it cool in air, not water). Bend rebar cold with a pipe "
     "over it; rebar bent hot and quenched gets brittle."),
    # fencing and the lane, a third round (a fencing and pasture sweep, 2026-12-11: each went to the model), first
    (r"\b(?:set\w*|install\w*|put\w* in|dig\w*)\b[^?]*\b(?:corner|end|brace|gate) posts?\b|\bcorner posts?\b[^?]*\b(?:set|deep|how)\b",
     "Setting a corner or end post for a wire fence: the strongest post in the line, 6 to 8 in across and 8 ft long, "
     "set 3.5 to 4 ft deep. Tamp the soil back in a few inches at a time with a tamping bar, hard, so it's tighter than "
     "concrete in most soils (concrete in wet ground can rot a wood post and heave). Lean it slightly away from the "
     "pull, then brace it with an H brace to the next post, since a lone post will lean as the wire tightens."),
    (r"\b(?:how )?tight\b[^?]*\bbarb(?:ed)? ?wire\b|\bbarb(?:ed)? ?wire\b[^?]*\b(?:tight|tension|stretch\w*|sag\w*)\b",
     "Barbed wire tension: stretch it with a fence stretcher or come-along from a braced end until the sag between "
     "posts is gone and it hums when plucked, about 250 lb of pull; overstretched wire snaps in cold weather. Run it "
     "on the livestock side of the posts, the bottom strand first, and tie off around the end post. Gloves, eye "
     "protection, and never stand in line with a wire under tension: a snapped one whips back."),
    (r"\bhigh[- ]tensile\b",
     "High-tensile fence is 12.5 gauge smooth steel wire stretched tight (about 250 lb a strand) with in-line "
     "strainers, on posts spaced far apart (often 15 to 30 ft, with fiberglass line posts between). It's cheaper a "
     "mile than woven or barbed, lasts 30 years or more, and is usually electrified. It needs strong, well-braced "
     "corners, since the total pull is huge, and a crimping tool for joins. Bad for horses unless it's well "
     "electrified and visible."),
    (r"\bt[- ]?posts?\b[^?]*\b(?:corners?|ends?|braces?)\b|\b(?:corners?|ends?)\b[^?]*\bt[- ]?posts?\b",
     "T-posts aren't strong enough for corners or ends on a tight wire fence: the pull bends them. Use wood posts "
     "with an H brace there (or a steel pipe brace welded or kitted together). For a light run, such as electric "
     "polywire or a garden fence, a T-post corner can work with a brace kit and two angled T-posts as struts."),
    (r"\b(?:drive|driving|pound\w*|install\w*|set\w*|put\w* in)\b[^?]*\bt[- ]?posts?\b",
     "Driving T-posts: a post driver (a heavy capped pipe with handles), the studs and anchor plate facing the way "
     "the wire will go (the livestock side usually), and the anchor plate fully in the ground, about 2 ft deep for a "
     "6 ft post. Run a string line between braced ends to keep them straight, check plumb every few hits, and wear "
     "ear and eye protection and gloves. In rocky ground, start the hole with a steel bar."),
    (r"\b(?:pull\w*|remov\w*|get\w* out)\b[^?]*\bt[- ]?posts?\b",
     "Pulling T-posts: a T-post puller (a jack-style lever that grips the studs) lifts them straight up with a few "
     "pumps; a farm jack with a chain wrapped round the post works too, or a loop of chain on a tractor's bucket, "
     "lifting slowly and straight. Wiggling side to side loosens a stubborn one. Gloves on; the tops are sharp."),
    (r"\bwhat(?:'s| is| are) (?:a )?(?:cattle|hog|livestock|combo|goat) panels?\b|\b(?:cattle|hog) panels?\b[^?]*\b(?:use|good|for)\b",
     "A cattle panel is a rigid welded-wire panel, usually 16 ft long by about 50 in tall, of 4 gauge galvanized "
     "rod; hog panels are shorter (about 34 in) with tighter spacing at the bottom. Fastened to T-posts or wood posts "
     "they make a strong, quick fence for pens and corrals, and bent into an arch they make a hoop house, a trellis "
     "or a shelter frame. They need a truck or trailer to carry."),
    (r"^(?![^?]*\b(?:sag\w*|droop\w*|drag\w*)\b)[^?]*?\b(?:hang\w*|install\w*|mount\w*|put\w* up)\b[^?]*\b(?:farm |tube |steel |metal |pasture )?gates?\b",
     "Hanging a farm gate: the hinge post the strongest you have, 6 to 8 in, set 3.5 to 4 ft deep (a gate's weight "
     "pulls it over), braced if the fence pulls on it too. Set the gate on blocks at its height, a few inches off the "
     "ground, mark and drill for the screw hinges (top one pointing down, bottom one pointing up so it can't be "
     "lifted off), hang it, then check it swings level and set the latch post. Leave an inch or two of clearance."),
    (r"\bdeer\b[^?]*\bfenc\w*\b|\bfenc\w*\b[^?]*\bdeer\b",
     "Fencing out deer: 8 ft tall is what stops them for sure (they jump 7 or more). Woven deer netting or wire on tall "
     "posts, or two fences: a 4 to 5 ft fence and another about 3 to 4 ft outside it, since deer won't jump into a "
     "narrow space. An electric fence baited with peanut butter on foil teaches them to stay away, and a slanted "
     "fence works too. Shorter fences only slow them down."),
    (r"\bdogs?\b[^?]*\b(?:dig\w*|tunnel\w*)\b[^?]*\b(?:under|out)\b|\b(?:dig\w*) under\b[^?]*\bfenc\w*\b",
     "Stopping a dog digging under a fence: bury an L-shaped apron of welded wire or hardware cloth along the bottom, "
     "a foot or two flat on the ground outward (grass grows through it), or bury the fence bottom 12 in deep. Rocks or "
     "pavers along the line, or a hot wire about 6 in off the ground inside, also work. Then why it digs: boredom, "
     "heat (a cool shaded spot), or chasing something; more exercise and company help."),
    (r"\bwash(?:ed)?[- ]?out\b[^?]*\b(?:drive\w*|lane|road)\b|\b(?:drive\w*|lane|road)\b[^?]*\bwash(?:ed)?[- ]?(?:out|away)\b|"
     r"\b(?:ruts?|rutted|gull(?:y|ies))\b[^?]*\b(?:drive\w*|lane|road)\b",
     "Fixing a washed-out driveway: the cause is water running down it, so stop that first: crown the drive so it "
     "sheds water to both sides, cut ditches along it, and add water bars or a culvert where water crosses. Then fill "
     "the ruts with crushed stone (not round gravel or dirt), larger stone at the bottom, compacted in layers, and "
     "top with 3/4 in crushed stone with fines that packs hard. Grade it after big storms before ruts deepen."),
    # a building sweep two (2026-12-11: each went to the model), first so older broad rows don't take them
    (r"\b(?:test\w*|check\w*)\b[^?]*\belectric fenc\w*\b|\belectric fenc\w*\b[^?]*\b(?:test\w*|not working|weak|no shock|isn'?t shocking)\b",
     "Testing an electric fence: a digital fence tester (a few dollars more than a bulb tester, and it gives the "
     "voltage) touched to the wire with its probe in the ground. About 4,000 volts or more holds most stock (goats and "
     "sheep want 5,000 plus). Test near the charger and at the far end: a big drop means a short in between, usually "
     "weeds or a broken insulator letting the wire touch a post, or a poor ground. Never test with your hand, and never "
     "touch it with a wet ground under you."),
    (r"\bjoules?\b[^?]*\b(?:charger|energi[sz]er|fence)\b|\b(?:charger|energi[sz]er)\b[^?]*\b(?:size|how big|joules?|strong)\b",
     "Sizing a fence charger: a common rule is about 1 joule of output for every 6 miles of single wire, more with weeds "
     "touching it, more wires or animals that test it (goats, sheep, pigs). Count every strand: 1 mile of 4-strand fence "
     "is 4 miles of wire. Low-impedance chargers handle weeds best. Buy more than you need, and match it with enough "
     "ground rods (often 3 feet of rod for every joule)."),
    (r"\bground\w*\b[^?]*\belectric fenc\w*\b|\belectric fenc\w*\b[^?]*\bground\w*\b|\bground rods?\b[^?]*\b(?:fence|charger|loose|wobbl\w*|rusted|pulled out)\b",
     "Grounding an electric fence: most weak fences are bad grounds. Drive at least three galvanized ground rods, 6 to 8 "
     "ft long, 10 ft apart, in moist soil (the charger's manual may want more), at least 50 ft from the house's "
     "electrical ground or any water line. Join them with one continuous insulated galvanized wire and ground clamps "
     "to the charger's ground terminal. Call 811 in the US before you drive them. In dry ground, a ground return wire "
     "along the fence helps."),
    (r"^(?![^?]*\bsag\w*\b)[^?]*?\b(?:build\w*|make|making)\b[^?]*\b(?:wood(?:en)? |farm |garden |fence |walk )?gates?\b",
     "Building a wooden gate: make it about 1/2 in narrower than the opening for hinge and latch room. A frame of 2x4s "
     "(top, bottom and sides) with one diagonal brace running from the bottom hinge side up to the top latch side, so "
     "it pushes up on the latch corner, and boards or wire on it. Exterior screws, not nails. Hang it on heavy strap or "
     "T-hinges into a post set deep (3 ft, or a third of its length) in concrete; for a wide farm gate, a steel tube "
     "gate is usually cheaper than building."),
    (r"\bsquar\w*\b[^?]*\b(?:foundation|footing|slab|layout|building|shed|corners?|batter boards)\b|\b3[- ]4[- ]5\b",
     "Squaring a foundation: set batter boards past each corner and run string lines. Measure 3 ft along one line and 4 "
     "ft along the other from the corner: the diagonal between those marks is exactly 5 ft when it's square (6-8-10 or "
     "9-12-15 for more accuracy). Then measure both diagonals corner to corner: when they match, the whole thing is "
     "square. Adjust the strings, not the tape."),
    (r"\b(?:lay\w*|build\w*|make|put\w* in)\b[^?]*\b(?:brick|paver|flagstone|stone) (?:path\w*|walk\w*|patio)\b",
     "Laying a brick or paver path: mark it, dig out about 6 to 7 in (4 in of gravel base, 1 in of sand, plus the "
     "brick), sloped a little to drain. Lay landscape fabric, then crushed gravel (3/4 in minus) tamped in layers, then "
     "screed 1 in of coarse sand flat. Set the bricks tight in your pattern, an edge restraint along both sides, then "
     "sweep polymeric or plain sand into the joints, tamp, and wet it."),
    (r"\b(?:build\w*|make|put\w* up)\b[^?]*\b(?:hoop ?house|high tunnel|low tunnel|polytunnel|hoop greenhouse)\b",
     "Building a hoop house: ground posts (steel pipe driven 2 ft or set in concrete) about 4 ft apart on each side, "
     "bent galvanized pipe or cattle-panel hoops into them, a ridge pole and purlins tying the hoops, and wood "
     "end walls with a door and vents. Cover with greenhouse film (6 mil, UV-rated, lasts about 4 years) pulled tight on "
     "a still day and held with wiggle wire in channel. Roll-up sides vent it; anchor it well against wind, and slope "
     "it to shed snow (or brace it)."),
    (r"\b(?:build\w*|make|making)\b[^?]*\bcompost (?:bins?|piles?|heaps?)\b",
     "Building a compost bin: three bays side by side, each about 3 by 3 by 3 ft (the size a pile heats up), from "
     "pallets wired together, or posts and boards or hardware cloth, with a removable front of slats. Fill one, turn it "
     "into the next as it works, and use the third when it's finished. A lid or tarp against rain, on bare ground so "
     "worms come in."),
    (r"\b(?:build\w*|make|making)\b[^?]*\brain barrel (?:stand|platform)\b|\brain barrel stand\b",
     "A rain barrel stand: a full 55-gallon barrel weighs about 460 lb, so build stout: cinder blocks on leveled, "
     "tamped gravel, or a 4x4 and 2x6 frame with treated lumber. Raise it 1 1/2 to 2 ft so a bucket fits under the "
     "spigot and gravity gives pressure (each foot of height is under half a psi). Level, on firm ground, close to the "
     "downspout."),
    (r"\bmuddy\b[^?]*\b(?:driveway|drive|lane|road|yard|gateway|barnyard|paddock|sacrifice area|dry lot)\b|\b(?:driveway|lane)\b[^?]*\bmud\w*\b",
     "Fixing a muddy driveway or gateway: water is the cause, so first ditch it so water runs off and away (the drive "
     "crowned or sloped, a culvert where it crosses). Then scrape off the mud, lay geotextile fabric (it keeps the stone "
     "from sinking), and 4 to 6 in of large crushed stone (#3 or #2), then 2 to 3 in of crusher run or 3/4 in minus on "
     "top, packed. Grid pavers filled with gravel work at a gate or a feeding area."),
    (r"\bgrad\w*\b[^?]*\b(?:yard|lot|ground|land|house)\b[^?]*\b(?:drain\w*|water|slope)\b|\bslope\b[^?]*\baway from\b[^?]*\b(?:house|foundation)\b|"
     r"\bwater\b[^?]*\b(?:pool\w*|puddl\w*|stand\w*|collect\w*)\b[^?]*\b(?:by|around|next to|against|along) (?:the |my |our )?(?:foundation|house)\b",
     "Grading for drainage: the ground should fall away from the house about 6 in over the first 10 ft (a 5% slope), "
     "then on at least 1 to 2% to a ditch, swale or low spot away from buildings. Check it with a string line and line "
     "level on stakes. Add topsoil against the foundation (keeping siding 6 in clear of soil), rake it, tamp and seed. "
     "Downspouts out 5 to 10 ft. Call 811 in the US before you dig."),
    (r"\bfrench drains?\b",
     "A French drain: dig a trench about 6 in wide and 18 to 24 in deep, sloping at least 1% (about 1 in every 8 to 10 "
     "ft) to where water can go. Line it with landscape fabric, add 2 in of washed gravel, lay 4 in perforated pipe "
     "with the holes down, cover with gravel to near the top, fold the fabric over, and top with soil or stone. Call 811 "
     "in the US before you dig."),
    (r"\b(?:dig\w*|build\w*|make|put\w* in)\b[^?]*\b(?:farm |small |fish |garden )?ponds?\b",
     "Digging a pond: it holds water only in clay soil (check with a soil test or a hole that holds water); sandy soil "
     "needs bentonite clay or a liner. Pick a low spot with a small watershed, away from septic systems. Dig at least 8 "
     "to 10 ft deep in part for fish and against weeds, with sides about 3 to 1. Build the dam on compacted clay with a "
     "core, and an overflow spillway so it never washes out. Your county's soil and water office or NRCS helps for free; "
     "some places need a permit. Call 811 in the US before you dig."),
    (r"\b(?:build\w*|make|put\w* up)\b[^?]*\b(?:wood ?shed|firewood shed|wood storage|firewood shelter)\b",
     "Building a woodshed: a roof and open sides, so wood dries. Post on blocks or posts in the ground, a floor of pallets "
     "or gravel off the dirt, a sloped metal roof with a big overhang, and slatted or open sides facing the wind. Size it "
     "for a year's wood or two: a cord is 4 by 4 by 8 ft (128 cubic feet), so a 4 ft deep, 6 ft tall shed holds a cord "
     "every 5 1/3 ft of length."),
    (r"\b(?:build\w*|make|put\w* up)\b[^?]*\b(?:goat|sheep|livestock|animal) (?:shelter|shed|barn|house)\b",
     "A goat shelter: three sides and a roof, open away from the wind, dry and draft-free. About 10 to 15 sq ft a goat "
     "inside (more for big breeds), a floor of packed dirt or gravel with bedding, raised sleeping benches (goats like "
     "to be up), and good airflow at the roof against ammonia. Keep feeders off the floor. Goats hate rain more than "
     "cold."),
    (r"^(?![^?]*\b(?:windshield|windows?|glass|concrete|plastic|poly\w*|pvc|cast iron|engine|block|aluminum|"
     r"aluminium|skillet|pan|tank|workbench)\b)(?:[^?]*\bweld\w*\b[^?]*\bcrack\w*\b|[^?]*\bcrack\w*\b[^?]*\bweld\w*\b)",
     "Welding a crack: drill a 1/8 in hole just past each end so it stops running, grind a V along it to bright metal, "
     "weld it in short passes letting it cool between, grind it flush, and add a fish plate across it on a frame or "
     "beam. A crack in a trailer's tongue, hitch, coupler or axle mount, or anything holding a load on the road, goes "
     "to a certified welding shop: if it lets go at speed, people die."),
    (r"^(?![^?]*\b(?:fix\w*|repair\w*|crack\w*|finish\w*|stain\w*|seal\w*|oil\w*)\b)(?:[^?]*\b(?:wood|lumber)\b[^?]*"
     r"\bworkbench\b|[^?]*\bworkbench\b[^?]*\b(?:wood|lumber)\b)",
     "A workbench's wood: southern yellow pine or Douglas fir 2x lumber for the frame and legs (4x4s or doubled 2x4s), "
     "a top of 2x material laminated on edge, or two layers of 3/4 in plywood, or maple or beech butcher block for a "
     "woodworker's bench, about 34 to 38 in high (your wrist's height standing), with a shelf low down for weight."),
    # a sweep, 2026-12-02: it went to the model; wood glue only, never super, hot, PVC or tire glue, nor a screw's
    # length asked with glue in it (the review)
    (r"^(?![^?]*\b(?:super|hot|gorilla|pvc|cpvc|abs|tire|patch|rubber|contact|construction|cyanoacrylate|ca|screws?|"
     r"nails?)\b)(?:[^?]*\bhow long\b[^?]*\b(?:wood |pva |titebond(?: i{1,3})? |carpenter'?s? |yellow )?(?:glue|titebond)"
     r"\b[^?]*\b(?:dry|set|cure|clamp\w*|harden)\b|[^?]*\b(?:wood )?glue\b[^?]*\bhow long\b|[^?]*\bhow long\b[^?]*\b(?:clamp|"
     r"leave)\b[^?]*\bglue\b)",
     "Wood glue (PVA, like Titebond): clamp 30 to 60 minutes, then no stress on the joint for 24 hours, when it's "
     "fully cured; work above its label's minimum, about 45 to 55 F (Titebond II's is 55; colder, it chalks and "
     "never bonds), and longer in damp or cold air. Epoxy goes by its own label (5-minute sets in minutes, cures in a "
     "day); polyurethane glue foams and wants clamping an hour or more."),
    (r"^(?![^?]*\b(?:pvc|cpvc|abs|tire|shoes?|boot|fabric|tent|glass|aquarium|plastic|metal)\b)[^?]*\b(?:glue|adhesive)\b[^?]*\b(?:outdoors?|"
     r"outside|exterior|waterproof|water.?resistant|weather\w*|rain|patio|porch|deck|outdoor furniture|garden)\b|^(?![^?]*\b(?:pvc|"
     r"tire|shoes?|fabric|glass|plastic|metal)\b)[^?]*\b(?:outdoors?|outside|exterior|waterproof)\b[^?]*\b(?:glue|adhesive)\b",
     # sweep 375: "the best glue for outdoor furniture" (the model's); wood only, never a pipe's, a shoe's or glass
     "Glue for outdoor wood: Titebond III (or another PVA rated waterproof, ANSI Type I) for most joints, at 47 F or "
     "warmer, clamped tight; epoxy where joints are loose, gappy or under water (boats, posts), since it fills gaps; "
     "polyurethane glue (Gorilla) foams to fill but is weak in the foam. Regular yellow glue (Titebond Original) is "
     "for indoors only. Outdoors, the joint itself and a good finish matter more than the glue: pin or screw it too."),
    (r"\b(?:how far apart|spacing|on cent(?:er|re))\b[^?]*\bstuds?\b|\bstuds?\b[^?]*\b(?:apart|spacing|on cent(?:er|re))\b",
     "Studs go 16 in on center, the usual for walls (sheet goods and drywall break on them every 4 ft); 24 in on center "
     "is allowed for 2x6 walls and many non-bearing ones. Doubled at corners, kings and jacks at openings."),
    (r"\b(?:size|kind|what|which)\b[^?]*\bnails?\b[^?]*\b(?:fram\w*|decks?)\b|\bfram\w*\b[^?]*\bnails?\b",
     "Framing: 16d nails (3 1/2 in commons, or 3 1/4 in sinkers for a nail gun) through a stud into another and "
     "face-nailing plates; 10d (3 in) for toenailing studs and nailing two 2x together face to face; 8d (2 1/2 in) for "
     "sheathing, every 6 in on the edges and 12 in in the field. Hot-dip galvanized outdoors, on a deck and in treated "
     "lumber."),
    (r"\bdrywall\b[^?]*\bscrews?\b[^?]*\b(?:long|length|size)\b|\b(?:long|length|size)\b[^?]*\bscrews?\b[^?]*\bdrywall\b",
     "Drywall screws: 1 1/4 in coarse-thread for 1/2 in board on wood studs, 1 5/8 in for 5/8 in; fine-thread on metal "
     "studs. Every 12 in on ceilings and 16 in on walls, the heads just dimpled below the paper, not torn through."),
    (r"(?![^?]*\b(?:machine|tap|bolt|metal|steel|last)\b)\bhow long\b[^?]*\bscrews?\b|"
     r"(?![^?]*\b(?:machine|tap|bolt|metal|steel|last)\b)\bscrews?\b[^?]*\bhow long\b|"
     r"(?![^?]*\b(?:machine|tap|bolt|metal|steel)\b)\blength of (?:a |the )?screws?\b",
     "A screw long enough to go through the piece being fastened and at least 1 in (or two-thirds of its length) into "
     "the one behind: 3/4 in plywood to framing takes 1 5/8 to 2 in; a 2x to a 2x, 3 in; deck boards 2 1/2 in (5/4) or "
     "3 in (2x); never so long it pokes through."),
    (r"(?![^?]*\b(?:last|how long)\b)\b(?:screws?|fasteners?)\b[^?]*\b(?:decks?|treated|pressure[- ]treated|ground "
     r"contact)\b|(?![^?]*\b(?:last|how long)\b)\b(?:decks?|treated lumber)\b[^?]*\b(?:screws?|fasteners?)\b",
     "Deck screws: exterior-rated, coated or stainless, 2 1/2 in for 5/4 deck boards and 3 in for 2x boards, two per "
     "joist. Treated lumber eats plain steel: nails and screws hot-dip galvanized (ASTM A153) or stainless, hangers and "
     "connectors G185 or stainless, and stainless near salt water or for cedar and redwood."),
    (r"\b(?:slope|fall|pitch|grade)\b[^?]*\b(?:drains?|sewer|waste|drain ?pipes?|plumbing)\b|\b(?:drains?|sewer|waste|"
     r"drain ?pipes?)\b[^?]*\b(?:slope|fall|pitch|grade)\b",
     "A drain pipe falls 1/4 in per foot for pipes 2 1/2 in and smaller and at least 1/8 in per foot for 3 in and "
     "larger under the IRC (the UPC wants 1/4 in for 3 in too, so 1/4 in is the safe choice); much steeper isn't "
     "better, the water outruns the solids."),
    (r"(?![^?]*\b(?:bag|bags|bucket|mud|compound|box)\b)\b(?:weigh|weight)\b[^?]*\b(?:plywood|osb|drywall|sheetrock)\b|"
     r"(?![^?]*\b(?:bag|bags|bucket|mud|compound|box)\b)\b(?:plywood|osb|drywall|sheetrock)\b[^?]*\b(?:weigh|weight)\b",
     "A 4x8 sheet weighs about: 3/4 in plywood 60 to 70 lb, 1/2 in plywood 40 to 50, 7/16 in OSB about 50, 3/4 in OSB "
     "about 75, 1/2 in drywall about 55, 5/8 in drywall about 70. Two people for anything over about 50 lb up a ladder."),
    (r"\b(?:grit|sandpaper|sanding)\b[^?]*\b(?:drywall|sheetrock|mud|joint compound|plaster)\b|\b(?:drywall|sheetrock|"
     r"mud|joint compound)\b[^?]*\b(?:grit|sandpaper|sanding)\b",
     "Drywall mud: 120 to 150 grit (or a fine sanding sponge), light pressure, just to knock down the ridges between "
     "coats; 220 for the last pass before primer. Coarser tears the paper face."),
    (_NOT_WOOD + r"\b(?:grit|sandpaper)\b[^?]*\b(?:wood|finish\w*|stain\w*|furniture|cutting boards?|table|cabinets?|"
     r"deck|floors?|boards?|pine|oak|walnut|maple|smooth\w*|between coats|polyurethane|poly|varnish)\b|" + _NOT_WOOD +
     r"\bsand(?:ing)? (?:wood|a table|furniture|a cutting board|a deck|floors?|cabinets?)\b|" + _NOT_WOOD +
     r"^\s*(?:hey mia,? )?what grit(?: sandpaper)?\s*[?.!]*\s*$|" + _NOT_WOOD +
     # sweep 333: "what grit should I start sanding with" (the model's)
     r"^\s*(?:hey mia,? )?(?:what|which) grit (?:should|do) (?:i|you|we) (?:start|begin|finish|end)(?: sanding)?(?: with| "
     r"on| at)?\s*[?.!]*\s*$",
     "Sandpaper: 60 to 80 grit to shape or take off old finish, 100 to 120 to smooth, 150 to 180 before a stain or "
     "finish, 220 to 320 lightly between finish coats. Don't skip more than one step, and sand with the grain."),
    # the shop's next rules (a making sweep, 2026-12-02: each went to the model)
    # a welder's size, never a welder's salary, cleaning one, or aluminum and stainless (another kind: the review)
    (r"^(?![^?]*\b(?:salary|pay|paid|make a year|clean\w*|alumin\w*|stainless|cast iron|best brand)\b)[^?]*?\b(?:what "
     r"size|how big|what kind of|which|what)\b[^?]*\bwelders?\b(?![^?]*\b(?:helmet|gloves?|rod|wire|jacket)\b)",
     "A welder by what you'll weld: a 120 V flux-core or MIG welder handles up to about 3/16 to 1/4 in steel in one "
     "pass, enough for most farm repairs, gates and trailers' light work; a 240 V MIG or stick welder (140 to 225 amps) "
     "for 3/8 to 1/2 in, heavy equipment and anything structural. Stick works outside in the wind and on rusty steel; "
     "MIG is easier to learn and cleaner indoors. A welding helmet, leather gloves and a jacket, and nothing that "
     "burns nearby."),
    # a welding rod named as one, never a fishing rod; mild steel's only (the review, 2026-12-02)
    (r"^(?![^?]*\b(?:fish\w*|trout|bass|pond|lake|lightning|curtain|stainless|alumin\w*|cast iron)\b)[^?]*?(?:\b(?:what|"
     r"which)\b[^?]*\b(?:welding|stick) rods?\b|\b(?:what|which)\b[^?]*\brods?\b[^?]*\b(?:weld\w*|steel)\b|"
     r"\b(?:6011|6013|7018)\b)",
     "Stick rods for mild steel: 6011 for dirty, rusty or painted farm steel and welding in any position (it digs in "
     "deep); 6013 for thin, clean steel and the easiest to start; 7018 for the strongest, cleanest welds on clean steel "
     "(keep it dry: a sealed tube or a rod oven). 1/8 in rods at about 90 to 130 amps cover most farm work."),
    (r"\bhow long\b[^?]*\bconcrete\b[^?]*\b(?:cure|set|dry|harden|before)\b|\bconcrete\b[^?]*\bhow long\b[^?]*\b(?:cure|set|"
     r"dry|harden)\b",
     "Concrete: walk on it after about 24 to 48 hours, build on it or put weight on it after about 7 days (about 70% "
     "of its strength), drive on it after 7 to 10 days, and it reaches full strength at about 28 days. Keep it moist "
     "the first week (mist it or cover it with plastic): concrete cures, it doesn't dry, and fast drying cracks it. "
     "Below about 40 F it needs blankets."),
    (r"\b(?:how many|how much)\b[^?]*\b(?:bags?|concrete|quikrete|sakrete)\b[^?]*\b(?:post ?holes?|fence posts?|posts?|"
     r"mailbox)\b",
     "A post hole about three times the post's width and a third of its length deep (plus 6 in of gravel at the "
     "bottom): a 4x4 in a 10 in hole 3 ft deep takes about 1.4 cubic feet of concrete, about 2 1/2 bags of 80 lb (3 to "
     "be safe) or 4 of 50 lb; a 6x6 in a 12 in hole 3 ft deep about 3 bags of 80 lb (4 to be safe). Slope the top "
     "away from the post."),
    # a sweep, 2026-12-02: these went to the model
    # a fence's posts, never a deck's or a porch's (the review)
    (r"\bhow far apart\b[^?]*\b(?:fence ?posts?|t-? ?posts?)\b|\bhow far apart\b[^?]*\bposts\b[^?]*\b(?:fence|barbed|"
     r"woven|electric)\b|\b(?:fence ?posts?|t-? ?posts?)\b[^?]*\bhow far apart\b|\b(?:fence|t-? ?post) (?:post )?spacing\b",
     "Fence post spacing: a wood privacy or picket fence every 8 ft (6 for a tall or windy one); woven wire on T-posts "
     "every 10 ft, barbed every 12 (up to 16 with wire stays), electric polywire or tape every 15 to 25 ft and "
     "high-tensile every 30 to 50 ft on level ground; closer on hills and curves. Every end, corner and gate gets a "
     "wood H-brace, set 3 1/2 ft deep, that holds the wire's pull."),
    (r"\bhow (?:do|should|can) (?:i|we|you) sticker\b|\bsticker(?:ing)? (?:lumber|boards|wood|a stack)\b",
     "Stickering lumber: lay level foundation timbers a foot or more off the ground every 2 ft or so; put the boards "
     "on in layers, edges an inch apart, with dry stickers (3/4 to 1 in square, the same thickness) across every 16 to "
     "24 in, each one straight above the one below so the boards stay flat; seal the ends with wax or paint, weight "
     "the top, and roof it while leaving the sides open to the air. About a year an inch of thickness to air-dry."),
    (r"^(?![^?]*\b(?:glue|stain|paint\w*|finish\w*|poly\w*|rain|wet|fire ?wood|burn\w*|stove)\b)[^?]*?\bhow long\b[^?]*"
     r"(?:\b(?:lumber|boards?|wood|slabs?|planks?)\b[^?]*\b(?:air[- ]?dry|dry|season)\b|\b(?:air[- ]?dry|dry|season)\b"
     r"[^?]*\b(?:lumber|boards?|slabs?|planks?)\b)",
     "Air-drying lumber: about a year for each inch of thickness, stacked flat on level supports with stickers (dry "
     "3/4 in sticks) every 16 to 24 in, ends sealed with wax or paint against checking, off the ground, covered on top "
     "and open to the air on the sides. Outdoors it reaches about 12 to 15% moisture; for furniture, finish it "
     "indoors (or a kiln) to 6 to 8%. A moisture meter tells you."),
    # a moisture content for furniture or woodworking (sweep 333: the model's)
    (r"\bmoisture (?:content|level|percent\w*)\b[^?]*\b(?:furniture|woodworking|indoor\w*|lumber|wood|boards?|"
     r"building|framing)\b|\bhow dry\b[^?]*\b(?:lumber|wood|boards?)\b[^?]*\b(?:furniture|woodworking|build\w*)\b",
     "Wood's moisture content: 6 to 8% for indoor furniture and cabinets in most of the US (up to 9 to 11% in humid "
     "coastal places), about 12 to 15% for outdoor work and air-dried lumber, under 19% for framing lumber (\"KD-19\"). "
     "Let boards sit in the room they'll live in for a week or two before you mill them, and check with a moisture "
     "meter."),
    # a board's own weight, never what it holds or a wall's (the review)
    (r"^(?![^?]*\b(?:hold|holds|support\w*|carry|carries|bear\w*|load|walls?|span)\b)[^?]*?(?:\b(?:weigh|weight)\b[^?]*"
     r"\b(?:2x4|2 ?by ?4|2x6|2 ?by ?6|4x4|2x8|2x10|2x12)s?\b|\b(?:2x4|2 ?by ?4|2x6|4x4|2x8|2x10|2x12)s?\b[^?]*\b(?:weigh|"
     r"weight)\b)",
     "Kiln-dried pine or SPF framing lumber, an 8 ft board: a 2x4 about 9 to 10 lb, a 2x6 about 14, a 2x8 about 19, a "
     "2x10 about 24, a 2x12 about 29, a 4x4 about 18. Pressure-treated, still wet, about half again more; green "
     "rough-sawn hardwood more still."),
    (r"\b(?:how far apart|spacing|on cent(?:er|re))\b[^?]*\b(?:deck )?joists?\b|\bjoists?\b[^?]*\b(?:apart|spacing|on "
     r"cent(?:er|re))\b",
     "Deck joists go 16 in on center for decking laid square to them, wood or most composites (by the maker's spacing "
     "rules), and 12 in for decking laid on a diagonal; floor joists in a house are 16 in usually. The joist's "
     "size for its span: ask \"what size joist for a 12 foot span?\""),
    (r"\bhow (?:do|can|should) (?:i|you|we) (?:calculate|figure|work out|measure)\b[^?]*\bboard (?:feet|foot)\b|\bboard "
     r"(?:feet|foot)\b[^?]*\b(?:formula|calculat\w*|figured)\b",
     "Board feet: thickness in inches times width in inches times length in feet, divided by 12 (a board foot is 12 by "
     "12 by 1 in). A 2x4 8 ft long is 2 x 4 x 8 / 12 = about 5.3 board feet; rough lumber is figured on its rough "
     "size, planed lumber on its named size. Ask \"how many board feet in a 2x6x10?\" for one."),
    # a vehicle's 12 V battery named as one, never a phone's, an electric car's or a golf cart's (the review)
    (r"^(?![^?]*\b(?:phone|laptop|ebike|e-bike|drill|tool|watch|ev|tesla|electric car|golf cart|airpods|ipad|solar)\b)"
     r"[^?]*?(?:\bhow long\b[^?]*\bcharg\w*\b[^?]*\b(?:car|truck|tractor|12 ?v(?:olt)?|lead[- ]acid|deep[- ]cycle) "
     r"batter(?:y|ies)\b|\bhow long\b[^?]*\b(?:car|truck|tractor|12 ?v(?:olt)?|lead[- ]acid|deep[- ]cycle) "
     r"batter(?:y|ies)\b[^?]*\bcharg\w*\b)",
     "A flat car battery on a 10 amp charger takes about 4 to 8 hours, on a 2 amp trickle charger a day or more (a "
     "typical one holds about 50 amp-hours; a deep-cycle one more, so longer). Charge it in the open with the caps "
     "off a flooded battery (it gives off hydrogen), clamps on before the charger's plugged in, never a frozen battery "
     "(let it thaw first: it can burst), and a battery that won't hold a charge after that is done."),
    # metal and mending (a shop sweep, 2026-12-11: each went to the model)
    (r"\bweld\w*\b[^?]*\b(?:two|2|pieces?|steel|metal|together)\b",
     "Welding two pieces of steel, the basics: safety first: an auto-darkening helmet (shade 10 to 13), leather gloves "
     "and jacket, no synthetics, an extinguisher, nothing that burns within 35 ft, and fresh air (never galvanized "
     "steel without a respirator: zinc fumes poison). Grind the joint to bright metal, clamp it (bevel pieces over "
     "1/4 inch), the ground clamp on clean metal near the joint. Tack each end, then run the bead at a steady speed, "
     "watching the puddle wet into both pieces; the amps from the welder's chart for the thickness. Practice on scrap; "
     "a community college welding class is the fastest way to learn."),
    (r"\b(?:mig|stick|tig|flux ?core)\b[^?]*\b(?:vs|versus|or|difference|better)\b[^?]*\b(?:mig|stick|tig|flux ?core)\b|"
     r"\bdifference\b[^?]*\b(?:mig|stick|tig)\b",
     "MIG, stick and TIG: MIG feeds wire through a gun with shielding gas: the easiest to learn, clean and fast, best "
     "on thin to medium steel indoors (wind blows the gas away); flux-core wire needs no gas and works outside. Stick "
     "uses a flux-coated rod: cheap machines, works outdoors, on rusty or dirty and thick steel, the farm-repair "
     "standard, but harder to learn and there's slag to chip. TIG is precise and clean for thin metal and aluminum, "
     "and the hardest and slowest. For farm repairs: stick or flux-core."),
    (r"\bcut\w*\b[^?]*\b(?:metal|steel|iron|angle iron|rebar|pipe|sheet metal)\b",
     "Cutting metal without a torch: an angle grinder with a thin cut-off wheel is the everyday choice (guard on, face "
     "shield, both hands, a wheel rated for the grinder's speed, sparks away from anything that burns); a metal chop "
     "saw for straight cuts in bar and pipe; a reciprocating saw or jigsaw with a fine metal blade (18 to 24 teeth an "
     "inch for thin stock); tin snips or a nibbler for sheet; a hacksaw for small jobs; and a plasma cutter for a lot "
     "of it. Clamp the work, and file the edges: they're sharp."),
    (r"\b(?:drill(?:ing)?|bits?)\b[^?]*\b(?:metal|steel|iron|stainless)\b",
     "Drilling metal: high-speed steel (HSS) bits for mild steel, cobalt for hard or stainless steel. Center-punch the "
     "spot, clamp the work (never hold it by hand: a bit that grabs spins it), drill slowly (the bigger the bit, the "
     "slower), with cutting oil, and step up through sizes for a big hole or use a step bit in sheet. Long curls mean "
     "it's cutting; smoke and squealing mean too fast or dull."),
    (r"\btap\w*\b[^?]*\bthreads?\b|\btap(?:ping)? (?:a )?holes?\b|\b(?:drill|bit)\b[^?]*\bfor (?:a |an )?[\d/#-]+(?:-\d+)? tap\b|\bthread\w*\b[^?]*\b(?:a )?hole\b[^?]*\b(?:steel|metal)\b",
     "Tapping threads in steel: drill the tap drill size from a tap chart (1/4-20 takes a #7 drill, 3/8-16 a 5/16 "
     "inch, M6 x 1.0 a 5 mm, M8 x 1.25 a 6.8 mm), square and straight. Start the tap in a tap handle square to the "
     "hole, with cutting oil, half a turn in and a quarter turn back to break the chip; finish a blind hole with a "
     "bottoming tap. Never force it: a snapped tap is very hard to get out."),
    (r"\bstripped\b[^?]*\bscrews?\b|\bscrews?\b[^?]*\bstripped\b",
     "A stripped screw: a wide rubber band pressed between the bit and the head gives grip; or a bigger or different "
     "bit (a Torx or square bit can bite a stripped Phillips), tapped in with a hammer. Then a screw extractor: drill a "
     "small pilot hole in the head and drive the extractor in counterclockwise; it backs the screw out. Locking pliers "
     "on a head that stands proud. Last, drill the head off, take the piece apart, and turn the stub out with pliers."),
    (r"\b(?:rust\w*|seized|stuck|frozen)\b[^?]*\b(?:bolts?|nuts?)\b|\b(?:bolts?|nuts?)\b[^?]*\b(?:rust\w*|seized|stuck|frozen)\b",
     "A rusted bolt: soak it in penetrating oil (or half acetone, half automatic transmission fluid) and give it time, "
     "overnight if you can, tapping the bolt to help it wick in. A six-point socket (a twelve-point rounds it) and a "
     "breaker bar; a sharp hammer tap on the wrench or an impact wrench beats steady force. Try a hair tighter first, "
     "then loosen. Heat on the nut, not the bolt, expands it: never near fuel, brake lines or anything that burns. A "
     "rounded head takes an extractor socket; last, a nut splitter or cutting it off."),
    (r"\b(?:patch\w*|fix\w*|repair\w*|mend\w*)\b[^?]*\btarps?\b",
     "Patching a tarp: clean and dry the spot. A poly tarp: tarp repair tape on both sides, corners rounded, an inch "
     "past the hole. Vinyl: a vinyl patch and vinyl cement. Canvas: a canvas patch sewn or glued on, then "
     "re-waterproofed. A torn grommet: a grommet kit a few inches in from the old one, through a patch for strength."),
    (r"\bsplic\w*\b[^?]*\b(?:rope|line)\b|\beye splice\b",
     "Splicing three-strand rope (an eye splice): unlay about ten to twelve times the rope's width and tape each "
     "strand's end, form the eye, and tuck the middle strand under one strand of the standing part against the lay, "
     "the next strand under the next, then turn it over and tuck the last; then each strand over one and under one, "
     "at least five full rounds for synthetic rope, four for natural. A short splice joins two ropes the same way. "
     "Braided rope needs a fid and the maker's method. A splice keeps most of a rope's strength; a knot loses far more."),
    (r"\b(?:garden |water )?hoses?\b[^?]*\b(?:leak\w*|drip\w*|hole|split|crack\w*)\b|\b(?:leak\w*|fix\w*|repair\w*)\b[^?]*\b(?:garden )?hoses?\b",
     "A leaking garden hose: at the faucet end, usually a worn or missing rubber washer in the coupling: replace it. "
     "A leak in the hose itself: cut out the bad bit and join the ends with a hose mender (a barbed coupler with "
     "clamps, sized to the hose; 5/8 inch is common), or wrap a pinhole in self-fusing silicone tape. A bad end: cut "
     "it off and clamp on a new one."),
    # a whole-turn sweep, 2026-12-03: these went to the model
    # building, fencing and the lane (a building sweep, 2026-12-11: 28 of 40 went to the model)
    (r"\b(?:set\w*|install\w*|put\w*)\b[^?]*\b(?:fence |gate )?posts?\b[^?]*\bconcrete\b",
     "Setting a fence post in concrete: dig the hole about three times the post's width and a third of its length deep, plus 6 inches for gravel in the bottom (drainage). Set the post on the gravel, brace it plumb on two sides, and fill with concrete to just above the ground, sloped away from the post so water runs off (follow the bag). Let it set a day or two before hanging anything on it, and call your utility locate service (811 in the US) before digging."),
    (r"\bstretch\w*\b[^?]*\b(?:woven|field|page|net|game|goat|sheep)?\s*(?:wire|fence|fencing)\b",
     "Stretching woven wire: braced corners and ends first (H braces), since the stretch pulls hard on them. Unroll it along the posts, tie one end off round the end post, then clamp a stretcher bar across the other end and pull with a come-along to a sturdy anchor until the crimps (the little waves) are about a third flattened. Staple or clip it to each post, top and bottom first, then tie it off. Gloves and eye protection: a snapped wire whips."),
    (r"\bh[- ]?brace\b|\bbrace\w*\b[^?]*\b(?:corner|end) posts?\b|\b(?:corner|end) posts?\b[^?]*\b(?:pulling out|pulling up|coming out|leaning in)\b",
     "An H brace for a fence corner: two posts about 8 ft apart (about twice the fence's height), each set 3.5 to 4 ft deep, with a horizontal rail between them about two-thirds of the way up, pinned into each. Then a brace wire looped from the top of the brace post down to the bottom of the corner post, twisted tight with a stick until the brace is solid, so the corner can't lean under the fence's pull. One at every corner, end and gate."),
    (r"\b(?:install\w*|put\w* up|build\w*|set\w* up|run\w*)\b[^?]*\belectric fenc\w*\b",
     "Installing an electric fence: a charger sized to the fence's length and the animal, and 3 or more ground rods 6 to 8 ft long, 10 ft apart in moist ground, wired to its ground terminal (most failures are a poor ground). Insulators on the posts, and wire or tape at your animal's heights (more, lower strands for goats and pigs; higher for cattle and horses). Keep grass and branches off it and check it with a fence tester (several thousand volts for most livestock, more for goats and sheep). A warning sign where people walk, never charge barbed wire, and train animals to it in a small pen first."),
    (r"\bmix\w*\b[^?]*\bconcrete\b[^?]*\bby hand\b|\bhand[- ]mix\w*\b[^?]*\bconcrete\b|\bmix\w*\b[^?]*\bconcrete\b[^?]*\bwheel ?barrow\b",
     "Mixing concrete by hand: in a wheelbarrow or tub, dump the bag in, make a crater, add about three-quarters of the water the bag says, and pull the dry mix into it with a hoe, then add the rest a little at a time until it's like thick oatmeal and holds a ridge (too wet is weaker). Mix only what you can place in about 30 minutes. Gloves and eye protection: wet concrete burns skin. An 80 lb bag makes about 0.6 cubic feet, a 60 lb about 0.45."),
    (r"\b(?:pour\w*|build\w*|form\w*)\b[^?]*\b(?:concrete )?slab\b(?![^?]*\b(?:how much|how many)\b)",
     "Pouring a concrete slab, in outline: strip the topsoil to firm ground; build forms of 2x4s or 2x6s staked level (an outdoor slab sloped about 1/8 inch a foot to drain); lay 4 inches of compacted gravel, a vapor barrier under anything heated, and rebar or wire mesh on chairs so it sits mid-depth. Place the concrete (a truck for more than about a cubic yard), screed it level with a straight board, float it, edge it, cut control joints a quarter of the depth every 8 to 12 ft, and broom it for grip. Keep it damp a week as it cures. Check for a permit, and call your utility locate service (811 in the US) before digging."),
    (r"\b(?:how thick|thickness)\b[^?]*\bslab\b",
     "A slab's thickness: 4 inches of concrete over 4 inches of compacted gravel for a shed or garden building, with wire mesh or rebar; 5 to 6 inches, thickened at the edges, for a garage or anything parking a vehicle or tractor. A bigger building may need a footing below the frost line at its edge: your building department says."),
    (r"\b(?:shed|barn|coop|cabin)\b[^?]*\bfoundations?\b|\bfoundations?\b[^?]*\b(?:shed|coop)\b",
     "A shed foundation, by size and ground: a gravel pad (4 to 6 inches of compacted crushed stone, a foot wider than the shed, edged with treated timbers) under treated skids is simplest and drains well; concrete or deck blocks on compacted gravel, leveled, for a small shed on a slope; concrete piers below the frost line for a big or heavy one; a slab for a workshop or garage. Keep wood at least 6 inches off the soil, use ground-contact lumber for skids, and check your town's size and setback rules."),
    (r"\bfram\w*\b[^?]*\b(?:a |the )?walls?\b",
     "Framing a wall: snap lines on the floor, cut a bottom and top plate the wall's length and mark them together for studs 16 inches on center (from one end, so sheathing edges land on a stud), plus doors and windows. Studs are the wall's height less the plates (92 5/8 inch precut studs make an 8 ft 1 1/8 inch wall with a double top plate). Nail each stud through the plates with two 16d nails at each end, frame openings with headers, king and jack studs, then stand it, plumb and brace it, nail the bottom plate down and add the double top plate, overlapping at the corners."),
    (r"\b(?:how far apart|spacing|space)\b[^?]*\b(?:rafters?|trusses|purlins?)\b|\b(?:rafters?|trusses)\b[^?]*\bhow far apart\b",
     "Rafters and trusses are usually 16 or 24 inches on center (24 is common with trusses and for sheds); a rafter's size depends on its span, the pitch, the spacing and your snow load, from the building code's span tables or a lumberyard's chart (your building department has the snow load). Purlins under metal roofing are spaced as the panel maker says, often about 24 inches."),
    (r"\boverhang\b[^?]*\bmetal roof\w*\b|\bmetal roof\w*\b[^?]*\boverhang\b",
     "Metal roof panels usually overhang the eave about 1 to 2 inches past the drip edge, enough to drip clear into the gutter and short enough (under about 3 inches unsupported) that wind can't lift and bend it; trim covers the gable edges. The panel maker's figure wins."),
    (r"\b(?:put\w* on|install\w*|lay\w*|do)\b[^?]*\bmetal roof\w*\b|\bmetal roof\w*\b[^?]*\binstall\w*\b",
     "Putting on a metal roof, in outline: over solid sheathing with synthetic underlayment, or over purlins as the panel maker says. Start at the end away from the prevailing wind so laps face away from it, square the first panel to the eave with a 1 to 2 inch overhang, and fasten with the maker's screws with rubber washers, snug not crushed, in straight lines where the maker says. Lap each panel a rib, add closure strips at the eave and ridge, then the ridge cap and trim. Roof work: fall protection, soft-soled shoes, and never on wet or frosty metal."),
    (r"\binsulat\w*\b[^?]*\b(?:shed|barn|workshop|shop|garage|cabin)\b",
     "Insulating a shed: rodent-proof and seal gaps first (hardware cloth, caulk and foam), then fiberglass or mineral wool batts between the studs and rafters, or rigid foam cut to fit and taped (better against damp), with a vapor barrier on the warm side in a cold climate if it's heated. Insulate the floor too (rigid foam between or under the joists), cover the walls with plywood or OSB, and vent the roof so moisture leaves."),
    (r"\b(?:hang\w*|put\w* up|install\w*)\b[^?]*\b(?:drywall|sheet ?rock|plasterboard)\b",
     "Hanging drywall: ceilings first, then walls, sheets laid horizontally (fewer seams) with tapered edges meeting. Mark the studs, cut a sheet by scoring the face with a utility knife and snapping it, and screw it every 12 inches on ceilings and 16 on walls, each screw just below the surface without tearing the paper, seams staggered. Then tape and three thin coats of joint compound, sanding between. A lift or a helper for ceilings, and a dust mask for sanding."),
    (r"\bflapper\b",
     "Replacing a toilet flapper: shut the water at the valve behind the toilet and flush to empty the tank. Unhook the chain and pop the old flapper's ears off the overflow tube's pegs (or slide its ring off). Match the drain's size (2 or 3 inch, or take the old one to the store), fit the new one, and hook the chain with about half an inch of slack. Water on and test: no hiss, no slow refilling. A few drops of food coloring in the tank show a leak in the bowl within 15 minutes."),
    (r"\bpex\b",
     "PEX fittings: cut the pipe square with a PEX cutter. Crimp: slide a copper crimp ring on, push the fitting in fully, set the ring 1/8 to 1/4 inch from the pipe's end and squeeze it with the crimp tool, then check it with the go/no-go gauge; cinch rings work the same with a cinch tool. Push-to-connect fittings need a square, deburred cut marked at the insertion depth and pushed in to the mark. Support it every 32 inches or so, keep it out of sunlight, and never straight onto a gas water heater (about 18 inches of metal pipe first)."),
    (r"\b(?:run\w*|get\w*|bring\w*|wir\w*)\b[^?]*\b(?:power|electric\w*)\b[^?]*\bto (?:a |the |my )?(?:shed|barn|shop|garage|coop|workshop)\b",
     "Running power to a shed needs a permit in most places and is safest done or checked by a licensed electrician. The usual way: a dedicated circuit from the house panel (a 20 A for lights and tools, a subpanel for more), in a trench with UF-B cable buried 24 inches deep or wire in PVC conduit at 18 inches, GFCI protection, a disconnect at the shed, and a ground rod there for a subpanel. Power off at the breaker and tested before touching anything, and call your utility locate service (811 in the US) before digging."),
    (r"\b(?:build\w*|frame\w*)\b[^?]*\bdeck\b",
     "Building a deck, in outline: a permit and a plan first (most places require one for a deck over 30 inches high or attached to the house). Footings below the frost line, posts (6x6 for most) and beams on them, joists across the beams (ask \"how far can a 2x8 span?\"), and at the house a flashed ledger bolted to the rim joist, never nailed, with joist hangers. Ground-contact treated lumber near the soil, hot-dipped galvanized or stainless fasteners for treated wood. Railings 36 inches tall with balusters under 4 inches apart wherever it's 30 inches or more off the ground."),
    (r"\blevel\w*\b[^?]*\bfloor\b",
     "Leveling a floor: find how far out it is with a long level or a laser. Concrete with dips: a self-leveling compound over its primer, up to the depth its bag says. A wood subfloor: plane down humps, fill low spots with patch or shims under a new layer of plywood, or sister the joists that sag. A floor sloping from sagging joists or a settled foundation needs the structure fixed first: ask a builder or a structural engineer when it's more than about an inch."),
    (r"\b(?:build\w*|stair\w*|steps?)\b[^?]*\b(?:stairs|steps|stringers?)\b|\brise and run\b|\briser height\b",
     "Stairs: measure the total rise, floor to floor, divide by about 7 and round up for the number of risers, then divide the total rise by that for each riser's height: most codes allow up to 7 3/4 inches in a house (7 is comfortable), all within 3/8 inch of each other, with treads at least 10 inches deep; two risers plus a tread of about 25 inches feels right. Lay it out on 2x12 stringers with a framing square, cut one, check it in place, then copy it. Stringers about 16 inches apart, at least 36 inches wide, and a handrail on any stair of 4 or more risers."),
    (r"\bretaining walls?\b",
     "A retaining wall: up to about 3 to 4 ft a homeowner can build with interlocking concrete blocks: a trench with 6 inches of compacted gravel, the first course buried about an inch for every 8 inches of wall height, each course set back as the blocks are made, 12 inches of gravel backfill behind with a perforated drain pipe at the bottom draining to daylight, and fabric between the gravel and the soil. Taller, or holding up a driveway, a slope or a building, needs an engineer's design and usually a permit; call your utility locate service (811 in the US) before digging."),
    (r"\bgates?\b[^?]*\b(?:sag\w*|droop\w*|drag\w*|doesn'?t sag|won'?t sag)\b|\b(?:sag\w*|dragg\w*) gates?\b",
     "A gate that won't sag: a stout post set deeper than the fence posts, in concrete (braced to the next post for a wide gate), and a frame with a diagonal brace from the bottom of the hinge side up to the top of the latch side, or a cable and turnbuckle from the top hinge corner to the bottom latch corner that you can tighten later. Heavy strap hinges with through-bolts, and a wheel under the latch end of a long one."),
    (r"\bpole (?:barn|building|shed)\b",
     "A pole barn, in outline: a permit and an engineered plan or kit for your snow and wind loads. Treated 6x6 posts or laminated columns in holes below the frost line on concrete footing pads, usually 8 to 12 ft apart, plumbed and braced; girts across the walls; a carrier beam, trusses on the posts (often 4 ft apart) and purlins across them; then metal siding and roofing. Call your utility locate service (811 in the US) before digging."),
    (r"\b(?:lay\w*|build\w*|put\w* in|make)\b[^?]*\bgravel (?:driveway|drive|road|lane)\b",
     "A gravel driveway: strip the topsoil to firm subsoil, grade a crown (higher in the middle, about 1/2 inch a foot) with ditches or a culvert so water runs off, fabric on soft ground, then 4 to 6 inches of big crushed stone, compacted, 2 to 4 inches of smaller crushed stone, and a top layer of crushed stone with fines (crusher run) that packs hard, rolled or compacted. Angular crushed stone locks together; round pea gravel rolls away."),
    (r"\bpot ?holes?\b",
     "A pothole in a gravel road: dig out the loose stuff and mud, square the sides, and fill with crushed stone with fines (crusher run, not round gravel) in 2 to 3 inch layers, each wetted and tamped hard, mounded a little so traffic packs it level. Then fix the cause: standing water makes potholes, so restore the crown and the ditches."),
    (r"\bculverts?\b",
     "Installing a culvert: size it for the water it carries (12 inches across is the usual minimum for a driveway; along a public road the road department often sets it and needs a permit). Dig along the ditch's flow line, bed the pipe on compacted gravel at a slight downhill slope, and backfill in layers, compacting each round the pipe, with at least 12 inches of cover (or half its width, whichever is more) before driving over it. Rock at both ends so water can't wash them out."),
    (r"\b(?:build\w*|make|making)\b[^?]*\b(?:chicken|hen|poultry) runs?\b",
     "A chicken run: about 10 square feet per bird outside (4 inside the coop). Half-inch hardware cloth, not chicken wire (which keeps hens in but lets raccoons in), on the walls, buried 12 inches or laid out as a 2 ft apron round the base against digging, and a covered top against hawks and climbers. Posts set like a fence, a door you can walk through, shade, a dry corner, and sand or wood chips underfoot."),
)


WINTER_SHOP = (  # sweep 402: the wood shop on a winter day (each went to the model), checked first
    # sweep 448: rust on a table saw (it went to the model)
    (r"\b(?:rust\w*)\b[^?]*\b(?:table ?saw|jointer|planer|cast ?iron|saw top|bandsaw table)\b|\b(?:table ?saw|cast ?iron)\b[^?]*\brust\w*\b",
     "Rust on a table saw's cast iron: light surface rust comes off with WD-40 or a little mineral spirits and a "
     "fine (maroon or gray) abrasive pad or 400-grit paper on a sanding block, moving with the grain of the top; wipe "
     "it clean. Then protect it: paste wax (with no silicone) buffed out, or a dry lube like Boeshield T-9, every few "
     "weeks in a damp shop. Winter rust comes from warm, moist air hitting cold iron, so cover the saw, keep the shop "
     "at an even temperature and run a dehumidifier."),
    # sweep 420: the shop in the cold (each went to the model)
    (r"\bspray ?paint\w*\b[^?]*\b(?:cold|winter|below \d+)\b|\b(?:cold|winter)\b[^?]*\bspray ?paint\w*\b",
     "Spray paint in the cold: most cans want 50 to 90 F, the air and the piece both, and humidity under about 65%. "
     "Below that it sputters, runs, wrinkles and takes days to dry. Warm the can in a bucket of warm tap water (never "
     "hot, never near a flame), paint the piece in a warm room with air moving out a window, or use a can labeled for "
     "cold weather (some go down to 35 F). Let it dry warm."),
    (r"\b(?:store|keep|storing)\b[^?]*\b(?:paint|stain)\b[^?]*\b(?:winter|cold|freez\w*)\b|\b(?:paint|stain)\b[^?]*\bfreez\w*\b",
     "Storing paint over winter: latex and water-based stain must not freeze, so keep them indoors above about 40 F "
     "(a basement or closet, not the shed or garage). Wipe the rim, lay plastic wrap over the opening, tap the lid "
     "down, and store the can upside down for a minute so it seals. A latex can that froze: thaw it slowly and stir; "
     "smooth is fine, cottage cheese or rubbery lumps go to hazardous waste. Oil-based paints handle cold better."),
    (r"\b(?:tool|drill|lithium|cordless|power ?tool)\b[^?]*\bbatter(?:y|ies)\b[^?]*\b(?:winter|cold|inside|freez\w*)\b|\bbring\b[^?]*\bbatter(?:y|ies)\b[^?]*\b(?:in|inside)\b",
     "Cordless tool batteries in winter: bring them inside. Store lithium packs at 40 to 80 F, about half charged, off "
     "the charger. Cold doesn't ruin them stored, but they give much less power cold, and charging one below 32 F "
     "damages it: let a cold pack warm to room temperature before it goes on the charger. A car or tractor battery "
     "is its own: keep it charged, since a flat lead-acid battery can freeze and crack."),
    (r"\bhow (?:warm|hot|cold)\b[^?]*\bshop\b[^?]*\b(?:finish\w*|stain\w*|varnish\w*|poly\w*|spray\w*)\b|\bwhat temperature\b[^?]*"
     r"\b(?:finish\w*|stain\w*|varnish\w*|poly\w*)\b|\btoo cold (?:for|to) (?:apply |use |put on )?(?:poly\w*|varnish\w*|stain\w*|finish\w*)\b",
     "Shop temperature for finishing: 60 to 70 F for the wood, the finish and the air, and at least 50 F through "
     "the whole drying time, overnight included, with humidity under about 70%. Bring the can and the piece into "
     "the warmth a day ahead. Below that, oil and poly stay tacky for days and water-based finish can turn cloudy "
     "or crack. Heat the room, then shut off any flame-type heater before you open the can."),
    (r"\bflatten\w*\b[^?]*\b(?:board|slab|top|plank|panel)\b|\b(?:board|slab|top|plank)\b[^?]*\bflat(?:ten)?\b",
     "Flattening a board: with a jointer, face-joint one side flat (cupped side down), then plane the other face "
     "parallel, taking light passes off both faces so it stays balanced. Too wide for the jointer: a planer sled "
     "(the board shimmed so it can't rock, on a flat carrier) or a router sled over a frame for slabs. By hand: winding "
     "sticks to see the twist, a jack plane across the grain then diagonally, then a smoother with it, checking with "
     "a straightedge. Let it sit a day after and check again; wood moves when you open it up."),
)


def shop_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`WINTER_SHOP`, the shop's temperature for finishing and flattening a board, sweep 402, then `OUTDOOR`, decks, sheds and outdoor building, first, then `FENCING`, then `CONCRETE`, concrete and masonry, then `NATURAL`, natural building, then
    `ROOF`, roofs and siding, then `RULES`), or
    None."""
    said = str(words or "")
    for pattern, answer in WINTER_SHOP + OUTDOOR + FENCING + CONCRETE + NATURAL + ROOF + RULES:  # outdoor building first (2026-12-13)
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_shop_fact_actions(registry) -> None:
    """Registers pilot_hole, span_for and shop_rule (the Toolbox's): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("pilot_hole", pilot_hole, "The pilot hole for a wood screw by gauge or a lag screw by diameter.",
         ("pilot hole", "drill bit for a")),
        ("span_for", span_for, "How far a floor joist spans by its size, with the code note.", ("how far can a",)),
        ("shop_rule", lambda c, w: shop_rule(w) or "Which one? I know stud spacing, framing nails, deck screws, a "
                                                   "screw's length, a drain's slope, a sheet's weight and sandpaper "
                                                   "grits.",
         "A shop rule of thumb: studs, nails, deck screws, screw length, drain slope, sheet weight, sandpaper.",
         ("how far apart should studs", "what size nails", "what grit")),
    ):
        registry.register(AssistantAction(name=name, domain="toolbox", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
