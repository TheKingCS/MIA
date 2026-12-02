"""
core.more_sums
================

A fifth live sweep's homestead sums, worked out in code (2026-12-01; each had been answered from the model's memory:
a hive "can produce up to 50 kg of honey per year", fruit trees "a mix of 3-5", compost answered with a page of
unrelated facts, a fish pond as "I don't have a trip called 'pond'"). Each is a read-only tool that takes his words,
each figure said as the usual extension figure it is:

- **Fruit trees** (`fruit_trees`): about 150 lb of fruit a person a year (`FRUIT_LB_A_PERSON`, fresh and put by), over
  what a mature semi-dwarf tree bears (`TREE_LB`, a mix of apples, pears, peaches and plums: about 200 lb), for the
  people his words say or his household; with the years to bearing, a second variety to pollinate and the room they
  take (`TREE_SQFT`, 15 ft apart).
- **Bees** (`hives_for_honey`): an established hive gives about 40 lb of honey to take a year (`HIVE_LB`, cautious;
  much more in a good year, and often none the first), for the pounds his words want, and never fewer than two hives
  (`MIN_HIVES`), so one can help the other; and what starting them costs (`hive_start_cost`, `HIVE_START`).
- **Compost** (`compost_needed`): an inch or two a year on the beds (`COMPOST_INCHES`), in cubic yards and in 1 cubic
  foot bags, for the square feet his words give ("a 4.5 by 8 bed", "3 beds that are 4 by 8", "200 sq ft", "20' by
  30'"), or his newest garden plan's beds; a depth said ("12 inches deep") is the fill for that depth. Straw, wood
  chips or leaves asked for instead are mulch (`MULCH`, `_mulch_said`): straw in small square bales at about 75
  square feet a bale, chips in cubic yards 3 inches deep, shredded leaves by depth.
- **A fish pond** (`fish_pond`): what a pond gives to harvest a year (`POND_LB_AN_ACRE`): about 25 to 50 lb an acre
  unfed (bass and bluegill: it holds more, but takes only that much a year to stay balanced), about 1,000 fed (catfish),
  about 2,000 fed and aerated; the surface it takes for the pounds a year his words want, never under a quarter acre
  (`MIN_POND_ACRES`), 8 ft deep in part, for a pond that keeps itself. An aquaponics tank instead (`tank_numbers`):
  its gallons from its size, the fish it carries (a pound for every 5 to 10 gallons) and its grow bed (1 to 2 times its
  volume), as rules of thumb.
- **The garden's water** (`garden_water`): an inch a week on the beds he names or his garden plan's, in gallons
  (0.623 a square foot an inch), against his logged rain.
- **Numbers in words** (`number_in`): "two hundred pounds", "a hundred lb", as well as figures.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

FRUIT_LB_A_PERSON = 150
TREE_LB = 200  # a mature semi-dwarf tree, a mix of kinds
TREE_SQFT = 225  # 15 ft apart
HIVE_LB, MIN_HIVES = 40, 2
COMPOST_INCHES = (1, 2)
BAG_CUFT = 1.0  # bagged compost runs 0.75 to 2 cubic feet; counted by the cubic foot
POND_LB_AN_ACRE = {"unfed": (25, 50), "fed": (1000, 1000), "fed and aerated": (2000, 2000)}  # harvest a year
MIN_POND_ACRES = 0.25
_WORDS = {"a": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
          "ten": 10, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}
ACRE = 43_560


def _people(context, words: str) -> int:
    """The people his words say, else his household (core/food_plan)."""
    from core import food_plan

    return food_plan._people(context, food_plan.people_in(words))


def number_in(said: str) -> Optional[float]:
    """Pure logic. A number in figures or words ("200", "1,000", "two hundred", "a hundred", "fifty"), or None."""
    said = str(said or "").strip().lower()
    if re.fullmatch(r"\d[\d,]*(?:\.\d+)?", said):
        return float(said.replace(",", ""))
    found = re.fullmatch(r"(a|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty)"
                         r"(?: (hundred))?", said)
    if not found:
        return None
    return float(_WORDS[found.group(1)] * (100 if found.group(2) else 1))


def _number_before(words: str, unit: str) -> Optional[float]:
    """Pure logic. The number said before a unit ("60 lb", "200 square feet", "two hundred pounds"), or None."""
    found = re.search(rf"\b(\d[\d,]*(?:\.\d+)?|(?:a|one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|"
                      rf"forty|fifty)(?: hundred)?)\s*(?:{unit})\b", str(words or "").lower())
    return number_in(found.group(1)) if found else None


def fruit_trees(context, words: str = "") -> str:
    """How many fruit trees feed his household, and what they take."""
    people = _people(context, words)
    trees = max(4, math.ceil(FRUIT_LB_A_PERSON * people / TREE_LB))  # two kinds, two varieties each at least
    who = "you" if people == 1 else f"{people} people"
    return (f"For {who}, about {trees} fruit trees: {FRUIT_LB_A_PERSON} lb of fruit a person a year, fresh and put "
            f"by, from semi-dwarf trees that bear about {TREE_LB} lb each once they're grown (a mix of apples, pears, "
            f"peaches and plums; dwarfs bear a quarter of that). Plant at least two varieties of each kind that needs a "
            f"partner, plus a couple more for losses: they take 3 to 6 years to bear. At 15 ft apart they need about "
            f"{trees * TREE_SQFT:,} square feet. Ask \"what does a peach tree need?\" for one kind's chill hours and "
            "spacing.")


# starting bees, late-2026 typical prices: (low, high) each
HIVE_START = {"hive": (200, 350), "bees": (150, 250), "gear": (75, 150), "tools": (50, 80)}


def hive_start_cost(words: str = "") -> str:
    """Pure logic. What starting bees costs: the hive, the bees, the suit and the tools, for the hives his words say
    (two unless said), the suit and tools bought once."""
    found = re.search(r"\b(\d{1,2})\s+(?:bee ?)?hives?\b", str(words or ""), re.I)
    hives = int(found.group(1)) if found else MIN_HIVES
    from core.region import money

    h = HIVE_START
    each = (h["hive"][0] + h["bees"][0], h["hive"][1] + h["bees"][1])
    once = (h["gear"][0] + h["tools"][0], h["gear"][1] + h["tools"][1])
    m = lambda v: money(v, ",.0f")  # noqa: E731
    return (f"Starting {hives} hive{'s' if hives != 1 else ''}: each a 10-frame Langstroth with two deep boxes and a "
            f"honey super ({m(h['hive'][0])} to {m(h['hive'][1])}) and its bees, a package or a nucleus colony "
            f"({m(h['bees'][0])} to {m(h['bees'][1])}, ordered in winter for spring); once, a veil or suit and gloves "
            f"({m(h['gear'][0])} to {m(h['gear'][1])}) and a smoker and hive tool ({m(h['tools'][0])} to "
            f"{m(h['tools'][1])}): about {m(each[0] * hives + once[0])} to {m(each[1] * hives + once[1])} in all. "
            "An extractor can be borrowed or rented from a local club the first years, and expect little honey the "
            "first year. Typical late-2026 prices; a local beekeeping club often sells nucs and mentors new keepers.")


def hives_for_honey(context, words: str = "") -> str:
    """The hives it takes for the honey his words want (or two to start), at a cautious harvest a hive; what starting
    them costs when his words ask that (`hive_start_cost`), for the hives his honey takes when he says both."""
    wanted = _number_before(words, r"lb|lbs|pounds?")
    if re.search(r"\b(?:cost|costs|price|spend|expensive|budget)\b", str(words or ""), re.I):
        if not wanted:
            return hive_start_cost(words)
        hives = max(MIN_HIVES, math.ceil(wanted / HIVE_LB))  # both asked (the review): the sizing, then its cost
        return (f"For {wanted:g} lb of honey a year, {hives} hives (about {HIVE_LB} lb each to take once they're "
                f"established). " + hive_start_cost(f"{hives} hives"))
    if wanted:
        hives = max(MIN_HIVES, math.ceil(wanted / HIVE_LB))
        head = f"For {wanted:g} lb of honey a year, {hives} hives"
    else:
        hives = MIN_HIVES
        head = f"Start with {hives} hives"
    return (f"{head}: an established hive gives about {HIVE_LB} lb to take a year once it's left enough to winter on "
            f"(60 lb or more in a good year, and often none the first year while the colony builds). Two at the least, "
            "so one can lend the other brood or a queen. Each starts from a package or a nucleus colony of about 10,000 "
            "bees in spring, and grows to 40,000 or more by summer. Check your state's apiary registration.")


# mulch: (inches laid, what one unit covers at that depth, the unit); a small square bale of straw is about 40 lb
MULCH = {"straw": (4, 75, "small square bales"), "wood chips": (3, 108, "cubic yards"),
         "leaves": (3, 0, "")}
_MULCH = re.compile(r"\b(straw|wood ?chips?|chips|leaves|leaf mulch|mulch)\b", re.I)


def _mulch_said(kind: str, sqft: float, where: str) -> str:
    """Pure logic. The mulch for these square feet: straw in bales, wood chips in cubic yards, leaves by depth."""
    inches, covers, unit = MULCH[kind]
    if kind == "straw":
        bales = math.ceil(sqft / covers)
        return (f"For {where} {sqft:,.0f} square feet: about {bales} small square bale{'s' if bales != 1 else ''} of "
                f"straw, laid {inches} to 6 inches deep (it settles to 2 or 3), a bale covering about {covers} square "
                "feet. Straw, not hay: hay carries seeds. Keep it an inch off the stems, and lay it once the soil has "
                "warmed in spring (it keeps cold soil cold).")
    if kind == "wood chips":
        yards = sqft * inches / 12 / 27
        return (f"For {where} {sqft:,.0f} square feet, {inches} inches deep: about {yards:.1f} cubic yards of wood chips "
                f"({sqft * inches / 12:,.0f} cubic feet). On paths and around trees and shrubs they're ideal; on "
                "vegetable beds keep them on top, never dug in, since they tie up nitrogen where they're mixed in. "
                "Tree services often drop chips for free.")
    return (f"For {where} {sqft:,.0f} square feet: shredded leaves {inches} inches deep, about "
            f"{sqft * inches / 12:,.0f} cubic feet; shred them first (a mower does it) or they mat and shed water.")


def compost_needed(context, words: str = "") -> str:
    """The compost an inch or two a year takes for the beds his words give, or his newest garden plan's; straw, wood
    chips or leaves for mulch when his words ask for those instead (`_mulch_said`, `MULCH`); soil to fill a raised
    bed at the depth said, its third number (in feet when said so or 1 to 4, else inches), or 12 inches said as
    assumed; compost worked into soil stays compost."""
    said = str(words or "").lower()
    found = _MULCH.search(said) if "compost" not in said else None
    mulch = None
    if found:
        word = found.group(1).lower()
        mulch = ("straw" if word in ("straw", "mulch") else "leaves" if word.startswith("lea") else "wood chips")
    if re.search(r"\d\s*(?:m|meters?|metres?)\b", said):
        return "In feet, please: like \"a 20 by 30 garden\" or \"200 square feet\"."
    sqft = _number_before(said, r"sq\.? ?ft\.?|square feet|square foot|sqft")
    where = "those"
    depth = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:inches|inch|in)\s+deep\b", said)
    if sqft is None:
        found = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft\b|foot\b|feet\b)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*'?", said)
        if found:
            sqft = float(found.group(1)) * float(found.group(2))
            beds = re.search(r"\b(\d+)\s+(?:raised\s+)?beds\b", said)
            if beds:
                sqft *= float(beds.group(1))
    # soil to fill a bed, never compost worked into soil ("how much compost should I add to the soil": the review)
    soil = re.search(r"\b(?:soil|dirt|topsoil|fill|raised bed mix)\b", said) and not mulch and "compost" not in said
    assumed = ""
    if soil and sqft and not depth:  # "soil for a 4x8 raised bed": its third number, else 12 inches said as such
        unit = r"\s*(?:'|ft|foot|feet)?\s*"
        third = re.search(rf"\d+(?:\.\d+)?{unit}(?:x|by)\s*\d+(?:\.\d+)?{unit}(?:x|by)\s*(\d+(?:\.\d+)?)\s*"
                          r"('|ft\b|foot\b|feet\b|\"|in\b|inch\w*)?", said)
        if third:
            n, said_unit = float(third.group(1)), (third.group(2) or "").lower()
            # a foot unit, or a bare 1 to 4 (a bed 2 deep is 2 feet, never 2 inches: the review), is feet
            inches = n * 12 if said_unit in ("'", "ft", "foot", "feet") or (not said_unit and n <= 4) else n
        else:
            inches = 12.0
        depth = re.search(r"(\d+(?:\.\d+)?)", f"{inches:g}")
        assumed = "" if third else " (12 inches, the usual; say yours)"
    if sqft and depth and not mulch:
        cuft = sqft * float(depth.group(1)) / 12
        return (f"To fill {sqft:,.0f} square feet {float(depth.group(1)):g} inches deep{assumed}: {cuft:,.0f} cubic "
                f"feet, {cuft / 27:.1f} cubic yards (about {math.ceil(cuft / 1.5)} bags of 1.5 cubic feet). For raised "
                f"beds, a mix of about a third compost to topsoil is usual: {cuft / 3 / 27:.1f} yards of compost.")
    if sqft is None:
        try:
            book = getattr(context, "project_plans", None)
            plans = sorted((p for p in (book.plans.values() if book is not None else [])
                            if p.kind == "garden" and p.status != "dropped" and p.beds),
                           key=lambda p: p.created_at or "", reverse=True)
            if plans:
                sqft = sum(b["length_ft"] * b["width_ft"] for b in plans[0].beds)
                where = "your garden plan's"
        except Exception:  # noqa: BLE001 - asked for instead
            log.exception("Compost: the garden plan couldn't be read")
    if not sqft:
        what = mulch or "compost"
        return f"For how many square feet of beds? Like \"{what} for 200 square feet\" or \"for a 20 by 30 garden\"."
    if mulch:
        return _mulch_said(mulch, sqft, where)
    low, high = (sqft * inch / 12 for inch in COMPOST_INCHES)
    return (f"For {where} {sqft:,.0f} square feet, an inch to two a year: about {low:,.0f} to {high:,.0f} cubic feet, "
            f"{low / 27:.1f} to {high / 27:.1f} cubic yards, or {math.ceil(low / BAG_CUFT)} to "
            f"{math.ceil(high / BAG_CUFT)} one-cubic-foot bags. Bought by the yard it's far cheaper than "
            "bags; your own pile of manure, bedding and leaves is free.")


GALLONS_A_CUBIC_FOOT = 7.48
TANK_GALLONS_A_LB = (5, 10)  # aquaponics rule of thumb: a pound of fish at harvest for every 5 to 10 gallons
BED_TO_TANK = (1, 2)  # media grow bed volume to fish tank volume, 1:1 to 2:1


def tank_numbers(words: str) -> str:
    """Pure logic. An aquaponics tank's gallons from its size (feet, its depth in inches when said so: "a 4 by 8 tank
    2 feet deep", "a 4 by 8 by 24 inch tank"), the fish it carries at the rule of thumb (`TANK_GALLONS_A_LB`, a tilapia
    about a pound at harvest), and the grow bed it feeds (`BED_TO_TANK`), for the gallons said or worked out; "a
    gallon" asks the rule; said as rules of thumb (a sweep, 2026-12-02)."""
    said = str(words or "")
    gallons = _number_before(said, r"gal|gallons?")
    if re.search(r"\b(?:per|a|an|each|every) gal(?:lon)?\b", said, re.I) and not re.search(r"\d\s*(?:gal|gallons?)\b",
                                                                                         said, re.I):
        gallons = None  # "how many trout a gallon?" asks the rate, never one gallon's (the review)
    # the depth in its own unit: "24 inch" or "30 inches deep" is inches, never feet (the review)
    size = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*(?:'|ft|foot|feet)?"
                     r"(?:\s*(?:x|by)\s*(\d+(?:\.\d+)?)\s*(?P<u3>\"|in\b|inch\w*|'|ft\b|foot\b|feet\b)?|[^?]*?\b"
                     r"(\d+(?:\.\d+)?)\s*(?P<u4>'|ft|foot|feet|\"|in|inch\w*)\s*deep)", said, re.I)
    head = ""
    if gallons is None and size:
        depth = float(size.group(3) or size.group(5))
        unit = (size.group("u3") or size.group("u4") or "").lower()
        if unit in ('"', "in") or unit.startswith("inch"):
            depth /= 12
        cubic = float(size.group(1)) * float(size.group(2)) * depth
        gallons = cubic * GALLONS_A_CUBIC_FOOT
        head = (f"A {size.group(1)} by {size.group(2)} tank {depth:g} ft deep holds about {gallons:,.0f} gallons "
                f"({cubic:g} cubic feet at 7.48 a cubic foot; fill it to about 90%). ")
    if gallons is None:
        return ("The rule of thumb: about a pound of fish at harvest (about one tilapia) for every 5 to 10 gallons of "
                "tank, and a media grow bed 1 to 2 times the tank's volume. Tell me the tank's gallons, or its size in "
                "feet (\"a 4 by 8 tank 2 feet deep\"), and I'll work out yours.")
    fish = (gallons / TANK_GALLONS_A_LB[1], gallons / TANK_GALLONS_A_LB[0])
    beds = (gallons * BED_TO_TANK[0] / GALLONS_A_CUBIC_FOOT, gallons * BED_TO_TANK[1] / GALLONS_A_CUBIC_FOOT)
    return (head + f"For {gallons:,.0f} gallons of fish tank: about {fish[0]:,.0f} to {fish[1]:,.0f} lb of fish at "
            f"harvest (a pound for every 5 to 10 gallons; that many tilapia at about a pound each, start with the low "
            f"end), and a media grow bed of about {beds[0]:,.0f} to {beds[1]:,.0f} cubic feet (1 to 2 times the tank's "
            "volume; a 12 inch deep bed that's the same in square feet). Tilapia reach about a pound in 6 to 9 months in "
            "75 to 85 F water. Rules of thumb: your plants, your feed and your water tests say whether the system "
            "carries more.")


def fish_pond(context, words: str = "") -> str:
    """The pond surface it takes for the pounds of fish a year his words want, unfed, fed and aerated; an
    aquaponics tank's gallons, fish and grow bed (a tank, a grow bed, a fish kind or gallons named, never a pond or a
    livestock stock tank) are `tank_numbers`."""
    said = str(words or "")
    if re.search(r"\b(?:tanks?|aquaponics?|grow ?beds?|tilapia|trout|catfish|perch|bluegill|gallons?)\b", said, re.I) \
            and not re.search(r"\b(?:pond|stock tank|water trough)\b", said, re.I):  # a stock tank waters livestock
        return tank_numbers(words)
    wanted = _number_before(words, r"lb|lbs|pounds?")

    def size(small: float, big: float) -> str:
        """An acreage or a range of them, never under the least a pond that keeps itself takes."""
        small, big = max(small, MIN_POND_ACRES), max(big, MIN_POND_ACRES)
        said = f"{small:.2f}" + (f" to {big:.2f}" if round(big, 2) != round(small, 2) else "") + " acres"
        return said if big >= 1 else said + f" ({big * ACRE:,.0f} square feet)"

    parts = []
    if wanted:
        for how, (low, high) in POND_LB_AN_ACRE.items():
            parts.append(f"{how} about {size(wanted / high, wanted / low)}")
        head = (f"For {wanted:g} lb of fish to harvest a year: " + "; ".join(parts) + " (a quarter acre at the least "
                "either way).")
    else:
        head = ("A pond gives about 25 to 50 lb of fish an acre to harvest a year unfed (bass and bluegill: it holds "
                "more, but takes only that to stay balanced), about 1,000 fed (catfish), and about 2,000 fed and "
                "aerated. Tell me the pounds a year you want and I'll size it.")
    return (head + " For a pond that keeps itself, 8 ft deep in part so it doesn't "
            "freeze solid or overheat; smaller ponds and tanks need feeding, aeration and filtering (aquaponics). "
            "Check your state's rules for stocking and for digging a pond.")


def _tool(fn):
    """A tool handler around one sum that reads his words."""
    def handler(context, arguments: dict) -> str:
        """Tool: the sum on his words."""
        return fn(context, str(arguments.get("question") or ""))
    return handler


def register_more_sum_actions(registry) -> None:
    """Registers fruit_trees, hives_for_honey (starting bees too), compost_needed (mulch too), fish_pond and
    garden_water: read only, his own words."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, domain, fn, description, phrases in (
            ("fruit_trees", "today", fruit_trees, "How many fruit trees feed his household, and the room they take.",
             ("how many fruit trees", "fruit trees should i plant", "how many apple trees")),
            ("hives_for_honey", "today", hives_for_honey, "How many beehives for the honey he wants.",
             ("how many hives", "how many bees", "bees for honey", "hives for honey")),
            ("compost_needed", "today", compost_needed,
             "How much compost his beds need a year, or straw, wood chips or leaves to mulch them.",
             ("how much compost", "compost do i need", "yards of compost")),
            ("fish_pond", "today", fish_pond, "How big a pond for the fish he wants.",
             ("pond for fish", "fish pond", "how big a pond", "how big of a pond")),
            ("garden_water", "today", garden_water, "How much water his garden needs a week, in gallons.",
             ("how much water does my garden", "water my garden needs", "gallons for my garden"))):
        registry.register(AssistantAction(name=name, domain=domain, description=description, parameters=words,
                                          handler=_tool(fn), prompt_arg="question", trigger_phrases=phrases))


GALLONS_AN_INCH_SQFT = 0.623


def _bed_area(said: str) -> Optional[float]:
    """Pure logic. Square feet from "a 20 by 30 garden", "20 ft by 30 ft", "10 feet x 20 feet", "two 4x8 beds", "3
    beds 4 by 8" (beds counted), or None."""
    found = re.search(r"(\d+(?:\.\d+)?)\s*(?:'|ft|feet|foot)?\s*(?:x|by)\s*(\d+(?:\.\d+)?)", said)
    if not found:
        return None
    area = float(found.group(1)) * float(found.group(2))
    beds = re.search(r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten)\s+(?:\d+\s*(?:x|by)\s*\d+\s+)?(?:raised\s+)?"
                     r"beds\b", said)
    if beds:
        area *= number_in(beds.group(1)) or 1
    return area


def garden_water(context, words: str = "") -> str:
    """For "how much water does my garden need?": an inch a week on the beds his words give or his garden plan's, in
    gallons a week and a day, less the rain he's logged this week."""
    from datetime import date, timedelta

    said = str(words or "").lower()
    sqft = _number_before(said, r"sq\.? ?ft\.?|square feet|square foot|sqft")
    where = "those"
    if sqft is None:
        sqft = _bed_area(said)
    if sqft is None:
        try:
            book = getattr(context, "project_plans", None)
            plans = sorted((p for p in (book.plans.values() if book is not None else [])
                            if p.kind == "garden" and p.status != "dropped" and p.beds),
                           key=lambda p: p.created_at or "", reverse=True)
            if plans:
                sqft = sum(b["length_ft"] * b["width_ft"] for b in plans[0].beds)
                where = "your garden plan's"
        except Exception:  # noqa: BLE001
            log.exception("Garden water: the garden plan couldn't be read")
    if not sqft:
        return ("About an inch of water a week, rain included. Tell me the beds' size (\"a 20 by 30 garden\") or plan "
                "them on the Planner and I'll say it in gallons.")
    week = sqft * GALLONS_AN_INCH_SQFT
    said_out = (f"For {where} {sqft:,.0f} square feet, an inch a week is about {week:,.0f} gallons a week, "
                f"{week / 7:,.0f} a day, rain included; more in heat and wind, and for sandy soil.")
    try:
        from core import rain_catchment

        rain = rain_catchment._rain_30(context, date.today())
        if rain:
            said_out += (f" Your gauge logged {rain:g} inches in the last 30 days (about {rain / 4.3:.1f} a week): "
                         "water only the difference.")
    except Exception:  # noqa: BLE001
        pass
    return said_out + " Push a finger in 1 to 2 inches: water when it's dry there."
