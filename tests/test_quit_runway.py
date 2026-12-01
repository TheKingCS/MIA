"""
tests.test_quit_runway
========================

"How much do I need to save to quit my job?" from his own money (core/quit_runway.py, a live sweep 2026-12-01): a
month's spending over the months he logged, what comes in without the job (never salary), the gap, six and twelve
months of it, what his savings carry, and "I have $12,000 saved" kept.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, quit_runway


def _budget(expenses):
    """A budget with these expenses, a rental's income and a salary."""
    return E(all_expenses=lambda: expenses,
             all_income=lambda: [E(amount=600, date="2026-10-01", category="Rental"),
                                 E(amount=4000, date="2026-10-01", category="Salary")])


def test_the_gap_is_spending_less_what_comes_in_without_the_job():
    spent = [E(amount=3000, date=f"2026-{m:02d}-05") for m in (9, 10, 11)]
    got = quit_runway.monthly(E(budget=_budget(spent)), date(2026, 12, 1))
    assert got["spent"] == 3000.0 and got["other_income"] == 200.0 and got["gap"] == 2800.0
    said = quit_runway.say(E(budget=_budget(spent), ledger=None), date(2026, 12, 1))
    assert "Six months of it is $16,800.00, a year $33,600.00" in said


def test_one_month_logged_is_one_months_spending_never_a_third():
    got = quit_runway.monthly(E(budget=_budget([E(amount=3000, date="2026-11-05")])), date(2026, 12, 1))
    assert got["spent"] == 3000.0 and got["months_counted"] == 1


def test_his_savings_are_read_from_his_words():
    assert quit_runway.savings_said("I have $12,000 saved") == 12000.0
    assert quit_runway.savings_said("we have 8k in savings") == 8000.0
    assert quit_runway.savings_said("I have saved some money") is None


def test_his_words_reach_it():
    def first(words):
        """The first code route these words reach."""
        return next((n for n, p, _w in assistant_turn._OWN_TOOLS if p.search(words)), None)

    for words in ("how much money do I need to save to quit my job?", "can I afford to quit my job?",
                  "I have $12,000 saved"):
        assert first(words) == "quit_runway", words
    assert first("how do I quit smoking") is None
