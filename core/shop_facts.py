"""
core.shop_facts
=================

The workshop's and the job site's reference facts, in code (a shop sweep, 2026-12-02: each went to the model):

- **Pilot holes** (`pilot_hole`): for wood screws by gauge (#6 to #12) and lag screws by diameter (1/4 to 1/2 in), in
  softwood and hardwood, from the usual charts (`SCREW_PILOTS`, `LAG_PILOTS`).
- **A joist's span** (`span_for`): the floor joist spans core/build_calcs uses (`JOIST_SPANS`, kept below the weakest
  common species in the IRC's table), with the code-and-span-table note.
- **Rules of thumb** (`shop_rule`, `RULES`): stud spacing, framing nails, deck screws (and treated lumber's
  fasteners), a screw's length, a drain's slope, a sheet's weight, sandpaper grits; and metal and mending (2026-12-11): welding,
  MIG against stick, cutting and drilling metal, tapping threads, a stripped screw, a rusted bolt, a tarp, a rope
  splice, a leaking hose.

Usual trade figures, said as such; local code has the last word. Read only.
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
RULES = (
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
     r"^\s*(?:hey mia,? )?what grit(?: sandpaper)?\s*[?.!]*\s*$",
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
    (r"\btap\w*\b[^?]*\bthreads?\b|\bthread\w*\b[^?]*\b(?:a )?hole\b[^?]*\b(?:steel|metal)\b",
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
)


def shop_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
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
