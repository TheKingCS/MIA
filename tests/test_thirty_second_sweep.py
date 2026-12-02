"""
tests.test_thirty_second_sweep
================================

A sweep of money planning (2026-12-01): saving for a thing by a date or at a pace, worked out whether or not it's a
goal yet (core/savings_goals.save_for; "how much should I save each month for a $3,000 tractor by June?" had been
"you don't have a savings goal"), buying a tool or renting it (core/buy_or_rent.py; the finds for his projects had
answered), his savings rate (core/money_periods.savings_rate), and "how much could I save by growing my own
vegetables?" to buy or grow. Placeholder figures only.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, buy_or_rent, money_periods, savings_goals


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_saving_for_a_thing_by_a_date_or_at_a_pace():
    today = date(2026, 12, 1)
    said = savings_goals.save_for("how much should i save each month for a 3000 dollar tractor by june", today)
    assert said.startswith("$3,000 by June 30, 2027 (211 days): about $433 a month, $100 a week.")
    assert 'Say "I want to save $3,000 by June 30, 2027 for a tractor"' in said
    paced = savings_goals.save_for("how long will it take to save $5000 for a sawmill at $300 a month", today)
    assert paced.startswith("$5,000 at $300 a month: 17 months, about May 1, 2028.") and "for a sawmill" in paced
    assert savings_goals.save_for("how long will it take to save 5000 dollars", today).startswith("At what pace?")
    assert savings_goals.save_for("how much should i save each paycheck for the house", today) is None


def test_buy_or_rent_from_typical_or_his_own_figures():
    said = buy_or_rent.say(None, "should I buy or rent a tiller, it rents for $85 a day and I can buy one for $1400, "
                                 "I use it 4 days a year")
    assert said.startswith("A tiller rents for about $85 a day and costs about $1,400 new")
    assert "about 16 days of renting buy one. At 4 days a year, buying pays for itself in about 4 years." in said
    assert buy_or_rent.tool_in("should I buy a house?") is None


def test_the_savings_rate_and_never_one_without_spending():
    budget = E(total_expenses_by_category=lambda s, e, entity_id="": {"Groceries": 3000.0}, all_income=lambda: [
        E(amount=4000.0, category="Salary", description="", date="2026-06-01", entity_id="")])
    said = money_periods.savings_rate(E(budget=budget, ledger=None), "", date(2026, 12, 1))
    assert said.startswith("This year: $4,000.00 came in and $3,000.00 went out, so you kept $1,000.00: a savings rate "
                           "of 25% (a strong rate).")
    none = E(total_expenses_by_category=lambda s, e, entity_id="": {}, all_income=budget.all_income)
    assert "no spending is logged" in money_periods.savings_rate(E(budget=none, ledger=None), "", date(2026, 12, 1))


def test_each_route_takes_its_own_question():
    for words, name in (("should I buy or rent a tiller?", "buy_or_rent"),
                        ("is it worth buying a log splitter?", "buy_or_rent"),
                        ("what's my savings rate?", "savings_rate"),
                        ("how much could I save by growing my own vegetables?", "buy_or_grow")):
        assert _route(words) == name, words
