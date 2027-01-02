"""
tests/test_mixed_day_sweep_six_hundred_and_twelve.py — mixed day sweep 612, personal money.

What it is: the fix from putting a day of personal money questions through whole turns. What it does: checks that
how to save for retirement, a good car loan rate and negotiating a lower bill get core/money_rules' new rows through
a new route, that how much to save for retirement keeps its yardstick row, and that one's own retirement balance
isn't answered with a rule of thumb. How: the route list and money_rules.money_rule.
"""

from core import assistant_turn, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_money_question_gets_its_row():
    for said, start in (("how do I save for retirement", "Saving for retirement"),
                        ("what's a good interest rate on a car loan", "A good car loan rate"),
                        ("how do I negotiate a lower bill", "Getting a bill lowered")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith(start), said
    assert money_rules.money_rule(None, "how much should I save for retirement").startswith("A common yardstick")


def test_my_own_retirement_balance_is_not_a_rule_of_thumb():
    said = "how much do I have saved for retirement"
    assert not (money_rules.money_rule(None, said) or "").startswith(("Saving for retirement", "A common yardstick"))
