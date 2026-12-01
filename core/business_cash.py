"""
core.business_cash
====================

The business's money watched (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md step 5): three checks over his
workshop ledger (core/ledger_manager.py) and business book (core/business_book.py), each judged against his own
history, never a fixed number from somewhere else. They're offered through the daily check `unusual`
(core/unusual.findings), each once in its own period, and said on the Business page and by voice ("how's the
business money?").

- **A charge out of pattern** (`odd_charges`): a business expense in the last week at least `ODD_TIMES` its
  category's usual charge (the median of that category's earlier charges, at least `ODD_HISTORY` of them) and at
  least `ODD_MARGIN` over it. Once for each charge.
- **A payment late** (`late_payments`): a delivered order with money still owed on it, delivered at least
  `LATE_DAYS` ago (from the day core/customer_care.py first saw it delivered; its due date when that's later; an
  order delivered before that first look counts from its due date alone, or not at all). Never an Etsy order: Etsy
  took its payment. Once a week for each order, while it's owed.
- **A month heading short** (`month_short`): from the `SHORT_FROM_DAY`th of the month on, what's come in so far, at
  the month's pace, would finish below `SHORT_SHARE` of a usual month (the average of the last three full months that
  had revenue, at least two of them). Once a month.

Each finding is {kind, title, text, key}, like core/unusual.py's.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from statistics import median

from core.logger import get_logger

log = get_logger(__name__)

ODD_TIMES = 3.0
ODD_HISTORY = 4
ODD_MARGIN = 25.0
ODD_WITHIN_DAYS = 7
LATE_DAYS = 14
SHORT_FROM_DAY = 10
SHORT_SHARE = 0.6
SHORT_MONTHS = 3


def _day(text: str):
    """A record's YYYY-MM-DD as a date, or None."""
    try:
        return date.fromisoformat(str(text or "")[:10])
    except ValueError:
        return None


def odd_charges(expenses: list, today: date) -> list[dict]:
    """Pure logic. Expenses of the last `ODD_WITHIN_DAYS` far past their category's usual charge: each {entry,
    usual}, the largest first. `expenses` are ledger ExpenseEntry records; one with no category is compared with
    the others that have none."""
    out = []
    for entry in expenses:
        when = _day(entry.date)
        if when is None or not (today - timedelta(days=ODD_WITHIN_DAYS) <= when <= today):
            continue
        earlier = [float(e.amount or 0) for e in expenses if (e.category or "") == (entry.category or "")
                   and e is not entry
                   and (_day(e.date) or today) < when and float(e.amount or 0) > 0]
        if len(earlier) < ODD_HISTORY:
            continue
        usual = median(earlier)
        amount = float(entry.amount or 0)
        if amount >= usual * ODD_TIMES and amount - usual >= ODD_MARGIN:
            out.append({"entry": entry, "usual": round(usual, 2)})
    return sorted(out, key=lambda f: -float(f["entry"].amount or 0))


def late_payments(context, today: date) -> list[dict]:
    """Delivered orders with money still owed, delivered `LATE_DAYS` ago or more (see the module docstring): each
    {order, owed, days}, the longest first."""
    from core import customer_care, etsy_orders
    from core.business_actions import _paid

    book = getattr(context, "business", None)
    if book is None:
        return []
    delivered = customer_care._kept(context)["delivered"]
    out = []
    for order in book.orders:
        if order.status != "Delivered" or float(order.price or 0) <= 0 or etsy_orders.is_etsy(order):
            continue  # Etsy took an Etsy order's payment: nothing is owed to him on it
        owed = round(float(order.price) - _paid(context, order), 2)
        if owed <= 0:
            continue
        since = _day(delivered.get(order.order_id, ""))
        due = _day(order.due_date)
        start = max(d for d in (since, due) if d) if (since or due) else None
        if start is None or (today - start).days < LATE_DAYS:
            continue
        out.append({"order": order, "owed": owed, "days": (today - start).days})
    return sorted(out, key=lambda f: -f["days"])


def month_short(revenue: list, today: date):
    """Pure logic. {so_far, pace, usual} when this month's revenue is heading below `SHORT_SHARE` of a usual month
    (see the module docstring); None otherwise. `revenue` are ledger RevenueEntry records."""
    from core.unusual import _month_bounds

    if today.day < SHORT_FROM_DAY:
        return None
    months = []
    for back in range(1, SHORT_MONTHS + 1):
        start, end = _month_bounds(today, back)
        total = sum(float(r.amount or 0) for r in revenue if (d := _day(r.date)) and start <= d <= end)
        if total > 0:
            months.append(total)
    if len(months) < 2:
        return None
    usual = sum(months) / len(months)
    start, _end = _month_bounds(today, 0)
    so_far = sum(float(r.amount or 0) for r in revenue if (d := _day(r.date)) and start <= d <= today)
    pace = so_far / today.day * calendar.monthrange(today.year, today.month)[1]
    if pace >= usual * SHORT_SHARE:
        return None
    return {"so_far": round(so_far, 2), "pace": round(pace, 2), "usual": round(usual, 2)}


def findings(context, today: date) -> list[dict]:
    """Every business money finding today, as core/unusual.py's: {kind, title, text, key} (a charge with no category
    said as "Other"); a record that can't be read leaves its check out."""
    from core.region import money

    out = []
    ledger = getattr(context, "ledger", None)
    if ledger is not None:
        try:
            for f in odd_charges(ledger.all_expenses(), today):
                e = f["entry"]
                kind = e.category or "Other"
                what = e.description or kind
                out.append({"kind": "business_charge", "title": f"A {kind.lower()} charge out of pattern",
                            "text": (f"The business paid {money(float(e.amount))} for {what} on "
                                     f"{_day(e.date).strftime('%B')} {_day(e.date).day}; a usual "
                                     f"{kind.lower()} charge is about {money(f['usual'])}. Worth a look that "
                                     "it's right."),
                            "key": f"business-charge-{e.entry_id}"})
        except Exception:  # noqa: BLE001 - the ledger that can't be read never stops the rest
            log.exception("Business cash: the expenses couldn't be read")
        try:
            short = month_short(ledger.all_revenue(), today)
            if short:
                out.append({"kind": "business_month", "title": "The business month heading short",
                            "text": (f"The business has taken in {money(short['so_far'])} so far this month; at this "
                                     f"pace that's about {money(short['pace'])} by the end, against a usual "
                                     f"{money(short['usual'])}. Quotes waiting on an answer or quiet regulars may be "
                                     "worth a nudge."),
                            "key": f"business-month-{today:%Y-%m}"})
        except Exception:  # noqa: BLE001
            log.exception("Business cash: the revenue couldn't be read")
    try:
        names = {c.customer_id: c.name for c in getattr(context.business, "customers", [])} \
            if getattr(context, "business", None) is not None else {}
        year, week, _ = today.isocalendar()
        for f in late_payments(context, today):
            o = f["order"]
            who = names.get(o.customer_id, "")
            out.append({"kind": "business_late", "title": f"{o.title}: still owed",
                        "text": (f"{money(f['owed'])} is still owed on {o.title}" + (f" from {who}" if who else "")
                                 + f", delivered {f['days']} days ago. An invoice email is one press on the order."),
                        "key": f"business-late-{o.order_id}-{year}-W{week:02d}"})
    except Exception:  # noqa: BLE001
        log.exception("Business cash: the orders couldn't be read")
    return out


def say(context, today=None) -> str:
    """For "how's the business money?": each finding, or that nothing looks off."""
    found = findings(context, today or date.today())
    if not found:
        return "Nothing in the business's money looks off: no odd charges, nothing owed late, and the month is on pace."
    return " ".join(f["text"] for f in found)
