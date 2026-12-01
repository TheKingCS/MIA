"""
tests.test_quit_runway
========================

"How much do I need to save to quit my job?" from his own money (core/quit_runway.py, a live sweep 2026-12-01): a
month's spending over the months he logged, what comes in without the job (never salary), the gap, six and twelve
months of it, what his savings carry, and "I have $12,000 saved" kept; a paycheck filed as "Other" is the job's,
income counts over the months he logged, and pocket money, bonds or money saved for a thing never are his savings.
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


def test_a_paycheck_filed_as_other_is_still_the_jobs():
    """The review (2026-12-01): income filed as "Other" (the default) that says it's a paycheck is the job's pay."""
    spent = [E(amount=3000, date=f"2026-{m:02d}-05") for m in (9, 10, 11)]
    pay = [E(amount=4000, date=f"2026-{m:02d}-15", category="Other", description="Paycheck", notes="")
           for m in (9, 10, 11)]
    budget = E(all_expenses=lambda: spent, all_income=lambda: pay, all_income_sources=lambda: [])
    got = quit_runway.monthly(E(budget=budget), date(2026, 12, 1))
    assert got["other_income"] == 0 and got["job"] == 4000.0 and got["gap"] == 3000.0


def test_income_is_counted_over_the_same_months_as_the_spending():
    budget = E(all_expenses=lambda: [E(amount=3000, date="2026-11-05")],
               all_income=lambda: [E(amount=600, date=f"2026-{m:02d}-01", category="Rental Income", description="",
                                     notes="") for m in (9, 10, 11)], all_income_sources=lambda: [])
    got = quit_runway.monthly(E(budget=budget), date(2026, 12, 1))
    assert got["other_income"] == 600.0 and got["gap"] == 2400.0


def test_pocket_money_bonds_and_things_saved_for_are_never_his_savings():
    for words in ("I have 5 dollars saved", "I have $500 saved up for a truck", "I've got $200 in savings bonds",
                  "I have 401k saved", "I have $2,500 in savings and $3,000 saved"):
        assert quit_runway.savings_said(words) is None, words
    assert quit_runway.savings_said("I have about 12 grand saved up") == 12000.0
