"""
core.business_morning
=======================

The business part of his morning (docs/future/BUSINESS_DESK_AND_DISTILLATION_PLAN.md, step 1, from the AI-run
business video Zac sent 2026-11-29: "every morning there's one page of what came in"). Read from his records, worked
out in code, nothing sent or changed:

- **came in yesterday**: money into the workshop's books (its ledger's revenue dated yesterday, the day it happened:
  order payments, market and other sales alike, so said as "sales and payments"), new customers and new orders;
- **waiting on him**: quotes sent with no answer `QUOTE_WAIT_DAYS` or more after they were sent (`sent_at`, else when
  made; one past its good-until date is said as expired, never as waiting), open orders due today or past their date
  and not delivered, and money still owed on delivered orders (core/receivables: the one to chase).

`page(context, today)` is the facts; `line(context, today)` one paragraph of them ("" when there's nothing, so the
morning briefing says nothing about a business with nothing in it); in the briefing (`weekly`) what waits is said on
Mondays, or on the day something joins it (a quote reaching a week, an order due today or late since yesterday), so
the same waiting list isn't said every morning (never nag). `say(context, today)` is the answer to "how's the business
this morning?" (all of it, something even when it's quiet). Steps 2 to 7 of the plan build on `page`. On Mondays
the briefing's line also carries one idea from his sales (core/sales_insights.py: where and when things sell).
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

QUOTE_WAIT_DAYS = 7  # the same week as list_quotes' follow-up (core/assistant_business_voice_actions.FOLLOW_UP_DAYS)
SHOW = 3  # names said per kind before "and N more"
OPEN = ("Open", "Building", "Ready")


def _day(stamp) -> str:
    """Pure logic. The YYYY-MM-DD at the start of a stamp ("" for none)."""
    return str(stamp or "")[:10]


def _said(day: str) -> str:
    """Pure logic. A date as a person says it ("Nov 28"); the text as it was when it isn't a date."""
    try:
        d = date.fromisoformat(day)
    except ValueError:
        return day
    return f"{d:%b} {d.day}"


def _names(titles: list) -> str:
    """Pure logic. Up to `SHOW` names, then "and N more"."""
    more = len(titles) - SHOW
    return ", ".join(titles[:SHOW]) + (f" and {more} more" if more > 0 else "")


def page(context, today: Optional[date] = None) -> Optional[dict]:
    """The morning's business facts: {paid: [amount], paid_total, customers: [name], orders: [title], quotes: [(title,
    days)], expired: [title], due_today: [title], late: [(title, due)], owed: [receivables lines, delivered and
    unpaid], owed_total, new_waiting (something joined the waiting list today)}. None without the business book."""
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
    quotes, expired, new_waiting = [], [], False
    for q in book.quotes:
        if q.status != "Sent":
            continue
        until = _day(q.valid_until)
        if until and until < today.isoformat():
            expired.append(q.title)
            continue
        try:
            days = (today - date.fromisoformat(_day(getattr(q, "sent_at", "") or q.created_at))).days
        except ValueError:
            continue
        if days >= QUOTE_WAIT_DAYS:
            quotes.append((q.title, days))
            new_waiting |= days == QUOTE_WAIT_DAYS
    quotes.sort(key=lambda q: -q[1])
    due_today, late = [], []
    for o in book.orders:
        due = _day(o.due_date)
        if o.status not in OPEN or not due:
            continue
        if due == today.isoformat():
            due_today.append(o.title)
            new_waiting = True
        elif due < today.isoformat():
            late.append((o.title, due))
            new_waiting |= due == yesterday
    late.sort(key=lambda o: o[1])
    customers = {c.customer_id: c.name for c in book.customers}
    owed = receivables.to_chase(receivables.owed(list(book.orders), lambda o: _paid(context, o), today,
                                                 customers)["lines"])
    return {"paid": paid, "paid_total": round(sum(paid), 2),
            "customers": [c.name for c in book.customers if _day(c.created_at) == yesterday],
            "orders": [o.title for o in book.orders if _day(o.created_at) == yesterday and o.status != "Cancelled"],
            "quotes": quotes, "expired": expired, "due_today": due_today, "late": late, "owed": owed,
            "owed_total": round(sum(l["left"] for l in owed), 2), "new_waiting": new_waiting}


def line(context, today: Optional[date] = None, weekly: bool = False) -> str:
    """The facts as one paragraph: "The business: yesterday ... came in ... Waiting on you: ..."; "" when nothing came
    in and nothing waits. `weekly` (the morning briefing): what waits only on Mondays or when something joined it
    today, and on Mondays one idea from his sales (core/sales_insights.line), when his sales hold one."""
    from core.region import money

    today = today or date.today()
    got = page(context, today)
    if got is None:
        return ""
    came = []
    if got["paid"]:
        n = len(got["paid"])
        came.append(f"{money(got['paid_total'], ',.2f')} came into the workshop's books from {n} "
                    f"{'sale or payment' if n == 1 else 'sales and payments'}")
    if got["orders"]:
        n = len(got["orders"])
        came.append(f"{n} new order{'s' if n != 1 else ''} ({_names(got['orders'])})")
    if got["customers"]:
        n = len(got["customers"])
        came.append(f"{n} new customer{'s' if n != 1 else ''} ({_names(got['customers'])})")
    wait = []
    if got["quotes"]:
        n, (title, days) = len(got["quotes"]), got["quotes"][0]
        wait.append(f"{n} quote{'s' if n != 1 else ''} sent with no answer (the oldest, {title}, sent {days} days "
                    "ago)")
    if got["due_today"]:
        wait.append(f"{_names(got['due_today'])} due today")
    if got["late"]:
        wait.append(f"{_names([f'{t} (due {_said(d)})' for t, d in got['late']])} past due and not delivered")
    if got["owed"]:
        n, first = len(got["owed"]), got["owed"][0]
        who = f"{first['customer']}'s " if first["customer"] else ""
        wait.append(f"{money(got['owed_total'], ',.2f')} owed on {n} delivered order{'s' if n != 1 else ''} "
                    f"(chase {who}{first['title']} first)")
    if got["expired"]:
        n = len(got["expired"])
        wait.append(f"{n} sent quote{'s' if n != 1 else ''} past {'its' if n == 1 else 'their'} good-until date "
                    f"({_names(got['expired'])}): renew or mark declined")
    if weekly and not (today.weekday() == 0 or got["new_waiting"]):
        wait = []
    idea = ""
    if weekly and today.weekday() == 0:
        from core import sales_insights

        idea = sales_insights.line(context, today)
    if not (came or wait or idea):
        return ""
    said = "The business:"
    if came:
        said += " yesterday " + "; ".join(came) + "."
    if wait:
        said += " Waiting on you: " + "; ".join(wait) + "."
    if idea:
        said += " " + idea
    return said


def say(context, today: Optional[date] = None) -> str:
    """For "how's the business this morning?": the paragraph, all of it, or that nothing came in yesterday and nothing
    waits."""
    if getattr(context, "business", None) is None:
        return "The business book isn't on this MIA, so there's nothing of the business to tell."
    return line(context, today) or ("The business: nothing came in yesterday and nothing's waiting on you: no quotes "
                                    "out a week without an answer, no orders due or late, nobody owing on a delivered "
                                    "order.")
