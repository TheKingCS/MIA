"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_one.py — mixed day sweep 451, maple sugaring.

What it is: the fix from putting a sugaring season through whole turns, where thirteen of fourteen already answered in
code. What it does: checks that "what's sugar sand" reaches core/woods_rules' filtering row, which explains it (no route
reached it). How: the route list and woods_rules.woods_rule.
"""

from core import assistant_turn, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sugar_sand_reaches_the_filtering_row():
    for said in ("what's sugar sand", "what is sugar sand in maple syrup"):
        assert "woods_rule" in _routes(said), said
        assert "sugar sand" in woods_rules.woods_rule(None, said), said
