"""
core.ready_to_buy
===================

Ready to buy more (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md step 6): for each customer with two orders or
more, a score from 0 to 100 of how due they are for their next one, with why, and the next offer (what they've
ordered most), all from his own business book.

How it's worked out (`score`, pure logic): their usual gap is the median of the days between their orders. The score
is how far through that gap they are now, peaking at 100 when the gap has just passed, falling to 40 by twice it, and
0 past that (by then they're a regular gone quiet, core/customer_care.py's). An order's day is the day it sold
(core/etsy_orders.sold_on: an Etsy order's sale date, never the day it was brought in). An order still open means they're buying now: 0.
More orders make the gap surer: with two orders the score is held to `TWO_ORDER_CAP`.

`ranked` lists those `READY_FROM` or over, highest first; on the Business page (a customer's "ready to buy" with why)
and by voice ("who's ready to buy again?").
"""

from __future__ import annotations

from collections import Counter
from datetime import date
from statistics import median
from typing import Optional

READY_FROM = 60
TWO_ORDER_CAP = 80


def score(days: list, today: date, still_open: bool = False) -> Optional[dict]:
    """Pure logic. {score, gap, since} for a customer's order dates (see the module docstring); None with fewer than
    two dated orders."""
    days = sorted(d for d in days if d)
    if len(days) < 2:
        return None
    gaps = [(b - a).days for a, b in zip(days, days[1:]) if (b - a).days > 0]
    if not gaps:
        return None
    gap = max(1, round(median(gaps)))
    since = (today - days[-1]).days
    if still_open:
        value = 0
    elif since <= gap:
        value = round(100 * since / gap)
    elif since <= 2 * gap:
        value = round(100 - 60 * (since - gap) / gap)  # still likely, fading toward gone quiet
    else:
        value = 0
    if len(days) == 2:
        value = min(value, TWO_ORDER_CAP)
    return {"score": max(0, value), "gap": gap, "since": since}


def ranked(context, today: Optional[date] = None) -> list[dict]:
    """Customers ready to buy more, highest score first: each {customer_id, name, score, gap, since, orders, offer,
    why}, each order dated by the day it sold (core/etsy_orders.sold_on); [] without the business book."""
    from core.etsy_orders import sold_on

    book = getattr(context, "business", None)
    if book is None:
        return []
    today = today or date.today()
    out = []
    for customer in book.customers:
        orders = [o for o in book.orders if o.customer_id == customer.customer_id and o.status != "Cancelled"]
        still_open = any(o.status in ("Open", "Building", "Ready") for o in orders)
        found = score([sold_on(o) for o in orders], today, still_open)
        if not found or found["score"] < READY_FROM:
            continue
        offer = Counter(o.title for o in orders).most_common(1)[0][0]
        why = (f"{len(orders)} orders, usually about {found['gap']} days apart, and it's been {found['since']} days "
               "since the last")
        out.append({"customer_id": customer.customer_id, "name": customer.name, "orders": len(orders),
                    "offer": offer, "why": why, **found})
    return sorted(out, key=lambda r: (-r["score"], r["name"]))


def say(context, today: Optional[date] = None) -> str:
    """For "who's ready to buy again?": each customer ready, with the score, why and the next offer."""
    ready = ranked(context, today)
    if not ready:
        return "No one looks due for another order yet: each repeat customer is still inside their usual gap, or " \
               "has something open."
    return " ".join(f"{r['name']}, {r['score']} out of 100: {r['why']}. Most often they order {r['offer']}."
                    for r in ready[:5])
