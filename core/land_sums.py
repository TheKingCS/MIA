"""
core.land_sums
================

The land's everyday sums and rules of thumb, in code (a land and field sweep, 2026-12-02: each went to the model):

- **Mulch** (`mulch`): a cubic yard covers about 324 sq ft an inch deep (108 at 3 in), a 2 cu ft bag about 8 sq ft
  at 3 in; for the area his words give (length by width, or square feet), the yards and bags at the depth said (3 in
  unless said).
- **Seed by the acre** (`seed_rate`): a lawn's (by grass) and a pasture's, new and overseeded.
- **Fertilizer** (`fertilizer_rate`): the soil test first; the usual figures until then (lime is
  core/land_rules').
- **Hay** (`hay_acre`): an acre's tons a cutting, small squares and round bales, for the acres said, and what it's
  worth at typical prices.
- **Clearing an acre** and **land's price** (`clearing_cost`, `land_price`): typical late-2026 US figures.

`land_sum(context, words)` answers whichever his words ask, None for none. Money through core.buying_prices' `_m`
and `_where` (his currency in the US, US dollars written as such elsewhere). Usual extension figures, said as such.
Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

ACRE = 43_560
YARD_SQFT_AN_INCH = 324  # a cubic yard spread an inch deep
BAG_CUFT = 2.0  # a bag of mulch


def _area(said: str) -> Optional[float]:
    """Pure logic. The square feet his words give: "10 by 20" (times the beds counted: "12 beds 4x8"), "200 square
    feet", or acres; None for none."""
    size = re.search(r"\b(\d{1,4}(?:\.\d+)?)\s*(?:ft|feet|foot|')?\s*(?:x|by)\s*(\d{1,4}(?:\.\d+)?)(?!\d)", said, re.I)
    if size:
        beds = re.search(r"\b(\d{1,3})\s+(?:raised |garden )?beds\b", said, re.I)  # "12 beds 4x8" is 12 of them
        return float(size.group(1)) * float(size.group(2)) * (int(beds.group(1)) if beds else 1)
    sqft = re.search(r"\b(\d[\d,]*(?:\.\d+)?)\s*(?:square (?:feet|foot)|sq\.? ?ft|sqft)\b", said, re.I)
    if sqft:
        return float(sqft.group(1).replace(",", ""))
    acres = re.search(r"\b(\d{1,4}(?:\.\d+)?)\s*acres?\b", said, re.I)
    return float(acres.group(1)) * ACRE if acres else None


def _inches(said: str, default: float) -> float:
    """Pure logic. The depth in inches his words give, else `default`."""
    found = re.search(r"\b(\d{1,2}(?:\.\d+)?)\s*(?:inches|inch|in\b|\")\s*(?:deep|thick|of)?", said, re.I)
    return float(found.group(1)) if found and 0 < float(found.group(1)) <= 36 else default


def mulch(words: str) -> str:
    """Pure logic. A yard's and a bag's cover, and for the area said the yards and bags at the depth said (3 in)."""
    said = str(words or "")
    depth = _inches(said, 3.0)
    yard = YARD_SQFT_AN_INCH / depth
    bag = BAG_CUFT * 12 / depth
    rule = (f"A cubic yard of mulch covers about {yard:,.0f} sq ft {depth:g} inches deep ({YARD_SQFT_AN_INCH} an inch "
            f"deep), and a 2 cu ft bag about {bag:.0f} sq ft; 13.5 bags make a yard, and bulk is usually far cheaper "
            "past a yard or so. Keep it a few inches back from stems and trunks.")
    area = _area(said)
    if not area or area > 5 * ACRE:
        return rule + " Tell me the beds' size, like \"a 10 by 20 bed\", and I'll work out yours."
    return (f"For {area:,.0f} sq ft at {depth:g} inches: about {area / yard:.1f} cubic yards, or {math.ceil(area / bag)} "
            "bags of 2 cu ft. " + rule)


SEED = (("tall fescue", 6, 8), ("Kentucky bluegrass", 2, 3), ("perennial ryegrass", 5, 7), ("bermuda (hulled)", 1, 2))


def seed_rate(words: str) -> str:
    """Pure logic. A lawn's seed by its grass (lb a 1,000 sq ft and an acre, half to overseed) and a pasture mix's, for
    the area said when given."""
    said = str(words or "")
    rows = "; ".join(f"{name} {low} to {high} lb a 1,000 sq ft ({low * 43.56:.0f} to {high * 43.56:.0f} lb an acre)"
                     for name, low, high in SEED)
    out = (f"Lawn seed, new: {rows}; overseeding an old lawn, about half. A pasture mix: about 15 to 25 lb an acre "
           "drilled, 25 to 35 broadcast, in early fall or early spring, pressed into firm soil.")
    area = _area(said)
    if area and re.search(r"\b(?:lawn|yard|grass)\b", said, re.I) and not re.search(r"\bpasture\b", said, re.I):
        out = (f"For {area:,.0f} sq ft of tall fescue: about {area / 1000 * 6:,.0f} to {area / 1000 * 8:,.0f} lb new, "
               "half that to overseed. " + out)
    when = "Sow cool-season grass in early fall (the best) or early spring; warm-season in late spring."
    if re.search(r"\bwhen\b", said, re.I):
        return when + " " + out  # "when should I overseed?" is the season first
    return out + " " + when


def fertilizer_rate(words: str) -> str:
    """Pure logic. Fertilizer by the soil test and the crop, with the usual figures."""
    return ("Fertilizer goes by a soil test and what you grow. The usual: a lawn about 1 lb of nitrogen a 1,000 sq ft "
            "a feeding (about 43 lb an acre), 2 to 4 feedings a year; a vegetable garden about 2 to 3 lb of 10-10-10 a "
            "100 sq ft before planting; a hay field replaces what each ton takes out, about 45 lb of nitrogen (grass "
            "hay), 12 of phosphate and 50 of potash. Manure and compost count toward it. Read the bag: 10-10-10 is 10% "
            "each of nitrogen, phosphate and potash, so a 50 lb bag holds 5 lb of each.")


HAY_TONS_A_CUTTING = (1.0, 2.0)  # a cutting's usual, the first the biggest (the review)
SMALL_BALE_LB, ROUND_BALE_LB = 50, 900
HAY_PRICE = {"small square bale": (5, 9), "round bale": (45, 85)}  # late 2026, at the barn


def hay_acre(context, words: str) -> str:
    """An acre's hay a cutting (`HAY_TONS_A_CUTTING`) in small squares and rounds, for the acres said, and its worth
    at typical prices (`HAY_PRICE`) when his words ask worth, price or money."""
    from core.buying_prices import _m, _where

    said = str(words or "")
    acres = re.search(r"\b(\d{1,4}(?:\.\d+)?)\s*acres?\b", said, re.I)
    many = float(acres.group(1)) if acres else 1.0
    low, high = (t * 2000 * many for t in HAY_TONS_A_CUTTING)
    where = f"{many:g} acre{'' if many == 1 else 's'}" if acres else "an acre"
    out = (f"{where[0].upper()}{where[1:]} of decent grass hay makes about {HAY_TONS_A_CUTTING[0] * many:g} to "
           f"{HAY_TONS_A_CUTTING[1] * many:g} tons a cutting: about {low / SMALL_BALE_LB:,.0f} to "
           f"{high / SMALL_BALE_LB:,.0f} small square bales, or {low / ROUND_BALE_LB:,.0f} to "
           f"{high / ROUND_BALE_LB:,.0f} round bales (4 by 5 ft). Most fields get 2 to 4 cuttings a year, the first the "
           "biggest.")
    if re.search(r"\b(?:worth|price|sell|money|make|value|earn)\b", said, re.I):
        small, rounds = HAY_PRICE["small square bale"], HAY_PRICE["round bale"]
        out += (f" At about {_m(context, small[0])} to {_m(context, small[1])} a small square ({_where(context)}), a "
                f"cutting sold in small squares is worth about {_m(context, low / SMALL_BALE_LB * small[0])} to "
                f"{_m(context, high / SMALL_BALE_LB * small[1])}; at {_m(context, rounds[0])} to {_m(context, rounds[1])} "
                f"a round, about {_m(context, low / ROUND_BALE_LB * rounds[0])} to "
                f"{_m(context, high / ROUND_BALE_LB * rounds[1])}; before fuel, twine, fertilizer and your time, or "
                "custom baling for a share.")
    return out


CLEARING_ACRE = (("light brush and small trees", 1500, 3000), ("wooded, with stumps pulled", 3000, 6500),
                 ("forestry mulching, stumps left", 1000, 3500))


def clearing_cost(context, words: str = "") -> str:
    """What clearing an acre usually costs by the ground (`CLEARING_ACRE`), and doing it yourself."""
    from core.buying_prices import _m, _where

    rows = "; ".join(f"{what} about {_m(context, low)} to {_m(context, high)}" for what, low, high in CLEARING_ACRE)
    return (f"Clearing an acre, hired ({_where(context)}): {rows}. The timber can pay part of it when it's worth "
            "selling (ask a forester before the dozer). Yourself: a rented skid steer with a mulching head or a grapple, "
            "and burning only with your county's permit.")


def land_price(context, words: str = "") -> str:
    """What land usually costs an acre, roughly, by its kind, said as varying most by place."""
    from core.buying_prices import _m

    return (f"US farmland averaged roughly {_m(context, 4000)} to {_m(context, 4500)} an acre in 2025 (USDA's survey): "
            f"cropland more, about {_m(context, 5500)} to {_m(context, 6000)}, pasture about half the average. Wooded "
            f"and recreational land runs from about {_m(context, 2000)} to well over {_m(context, 10000)} an acre, and "
            "small parcels near towns cost far more an acre than big ones far out. Your county's recent sales and "
            "the assessor's records say what land goes for where you'd buy; water, road frontage, a perc test and the "
            "zoning change the price most.")


def land_sum(context, words: str = "") -> Optional[str]:
    """The answer his words ask (see the module's opening), None for none: seed only for grass or pasture (never a
    vegetable's, clover's or wildflowers'), hay only by the acre, field or cutting (never what an animal eats or a
    bale's price), land's price only as land asked about (never landing a job, or fencing or tilling it: the review)."""
    said = str(words or "")
    if re.search(r"\bmulch\b", said, re.I) and not re.search(r"\bstraw\b", said, re.I):
        return mulch(said)
    if not re.search(r"\b(?:tomato\w*|corn|beans?|vegetables?|veggies?|flowers?|wildflowers?|clover|alfalfa|wheat|"
                     r"oats|garden)\b", said, re.I) and (re.search(r"\b(?:grass|lawn|yard|pasture|fescue|rye ?grass|"
                                                                    r"bluegrass|bermuda)\b[^?]*\bseed\b|\bseed\b[^?]*\b(?:"
                                                                    r"grass|lawn|yard|pasture)\b|\boverseed\w*\b",
                                                                    said, re.I)
                                                          or re.search(r"\bseed\b[^?]*\b(?:per|an?|each|for \d+(?:\.\d+)?)"
                                                                       r"\s+(?:acres?|1,?000)\b", said, re.I)):
        return seed_rate(said)
    if re.search(r"\bfertili[sz]\w*\b", said, re.I):
        return fertilizer_rate(said)
    if (re.search(r"\bhay\b", said, re.I) or re.search(r"\bbales?\b[^?]*\b(?:per|an?|from)\s+(?:\d+(?:\.\d+)?\s+)?"
                                                        r"acres?\b", said, re.I)) and re.search(
            r"\b(?:acres?|fields?|cuttings?|per acre|an acre)\b", said, re.I) and not re.search(
            r"\b(?:eat|eats|feed|need for|cows?|horses?|goats?|sheep|cattle|steers?|a bale cost)\b", said, re.I):
        return hay_acre(context, said)
    if re.search(r"\bclear\w*\b[^?]*\bacres?\b|\bland ?clearing\b", said, re.I):
        return clearing_cost(context, said)
    if re.search(r"\b(?:land|acreage|farmland|pasture ?land)\b(?! a\b)", said, re.I) and re.search(
            r"\b(?:cost|costs|price|prices|worth|go for|going for|going rate)\b", said, re.I) and not re.search(
            r"\bto land\b|\b(?:fenc\w*|till\w*|plow\w*|clear\w*|mow\w*|survey\w*|seed\w*|lime|fertili\w*|tax\w*|"
            r"rent\w*|lease\w*|insur\w*)\b", said, re.I):
        return land_price(context, said)
    return None


def register_land_sum_actions(registry) -> None:
    """Registers land_sum (the Knowledge app's, beside core/land_rules' land_rule): read only."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="land_sum", domain="project_plans",
        description="The land's sums: mulch, seed and fertilizer by the acre, hay an acre "
                    "and its worth, clearing an acre, land's price.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=lambda c, a: land_sum(c, str(a.get("question") or "")) or (
            "Which one? I know mulch, seed and fertilizer by the acre, hay an acre, "
            "clearing an acre and land's price."),
        prompt_arg="question", trigger_phrases=("how much mulch", "seed per acre", "fertilizer per acre", "bales per acre")))
