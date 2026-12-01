"""
core.market_offer
===================

"What can I sell at the farmers market?" from what he has (Zac's goal, 2026-12-01: making money and producing
things; a live sweep: the model offered a sheet of plywood). One list across the apps that each keep part of it,
each from its own records, nothing guessed:

- **Homestead goods on hand** (core/web_craft.goods_section): jams, breads, soaps and the like, the oldest first.
- **Workshop products in stock** (core/product_manager.py): with their prices.
- **Eggs this month** (core/production.made): the dozens collected, said as what's there to sell after his own use.

`say(context)` answers the question; with nothing on hand, it says what would give him something to sell, from what
MIA already knows how to help him make.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


def offer(context, today: Optional[date] = None) -> list[str]:
    """What he has to sell, one line each (one that can't be read is left out)."""
    from core.region import money

    out = []
    try:
        from core.web_craft import goods_section

        goods = [g for g in goods_section(context)["goods"] if g.get("on_hand")]
        if goods:
            out.append("Homestead goods: " + ", ".join(f"{g['on_hand_text']} of {g['name']}" for g in goods[:6]))
    except Exception:  # noqa: BLE001
        log.exception("Market offer: the goods couldn't be read")
    products = getattr(context, "products", None)
    if products is not None:
        try:
            stocked = [p for p in products.all_products() if float(getattr(p, "quantity_in_stock", 0) or 0) > 0]
            if stocked:
                out.append("From the workshop: " + ", ".join(
                    f"{int(p.quantity_in_stock)} {p.name}" + (f" at {money(float(p.base_price))}"
                                                             if getattr(p, "base_price", 0) else "")
                    for p in stocked[:6]))
        except Exception:  # noqa: BLE001
            log.exception("Market offer: the products couldn't be read")
    try:
        from core import production

        eggs = production.made(context, today or date.today())["eggs"]
        if eggs >= 12:
            out.append(f"Eggs: {eggs / 12:.0f} dozen collected this month, less what you keep")
    except Exception:  # noqa: BLE001
        log.exception("Market offer: the eggs couldn't be read")
    return out


def say(context, today: Optional[date] = None) -> str:
    """For "what can I sell at the farmers market?": what he has, from his records; with nothing, what would give
    him something."""
    got = offer(context, today)
    if got:
        return ("What you have to sell, from your records: " + "; ".join(got) + ". For a market day, ask "
                "\"how many should I bring?\" once you've logged a market's sales, and I'll go by what sold.")
    return ("Nothing on hand in your records to sell yet. Eggs from the flock, a batch of something from your kitchen "
            "recipes logged as goods, workshop products in stock, or a print from the catalog (\"what can I print "
            "for the homestead?\") would all show up here once they're logged.")
