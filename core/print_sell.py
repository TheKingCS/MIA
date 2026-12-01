"""
core.print_sell
=================

"What can I make and sell from my 3D printer?" from what MIA knows (a live sweep, 2026-12-01: the model said the
printer wasn't listed as a product; Zac's goal: making money and producing things). One answer across the parts that
each know some of it, nothing guessed:

- **What already sells** (core/make_next.ranked): his printed products that sold in the last 90 days, the ones
  running low first, with what each keeps an hour of his work.
- **His printed products' prices** (core/print_shop.page): each one's cost and the price that covers it at his margin.
- **What he could add** (core/print_catalog.ITEMS): the catalog parts homesteaders and gardeners buy (`SELLS`, each
  with who buys it), each with its plastic at the catalog's default size (its solid volume, the most it can be:
  infill makes it less) at a typical filament price (`TYPICAL_PER_KG`, said as typical), so a cheap part is plain.

`say(context)` answers; how to go from a part to a priced listing ends it (make it, choose what the file makes on the
Printer page, and the shop prices it).
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

TYPICAL_PER_KG = 20.0  # a 1 kg spool of PLA or PETG, a typical US price late 2026
# the catalog parts that sell, and who buys them
SELLS = {
    "seed-pot": "gardeners, every spring, in sets",
    "label": "gardeners and market growers, by the dozen",
    "egg-rack": "anyone with hens, and egg buyers as a gift",
    "film-clip": "hoop house and cold frame builders, by the bag",
    "dibber": "gardeners, a cheap add-on",
    "winder": "tomato growers, a small gift item",
    "hook": "workshops and barns, in sets",
    "pipe-clip": "anyone running drip or hose lines",
}


def catalog_rows() -> list[dict]:
    """The catalog parts that sell, each with its plastic at the default size: [{id, name, who, grams, plastic}]."""
    from core.print_catalog import BY_ID, build
    from core.print_parts import PLA_G_PER_CM3

    out = []
    for item_id, who in SELLS.items():
        item = BY_ID.get(item_id)
        if item is None:
            continue
        try:
            grams = build(item_id)["volume_cm3"] * PLA_G_PER_CM3
        except Exception:  # noqa: BLE001 - a part that can't be built is left out
            log.exception("Print sell: %s couldn't be built", item_id)
            continue
        out.append({"id": item_id, "name": item.name, "who": who, "grams": round(grams),
                    "plastic": round(grams / 1000 * TYPICAL_PER_KG, 2)})
    return sorted(out, key=lambda r: r["plastic"])


def say(context, today: Optional[date] = None) -> str:
    """For "what can I make and sell from my 3D printer?": what already sells, his products' prices, and the catalog
    parts he could add with their plastic cost; then how a part becomes a priced listing."""
    from core.region import money

    parts = []
    try:
        from core import make_next

        selling = make_next.ranked(context, today)[:3]
        if selling:
            parts.append("Already selling: " + "; ".join(
                f"{r['name']}, about {r['per_month']:g} a month" + (" (running low)" if r.get("low") else "")
                for r in selling) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Print sell: the sales couldn't be read")
    try:
        from core import print_shop

        priced = [r for r in print_shop.page(context)["products"] if r.get("price_text")][:3]
        if priced:
            parts.append("Your printed products: " + "; ".join(
                f"{r['name']} costs {r['cost_text']}, sells at {r['price_text']}" for r in priced) + ".")
    except Exception:  # noqa: BLE001
        log.exception("Print sell: the products couldn't be read")
    rows = catalog_rows()
    if rows:
        parts.append("Parts I can make that homesteaders buy, by plastic a piece (at a typical "
                     f"{money(TYPICAL_PER_KG)} a kilogram spool): " + "; ".join(
                         f"{r['name'].lower()} about {money(r['plastic'])} ({r['who']})" for r in rows[:6]) + ".")
    parts.append("Say \"make me a seed starting pot\" (or any of them) and I'll make the file at your size; print one, "
                 "choose what it makes on the Printer page, and I'll cost it with your own spool and time and give the "
                 "price that covers it.")
    return " ".join(parts)

