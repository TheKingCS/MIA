"""
core.money_now
================

His money right now, asked plainly, from his own records (a records sweep, 2026-12-02: "how much money do I have?"
and "what's my profit this year?" went to the model):

- **What he has** (`have`): his linked accounts' latest totals (core/finance_summary._net_worth's own accounts, never
  property; one that nets to a debt said as owed), what he's marked as saved in his savings goals (his count, not a
  balance); with none linked, said so first, and this month's money in less money out, or that nothing is logged.
- **What he's ahead** (`ahead`): what came in less what went out for the period his words give (this year unless
  "this month" or "last month"), from the budget's income and expenses, with the biggest of each.

Read only; MIA moves no money.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Optional

from core.logger import get_logger

log = get_logger(__name__)


def _money(amount: float) -> str:
    """The amount in his currency."""
    from core.region import money

    return money(amount, ",.2f")


def _period(words: str, today: date) -> tuple[date, date, str]:
    """Pure logic. (start, end, said) for the period his words give: this month, last month, last year, or this year
    (the default; a week or a day he named said as counted by the year instead, never silently)."""
    said = str(words or "").lower()
    if re.search(r"\blast month\b", said):
        end = today.replace(day=1) - timedelta(days=1)
        return end.replace(day=1), end, f"last month ({end:%B})"
    if re.search(r"\bthis month\b|\bso far this month\b", said):
        return today.replace(day=1), today, "this month"
    if re.search(r"\blast year\b", said):
        return date(today.year - 1, 1, 1), date(today.year - 1, 12, 31), f"last year ({today.year - 1})"
    if re.search(r"\b(?:this|last|past) week\b|\btoday\b|\byesterday\b", said):
        return date(today.year, 1, 1), today, "this year (I count by the month or the year)"
    return date(today.year, 1, 1), today, "this year"


def _signed(amount: float) -> str:
    """Pure logic-ish. An amount said in words when it's negative ("$350.00 behind" is the caller's; this is "minus
    $350.00"), never "$-350.00"."""
    return f"minus {_money(-amount)}" if amount < 0 else _money(amount)


def have(context, words: str = "") -> str:
    """For "how much money do I have?": his linked accounts' latest totals, money in them apart from any that net to a
    debt (a card or loan, said as owed); with none linked, that said first; what his savings goals hold, said as what
    he's marked as saved (his own count, not a balance); and this month's money in and out, or that nothing is logged
    (the review, 2026-12-02: a card's debt had been listed as money he has, a goal as cash, "$-350.00")."""
    from core.finance_summary import _net_worth

    said = str(words or "")
    accounts = [a for a in _net_worth(context)["sources"] if a["label"] != "Property equity"]
    budget = getattr(context, "budget", None)
    goals = [g for g in (budget.all_savings_goals() if budget is not None else []) if float(g.saved or 0) > 0]
    parts = []
    have_money = [a for a in accounts if a["value"] >= 0]
    owe = [a for a in accounts if a["value"] < 0]
    if have_money:
        parts.append("In your linked accounts: " + "; ".join(f"{a['label']} {_money(a['value'])}" for a in have_money)
                     + (f", {_money(sum(a['value'] for a in have_money))} in all." if len(have_money) > 1 else "."))
    if owe:
        parts.append("Owed on " + "; ".join(f"{a['label']} {_money(-a['value'])}" for a in owe) + ".")
    if not accounts:
        parts.append("No bank accounts are linked, so I can't see a balance.")
    if goals:
        parts.append("You've marked as saved: " + "; ".join(f"{_money(float(g.saved))} toward {g.name}" for g in goals)
                     + " (your own count, not a bank balance).")
    elif re.search(r"\bsavings?\b", said, re.I) and not accounts:
        parts.append("You haven't set any savings goals; say one, like \"save $2,000 for a tractor\".")
    if not accounts and budget is not None:
        today = date.today()
        start_day = today.replace(day=1).isoformat()
        came = budget.total_income(start_day, today.isoformat())
        went = budget.total_expenses(start_day, today.isoformat())
        if came or went:
            net = came - went
            parts.append(f"This month you've logged {_money(came)} in and {_money(went)} out, {_money(abs(net))} "
                         f"{'ahead' if net >= 0 else 'behind'}.")
        else:
            parts.append("Nothing is logged in or out this month yet.")
    if budget is None and not accounts:
        return "I don't have your money's records on this MIA."
    return " ".join(parts)


def ahead(context, words: str = "", today: Optional[date] = None) -> str:
    """For "what's my profit this year?": what came in less what went out for the period his words give
    (`_period`), with the biggest income and expense category of each, a negative amount said in words (`_signed`);
    said when nothing is logged."""
    budget = getattr(context, "budget", None)
    if budget is None:
        return "I don't have your money's records on this MIA."
    today = today or date.today()
    start, end, said = _period(words, today)
    came = budget.total_income(start.isoformat(), end.isoformat())
    went = budget.total_expenses(start.isoformat(), end.isoformat())
    if not came and not went:
        return f"Nothing logged in or out {said} yet."
    net = came - went
    top_in = sorted(budget.total_income_by_category(start.isoformat(), end.isoformat()).items(), key=lambda kv: -kv[1])
    top_out = sorted(budget.total_expenses_by_category(start.isoformat(), end.isoformat()).items(),
                     key=lambda kv: -kv[1])
    biggest = []
    if top_in:
        biggest.append(f"the most in from {top_in[0][0]} ({_money(top_in[0][1])})")
    if top_out:
        biggest.append(f"the most out on {top_out[0][0]} ({_money(top_out[0][1])})")
    return (f"{said[0].upper() + said[1:]}: {_signed(came)} in and {_signed(went)} out, {_money(abs(net))} "
            f"{'ahead' if net >= 0 else 'behind'}" + (f"; {', '.join(biggest)}" if biggest else "") + ".")


def register_money_now_actions(registry) -> None:
    """Registers money_have and money_ahead_by (the Budget's): read only."""
    from core.assistant_actions import AssistantAction

    words = {"type": "object", "properties": {"question": {"type": "string", "description": "his words"}},
             "required": []}
    for name, fn, description, phrases in (
        ("money_have", have, "How much money he has: linked accounts and savings goals, or this month's in and out.",
         ("how much money do i have", "money do i have")),
        ("money_ahead_by", ahead, "What came in less what went out for a period: this year, this month or last.",
         ("my profit this year", "am i ahead this year", "how much did i make this year")),
    ):
        registry.register(AssistantAction(name=name, domain="budget", description=description, parameters=words,
                                          handler=lambda c, a, fn=fn: fn(c, str(a.get("question") or "")),
                                          prompt_arg="question", trigger_phrases=phrases))
