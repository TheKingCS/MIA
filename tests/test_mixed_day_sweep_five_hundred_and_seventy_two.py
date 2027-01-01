"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_two.py — mixed day sweep 572, money.

What it is: the fix from putting a day of money questions through whole turns. What it does: checks that paying off
debt fast reaches core/money_rules' older debt snowball row (widened), and that the truck loan (his own record) never
gets the snowball by route. How: the route list and money_rule.
"""

from core import assistant_turn, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_paying_off_debt_reaches_the_snowball():
    for said in ("how do I pay off debt fast", "how do I pay off my credit cards"):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith("The debt snowball"), said


def test_the_truck_loan_is_not_routed_to_the_snowball():
    assert "money_rule" not in _routes("how do I pay off the truck loan")
