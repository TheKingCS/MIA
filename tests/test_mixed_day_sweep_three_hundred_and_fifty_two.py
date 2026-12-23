"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_two.py — mixed day sweep 352, the year's money.

What it is: the fixes from putting year-end money questions through whole turns. What it does: checks that "how much
did I save this year" is read as how far ahead he is, and that quarterly taxes and what he can deduct reach
core/money_rules (each went to the model). How: reshaped and the route list.
"""

from core import assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_how_much_was_saved_is_how_far_ahead():
    assert assistant_turn.reshaped("how much did I save this year") == "am I ahead this year"
    assert assistant_turn.reshaped("how much have we saved so far this month?") == "am I ahead this month"
    assert "money_ahead_by" in _routes("am I ahead this year")


def test_the_years_taxes_are_routed():
    for said in ("do I need to pay quarterly taxes", "when are quarterly taxes due",
                 "what can I deduct for the homestead"):
        assert "money_rule" in _routes(said), said
