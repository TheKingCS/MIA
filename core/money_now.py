"""
core.money_now
================

His money right now, asked plainly, from his own records (a records sweep, 2026-12-02: "how much money do I have?"
and "what's my profit this year?" went to the model):

- **What he has** (`have`): his linked accounts' latest totals (core/finance_summary._net_worth's own accounts, never
  property), and what his savings goals hold; with none linked, said so, and this month's money in less money out.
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
    """Pure logic. (start, end, said) for the period his words give: this month, last month, or this year (the
    default)."""
    said = str(words or "").lower()
    if re.search(r"\blast month\b", said):
        end = today.replace(day=1) - timedelta(days=1)
        return end.replace(day=1), end, f"last month ({end:%B})"
    if re.search(r"\bthis month\b|\bso far this month\b", said):
        return today.replace(day=1), today, "this month"
    if re.search(r"\blast year\b", said):
        return date(today.year - 1, 1, 1), date(today.year - 1, 12, 31), f"last year ({today.year - 1})"
    return date(today.year, 1, 1), today, "this year"


def have(context, words: str = "") -> str:
    """For "how much money do I have?": his linked accounts' latest totals and his savings goals' saved amounts; with
    nothing linked, that said, and this month's money in less money out from the budget."""
    from core.finance_summary import _net_worth

    accounts = [s for s in _net_worth(context)["sources"] if s["label"] != "Property equity"]
    budget = getattr(context, "budget", None)
    goals = [g for g in (budget.all_savings_goals() if budget is not None else []) if float(g.saved or 0) > 0]
    parts = []
    if accounts:
        parts.append("In your linked accounts: " + "; ".join(f"{a['label']} {_money(a['value'])}" for a in accounts)
                     + f", {_money(sum(a['value'] for a in accounts))} in all.")
    if goals:
        parts.append("Set aside in your savings goals: " + "; ".join(f"{g.name} {_money(float(g.saved))}"
                                                                      for g in goals) + ".")
    if parts:
        return " ".join(parts)
    if budget is None:
        return "I don't have your money's records on this MIA."
    today = date.today()
    start = today.replace(day=1).isoformat()
    came, went = budget.total_income(start, today.isoformat()), budget.total_expenses(start, today.isoformat())
    return (f"No bank accounts are linked, so I can't see a balance. This month you've logged {_money(came)} in and "
            f"{_money(went)} out, {_money(came - went)} {'ahead' if came >= went else 'behind'}. Tell me a savings goal's "
            "amount, or keep logging, and I'll keep count.")


def ahead(context, words: str = "", today: Optional[date] = None) -> str:
    """For "what's my profit this year?": what came in less what went out for the period his words give
    (`_period`), with the biggest income and expense category of each; said when nothing is logged."""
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
    return (f"{said[0].upper() + said[1:]}: {_money(came)} in and {_money(went)} out, {_money(abs(net))} "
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
