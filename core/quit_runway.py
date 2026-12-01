"""
core.quit_runway
==================

"How much do I need to save to quit my job?" from his own money (a live sweep, 2026-12-01: the model said "The
Dungeon (your job) doesn't have a pay rate" and to see a financial advisor; Zac's goal: making money and his position).
Worked out in code from what his records hold, each figure said:

- **What living costs him** (`monthly`): his Money expenses over the last three full months, a month's average.
- **What keeps coming in without the job**: his income that isn't salary or wages (`JOB_CATEGORIES`) over the same
  months, and the workshop's sales (core/ledger_manager.py), a month's average.
- **The gap** each month once the job stops, and the savings that carry it for six and twelve months (the usual
  cushion is six months of the gap; a year while a business grows).
- **What he has saved** (`money.savings`, his own figure, said by "I have $12,000 saved"), and the months it carries.

Nothing here is advice: the figures are his, the six-to-twelve months is the common rule of thumb, said as one.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)

JOB_CATEGORIES = ("Salary", "Wages", "Paycheck")
SAVINGS_KEY = "money.savings"


def _months_back(today: date, n: int = 3) -> tuple:
    """Pure logic. (first day, last day) of the n full months before this one, as ISO days."""
    y, m = today.year, today.month
    end_y, end_m = (y, m - 1) if m > 1 else (y - 1, 12)
    start_m, start_y = end_m - n + 1, end_y
    while start_m < 1:
        start_m, start_y = start_m + 12, start_y - 1
    last = date(y, m, 1).toordinal() - 1
    return date(start_y, start_m, 1).isoformat(), date.fromordinal(last).isoformat()


def monthly(context, today: Optional[date] = None, months: int = 3) -> dict:
    """{spent, other_income, sales, gap, months_counted}: a month's average over the last full `months`, counting only
    the months his spending was logged in (one month logged of three is one month's, never a third of it)."""
    today = today or date.today()
    since, until = _months_back(today, months)
    budget = getattr(context, "budget", None)
    inside = lambda d: since <= str(d or "")[:10] <= until  # noqa: E731
    rows = [e for e in (budget.all_expenses() if budget is not None else []) if inside(e.date)]
    spent = sum(float(e.amount or 0) for e in rows)
    months = max(1, len({str(e.date)[:7] for e in rows}))  # only the months he logged: one month logged is one
    other = sum(float(i.amount or 0) for i in (budget.all_income() if budget is not None else [])
                if inside(i.date) and i.category not in JOB_CATEGORIES)
    ledger = getattr(context, "ledger", None)
    sales = sum(float(r.amount or 0) for r in (ledger.all_revenue() if ledger is not None else []) if inside(r.date))
    spent, other, sales = spent / months, other / months, sales / months
    return {"spent": round(spent, 2), "other_income": round(other, 2), "sales": round(sales, 2),
            "gap": round(max(0.0, spent - other - sales), 2), "months_counted": months, "since": since}


def savings(context) -> Optional[float]:
    """What he's said he has saved (`money.savings`), or None."""
    try:
        from core import person_settings

        got = person_settings.get(context, SAVINGS_KEY, None)
        return float(got) if got not in (None, "") else None
    except (TypeError, ValueError, AttributeError):
        return None


def say(context, today: Optional[date] = None) -> str:
    """For "how much do I need to save to quit my job?": his monthly costs, what comes in without the job, the gap,
    six and twelve months of it, and what his savings carry."""
    from core.region import money

    got = monthly(context, today)
    if not got["spent"]:
        return ("I need your living costs first: log your spending in Money for a month or two (or connect it), and "
                "tell me what you have saved (\"I have $12,000 saved\"), and I'll work out what quitting takes.")
    said = (f"Over your last {got['months_counted']} months you spent about {money(got['spent'])} a month. Without the "
            f"job, about {money(got['other_income'] + got['sales'])} a month still comes in (other income "
            f"{money(got['other_income'])}, workshop sales {money(got['sales'])}), so the gap is "
            f"{money(got['gap'])} a month.")
    if got["gap"]:
        said += (f" Six months of it is {money(got['gap'] * 6)}, a year {money(got['gap'] * 12)}: the usual cushion is "
                 "six months, and a year while a business grows (a rule of thumb, not advice).")
        have = savings(context)
        if have is not None:
            said += f" Your {money(have)} saved carries about {have / got['gap']:.1f} months."
        else:
            said += " Tell me what you have saved (\"I have $12,000 saved\") and I'll say how many months it carries."
        said += " Ask \"how do I make more money from the homestead?\" for what would close the gap."
    else:
        said += " What comes in already covers what you spend: the job's pay is the margin."
    return said + " Health insurance and taxes on what you earn yourself aren't in your spending yet: count them."


def savings_said(words: str) -> Optional[float]:
    """Pure logic. The amount from "I have $12,000 saved", "we've got 8000 in savings", or None."""
    found = re.search(r"\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(k\b)?\s*(?:dollars )?(?:saved|in savings|put away|in the bank)",
                      str(words or "").lower())
    if not found:
        return None
    value = float(found.group(1).replace(",", "")) * (1000 if found.group(2) else 1)
    return value if 0 <= value < 100_000_000 else None


def _tool(context, arguments: dict) -> str:
    """Tool quit_runway: with his words saying what he has saved, keeps it first; then the answer."""
    from core import person_settings
    from core.region import money

    have = savings_said(str(arguments.get("question") or ""))
    if have is not None:
        person_settings.put(context, SAVINGS_KEY, have)
        return f"Kept: {money(have)} saved. " + say(context)
    return say(context)


def register_quit_runway_actions(registry) -> None:
    """Registers quit_runway: what quitting his job takes, from his own money (keeps what he has saved when he says
    it)."""
    from core.assistant_actions import AssistantAction

    registry.register(AssistantAction(
        name="quit_runway", domain="budget",
        description="How much he needs saved to quit his job: his monthly spending, what comes in without the job, the "
                    "gap, six and twelve months of it, and what his savings carry. Keeps what he has saved when he "
                    "says it.",
        parameters={"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
                    "required": []},
        handler=_tool, prompt_arg="question",
        trigger_phrases=("quit my job", "leave my job", "afford to quit", "i have saved", "in savings"),
    ))
