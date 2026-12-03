"""
core.house_sums
=================

A house's and a yard's everyday materials sums and rules of thumb, in code (a house and garage sweep, 2026-12-02:
each went to the model, and "how many sheets of drywall for a 12 by 12 room?" had been answered as a stud wall):

- **Drywall** (`drywall_needed`): a room's walls (length by width, an 8 ft ceiling unless a third number or "9 foot
  ceilings" says otherwise) and its ceiling, in 4x8 sheets (4x12 when he says so), less a door and a window, plus 10%
  for waste, with the mud and tape that go with them.
- **Gravel** (`gravel_needed`): a driveway, path or pad from its size (a driveway 10 ft wide unless said) and depth
  (4 in unless said), in cubic yards and tons at about 1.4 tons a yard.
- **Concrete block** (`blocks_needed`): an 8x16 block wall's blocks from its length and height (1.125 blocks a square
  foot, plus 5%), and the mortar at about a bag for 30 blocks; a foundation's walls around its footprint at the height
  said, a raised bed's courses around its edge, a brick wall in bricks (about 7 a square foot).
- **Shingles** (`shingles_needed`): a roof's squares (100 sq ft) from its area, at 3 bundles a square for
  architectural or 3-tab, plus 10% for waste (15% on a cut-up roof), and the footprint-to-roof step at the pitch said
  (else 6/12) when he gives the house's size; squares read as said.

A fresh review (2026-12-02) found numbers read from the wrong place; commas, inches and feet, "3 walls", one wall
and a foundation are now read as said (tests/test_review_of_the_house_and_land_sweeps.py).
- **Rules of thumb** (`house_rule`): how deep a fence post goes, where a vehicle's tire pressure is written, how many
  outlets go on a circuit, the attic insulation a climate wants, the water a person uses a day and the wood a stove
  burns a day; hooking a generator to the house and an emergency's food; walls' R-value, an insulation's R-value for
  its inches and the inches for an R (`r_value`, `R_PER_INCH`), a wood stove's size, and
  a house's heat load in BTU, worked out for the square feet said (`heat_load`); and a hoop greenhouse's heat
  (`greenhouse_heat`): its covering's loss by core/eng_calcs' greenhouse_heat, a night's propane and wood; and a
  woodshed's floor for the cords it holds (`woodshed_size`).
- **A pond's or a tank's gallons** (`water_volume`) by its three sizes, and **what a cubic yard weighs** (`yard_weight`) by the material (compost, gravel, topsoil, sand, mulch, concrete).

Figures are the usual trade figures, said as such. Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SHEET_SQFT = {"4x8": 32, "4x12": 48}
DOOR_SQFT, WINDOW_SQFT = 20, 15
WASTE = 1.10
GRAVEL_TONS_A_YARD = 1.4
BLOCKS_A_SQFT = 1.125  # an 8x16 block's face with its mortar joint
BLOCKS_A_BAG = 30  # blocks laid with one bag of mortar mix
BUNDLES_A_SQUARE = 3


def _clean(words: str) -> str:
    """Pure logic. His words with thousands commas dropped ("1,000" -> "1000") and "ft." read as "ft"."""
    said = re.sub(r"(?<=\d),(?=\d{3}\b)", "", str(words or ""))
    return re.sub(r"\b(ft|in)\.", r"\1", said, flags=re.I)


def _numbers(said: str) -> list[float]:
    """Pure logic. The numbers of a size as said ("12 by 14", "10x12x9", "100 by 10", "12 ft by 14 ft"), in order."""
    unit = r"\s*(?:'|ft|foot|feet)?"
    found = re.search(rf"(\d+(?:\.\d+)?){unit}\s*(?:x|by)\s*(\d+(?:\.\d+)?){unit}(?:\s*(?:x|by)\s*(\d+(?:\.\d+)?))?",
                      _clean(said), re.I)
    return [float(n) for n in found.groups() if n] if found else []


def _feet(value: float) -> str:
    """Pure logic. "12" for 12.0, "12.5" otherwise."""
    return f"{value:g}"


def _measure(said: str, word: str) -> Optional[float]:
    """Pure logic. The feet his words give a dimension ("12 feet wide", "3 ft high", "50 foot long"), or None."""
    found = re.search(rf"\b(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)\s*(?:-\s*)?(?:{word})\b", said, re.I)
    return float(found.group(1)) if found else None


def drywall_needed(context, words: str = "") -> str:
    """For "how many sheets of drywall for a 12 by 12 room?": the sheets for the walls and the ceiling (see the
    module's opening); the walls only when he says so, so many of the four walls when he counts them ("3 walls"), a
    single wall's face when he names one wall and no room; asks for the size when there's none."""
    said = _clean(words)
    size = _numbers(said)
    if len(size) < 2:
        return "What size is the room? Like \"how much drywall for a 12 by 14 room?\" (8 ft ceilings unless you say)."
    length, width = size[0], size[1]
    sheet = "4x12" if re.search(r"\b4\s*x\s*12\s*(?:sheets?|drywall|boards?|panels?)\b|\b12 (?:ft|foot) sheets?\b",
                                said, re.I) else "4x8"
    one_wall = re.search(r"\b(?:a|one|the|this|that)\s+(?:\d+(?:\.\d+)?\s*(?:'|ft|foot|feet)?\s*(?:x|by)\s*\d+(?:\.\d+)?"
                         r"\s*(?:'|ft|foot|feet)?\s+)?wall\b", said, re.I) and not re.search(r"\brooms?\b", said, re.I)
    if one_wall:
        area = length * width
        sheets = max(1, math.ceil(area / SHEET_SQFT[sheet]))
        return (f"A {_feet(length)} by {_feet(width)} ft wall, {area:,.0f} sq ft: {sheets} sheet"
                f"{'s' if sheets != 1 else ''} of {sheet} drywall, 1/2 inch, and one spare for a bad cut.")
    high = size[2] if len(size) > 2 else None
    tall = (re.search(r"\b(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)\s*(?:-\s*)?(?:ceilings?|walls?|tall|high)\b", said, re.I)
            or re.search(r"\bceilings?\s+(?:are |is |of )?(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?\b", said, re.I))
    if high is None and tall:
        high = float(tall.group(1))
    high = high or 8.0
    perimeter = 2 * (length + width)
    counted = re.search(r"\b(\d|two|three)\s+walls\b", said, re.I)
    share, which = 1.0, ""
    if counted and not re.search(r"\b\d+\s*(?:'|ft|foot|feet)\s*walls\b", said, re.I):
        n = {"two": 2, "three": 3}.get(counted.group(1).lower()) or int(counted.group(1))
        if 1 <= n < 4:
            share, which = n / 4, f", {n} of its 4 walls"
    walls = perimeter * high * share
    holes = DOOR_SQFT + WINDOW_SQFT if perimeter >= 30 and share == 1.0 else 0
    walls = max(walls - holes, 0.0)
    ceiling = 0.0 if re.search(r"\bwalls? only\b|\bjust (?:the )?(?:\w+ )?walls\b|\bno ceiling\b|\b\w+ walls\b", said,
                               re.I) else length * width
    area = walls + ceiling
    sheets = max(1, math.ceil(area * WASTE / SHEET_SQFT[sheet]))
    mud = max(1, math.ceil(area / 500))  # a 4.5 gallon bucket of all-purpose mud does about 500 sq ft
    part = f"walls {walls:,.0f} sq ft" + (f" and ceiling {ceiling:,.0f}" if ceiling else "")
    less = " (less a door and a window)" if holes else ""
    return (f"A {_feet(length)} by {_feet(width)} room{which}, {_feet(high)} ft ceilings: {part}{less}, so about "
            f"{sheets} sheet{'s' if sheets != 1 else ''} of {sheet} drywall with 10% for waste; 1/2 inch on walls"
            + (", 5/8 or ceiling-rated 1/2 on the ceiling" if ceiling else "") +
            f". With it: about {mud} bucket{'s' if mud != 1 else ''} of joint compound, a roll of tape and about a "
            "pound of screws a 500 sq ft.")


def gravel_needed(context, words: str = "") -> str:
    """For "how much gravel for a 100 foot driveway?" or "for a 10 by 20 pad 4 inches deep?": the cubic yards and
    tons (see the module's opening); a driveway's length alone is taken 10 ft wide and a path's 4, said as that; a
    width or length said in words ("12 feet wide", "50 feet long") and a depth in inches or feet are used as said."""
    said = _clean(words)
    size = _numbers(said)
    wide, long_ = _measure(said, "wide|across"), _measure(said, "long")
    deep_ft = _measure(said, "deep|thick")
    assumed = ""
    if len(size) >= 2:
        length, width = size[0], size[1]
    else:
        runs = [float(m.group(1)) for m in re.finditer(r"\b(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)\b(?!\s*(?:-\s*)?(?:deep|"
                                                       r"thick|wide|across))", said, re.I)]
        length = long_ or (runs[0] if runs else None)
        if not length or not re.search(r"\b(?:driveway|drive|lane|road|path|walkway|pad|parking)\b", said, re.I):
            return "What size? Like \"how much gravel for a 10 by 20 pad?\" or \"for a 100 foot driveway?\""
        width = wide
        if width is None:
            width = 4.0 if re.search(r"\b(?:path|walkway)\b", said, re.I) else 10.0
            assumed = f" (taken {_feet(width)} ft wide)"
    inches = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:-\s*)?(?:inch(?:es)?\b|in\b|\")", said, re.I)
    depth_in = float(inches.group(1)) if inches else (deep_ft * 12 if deep_ft else 4.0)
    yards = length * width * depth_in / 12 / 27
    tons = yards * GRAVEL_TONS_A_YARD
    return (f"{_feet(length)} by {_feet(width)} ft{assumed}, {_feet(depth_in)} in deep: about {yards:,.1f} cubic yards, "
            f"about {tons:,.1f} tons of gravel (about 1.4 tons a yard). A driveway wants 4 to 6 in of crushed stone "
            "over a compacted base, 8 to 12 in in all on soft ground; order 10% over for settling.")


BRICKS_A_SQFT, BRICKS_A_BAG = 7, 35  # modular brick with its joint; bricks laid with a bag of mortar mix
BLOCK_FT = 16 / 12  # an 8x16 block's length


def _bags(count: int, per_bag: int) -> str:
    """Pure logic. "about 4 bags", "about 1 bag"."""
    bags = max(1, math.ceil(count / per_bag))
    return f"about {bags} bag{'s' if bags != 1 else ''}"


def blocks_needed(context, words: str = "") -> str:
    """For "how many cinder blocks for a 10 by 10 wall?" or "how much mortar for 100 blocks?": the 8x16 blocks for
    the wall's length by height and the mortar for them (see the module's opening); a foundation's walls around its
    footprint at the height said (asked for when not); a raised bed's courses around its edge; a brick wall in
    bricks."""
    said = _clean(words)
    count = re.search(r"\bfor\s+(\d+)\s*(?:cinder |concrete |cmu )?(?:blocks?|bricks?)\b", said, re.I)
    brick = re.search(r"\bbricks?\b", said, re.I)
    if count and re.search(r"\bmortar\b", said, re.I):
        n = int(count.group(1))
        what, per = ("bricks", BRICKS_A_BAG) if brick else ("blocks", BLOCKS_A_BAG)
        kind = "Type N or S" if brick else "Type S for a block wall"
        return (f"{n:,} {what}: {_bags(n, per)} of mortar mix (80 lb, {kind}), about a bag for {per} {what}; a little "
                "more for a beginner or a wide joint.")
    size = _numbers(said)
    if len(size) < 2:
        return "How long and how tall is the wall? Like \"how many blocks for a 20 by 4 foot wall?\""
    if re.search(r"\b(?:raised )?(?:garden )?beds?\b", said, re.I):
        courses = re.search(r"\b(\d|one|two|three)\s+(?:courses?|blocks? (?:high|tall)|high)\b", said, re.I)
        rows = {"one": 1, "two": 2, "three": 3}.get((courses.group(1).lower() if courses else "one")) or int(
            courses.group(1))
        around = 2 * (size[0] + size[1])
        blocks = math.ceil(around / BLOCK_FT) * rows
        return (f"A {_feet(size[0])} by {_feet(size[1])} bed, {around:g} ft around: about {blocks} 8x16 blocks for "
                f"{rows} course{'s' if rows != 1 else ''}, dry-stacked on level ground (no mortar needed for one or "
                "two courses); block holes can be filled with soil and planted.")
    if re.search(r"\b(?:foundation|footprint|basement|crawl ?space|around)\b", said, re.I):
        high = size[2] if len(size) > 2 else _measure(said, "high|tall|deep")
        around = 2 * (size[0] + size[1])
        if not high:
            return (f"A {_feet(size[0])} by {_feet(size[1])} foundation is {around:g} ft of wall around: how tall? Like "
                    f"\"a {_feet(size[0])} by {_feet(size[1])} foundation 3 feet high\".")
        length, height, what = around, high, f"{_feet(size[0])} by {_feet(size[1])} foundation's {around:g} ft of wall"
    else:
        length, height = size[0], size[1]
        what = f"{_feet(length)} by {_feet(height)} ft wall"
    if brick:
        bricks = math.ceil(length * height * BRICKS_A_SQFT * 1.05)
        return (f"A {what}" + (f", {_feet(height)} ft high" if "foundation" in what else "") + f": about {bricks:,} modular bricks with 5% over (about 7 a sq ft, one "
                f"brick thick), and {_bags(bricks, BRICKS_A_BAG)} of mortar mix.")
    blocks = math.ceil(length * height * BLOCKS_A_SQFT * 1.05)
    return (f"A {what}" + (f", {_feet(height)} ft high" if "foundation" in what else "") +
            f": about {blocks:,} 8x16 blocks with 5% over for breakage (1.125 a sq ft), and {_bags(blocks, BLOCKS_A_BAG)}"
            " of mortar mix. It sits on a footing twice the wall's width; a wall over about 4 ft, or one holding back "
            "earth, wants rebar, grout and an engineer's or inspector's eye.")


def _pitch(said: str) -> tuple[float, str]:
    """Pure logic. The roof's slope factor and how it's said: the pitch his words give ("12/12", "8 12 pitch"), else
    a typical 6/12."""
    found = re.search(r"\b(\d{1,2})\s*(?:/|in|on|:)\s*12\b", said, re.I)
    rise = float(found.group(1)) if found else 6.0
    return math.sqrt(1 + (rise / 12) ** 2), (f"a {_feet(rise)}/12 pitch" if found else "a typical 6/12 pitch")


def shingles_needed(context, words: str = "") -> str:
    """For "how many shingles for a 1000 sq ft roof?", "for a 30 by 40 house?" or "a 25 square roof": the squares and
    bundles (see the module's opening); a house's floor area or footprint is turned into roof at the pitch said (else
    6/12) with a foot of overhang, a one-story house assumed and said."""
    said = _clean(words)
    factor, pitch = _pitch(said)
    squares_said = re.search(r"\b(\d+(?:\.\d+)?)\s*squares?\b", said, re.I)
    area_said = re.search(r"\b(\d+)\s*(?:sq\.? ?ft|square feet|square foot|sqft)\b(\s+(?:of\s+)?roof)?", said, re.I)
    size = _numbers(said)
    step = ""
    if squares_said and not area_said:
        area = float(squares_said.group(1)) * 100
    elif area_said:
        area = float(area_said.group(1))
        if not area_said.group(2) and re.search(r"\b(?:house|home|cabin|building|shop|barn|footprint|floor)\b", said,
                                                re.I):
            area *= factor * 1.12
            step = (f" (a one-story house's floor at {pitch} with the overhang; a two-story house of that floor area "
                    "has about half the roof)")
    elif len(size) >= 2:
        area = (size[0] + 2) * (size[1] + 2) * factor
        step = (f" (the {_feet(size[0])} by {_feet(size[1])} footprint with a foot of overhang all round, at {pitch}; "
                "if that's the roof's own area, say it in square feet)")
    else:
        return "What size is the roof? Like \"how many shingles for a 1,500 sq ft roof?\" or \"for a 30 by 40 house?\""
    waste = 1.15 if re.search(r"\b(?:hips?|valleys?|dormers?|cut ?up)\b", said, re.I) else 1.10
    squares = area / 100
    bundles = math.ceil(squares * waste * BUNDLES_A_SQUARE)
    return (f"About {area:,.0f} sq ft of roof{step}: {squares:,.1f} squares, so about {bundles} bundles of shingles with "
            f"{round((waste - 1) * 100)}% for waste (3 bundles a square). Also: underlayment, starter strip along the "
            "eaves and rakes, ridge cap and drip edge, and about 2 lb of roofing nails a square.")


# the rules of thumb, each by what his words ask (checked in order)
RULES = (
    # the generator named, never an ignition interlock, interlocking pavers or a solar transfer switch (the review)
    (r"\b(?:generator|breaker|panel|inlet)\b[^?]*\b(?:transfer switch|interlock)\b|\b(?:transfer switch|interlock)\b[^?]*"
     r"\b(?:generator|breaker|panel)\b|\b(?:hook|tie|wire|connect|plug)\w*\s+(?:up\s+)?(?:a |my |the |our )?generator\b"
     r"[^?]*\b(?:house|home|panel|cabin|breaker box)\b|\bbackfeed\w*\b",
     "Connect a generator to the house only through a transfer switch or a breaker-panel interlock with an inlet box, "
     "put in by an electrician to code; never a cord into a dryer or wall outlet (a \"suicide cord\"): it backfeeds "
     "the line and can kill a lineman or burn the house. Without one, run heavy-duty, outdoor-rated extension cords sized "
     "for the load from the generator to the things themselves. Always outside, 20 ft from the house, exhaust away from windows, with CO alarms inside."),
    (r"(?![^?]*\b(?:dogs?|cats?|chickens?|hens?|goats?|pigs?|horses?|animals?|party|parties|hike|camping)\b)\bhow much "
     r"(?:food|water and food|food and water)\b[^?]*\b(?:emergenc\w*|disasters?|outages?|power goes out|prepp\w*|"
     r"bug ?out|shtf|grid goes down)\b",
     "For an emergency, at least 3 days of food and water for everyone in the house (Ready.gov's minimum), 2 weeks if you "
     "can; for a homestead, a month is a good next step, then a year. Water: a gallon a person a day. Ask \"how much food "
     "should I store for a year?\" for your household's year."),
    (r"\b(?:gallons|water)\b.*\b(?:a|one|each|per) (?:person|people)\b",
     "Water a person a day: 1 gallon for drinking and cooking (the emergency figure; 2 in heat or hard work), about 5 "
     "to 10 more for frugal washing and dishes, 20 to 30 with a low-flow shower and toilet; a typical house on the "
     "grid uses 80 to 100. Ask \"how much water should I store?\" for your household's stores."),
    # a stove's size before its burn: "a cabin we use on weekends" is still a size (the review)
    (r"\b(?:size|big|large)\b[^?]*\bwood ?stove\b|\bwood ?stove\b[^?]*\b(?:size|big|large|square f(?:oo|ee)t|sq\.? ?ft)\b",
     "Size a wood stove by the space it heats in your climate: a small stove (under 2 cubic feet of firebox) for about "
     "500 to 1,000 sq ft, a medium one (2 to 3 cu ft) for 1,000 to 2,000, a large one (3 or more) past that. The "
     "makers' square-foot ratings are optimistic: in a cold climate or an open, leaky house, go a size up, since a "
     "stove a little big burns better than one run flat out; one far too big gets burned low and smoky, which builds "
     "creosote. Ask \"what size wood stove for a 1,500 square foot house?\" and I'll work out yours. An EPA-certified stove, on a hearth and chimney to its "
     "manual's clearances."),
    (r"\b(?:wood ?stove|stove|fire ?place)\b.*\b(?:burn|use|go through)\w*\b|\bhow much (?:fire)?wood\b.*\b(?:a|per) "
     r"(?:day|night|week)\b",
     "A wood stove heating a house in cold weather burns about 20 to 40 lb of seasoned hardwood a day (8 to 15 "
     "splits), half that in spring and fall; a cord weighs about 3,500 to 4,000 lb, so the coldest stretch can take "
     "about a cord in 3 to 6 weeks. Ask \"how many cords for a winter?\" for your house's size."),
    (r"\bhow deep\b.*\b(?:fence |gate |corner )?posts?\b|\bposts?\b.*\bhow deep\b",
     "A fence post goes into the ground a third to a half of the height it stands above it, at least 2 ft: 2 to 3 ft "
     "for a 6 ft fence, deeper for gate and corner posts, and below the frost line where the ground freezes hard. The "
     "hole about three times the post's width, a few inches of gravel at the bottom for drainage."),
    (r"\btire pressure\b|\bpressure (?:should|do|for) (?:my |the )?tires?\b|\bpsi\b.*\btires?\b|\btires?\b.*\bpsi\b|"
     r"\bpressure\b.*\btires?\b",
     "A tire's pressure is on the sticker inside the driver's door jamb (or the manual), not the number on the tire, "
     "which is its most. Check it cold, once a month: most cars 30 to 35 psi, trucks often 35 to 45 or more when "
     "loaded or towing; a trailer's tires to the number on their sidewall."),
    (r"\b(?:outlets?|receptacles?|plugs?)\b.*\b(?:circuit|breaker|\d+ ?amps?)\b",
     "For a house, the code sets no number of outlets on a general circuit. The usual rule is about 8 on a 15 A "
     "circuit and 10 on a 20 A (80% of the breaker at 1.5 A each). Kitchen counters, a bathroom and the laundry get "
     "their own 20 A circuits, and a big load (a space heater, a freezer, a microwave) its own."),
    (r"\b(?:insulation|r-?value)\b.*\battic\b|\battic\b.*\b(?:insulation|r-?value|insulate)\b",
     "An attic wants R-49 to R-60 in a cold climate (about 14 to 17 in of blown cellulose, 18 to 22 in of blown "
     "fiberglass), R-38 to R-49 in a mild one and R-30 to R-49 in a hot one. Seal the air leaks around lights, pipes "
     "and the hatch first, keep the soffit vents clear with baffles, and fill to the depth marked on rulers stapled to "
     "the joists."),
    # a sweep, 2026-12-02: each went to the model
    (r"\br[- ]?values?\b[^?]*\b(?:walls?|2x4|2x6|stud)\b|\b(?:walls?|2x4|2x6)\b[^?]*\br[- ]?values?\b",
     "Walls: R-13 to R-15 in 2x4 framing, R-19 to R-21 in 2x6, with continuous foam board outside (R-5 to R-10) in a "
     "cold climate, which is what the building codes ask there (R-20 cavity plus R-5, or R-13 plus R-10). Floors over a "
     "crawlspace R-19 to R-30 (R-38 in the coldest zones); a basement wall R-10 to R-15. Air sealing first does as much as the batts."),
    (r"\b(?:btus?|heat load)\b[^?]*\b(?:heat|house|home|cabin|square f(?:oo|ee)t|sq\.? ?ft)\b",
     "A rough heat load: about 25 BTU an hour a square foot in a mild winter to 40 in a cold one, and up to 60 for "
     "an old drafty house up north: a 1,500 sq ft house wants roughly 37,500 to 60,000 BTU an hour at its coldest. Tell me the square feet (\"how many btus to heat a 1,500 square foot house?\") and I'll work "
     "it out; a Manual J load calculation is the real figure before you buy a furnace or a heat pump."),
)


# a cubic yard of each, loose, in pounds (a sweep, 2026-12-02: the usual suppliers' figures; wet is the top)
YARD_WEIGHTS = (("compost", 1000, 1600), ("topsoil", 2000, 2700), ("gravel", 2400, 3000), ("crushed stone", 2400, 2900),
                ("sand", 2500, 3000), ("mulch", 400, 800), ("wood chips", 400, 800), ("concrete", 3900, 4100),
                ("clay", 2700, 3200), ("manure", 1200, 1600))
GALLONS_A_CUBIC_FOOT = 7.48


def yard_weight(words: str) -> Optional[str]:
    """Pure logic. For "how much does a cubic yard of compost weigh?": the material his words name (`YARD_WEIGHTS`), a
    yard's pounds and what 1,000 lb of payload carries of it; None when no material here is named or no weight asked. Never the material in his yard ("the sand in my yard")."""
    said = str(words or "")
    if not re.search(r"\bweigh\w*\b|\bhow heavy\b", said, re.I) or not re.search(r"\b(?:cubic )?yards?\b", said, re.I) \
            or re.search(r"\b(?:in|on|from) (?:my|the|our) yard\b", said, re.I):
        return None  # "the sand in my yard" is no cubic yard (the review)
    row = next((r for r in YARD_WEIGHTS if re.search(rf"\b{r[0]}\b", said, re.I)), None)
    if row is None:
        return None
    name, low, high = row
    loads = 1000 / high
    return (f"A cubic yard of {name} weighs about {low:,} to {high:,} lb (the top when it's wet or packed): every 1,000 lb of "
            f"payload carries about {loads:.1f} of a yard of it at the heavy end. Your truck's payload is on the "
            "door-jamb sticker; check it before you load.")


_NUM = r"(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"
_UNIT = r"\s*(\"|''|'|ft|feet|foot|in|inch(?:es)?|m|meters?|metres?)?"
# another question asked with a pond's size: the chemicals, a pump, watering, soil (the review, 2026-12-02)
_NOT_VOLUME = re.compile(r"\b(?:chlorine|shock|treat\w*|pumps?|gph|per hour|a (?:day|week)|each (?:day|week)|water(?:ing)? "
                         r"(?:a|the|my)|need|soil|compost|mulch|dirt|fish|stock\w*|goats?|cows?|round|diameter|circle|"
                         r"oval)\b", re.I)


def _size_in_feet(number: str, unit: Optional[str]) -> Optional[float]:
    """Pure logic. A size in feet: inches over 12, feet as they are, metres never (None)."""
    value = float(number.replace(",", ""))
    unit = (unit or "").lower()
    if unit.startswith("m"):
        return None
    return value / 12 if unit in ('"', "''", "in", "inch", "inches") else value


def water_volume(words: str) -> Optional[str]:
    """Pure logic. For "how many gallons in a 10 by 10 by 3 foot pond?": length times width times depth in cubic feet,
    times GALLONS_A_CUBIC_FOOT; a dug pond's sloped sides said as holding about half to two-thirds of that; its depth
    asked for when not said. Only a pond, a pool or a cistern (a tank or a trough is core/more_sums.tank_numbers', with
    its fish and grow bed), each size read with its own unit (inches over 12; "18 inches deep"), never metres, a size
    of 0, a round one (length times width would be wrong), or another question asked with the size (chlorine, a
    pump, watering, soil: `_NOT_VOLUME`, the review); None then."""
    said = str(words or "")
    if not re.search(r"\bgallons?\b", said, re.I) or not re.search(r"\b(?:pond|pool|cistern)\b", said, re.I) or \
            _NOT_VOLUME.search(said):
        return None
    dims = re.search(_NUM + _UNIT + r"\s*(?:x|by)\s*" + _NUM + _UNIT + r"(?:\s*(?:x|by)\s*" + _NUM + _UNIT + r")?", said,
                     re.I)
    if not dims:
        return None
    # a unit said once at the end belongs to the depth ("4 by 8 by 24 inch": 4 by 8 feet, 24 inches deep)
    length = _size_in_feet(dims.group(1), dims.group(2) or (dims.group(4) if not dims.group(5) else None))
    width = _size_in_feet(dims.group(3), dims.group(4))
    if dims.group(5):
        depth = _size_in_feet(dims.group(5), dims.group(6))
        if depth is None:
            return None  # metres
    else:
        found = re.search(_NUM + _UNIT + r"\s*deep\b", said, re.I)
        depth = _size_in_feet(found.group(1), found.group(2)) if found else None
        if found and depth is None:
            return None  # metres
    if length is None or width is None or not length or not width:
        return None  # metres, or a side of 0
    if depth is None:
        return (f"How deep? A {length:g} by {width:g} foot pond holds about {length * width * GALLONS_A_CUBIC_FOOT:,.0f} "
                "gallons for every foot of depth, if its sides were straight.")
    if not depth:
        return None
    gallons = length * width * depth * GALLONS_A_CUBIC_FOOT
    out = (f"{length:g} by {width:g} by {depth:g} feet is {length * width * depth:,.0f} cubic feet: about {gallons:,.0f} "
           f"gallons (7.48 a cubic foot), about {gallons * 8.34:,.0f} lb of water.")
    if re.search(r"\bpond\b", said, re.I):
        out += (f" A dug pond with sloped sides holds about half to two-thirds of that box figure "
                f"({gallons / 2:,.0f} to {gallons * 2 / 3:,.0f} gallons).")
    return out


HEAT_BTU_SQFT = (25, 40)  # BTU an hour a square foot, a mild winter to a cold one: the stove calculator's own
# (core/homestead_estimates.STOVE_BTU_SQFT), so the two never disagree (the review); an old drafty house up north to 60


def heat_load(words: str) -> Optional[str]:
    """Pure logic. For "how many btus to heat a 1500 square foot house?": the square feet said times HEAT_BTU_SQFT
    (the stove calculator's own figures), the older drafty house's top, the place said as he said it (a cabin, a
    shop); None without square feet said, or past 20,000."""
    found = re.search(r"\b(\d[\d,]{2,6})\s*(?:square ?(?:foot|feet)|sq\.? ?ft)\b", str(words or ""), re.I)
    if not found or not re.search(r"\bbtus?\b|\bheat load\b", str(words or ""), re.I):
        return None
    sqft = int(found.group(1).replace(",", ""))
    if not 100 <= sqft <= 20000:
        return None  # a house's, never a warehouse's
    place = next((w for w in ("cabin", "shop", "garage", "home") if re.search(rf"\b{w}\b", str(words), re.I)), "house")
    low, high = sqft * HEAT_BTU_SQFT[0], sqft * HEAT_BTU_SQFT[1]
    return (f"For {sqft:,} sq ft of {place}: roughly {low:,} to {high:,} BTU an hour at its coldest (about "
            f"{HEAT_BTU_SQFT[0]} BTU a square foot in a mild winter to {HEAT_BTU_SQFT[1]} in a cold one), and up to "
            f"{sqft * 60:,} for an old drafty one up north. A Manual J load calculation is the real figure before you "
            "buy a furnace or a heat pump.")


# a greenhouse covering's U-value, BTU an hour a square foot a degree F (extension greenhouse-heating guides)
GLAZING_U = (("single poly", r"\bsingle(?:[- ]layer)? (?:poly|plastic|film)\b|\bsingle poly\b", 1.15),
             ("double poly", r"\bdouble(?:[- ]layer)? (?:poly|plastic|film)\b|\binflated\b|\bdouble poly\b", 0.7),
             ("twin-wall polycarbonate", r"\b(?:twin[- ]?wall|polycarbonate|poly ?carb)\b", 0.6),
             ("glass", r"\bglass\b", 1.1))
PROPANE_BTU_GALLON, HEATER_EFF = 91_500, 0.8
WOOD_BTU_LB, STOVE_EFF = 6_000, 0.6  # dry hardwood, in a decent stove


def greenhouse_heat(words: str) -> Optional[str]:
    """Pure logic. For "how much does it take to heat a greenhouse?" or "how much propane to heat a 10 by 12
    greenhouse?": a hoop greenhouse's covering for the size said (its arc over the length plus two half-round ends),
    its heat loss through the covering said (`GLAZING_U`, double poly and single poly when none is said) by
    core/eng_calcs' greenhouse_heat, at the inside and outside temperatures said (40 F inside on a 10 F night unless
    said), and a 12-hour night's propane and wood at that cold (`PROPANE_BTU_GALLON`, `WOOD_BTU_LB`); the rule and a
    10 by 12's figures when no size is said, its size asked again when it's out of range; None unless his words ask a
    greenhouse's heat, or for a fish tank, a brooder or a mat in it (the review)."""
    from core import eng_calcs

    said = str(words or "")
    if not re.search(r"\b(?:greenhouse|hoop ?house|high tunnel|poly ?tunnel)\b", said, re.I) or not re.search(
            r"\b(?:heat\w*|warm|btus?|propane|wood|fuel|keep (?:it )?(?:from freezing|above))\b", said, re.I):
        return None
    if re.search(r"\b(?:fish ?tanks?|aquariums?|brooders?|chicks|heat mats?|seedling mats?|tanks?|pools?|coops?)\b", said,
                 re.I):
        return None  # a thing in the greenhouse, never the greenhouse (the review)
    size = re.search(r"\b(\d{1,3})\s*(?:ft|feet|foot|')?\s*(?:x|by)\s*(\d{1,3})\b", said, re.I)
    width, length = (float(size.group(1)), float(size.group(2))) if size else (10.0, 12.0)
    width, length = min(width, length), max(width, length)
    if not (4 <= width <= 60 and 6 <= length <= 300):
        return ("What size is the greenhouse, in feet? I work out a hoop greenhouse from 4 to 60 ft wide and 6 to 300 ft "
                "long, like \"a 12 by 24 greenhouse\".")  # never the house rules' "which one?" (the review)
    # the inside said with or without its unit ("above 32"), never a night's or the outside's (the review)
    inside = re.search(r"\b(?:keep(?: it)?|hold(?: it)?|at|above|to)\s+(?:at |above )?(\d{2})(?:\s*(?:degrees|°|f)\b)?"
                       r"(?!\s*(?:degrees?|°|f)?\s*(?:-?\s*degree\s*)?(?:nights?|outside|out\b|lows?))", said, re.I)
    outside = re.search(r"\b(?:down to|gets? (?:to|down to)|lows? (?:of|around)|nights? (?:of|at|around)|outside (?:is|at|"
                        r"of)|on an?|when it(?:'s| is))\s+(-?\d{1,2})\s*(?:degrees|°|f)?\b", said, re.I) or re.search(
        r"(-?\b\d{1,2})\s*(?:degrees|°|f)?\s*(?:outside|out\b|at night|overnight)", said, re.I)
    warm = float(inside.group(1)) if inside else 40.0
    cold = float(outside.group(1)) if outside else 10.0
    if warm <= cold:
        return None
    area = length * math.pi * width / 2 + 2 * math.pi * width ** 2 / 8  # the arc's run plus two half-round ends
    named = [(n, u) for n, pattern, u in GLAZING_U if re.search(pattern, said, re.I)][:1] or [
        ("double poly", 0.7), ("single poly", 1.15)]

    def loss(u):
        """BTU an hour through the covering at U `u`, by eng_calcs' greenhouse_heat."""
        result = eng_calcs.calculate("greenhouse_heat", {"area": f"{area:.0f} ft2", "u": f"{u:g} BTU/h/ft2/degF",
                                                         "inside": f"{warm:g} degF", "outside": f"{cold:g} degF"})
        return result["values"]["heat_loss"].number("BTU/h")

    first = loss(named[0][1])
    lost = f"{named[0][0]} loses about {first:,.0f} BTU an hour"
    if len(named) > 1:
        lost += f" ({named[1][0]} about {loss(named[1][1]):,.0f})"
    night = first * 12 * 1.15  # a 12-hour night at that cold, with 15% for air leaks
    gallons = night / (PROPANE_BTU_GALLON * HEATER_EFF)
    wood = night / (WOOD_BTU_LB * STOVE_EFF)
    which = "A" if size else "For example, a"
    ask = "" if size else " Tell me its size (\"a 12 by 24 greenhouse\") and its covering, and I'll work out yours."
    return (f"{which} {width:g} by {length:g} hoop greenhouse has about {area:,.0f} sq ft of covering. Holding "
            f"{warm:g} F inside on a {cold:g} F night, {lost}, plus 10 to 25% for air leaks. A 12-hour night that cold "
            f"takes about {gallons:.1f} gallons of propane (in a vented heater at about 80%) or {wood:.0f} lb of dry "
            "hardwood in a stove; most nights are milder, so a winter takes far less than every night at that. An "
            "unvented heater's fumes (and ethylene) harm plants and people: vent it, and add thermal mass (dark "
            "water barrels) and a second layer before more heat." + ask)


CORD_CUFT = 128  # a full cord stacked: 4 by 4 by 8 ft


def woodshed_size(words: str) -> Optional[str]:
    """Pure logic. For "how big a woodshed do I need?" or "a woodshed for 4 cords": the floor for the cords said (4
    when none, a middle winter's) stacked 6 ft high with about 20% for air and a path, as a shed 8 ft deep by the
    length it takes, and twice that for two winters' wood (one drying while the other burns); face cords a third of a
    full one, the cords asked again outside a quarter to 40 (the review); None unless his words ask a woodshed's or
    wood shelter's size."""
    said = str(words or "")
    if not re.search(r"\b(?:wood ?shed|firewood shed|wood shelter|firewood shelter|wood crib)\b", said, re.I) or not \
            re.search(r"\b(?:how (?:big|large|much room)|what size|size|dimensions?|how many square feet)\b", said, re.I):
        return None
    found = re.search(r"\b(\d{1,2}(?:\.\d+)?)\s*(face |rick |stove )?cords?\b", said, re.I)
    cords = float(found.group(1)) if found else 4.0
    face = ""
    if found and found.group(2):  # a face cord is a third of a full one (the review)
        face = f"{found.group(1)} {found.group(2).strip()} cords (about {cords / 3:.2g} full cords)"
        cords /= 3
    if not 0.25 <= cords <= 40:
        return ("How many cords should it hold? I work a woodshed out for a quarter cord to 40 cords, like \"a woodshed "
                "for 4 cords\".")  # never the house rules' "which one?" (the review)

    def floor(many):
        """The square feet and an 8 ft deep shed's length for `many` cords."""
        sqft = many * CORD_CUFT / 6 * 1.2
        return sqft, max(4, math.ceil(sqft / 8 / 2) * 2)

    one, length = floor(cords)
    two, length_two = floor(cords * 2)
    whose = (face or f"{cords:.2g} cord{'' if cords == 1 else 's'}") if found else \
        "4 cords (a middle winter's; tell me yours)"
    return (f"For {whose} stacked 6 ft high: about {one:,.0f} sq ft of floor with room for air and a path, a shed about "
            f"8 by {length:g} ft; for two winters' wood (one drying while you burn the other), about {two:,.0f} sq ft, "
            f"8 by {length_two:g}. Keep it roofed, open on the sides to the wind, the wood off the ground on pallets or "
            "rails, and the open side away from the weather. Ask for a lean-to's materials at that size and I'll list "
            "them.")


# an inch of each insulation's R-value, (low, high): the usual published ranges (the US Department of Energy's and the
# makers' figures), checked 2026-12-03; a sweep that day: "what's the r value of 6 inches of fiberglass?" went to
# the model
R_PER_INCH = (  # checked in order, the most exact first ("mineral wool batts" is never fiberglass: the review)
    (r"closed[- ]cell(?: spray)?(?: foam)?", "closed-cell spray foam", (6.0, 7.0)),
    (r"open[- ]cell(?: spray)?(?: foam)?", "open-cell spray foam", (3.5, 3.7)),
    (r"spray(?:ed)?[- ]?(?:in )?foam", "spray foam (open-cell R-3.5 to 3.7, closed-cell R-6 to 7)", (3.5, 7.0)),
    (r"mineral wool|rock ?wool|roxul", "mineral wool", (3.0, 4.0)),
    (r"(?:blown|blown[- ]in|loose[- ]fill) fiberglass", "blown fiberglass", (2.2, 2.9)),
    (r"fiberglass(?: batts?)?|fibreglass(?: batts?)?|batts?", "fiberglass batts", (3.1, 3.4)),
    (r"(?:blown(?:[- ]in)? )?cellulose", "blown cellulose", (3.2, 3.8)),
    (r"polyiso(?:cyanurate)?|foil[- ]faced foam", "polyiso board", (5.6, 6.5)),
    (r"eps|expanded polystyrene|beadboard", "EPS foam board", (3.6, 4.2)),
    (r"xps|extruded polystyrene|pink board|blue board|foam ?board", "XPS foam board", (5.0, 5.0)),
    (r"straw ?bales?|straw", "straw bale", (1.3, 1.6)),
)
_INCHES = r"(\d+(?:\.\d+)?|an?|one|two|three|four|five|six|eight|ten|twelve)\s*(?:inch(?:es)?|in\b|\")"


def r_value(words: str) -> Optional[str]:
    """Pure logic. The R-value of so many inches of an insulation he names ("6 inches of fiberglass": R-19 to R-20),
    or the inches one takes for an R he names ("how many inches of cellulose for r-49?"), from `R_PER_INCH`; None
    when his words give no insulation it knows or no figure."""
    said = str(words or "")
    kind = next(((name, per) for pattern, name, per in R_PER_INCH if re.search(rf"\b(?:{pattern})\b", said, re.I)), None)
    if kind is None:
        return None
    name, (low, high) = kind
    per = f"R-{low:g} an inch" if low == high else f"R-{low:g} to {high:g} an inch"
    target = re.search(r"\br[- ]?(\d{1,2})\b", said, re.I)
    inches = re.search(_INCHES, said, re.I)
    words_n = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10,
               "twelve": 12}
    if target and not inches:
        r = int(target.group(1))
        thick = f"{r / high:.1f}" if low == high else f"{r / high:.1f} to {r / low:.1f}"
        return (f"R-{r} takes about {thick} inches of {name} ({per}). Installed right: batts filling the cavity "
                "without gaps or squashing, and loose fill settled to its marked depth.")
    if not inches:
        return f"{name[:1].upper() + name[1:]} runs about {per}. Say the inches and I'll work out the R-value."
    n = float(words_n.get(inches.group(1).lower(), inches.group(1)))
    lo, hi = n * low, n * high
    rated = f"R-{lo:.0f}" if round(lo) == round(hi) else f"R-{lo:.0f} to R-{hi:.0f}"
    note = (" A batt squashed into a thinner cavity loses some, and gaps lose more." if "batt" in name else
            " Loose fill settles: blow it to the depth the bag's chart gives for the R you want." if "blown" in name
            else "")
    return f"{n:g} inch{'es' if n != 1 else ''} of {name} is about {rated} ({per}).{note}"


def house_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), a house's heat load worked out for the square
    feet said first (`heat_load`), a greenhouse's heat (`greenhouse_heat`), a woodshed's size (`woodshed_size`), an
    insulation's R-value for its inches or the inches for an R (`r_value`), or None."""
    said = str(words or "")
    worked = heat_load(said) or greenhouse_heat(said) or woodshed_size(said)
    if not worked and re.search(r"\br[- ]?values?\b[^?]*\b(?:inch|in\b|\")|\binch(?:es)?\b[^?]*\bfor r[- ]?\d", said,
                                re.I):
        worked = r_value(said)
    if worked:
        return worked
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_house_sum_actions(registry) -> None:
    """Registers drywall_needed, gravel_needed, blocks_needed, shingles_needed and house_rule (the Toolbox's; its
    fallback lists every rule it knows): read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("drywall_needed", drywall_needed, "The sheets of drywall, mud and tape for a room by its size.",
         ("how much drywall", "sheets of drywall", "how much sheetrock")),
        ("gravel_needed", gravel_needed, "The cubic yards and tons of gravel for a driveway, path or pad.",
         ("how much gravel", "yards of gravel", "tons of gravel")),
        ("blocks_needed", blocks_needed, "The concrete blocks and mortar for a block wall, or the mortar for a count.",
         ("how many cinder blocks", "how many blocks", "how much mortar")),
        ("shingles_needed", shingles_needed, "The squares and bundles of shingles for a roof or a house's size.",
         ("how many shingles", "bundles of shingles", "how many squares")),
        ("house_rule", lambda c, w: house_rule(w) or "Which one? I know how deep a fence post goes, where tire "
                                                     "pressure is written, outlets on a circuit, attic insulation, water a "
                                                     "person a day, a stove's wood, hooking a generator to the house and "
                                                     "an emergency's food.",
         "A house rule of thumb: a fence post's depth, tire pressure, outlets on a circuit, attic insulation, water a "
         "person a day, a stove's wood, a generator to the house, an emergency's food.",
         ("how deep should fence posts", "tire pressure", "outlets on a circuit", "attic insulation")),
    ):
        registry.register(AssistantAction(name=name, domain="toolbox", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
