"""
tests/test_mixed_day_sweep_five_hundred_and_twelve.py — mixed day sweep 512, firewood.

What it is: the fixes from putting a day of firewood questions through whole turns (12 of 14 already in code). What
it does: checks that a maul that keeps getting stuck and bugs in the firewood, said that way, reach
core/offgrid_rules' older stuck-maul and firewood-bugs rows; a car stuck in the mud stays out of the maul row. How:
the route list and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_stuck_maul_and_firewood_bugs_reach_their_rows():
    for said, start in (("the splitting maul keeps getting stuck", "A maul stuck in a round"),
                        ("there are bugs in the firewood", "Keeping bugs out of the house with firewood")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_a_stuck_truck_is_not_the_maul_row():
    assert "offgrid_rule" not in _routes("the truck keeps getting stuck")
