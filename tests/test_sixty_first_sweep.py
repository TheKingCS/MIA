"""
tests.test_sixty_first_sweep
==============================

A records sweep (2026-12-02): "how much money do I have?" from his linked accounts and savings goals, or this month's
in and out when none are linked; "what's my profit this year?" and "am I ahead this month?" from the budget's income
less expenses for the period (core/money_now); "am I on budget?" and "how am I doing on my budget?" to his budgets
(budget_left), each where the model had answered.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, money_now


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


class _Budget:
    """A stand-in budget: income and expenses by date and category, and savings goals."""

    def __init__(self, income=(), expenses=(), goals=()):
        """Keeps the (date, category, amount) rows and the goals."""
        self.income, self.expenses, self.goals = list(income), list(expenses), list(goals)

    def _sum(self, rows, start, end):
        """The total of rows between two ISO dates."""
        return sum(a for d, _c, a in rows if start <= d <= end)

    def _by(self, rows, start, end):
        """The rows' totals by category between two ISO dates."""
        out: dict = {}
        for d, c, a in rows:
            if start <= d <= end:
                out[c] = out.get(c, 0) + a
        return out

    def total_income(self, start, end):
        """Income in the range."""
        return self._sum(self.income, start, end)

    def total_expenses(self, start, end):
        """Expenses in the range."""
        return self._sum(self.expenses, start, end)

    def total_income_by_category(self, start, end):
        """Income by category in the range."""
        return self._by(self.income, start, end)

    def total_expenses_by_category(self, start, end):
        """Expenses by category in the range."""
        return self._by(self.expenses, start, end)

    def all_savings_goals(self):
        """The goals."""
        return self.goals


def test_ahead_for_a_period():
    """This year by default, this month and last month by their words; nothing logged said so."""
    budget = _Budget(income=[("2026-03-01", "Eggs", 500.0), ("2026-11-10", "Salary", 3000.0)],
                     expenses=[("2026-11-12", "Feed", 400.0), ("2026-12-01", "Fuel", 60.0)])
    context = SimpleNamespace(budget=budget)
    today = date(2026, 12, 2)
    assert money_now.ahead(context, "what's my profit this year?", today).startswith(
        "This year: $3,500.00 in and $460.00 out, $3,040.00 ahead; the most in from Salary ($3,000.00), the most out "
        "on Feed ($400.00)")
    assert money_now.ahead(context, "am I ahead this month?", today).startswith("This month: $0.00 in and $60.00 out, "
                                                                                "$60.00 behind")
    assert money_now.ahead(context, "what was my profit last month?", today).startswith("Last month (November)")


def test_money_on_hand_from_goals_or_the_month():
    """Savings goals named; with nothing linked or set aside, the month's in and out."""
    goal = SimpleNamespace(name="Tractor", saved=1200.0)
    context = SimpleNamespace(budget=_Budget(goals=[goal]))
    assert "Set aside in your savings goals: Tractor $1,200.00" in money_now.have(context)
    assert money_now.have(SimpleNamespace(budget=_Budget())).startswith("No bank accounts are linked")


def test_the_records_questions_route():
    """Each to its own answer; another person's earnings stay the model's."""
    for words, name in (("how much money do I have?", "money_have"), ("what's my profit this year?", "money_ahead_by"),
                        ("am I ahead this month?", "money_ahead_by"), ("what was my profit last month?",
                                                                       "money_ahead_by")):
        assert _route(words) == (name, True), words
    for words in ("am I on budget this month?", "how am I doing on my budget?", "am i over budget"):
        assert assistant_turn._OVER_BUDGET.match(words), words
    assert _route("how much money does a goat farmer make?") is None
