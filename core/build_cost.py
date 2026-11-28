"""
core.build_cost
=================

What a build's materials cost, by phase (the house plan, step 2: docs/future/HOUSE_BUILD_AND_SAVINGS_PLAN.md; Zac,
2026-11-28: "be able to generate costs"). From a calculator's material list (core/build_calcs), each item priced:

1. his own price first, the Workshop's materials' `unit_cost` (core/plan_library._match, as core/plan_price does);
2. else a typical price from `TYPICAL` (US big-box and lumber-yard prices, `PRICES_AS_OF`), said as an estimate:
   prices move with the market and the region, so it's never a quote;
3. else named as unpriced, never guessed.

The total is broken down by phase (`PHASES`: foundation, framing, roof, outside, insulation, inside), with a
contingency (`CONTINGENCY`), and says what isn't in it: permits and fees (his to fill in), labor unless he gives his
hours and rate, and the mechanical trades. `say_house(context, words)` is "what would a 24 by 32 house cost to
build?". Read only.
"""

from __future__ import annotations

import math
import re
from typing import Optional

PRICES_AS_OF = "late 2026"
CONTINGENCY = 0.10
# dollars a linear foot of framing lumber, by size (pressure-treated about a third more)
LUMBER_PER_FT = {"2x4": 0.55, "2x6": 0.85, "2x8": 1.15, "2x10": 1.55, "2x12": 2.00}
PT_FACTOR = 1.35
# (pattern on the item's name, price each unit as the list counts it)
TYPICAL = (
    (r"^concrete\b", 165.0), (r"compactible gravel", 45.0), (r"#4 rebar", 14.0), (r"rebar chairs", 0.5),
    (r"form stakes", 1.5), (r"concrete block", 2.5), (r"type s mortar", 14.0), (r"6-mil poly", 60.0),
    (r"10-mil vapor", 110.0), (r"anchor bolts", 2.5), (r"sill seal", 12.0), (r"2 in rigid foam", 45.0),
    (r"1 in rigid foam", 35.0), (r"roof trusses", None), (r"hurricane ties", 1.2), (r"h-clips", 0.15),
    (r"joist hangers", 1.75), (r"7/16 in (?:roof|wall) sheathing|sheathing \(7/16", 16.0),
    (r"1/2 in roof sheathing", 20.0), (r"3/4 in tongue-and-groove subfloor", 40.0), (r"t1-11 siding", 50.0),
    (r"construction adhesive", 6.0), (r"16d framing nails|8d nails|8d galvanized", 3.0),
    (r"header spacers", 2.0), (r"synthetic underlayment", 130.0), (r"ice and water shield", 120.0),
    (r"architectural shingles", 40.0), (r"starter strip", 45.0), (r"ridge cap", 60.0), (r"ridge vent", 3.0),
    (r"drip edge", 10.0), (r"roofing nails", 3.0), (r"fascia", 20.0), (r"soffit", 3.0),
    (r"house wrap", 170.0), (r"flashing tape", 25.0), (r"^siding", 250.0), (r"exterior doors", 350.0),
    (r"^windows", 350.0), (r"interior doors", 120.0), (r"interior stairs", 400.0),
    (r"r-13 batts", 0.6), (r"r-19 batts", 0.8), (r"r-20 batts", 0.85), (r"r-30 batts", 1.1), (r"r-38 batts", 1.3),
    (r"blown-in attic insulation", 15.0), (r"5/8 in drywall", 24.0), (r"1/2 in drywall", 20.0),
    (r"joint compound", 20.0), (r"drywall tape", 5.0), (r"corner bead", 4.0), (r"drywall screws", 8.0),
)
TRUSS_PER_FT_OF_SPAN = 7.0
PHASES = (  # (phase, pattern on the item's name), the first that fits
    ("foundation", r"pressure-treated|concrete|gravel|rebar|form|stakes|block|mortar|vapor|poly|anchor|sill|2 in rigid foam"),
    ("roof", r"truss|shingle|underlayment|ice and water|drip edge|roofing|ridge|h-clips|roof sheathing|fascia|soffit"
             r"|hurricane"),
    ("outside", r"house wrap|siding|1 in rigid foam|flashing|windows|exterior doors|wall sheathing"),
    ("insulation", r"batts|blown-in"),
    ("inside", r"drywall|joint compound|corner bead|interior doors"),
    ("framing", r"."),
)


def typical_price(name: str, unit: str = "") -> Optional[float]:
    """Pure logic. A typical price for one of what the list counts (a board, a sheet, a bag, a sq ft), or None."""
    text = (name or "").lower()
    lumber = re.search(r"\b(2x(?:4|6|8|10|12)) x (\d+) ft\b", text)
    if lumber and lumber.group(1) in LUMBER_PER_FT:
        each = LUMBER_PER_FT[lumber.group(1)] * int(lumber.group(2))
        return round(each * (PT_FACTOR if "pressure-treated" in text else 1), 2)
    truss = re.search(r"roof trusses.*?(\d+(?:\.\d+)?) ft span", text)
    if truss:
        return round(float(truss.group(1)) * TRUSS_PER_FT_OF_SPAN, 2)
    return next((price for pattern, price in TYPICAL if price is not None and re.search(pattern, text)), None)


def phase_of(name: str) -> str:
    """Pure logic. The phase an item belongs to."""
    text = (name or "").lower()
    return next(phase for phase, pattern in PHASES if re.search(pattern, text))


def priced(result, stock: list) -> dict:
    """A material list priced: {lines: [{name, qty, unit, cost, how}], by_phase, mine, typical, unpriced, total}, `how`
    being "yours", "typical" or "" (none)."""
    from core.plan_library import _match

    lines, by_phase, mine, typical, unpriced = [], {}, 0, 0, []
    for item in result.items:
        qty = float(item.qty or 0)
        if not qty:
            continue
        match = _match(item.name, stock) if stock else None
        if match is not None and getattr(match, "unit_cost", 0):
            cost, how = qty * float(match.unit_cost), "yours"
            mine += 1
        else:
            each = typical_price(item.name, item.unit)
            cost, how = (qty * each, "typical") if each is not None else (None, "")
            if each is None:
                unpriced.append(item.name)
            else:
                typical += 1
        if cost is not None:
            phase = phase_of(item.name)
            by_phase[phase] = by_phase.get(phase, 0.0) + cost
        lines.append({"name": item.name, "qty": qty, "unit": item.unit, "cost": None if cost is None else round(cost, 2),
                      "how": how})
    total = sum(by_phase.values())
    return {"lines": lines, "by_phase": {k: round(v, 2) for k, v in by_phase.items()}, "mine": mine, "typical": typical,
            "unpriced": unpriced, "total": round(total, 2)}


def say(context, result) -> str:
    """A material list's cost in words: the total and its contingency, by phase, how it was priced, and what isn't in
    it."""
    from core.region import money

    stock = list(getattr(getattr(context, "materials", None), "all_materials", lambda: [])())
    found = priced(result, stock)
    order = ("foundation", "framing", "roof", "outside", "insulation", "inside")
    phases = "; ".join(f"{p} {money(found['by_phase'][p])}" for p in order if found["by_phase"].get(p))
    extra = found["total"] * CONTINGENCY
    said = (f"Materials for the {result.title}: about {money(found['total'])}, and {money(found['total'] + extra)} with "
            f"a {int(CONTINGENCY * 100)}% contingency. By phase: {phases}.")
    how = []
    if found["mine"]:
        how.append(f"{found['mine']} item{'s' if found['mine'] != 1 else ''} at your own prices")
    if found["typical"]:
        how.append(f"{found['typical']} at typical {PRICES_AS_OF} prices, which vary by region and market")
    if how:
        said += " Priced: " + ", ".join(how) + "."
    if found["unpriced"]:
        said += " No price for: " + ", ".join(found["unpriced"][:5]) + "."
    said += (" Not in it: permits and fees, labor, plumbing, electrical, heating and cooling, and finishes. It's an "
             "estimate to plan and save toward, never a quote.")
    return said


_HOUSE_COST = re.compile(r"^\s*(?:hey mia,? )?(?:how much (?:would|will|does|did) (?:it )?(?:cost (?:me )?to build |a |an )|what "
                         r"(?:would|will|does) (?:it )?(?:cost (?:me )?to build |a |an )|(?:the )?cost (?:of|to build) )"
                         r"(?:an? )?(?P<size>\d+(?:\.\d+)?\s*(?:'|ft|feet|foot)?\s*(?:by|x)\s*\d+(?:\.\d+)?)\s*(?:'|ft|feet|"
                         r"foot)?\s*(?P<rest>(?:[\w-]+ ){0,4}?)(?:house|home|cabin)(?P<tail>[\w ,-]*?)(?: cost(?: to build)?)?"
                         r"\s*[?.!]*\s*$", re.I)


def say_house(context, words: str) -> Optional[str]:
    """For "what would a 24 by 32 house cost to build?": the house calculator at that size (and his words' stories,
    foundation, roof and climate zone), priced; None when the words aren't that."""
    from core import build_calcs
    from core.assistant_plan_actions import sizes_for

    found = _HOUSE_COST.match(words or "")
    if not found:
        return None
    sizes = {k: v for k, v in sizes_for("house", {"structure": words, "size": found.group("size")}).items()
             if v is not None}
    if not sizes.get("width_ft") or not sizes.get("length_ft"):
        return None
    if not (12 <= sizes["width_ft"] <= 60 and 12 <= sizes["length_ft"] <= 120):
        return None  # a size no house this calculator works out
    return say(context, build_calcs.house(**sizes))
