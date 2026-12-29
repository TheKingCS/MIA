"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_three.py — mixed day sweep 523, food keeping and money basics.

What it is: the fixes from putting a day of food keeping and money questions through whole turns (the food keeping
was all in code already). What it does: checks that renting or buying, a first credit card, what an IRA is, impulse
buying and paying a truck off early reach core/money_rules' new rows; renting a truck, an IRA's balance and a lost
card stay out of them. How: the route list and money_rules.money_rule.
"""

from core import assistant_turn, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_money_basics_reach_their_rows():
    for said, start in (("is it better to rent or buy", "Renting or buying"),
                        ("should I get a credit card", "A credit card helps only"),
                        ("how do I stop impulse buying", "Cutting impulse buying"),
                        ("should I pay off my truck early", "Paying a loan off early")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith(start), said
    assert "money_rule" in _routes("what is an IRA")


def test_a_rented_truck_an_ira_balance_and_a_lost_card_are_not_these_rows():
    for said in ("should I rent a truck or buy one", "what is an IRA account balance", "I lost my credit card"):
        assert not (money_rules.money_rule(None, said) or "").startswith(
            ("Renting or buying", "An IRA", "A credit card helps")), said
