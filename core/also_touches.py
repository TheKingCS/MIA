"""
core.also_touches
===================

Every sheet has "also touches" (docs/future/UNIFIED_INTELLIGENCE.md step 4): after a question plan gathers its sheet
(core/question_plans.gather), the one or two facts from another part of his life that the answer connects to are
added, each read from fields the records already have (never a stored link, never a guess), each marked as a fact
or a calculation from the app it came from. So a money answer knows what the business is still owed, a repair knows
the deliveries waiting on the truck, the business knows the filament running low, and the homestead knows a system
of his that needs him.

- **Money** (the plans money month, afford, debts, next dollar, freedom): money still owed to him on delivered orders
  (core/business_actions._paid against each order's price), and the quotes out waiting on an answer, with their worth.
- **A job or repair** (the job): his orders due in the next week, which a vehicle or tool off the road would hold up.
- **The business** (business month, products, product cost, market prep): a filament spool at its reorder point
  (core/filament.stock).
- **The homestead and the day** (homestead, today, coming up, winter): an invention of his that needs him: a tank low,
  gone quiet (core/inventions.panel).
- **What was made** (homestead, winter, money month): this month's eggs, harvest, jars, prints and builds
  (core/production.line).

Each line is added once (a sheet keeps each text once) and only when it says something: an empty fact isn't a line.
A rule that can't read its records is logged and left out; the sheet never fails for it.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

SOURCE = "also touches"
MONEY_PLANS = ("money month", "afford", "debts", "next dollar", "freedom")
JOB_PLANS = ("the job",)
BUSINESS_PLANS = ("business month", "products", "product cost", "market prep")
HOME_PLANS = ("homestead", "today", "coming up", "winter")


def _owed(context) -> list[tuple[str, str]]:
    """Money still owed on delivered orders and the quotes out, from the business book."""
    from core.region import money

    book = getattr(context, "business", None)
    if book is None:
        return []
    from core.business_actions import _paid

    out = []
    owed = [(o, round(float(o.price or 0) - _paid(context, o), 2)) for o in book.orders
            if o.status == "Delivered" and float(o.price or 0) > 0]
    owed = [(o, left) for o, left in owed if left > 0]
    if owed:
        out.append(("calculation", f"The business is still owed {money(sum(left for _o, left in owed))} on "
                                   f"{len(owed)} delivered order{'s' if len(owed) != 1 else ''}."))
    quotes = [q for q in book.quotes if q.status == "Sent" and float(q.price or 0) > 0]
    if quotes:
        out.append(("fact", f"{len(quotes)} quote{'s are' if len(quotes) != 1 else ' is'} out waiting on an answer, "
                            f"worth {money(sum(float(q.price) for q in quotes))}."))
    return out


def _deliveries(context, today: date) -> list[tuple[str, str]]:
    """His orders due in the next week (a vehicle or tool off the road would hold them up)."""
    book = getattr(context, "business", None)
    if book is None:
        return []
    soon = (today + timedelta(days=7)).isoformat()
    due = [o for o in book.orders if o.status in ("Open", "Building", "Ready") and o.due_date
           and today.isoformat() <= o.due_date[:10] <= soon]
    if not due:
        return []
    names = ", ".join(f"{o.title} ({o.due_date[:10]})" for o in sorted(due, key=lambda o: o.due_date)[:3])
    return [("fact", f"{len(due)} order{'s are' if len(due) != 1 else ' is'} due in the next week: {names}.")]


def _filament(context) -> list[tuple[str, str]]:
    """A filament spool at its reorder point."""
    try:
        from core import filament

        low = [r for r in filament.stock(context) if r.get("low")]
    except Exception:  # noqa: BLE001 - no printer or spools here
        return []
    if not low:
        return []
    return [("fact", "Filament running low: " + ", ".join(f"{r['name']} ({r['why']})" for r in low[:2]) + ".")]


def _inventions(context) -> list[tuple[str, str]]:
    """An invention of his that needs him (core/inventions.panel's needs)."""
    book = getattr(context, "inventions", None)
    if book is None:
        return []
    from core import inventions

    out = []
    for inv in book.inventions:
        got = inventions.panel(context, inv)
        if got and got["needs"]:
            out.append(("fact", f"{inv.name}: {got['needs'][0]}"))
    return out[:2]


def _made(context, today: date) -> list[tuple[str, str]]:
    """What the homestead made this month (core/production.line)."""
    from core import production

    got = production.line(context, today)
    return [("fact", got)] if got else []


def lines_for(context, plan_names: list, today: Optional[date] = None) -> list[tuple[str, str]]:
    """The also-touches lines for a sheet gathered by these plans: [(kind, text)], each rule once (what was made this
    month for the homestead, winter and money month plans)."""
    today = today or date.today()
    rules = []
    if any(p in MONEY_PLANS for p in plan_names):
        rules.append(lambda: _owed(context))
    if any(p in JOB_PLANS for p in plan_names):
        rules.append(lambda: _deliveries(context, today))
    if any(p in BUSINESS_PLANS for p in plan_names):
        rules.append(lambda: _filament(context))
    if any(p in HOME_PLANS for p in plan_names):
        rules.append(lambda: _inventions(context))
    if any(p in ("homestead", "winter", "money month") for p in plan_names):
        rules.append(lambda: _made(context, today))
    out = []
    for rule in rules:
        try:
            out.extend(rule())
        except Exception:  # noqa: BLE001 - one rule that can't read its records never stops the sheet
            log.exception("Also touches: a rule couldn't read its records")
    return out


def add_to(context, sheet, today: Optional[date] = None) -> None:
    """Adds the also-touches lines to a gathered sheet (its plan and the plans composed onto it)."""
    for kind, text in lines_for(context, [sheet.plan, *sheet.composed], today):
        sheet.add(kind, text, SOURCE)
