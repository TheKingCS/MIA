"""
core.receivables
==================

Who owes him money (Jarvis brainstorm, round 3: his businesses). "Who owes me?" (`say`) reads his orders
(core/business_book.py) for what's still unpaid: each order's price less the payments taken on it (the workshop
ledger's revenue entries, as `order.pay` records them), never a cancelled one, oldest due date first, the overdue ones
named: a delivered one still unpaid is the one to chase; one past its date but not delivered yet is his to finish,
never called money overdue (its balance is due on delivery, as the Business page reads a due date), and the total.
What's been paid is `business_actions._paid`, the same as the invoice and the Business page: its payments, and a
sale recorded on its build.

How: `owed(orders, paid_of, today)` is pure: it takes the orders and a function giving what's been paid on each, so
the arithmetic is code's and the model only phrases it. An order with no price set isn't counted (there's nothing to
owe yet) and is named so he can price it. A delivered order with money still on it is the one to chase first, so it
says so. Nothing here changes a record; the next step it offers is the invoice draft he already has (draft_invoice).
"Send them a reminder" after it (`chase`, core/follow_on) puts an invoice draft for each delivered order still unpaid
up for his yes, at most three; with nobody to chase it says so. Past the 5th of a month, a rental that paid in the
months before with no rent logged yet this month is named too (core/rent_collected.quiet_this_month; a sweep,
2026-12-01: his tenants' rent is money owed him as much as an order).
"""

from __future__ import annotations

from datetime import date
from typing import Callable, Optional



def owed(orders: list, paid_of: Callable, today: date, customers: Optional[dict] = None) -> dict:
    """Pure logic. {"lines": [{title, customer, left, due, days_late, delivered}], "total", "unpriced": [titles]}:
    every order not cancelled with money still on it, oldest due date first (no due date last)."""
    customers = customers or {}
    lines, unpriced = [], []
    for order in orders:
        if getattr(order, "status", "") == "Cancelled":
            continue
        price = float(getattr(order, "price", 0) or 0)
        if price <= 0:
            if getattr(order, "status", "") != "Delivered":
                unpriced.append(order.title)
            continue
        left = round(price - float(paid_of(order) or 0), 2)
        if left <= 0.005:
            continue
        due = str(getattr(order, "due_date", "") or "")[:10]
        try:
            late = (today - date.fromisoformat(due)).days if due else None
        except ValueError:
            due, late = "", None
        lines.append({"title": order.title, "customer": customers.get(getattr(order, "customer_id", ""), ""),
                      "left": left, "due": due, "days_late": late, "delivered": order.status == "Delivered"})
    lines.sort(key=lambda l: (l["due"] == "", l["due"], l["title"]))
    return {"lines": lines, "total": round(sum(l["left"] for l in lines), 2), "unpriced": unpriced}


def _line(l: dict, money) -> str:
    """Pure logic. One order in words: who, what, how much, and where it stands: delivered and unpaid (with days past
    its due date), not delivered yet past its date, due today, or its due date."""
    who = f"{l['customer']}, " if l["customer"] else ""
    text = f"{who}{l['title']}: {money(l['left'])}"
    late = l["days_late"]
    if l["delivered"]:
        text += f", delivered and {late} day{'s' if late != 1 else ''} past its due date" if late and late > 0 else \
            ", delivered and still unpaid"
    elif late is not None and late > 0:
        text += f", not delivered yet (it was due {l['due']})"
    elif late == 0:
        text += ", due today"
    elif l["due"]:
        text += f", due {l['due']}"
    return text


def to_chase(lines: list) -> list:
    """Pure logic. The orders to ask payment for: delivered with money still on them, longest past due first (an
    undelivered order's balance isn't due until he delivers it)."""
    return sorted((l for l in lines if l["delivered"]), key=lambda l: -(l["days_late"] or 0))


def say(context, today: Optional[date] = None) -> str:
    """For "who owes me?": the total, then each unpaid order oldest due first (a delivered one said as delivered and
    unpaid; one past its date and not delivered yet said as that, never as money overdue), the delivered one longest
    past due named to chase (`to_chase`), orders with no price yet ("and N more" past three), money people owe him
    personally (`_ious`, DEC-0301; said first when no order is owed, sweep 195), and a rental with no rent logged
    yet this month (`_rent_not_in`). Nothing owed at all says no orders or IOUs are open, when IOUs are kept (sweep
    313: it had named orders alone)."""
    from core.business_actions import _paid
    from core.region import money

    today = today or date.today()
    book = getattr(context, "business", None)
    lent = _ious(context)
    if book is None:
        return (lent if lent else "There are no orders here yet.") + _rent_not_in(context, today)
    customers = {c.customer_id: c.name for c in getattr(book, "customers", [])}
    got = owed(list(book.orders), lambda o: _paid(context, o), today, customers)
    fmt = lambda a: money(a, ",.2f")  # noqa: E731
    if not got["lines"] and lent and not got["unpriced"]:
        # people who owe him, first (sweep 195: "Nobody owes you anything" came before "Owed to you: Tom $100")
        return lent + " Nothing's owed on your orders." + _rent_not_in(context, today)
    if not got["lines"]:
        # sweep 313: "who owes me money" said orders alone, as if IOUs weren't kept
        said = ("Nobody owes you anything right now: no open orders or IOUs." if getattr(context, "ious", None)
                is not None else "Nobody owes you anything on your orders right now.")
    else:
        n = len(got["lines"])
        said = (f"{fmt(got['total'])} is owed on {n} order{'s' if n != 1 else ''}: "
                + "; ".join(_line(l, fmt) for l in got["lines"]) + ".")
        chase = to_chase(got["lines"])
        if chase:
            said += f" Chase {chase[0]['title']} first; I can draft its invoice if you'd like."
    if got["unpriced"]:
        more = len(got["unpriced"]) - 3
        said += " No price set yet on " + ", ".join(got["unpriced"][:3]) + (f" and {more} more" if more > 0 else "") + "."
    return said + (" " + lent if lent else "") + _rent_not_in(context, today)


def _ious(context) -> str:
    """Money people owe him personally (core/iou_book, DEC-0301), "" when nobody does."""
    book = getattr(context, "ious", None)
    if book is None or not book.open_ious():
        return ""
    from core import iou_book

    return iou_book.say(book)


def _rent_not_in(context, today: date) -> str:
    """" Rent not logged yet this month from Maple St, which paid in the months before." past the 5th of the month
    (core/rent_collected.quiet_this_month), or ""."""
    if today.day <= 5:
        return ""
    try:
        from core.rent_collected import quiet_this_month

        quiet = quiet_this_month(context, today)
    except Exception:  # noqa: BLE001 - the orders' answer stands
        return ""
    return (f" Rent not logged yet this month from {', '.join(quiet)}, which paid in the months before." if quiet
            else "")


def chase(context, today: Optional[date] = None) -> str:
    """For "send them a reminder" after "who owes me?": an invoice email drafted for each delivered order still unpaid
    (`to_chase`, longest past due first, at most three), each a card waiting for his yes (`order.invoice`: MIA only
    drafts, he presses Send); with nobody to chase, says so (never a reminder made up for someone)."""
    from core.actions import ActionError
    from core.business_actions import _paid

    today = today or date.today()
    book, actions = getattr(context, "business", None), getattr(context, "actions", None)
    if book is None:
        return "There are no orders here yet, so there's nobody to remind."
    customers = {c.customer_id: c.name for c in getattr(book, "customers", [])}
    got = owed(list(book.orders), lambda o: _paid(context, o), today, customers)
    lines = to_chase(got["lines"])
    if not lines:
        if got["lines"]:
            return ("Nobody to remind yet: what's owed is on orders not delivered, due when you deliver them.")
        return "Nobody owes you anything on your orders right now, so there's no one to remind."
    if actions is None:
        return "I can't draft them from here: it's on the Business page, Orders, Email Invoice."
    cards = []
    for line in lines[:3]:
        order = next((o for o in book.orders if o.title == line["title"] and o.status != "Cancelled"), None)
        if order is None:
            continue
        try:
            cards.append(actions.propose(context, "order.invoice", {"order_id": order.order_id}).summary)
        except ActionError as problem:
            cards.append(str(problem))
    more = f" ({len(lines) - 3} more after these)" if len(lines) > 3 else ""
    return ("For your yes, " + "; ".join(cards) + f"{more}. Each waits for Approve; nothing is sent until you press "
            "Send.")

