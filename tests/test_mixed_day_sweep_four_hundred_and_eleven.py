"""
tests/test_mixed_day_sweep_four_hundred_and_eleven.py — mixed day sweep 411, planning the new year.

What it is: the fixes from putting the week after Christmas, planning the year ahead, through whole turns. What it
does: checks that what to plant next year reaches core/crop_growing's garden plan (widened to next year) and that
"help me make a budget" reaches core/money_rules' budget (widened), each of which went to the model. How: the route
list, crop_growing.grow_rule and money_rules.money_rule.
"""

from core import assistant_turn, crop_growing, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_next_years_garden_reaches_the_garden_plan():
    for said in ("what should I plant next year", "plan my garden for next year"):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith("Planning the garden"), said


def test_help_me_make_a_budget_reaches_the_budget_answer():
    for said in ("help me make a budget for next year", "help me make a budget"):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith("A budget:"), said
