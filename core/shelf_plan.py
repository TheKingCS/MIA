"""
core.shelf_plan
=================

Sales teach the shelf (docs/future/JARVIS_BRAINSTORM.md round 20): how many of each printed product to keep ready,
from what actually sold, so "print for stock" prints what sells (core/goods.demand does the same for market days).

How it's worked out (`plan`, pure logic): the pieces of each printed recipe sold on orders (Etsy's and his own, not
cancelled) in the last `WINDOW_DAYS` (by the day each sold, core/etsy_orders.sold_on, never the day it was brought
in), as a weekly rate; enough for `COVER_WEEKS` at that rate is the shelf to keep,
rounded up; less what's on hand (its product's stock) is what to print, in whole prints (a print makes `makes`
pieces). An order's quantity for a printed recipe is its prints (core/print_queue.py), so its pieces are quantity ×
makes. A product with no sales in the window isn't suggested: nothing teaches it yet.

`for_shop(context)` lists each printed product with sales: {recipe_id, name, sold, weekly, keep, on_hand, pieces,
plates}; on the Printer page's shop (a product's "keep N on the shelf", with Print For Stock for what's short, the
action printqueue.recipe) and by voice ("what should I print for stock?").
"""

from __future__ import annotations

import math
from datetime import date, timedelta
from typing import Optional

WINDOW_DAYS = 56
COVER_WEEKS = 2


def plan(sold: float, on_hand: float, makes: float) -> dict:
    """Pure logic. From pieces sold in the window and pieces on hand: {weekly, keep, pieces, plates}."""
    weekly = sold / (WINDOW_DAYS / 7)
    keep = math.ceil(weekly * COVER_WEEKS) if sold > 0 else 0
    short = max(0, keep - int(on_hand or 0))
    plates = math.ceil(short / max(1.0, float(makes or 1))) if short else 0
    return {"weekly": round(weekly, 1), "keep": keep, "pieces": short, "plates": plates}


def for_shop(context, today: Optional[date] = None) -> list[dict]:
    """Each printed product that sold in the window (by the day each order sold, core/etsy_orders.sold_on), with its
    shelf (see the module docstring), the most short first; [] without the business book or printed recipes."""
    from core.etsy_orders import sold_on
    from core.print_queue import recipes_printed

    book = getattr(context, "business", None)
    if book is None:
        return []
    today = today or date.today()
    since = today - timedelta(days=WINDOW_DAYS)
    products = getattr(context, "products", None)
    out = []
    for recipe in recipes_printed(context):
        makes = float(recipe.makes or 1)
        sold = sum(float(o.quantity or 0) * makes for o in book.orders
                   if o.recipe_id == recipe.recipe_id and o.status != "Cancelled" and (sold_on(o) or date.min) >= since)
        if sold <= 0:
            continue
        product = products.get_product(recipe.product_id) if products is not None and recipe.product_id else None
        on_hand = float(getattr(product, "quantity_in_stock", 0) or 0)
        out.append({"recipe_id": recipe.recipe_id, "name": recipe.name, "sold": round(sold),
                    "on_hand": int(on_hand), **plan(sold, on_hand, makes)})
    return sorted(out, key=lambda r: (-r["pieces"], r["name"]))


def say(context, today: Optional[date] = None) -> str:
    """For "what should I print for stock?": what's short of its shelf, and what's covered."""
    rows = for_shop(context, today)
    if not rows:
        return "Nothing printed has sold in the last eight weeks, so there's nothing to go on for the shelf yet."
    short = [r for r in rows if r["plates"]]
    parts = [f"{r['name']}: {r['sold']} sold in eight weeks, keep {r['keep']}, you have {r['on_hand']}, so print "
             f"{r['plates']} ({r['pieces']} pieces)" for r in short]
    covered = [r["name"] for r in rows if not r["plates"]]
    said = ("For the shelf, " + "; ".join(parts) + ".") if parts else "The shelf is covered for the next two weeks."
    if covered and parts:
        said += " Covered: " + ", ".join(covered) + "."
    if short:
        said += " Print For Stock is beside each on the Printer page's shop, or ask me to queue them."
    return said
