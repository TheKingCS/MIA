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
  foot, plus 5%), and the mortar at about a bag for 30 blocks.
- **Shingles** (`shingles_needed`): a roof's squares (100 sq ft) from its area, at 3 bundles a square for
  architectural or 3-tab, plus 10% for waste (15% on a cut-up roof), and the footprint-to-roof step when he gives the
  house's size.
- **Rules of thumb** (`house_rule`): how deep a fence post goes, where a vehicle's tire pressure is written, how many
  outlets go on a circuit, and the attic insulation a climate wants.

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


def _numbers(said: str) -> list[float]:
    """Pure logic. The numbers of a size as said ("12 by 14", "10x12x9", "100 by 10"), in order."""
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?"
                      r"(?:\s*(?:x|by)\s*(\d+(?:\.\d+)?))?", said, re.I)
    return [float(n) for n in found.groups() if n] if found else []


def _feet(value: float) -> str:
    """Pure logic. "12" for 12.0, "12.5" otherwise."""
    return f"{value:g}"


def drywall_needed(context, words: str = "") -> str:
    """For "how many sheets of drywall for a 12 by 12 room?": the sheets for the walls and the ceiling (see the
    module's opening), the walls only when he says so; asks for the size when there's none."""
    said = str(words or "")
    size = _numbers(said)
    if len(size) < 2:
        return "What size is the room? Like \"how much drywall for a 12 by 14 room?\" (8 ft ceilings unless you say)."
    length, width = size[0], size[1]
    high = size[2] if len(size) > 2 else None
    tall = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?\s*(?:-\s*)?(?:ceilings?|walls?|tall|high)\b", said, re.I)
    if high is None and tall:
        high = float(tall.group(1))
    high = high or 8.0
    sheet = "4x12" if re.search(r"\b4\s*x\s*12\b|\b12 (?:ft|foot) sheets?\b", said, re.I) else "4x8"
    walls = 2 * (length + width) * high - DOOR_SQFT - WINDOW_SQFT
    ceiling = 0.0 if re.search(r"\bwalls? only\b|\bjust the walls\b|\bno ceiling\b", said, re.I) else length * width
    area = walls + ceiling
    sheets = math.ceil(area * WASTE / SHEET_SQFT[sheet])
    mud = max(1, math.ceil(area / 500))  # a 4.5 gallon bucket of all-purpose mud does about 500 sq ft
    part = f"walls {walls:,.0f} sq ft" + (f" and ceiling {ceiling:,.0f}" if ceiling else "")
    return (f"A {_feet(length)} by {_feet(width)} room, {_feet(high)} ft ceilings: {part} (less a door and a window), so "
            f"about {sheets} sheets of {sheet} drywall with 10% for waste; 1/2 inch on walls, 5/8 or ceiling-rated 1/2 "
            f"on the ceiling. With it: about {mud} bucket{'s' if mud != 1 else ''} of joint compound, a roll of tape "
            "and about a pound of screws a 500 sq ft.")


def gravel_needed(context, words: str = "") -> str:
    """For "how much gravel for a 100 foot driveway?" or "for a 10 by 20 pad 4 inches deep?": the cubic yards and
    tons (see the module's opening); a driveway's length alone is taken 10 ft wide, said as that."""
    said = str(words or "")
    size = _numbers(said)
    assumed = ""
    if len(size) >= 2:
        length, width = size[0], size[1]
    else:
        run = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:-\s*)?(?:ft|foot|feet)\b(?! deep)", said, re.I)
        if not run or not re.search(r"\b(?:driveway|drive|lane|road|path|walkway)\b", said, re.I):
            return "What size? Like \"how much gravel for a 10 by 20 pad?\" or \"for a 100 foot driveway?\""
        length, width = float(run.group(1)), (4.0 if re.search(r"\b(?:path|walkway)\b", said, re.I) else 10.0)
        assumed = f" (taken {_feet(width)} ft wide)"
    deep = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:-\s*)?(?:in|inch|inches|\")\b", said, re.I)
    depth_in = float(deep.group(1)) if deep else 4.0
    yards = length * width * depth_in / 12 / 27
    tons = yards * GRAVEL_TONS_A_YARD
    return (f"{_feet(length)} by {_feet(width)} ft{assumed}, {_feet(depth_in)} in deep: about {yards:,.1f} cubic yards, "
            f"about {tons:,.1f} tons of gravel (about 1.4 tons a yard). A driveway wants 4 to 6 in of crushed stone "
            "over a compacted base, 8 to 12 in in all on soft ground; order 10% over for settling.")


def blocks_needed(context, words: str = "") -> str:
    """For "how many cinder blocks for a 10 by 10 wall?" or "how much mortar for 100 blocks?": the 8x16 blocks for
    the wall's length by height and the mortar for them (see the module's opening)."""
    said = str(words or "")
    count = re.search(r"\b(\d[\d,]*)\s*(?:cinder |concrete |cmu )?blocks?\b", said, re.I)
    if count and re.search(r"\bmortar\b", said, re.I):
        blocks = int(count.group(1).replace(",", ""))
        bags = math.ceil(blocks / BLOCKS_A_BAG)
        return (f"{blocks:,} blocks: about {bags} bags of mortar mix (80 lb, Type S for a block wall), about a bag "
                f"for {BLOCKS_A_BAG} blocks; a little more for a beginner or a wide joint.")
    size = _numbers(said)
    if len(size) < 2:
        return "How long and how tall is the wall? Like \"how many blocks for a 20 by 4 foot wall?\""
    length, height = size[0], size[1]
    blocks = math.ceil(length * height * BLOCKS_A_SQFT * 1.05)
    bags = math.ceil(blocks / BLOCKS_A_BAG)
    return (f"A {_feet(length)} by {_feet(height)} ft wall: about {blocks:,} 8x16 blocks with 5% over for breakage "
            f"(1.125 a sq ft), and about {bags} bags of mortar mix. It sits on a footing twice the wall's width; "
            "a wall over about 4 ft, or one holding back earth, wants rebar, grout and an engineer's or inspector's eye.")


def shingles_needed(context, words: str = "") -> str:
    """For "how many shingles for a 1000 sq ft roof?" or "for a 30 by 40 house?": the squares and bundles (see the
    module's opening); a house's footprint is turned into roof at a typical 6/12 pitch with a foot of overhang."""
    said = str(words or "")
    area_said = re.search(r"\b(\d[\d,]*)\s*(?:sq\.? ?ft|square feet|square foot|sqft)\b", said, re.I)
    size = _numbers(said)
    step = ""
    if area_said:
        area = float(area_said.group(1).replace(",", ""))
        if re.search(r"\b(?:house|home|cabin|building|footprint)\b", said, re.I) and not re.search(r"\broof\b", said,
                                                                                                  re.I):
            area *= 1.25
            step = " (the footprint taken up a quarter for a 6/12 pitch and the overhang)"
    elif len(size) >= 2:
        area = (size[0] + 2) * (size[1] + 2) * 1.12
        step = (f" (the {_feet(size[0])} by {_feet(size[1])} footprint with a foot of overhang all round, at a "
                "typical 6/12 pitch)")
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
)


def house_rule(words: str) -> Optional[str]:
    """Pure logic. The rule of thumb his words ask about (`RULES`), or None."""
    said = str(words or "")
    for pattern, answer in RULES:
        if re.search(pattern, said, re.I):
            return answer
    return None


def register_house_sum_actions(registry) -> None:
    """Registers drywall_needed, gravel_needed, blocks_needed, shingles_needed and house_rule (the Toolbox's): read
    only, his own words."""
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
                                                     "pressure is written, outlets on a circuit and attic insulation.",
         "A house rule of thumb: a fence post's depth, tire pressure, outlets on a circuit, attic insulation.",
         ("how deep should fence posts", "tire pressure", "outlets on a circuit", "attic insulation")),
    ):
        registry.register(AssistantAction(name=name, domain="toolbox", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
