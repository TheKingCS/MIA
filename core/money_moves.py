"""
core.money_moves
==================

"How do I make more money from the homestead?" answered from his own records (Zac's goal, 2026-12-01: "making money
and producing things"; a live check: the model listed three courses to start). Each line is a lever his records
already show, worked out by the module that keeps it, most money first; nothing is guessed and nothing is sent:

- **Money waiting**: owed on delivered orders (core/also_touches._owed's sum) and quotes out with no answer
  (core/quote_followups.due), each with what it's worth and the next step (an invoice, a follow-up).
- **Customers due to reorder** (core/ready_to_buy.ranked): who, and what they order most.
- **Priced too low** (core/product_pricing.checked): a product under its materials and his time at his rate, and the
  price that covers it.
- **His best work an hour** (core/hourly_earnings.per_job): what pays him most for his hours, to make more of.
- **What to print for stock** (core/shelf_plan.for_shop): what sells and is short on the shelf.

`moves(context)` is the list (each {kind, text, worth}); `say` answers the question, and with nothing in his records
yet says what to log so it can.
"""

from __future__ import annotations

from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


def moves(context, today: Optional[date] = None) -> list[dict]:
    """Every lever his records show, most money first (one that can't be read is left out)."""
    from core.region import money

    today = today or date.today()
    out = []
    book = getattr(context, "business", None)
    if book is not None:
        try:
            from core.business_actions import _paid

            owed = [(o, round(float(o.price or 0) - _paid(context, o), 2)) for o in book.orders
                    if o.status == "Delivered" and float(o.price or 0) > 0]
            owed = [(o, left) for o, left in owed if left > 0]
            if owed:
                total = sum(left for _o, left in owed)
                out.append({"kind": "owed", "worth": total,
                            "text": f"Collect what's owed: {money(total)} on {len(owed)} delivered order"
                                    f"{'s' if len(owed) != 1 else ''} (an invoice email is one press on each)."})
        except Exception:  # noqa: BLE001
            log.exception("Money moves: what's owed couldn't be read")
        try:
            from core import quote_followups

            waiting = [r for r in quote_followups.due(context, today) if r["step"] != "let_go"]
            if waiting:
                total = sum(float(r["quote"].price or 0) for r in waiting)
                out.append({"kind": "quotes", "worth": total,
                            "text": f"Follow up {len(waiting)} quote{'s' if len(waiting) != 1 else ''} worth "
                                    f"{money(total)} with no answer yet (\"follow up on the quote\")."})
        except Exception:  # noqa: BLE001
            log.exception("Money moves: the quotes couldn't be read")
    try:
        from core import ready_to_buy

        ready = ready_to_buy.ranked(context, today)[:3]
        if ready:
            out.append({"kind": "reorder", "worth": 0.0,
                        "text": "Reach out to who's due to buy again: " + "; ".join(
                            f"{r['name']} (usually {r['offer']})" for r in ready) + "."})
    except Exception:  # noqa: BLE001
        log.exception("Money moves: the customers couldn't be read")
    try:
        from core import product_pricing

        low = [r for r in product_pricing.checked(context) if r["gap"] and r["gap"] > 0][:2]
        if low:
            out.append({"kind": "prices", "worth": sum(r["gap"] for r in low),
                        "text": "Raise prices that don't cover your time: " + "; ".join(
                            f"{r['name']} sells at {money(r['price'])}, under the {money(r['floor'])} its materials "
                            f"and hours take" for r in low) + "."})
    except Exception:  # noqa: BLE001
        log.exception("Money moves: the prices couldn't be read")
    try:
        from core import hourly_earnings

        jobs, _unlinked = hourly_earnings.per_job(context)
        if jobs:
            best = jobs[0]
            out.append({"kind": "best", "worth": 0.0,
                        "text": f"Make more of what pays best: {best['name']} made {money(best['per_hour'])} an hour."})
    except Exception:  # noqa: BLE001
        log.exception("Money moves: the hourly earnings couldn't be read")
    try:
        from core import shelf_plan

        short = [r for r in shelf_plan.for_shop(context, today) if r["plates"]][:2]
        if short:
            out.append({"kind": "stock", "worth": 0.0,
                        "text": "Print for stock what's selling: " + "; ".join(
                            f"{r['name']} ({r['sold']} sold in eight weeks, {r['on_hand']} on hand)" for r in short)
                        + "."})
    except Exception:  # noqa: BLE001
        log.exception("Money moves: the shelf couldn't be read")
    return sorted(out, key=lambda m: -m["worth"])


def say(context, today: Optional[date] = None) -> str:
    """For "how do I make more money from the homestead?": the levers his records show, most money first; with none
    yet, what to log so there will be."""
    got = moves(context, today)
    if not got:
        return ("Your records don't show a lever yet. Log your sales against what you made, your hours on each build "
                "and your customers' orders, and set your hourly rate, and I'll show you what pays best, who's due "
                "to buy again and where your prices are too low. To start something new, ask \"what can I print for "
                "the homestead?\" or \"what can I sell at the market?\".")
    return "From your records, most money first: " + " ".join(f"{n}. {m['text']}" for n, m in enumerate(got, 1))
