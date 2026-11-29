"""
core.business_morning
=======================

The business part of his morning (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md, step 1, from the AI-run
business video Zac sent 2026-11-29: "every morning there's one page of what came in and what went out"). Read from his
records, worked out in code, nothing sent or changed:

- **came in yesterday**: payments (the workshop ledger's revenue dated yesterday, the day they happened), new
  customers and new orders (made yesterday);
- **waiting on him**: quotes sent with no answer `QUOTE_WAIT_DAYS` or more after they were made (the quote keeps no
  sent date, so said as made N days ago), open orders due today or past their date and not delivered, and money still
  owed on delivered orders (core/receivables: the one to chase).

`page(context, today)` is the facts; `line(context, today)` one paragraph of them ("" when there's nothing, so the
morning briefing says nothing about a business with nothing in it); `say(context, today)` the answer to "how's the
business this morning?" (something even when it's quiet). The morning briefing adds `line` after the day
(core/morning_briefing.briefing). Steps 2 to 7 of the plan (leads, follow-ups, reviews...) build on `page`.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

QUOTE_WAIT_DAYS = 5  # a quote out this long with no answer is worth a follow-up
SHOW = 3  # names said per kind before "and N more"
OPEN = ("Open", "Building", "Ready")


def _day(stamp) -> str:
    """Pure logic. The YYYY-MM-DD at the start of a stamp ("" for none)."""
    return str(stamp or "")[:10]


def _names(titles: list) -> str:
    """Pure logic. Up to `SHOW` names, then "and N more"."""
    more = len(titles) - SHOW
    return ", ".join(titles[:SHOW]) + (f" and {more} more" if more > 0 else "")


def page(context, today: Optional[date] = None) -> Optional[dict]:
    """The morning's business facts: {paid: [amount], paid_total, customers: [name], orders: [title], quotes: [(title,
    days)], due_today: [title], late: [(title, due)], owed: [receivables lines, delivered and unpaid], owed_total}.
    None without the business book."""
    from core import receivables
    from core.business_actions import _paid

    book = getattr(context, "business", None)
    if book is None:
        return None
    today = today or date.today()
    yesterday = (today - timedelta(days=1)).isoformat()
    ledger = getattr(context, "ledger", None)
    paid = [float(r.amount or 0) for r in (ledger.all_revenue() if ledger is not None else [])
            if _day(r.date) == yesterday and float(r.amount or 0) > 0]
    quotes = []
    for q in book.quotes:
        made = _day(q.created_at)
        try:
            days = (today - date.fromisoformat(made)).days
        except ValueError:
            continue
        if q.status == "Sent" and days >= QUOTE_WAIT_DAYS:
            quotes.append((q.title, days))
    quotes.sort(key=lambda q: -q[1])
    due_today, late = [], []
    for o in book.orders:
        if o.status not in OPEN or not _day(o.due_date):
            continue
        if _day(o.due_date) == today.isoformat():
            due_today.append(o.title)
        elif _day(o.due_date) < today.isoformat():
            late.append((o.title, _day(o.due_date)))
    late.sort(key=lambda o: o[1])
    customers = {c.customer_id: c.name for c in book.customers}
    owed = receivables.to_chase(receivables.owed(list(book.orders), lambda o: _paid(context, o), today,
                                                 customers)["lines"])
    return {"paid": paid, "paid_total": round(sum(paid), 2),
            "customers": [c.name for c in book.customers if _day(c.created_at) == yesterday],
            "orders": [o.title for o in book.orders if _day(o.created_at) == yesterday and o.status != "Cancelled"],
            "quotes": quotes, "due_today": due_today, "late": late, "owed": owed,
            "owed_total": round(sum(l["left"] for l in owed), 2)}


def line(context, today: Optional[date] = None) -> str:
    """The facts as one paragraph: "The business: yesterday ... came in ... Waiting on you: ..."; "" when nothing came
    in and nothing waits."""
    from core.region import money

    got = page(context, today)
    if got is None:
        return ""
    came = []
    if got["paid"]:
        n = len(got["paid"])
        came.append(f"{money(got['paid_total'], ',.2f')} came in from {n} payment{'s' if n != 1 else ''}")
    if got["orders"]:
        n = len(got["orders"])
        came.append(f"{n} new order{'s' if n != 1 else ''} ({_names(got['orders'])})")
    if got["customers"]:
        n = len(got["customers"])
        came.append(f"{n} new customer{'s' if n != 1 else ''} ({_names(got['customers'])})")
    wait = []
    if got["quotes"]:
        n, (title, days) = len(got["quotes"]), got["quotes"][0]
        wait.append(f"{n} quote{'s' if n != 1 else ''} sent with no answer (the oldest, {title}, made {days} days ago)")
    if got["due_today"]:
        wait.append(f"{_names(got['due_today'])} due today")
    if got["late"]:
        wait.append(f"{_names([f'{t} (due {d})' for t, d in got['late']])} past due and not delivered")
    if got["owed"]:
        n, first = len(got["owed"]), got["owed"][0]
        who = f"{first['customer']}'s " if first["customer"] else ""
        wait.append(f"{money(got['owed_total'], ',.2f')} owed on {n} delivered order{'s' if n != 1 else ''} "
                    f"(chase {who}{first['title']} first)")
    if not (came or wait):
        return ""
    said = "The business:"
    if came:
        said += " yesterday " + "; ".join(came) + "."
    if wait:
        said += " Waiting on you: " + "; ".join(wait) + "."
    return said


def say(context, today: Optional[date] = None) -> str:
    """For "how's the business this morning?": the paragraph, or that nothing came in yesterday and nothing waits."""
    if getattr(context, "business", None) is None:
        return "The business book isn't on this MIA, so there's nothing of the business to tell."
    return line(context, today) or ("The business: nothing came in yesterday and nothing's waiting on you: no quotes "
                                    "out past five days, no orders due or late, nobody owing on a delivered order.")
