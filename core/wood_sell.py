"""
core.wood_sell
================

"What can I make and sell from wood?" from what MIA knows, in code (a stubbed sweep, 2026-12-01: it went to the
model). One answer across the parts that each know some of it, nothing guessed:

- **What already sells** (core/make_next.ranked): his own wood goods (`_WOODEN`, by name) that sold lately, as a count
  in the window, the ones running low first.
- **Builds she can work out** (`BUILDS`, each worked out by core/build_calcs at a common size and priced
  by core/build_cost.priced: his own prices first, then his price book, then typical prices said as typical): a 4 by
  8 raised bed, a 3-bay compost bin, a cold frame, a firewood rack, a picnic table, each with its materials' cost.
- **Small wood goods** (core/goods_starters: the starter recipes' wood goods, with their hours), to add in the
  Workshop and price from his own costs.

How to price ends it: materials plus his hours at his rate, which the Workshop works out once a build is logged.
Read only.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

import re

# a product that's wood by its name (the shop's other goods, eggs or soap, are never in a wood answer)
_WOODEN = re.compile(r"\b(?:wood(?:en)?|cedar|oak|walnut|maple|cherry|pine|board|boards|box|bench|table|shelf|"
                     r"shelves|sign|planter|rack|stool|crate|tray|spoon|bowl|frame|birdhouse|bed)\b", re.I)

# (said as, the calculator, its size)
BUILDS = (
    ("a 4 by 8 raised bed", "raised_bed", (8, 4)),
    ("a 3-bay compost bin", "compost_bin", ()),
    ("a 3 by 6 cold frame", "cold_frame", ()),
    ("an 8 ft firewood rack", "firewood_rack", ()),
    ("an 8 ft picnic table", "picnic_table", ()),
)


def builds_priced(context) -> list[tuple[str, float, bool]]:
    """(said as, its materials' cost, whether all of it is priced) for each of `BUILDS`, his prices first."""
    from core import build_calcs
    from core.build_cost import _stock, priced

    out = []
    for said, calc, size in BUILDS:
        try:
            result = getattr(build_calcs, calc)(*size)
            got = priced(result, _stock(context), getattr(context, "prices", None))
        except Exception:  # noqa: BLE001 - the others still stand
            log.exception("Wood sell: %s couldn't be priced", calc)
            continue
        whole = not [n for n in got["unpriced"] if "soil" not in n.lower()]  # a bed's soil isn't the build's
        out.append((said, float(got["total"]), whole))
    return out


def say(context, today: Optional[date] = None) -> str:
    """For "what can I make and sell from wood?": what already sells of his, the builds people buy with their
    materials' cost, the small wood goods, and how to price them."""
    from core.region import money

    parts = []
    try:
        from core import make_next

        selling = [r for r in make_next.ranked(context, today) if _WOODEN.search(r["name"])][:3]
        if selling:
            parts.append("Your wood goods already selling: " + "; ".join(
                f"{r['name']}, {r['sold']:g} sold in the last {make_next.WINDOW_DAYS} days"
                + (" (running low)" if r.get("low") else "") for r in selling) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Wood sell: the sales couldn't be read")
    rows = builds_priced(context)
    if rows:
        parts.append("Builds I can work out for you, with their materials' cost: " + "; ".join(
            f"{said} about {money(total, ',.0f')}" + ("" if whole else " (some parts unpriced)")
            for said, total, whole in rows) + ".")
    try:
        from core.goods_starters import STARTERS

        small = [s for s in STARTERS if s.get("group") == "Wood goods"]
        if small:
            parts.append("Small wood goods with starter recipes in the Workshop: " + ", ".join(
                f"{s['name'].lower()} (about {s.get('est_hours', 1):g} hours for {s.get('makes', 1)})"
                for s in small) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Wood sell: the starters couldn't be read")
    parts.append("Price each one to cover its materials and your hours at your rate: log a build and the Workshop "
                 "works it out. Ask for one's materials (\"materials for a 4 by 8 raised bed\") for the cut list. "
                 "The materials are at your prices where you've given them, else typical late-2026 ones.")
    return " ".join(parts)


def register_wood_sell_actions(registry) -> None:
    """Registers wood_to_sell (read only)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="wood_to_sell", domain="business",
        description="What he can make and sell from wood: what already sells, builds people buy with their "
                    "materials' cost, and small wood goods with starter recipes.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=lambda c, a: say(c),
        trigger_phrases=("sell from wood", "make and sell from wood", "woodworking projects that sell",
                         "wood projects that sell"),
    ))
