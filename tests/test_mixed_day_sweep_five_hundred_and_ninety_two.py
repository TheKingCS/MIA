"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_two.py — mixed day sweep 592, laundry.

What it is: the fix from putting a day of laundry questions through whole turns. What it does: checks that "can I put
a wool sweater in the dryer?" (and cashmere) reaches core/house_fixes' new wool-in-the-dryer row through its route,
that washing wool still gets the older washing row, and that wool dryer balls stay off the route. How: the route list
and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_wool_in_the_dryer_gets_its_own_row():
    for said in ("can I put a wool sweater in the dryer", "can I dry a cashmere sweater in the dryer"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("Wool in the dryer: no"), said
    assert house_fixes.house_fix(None, "how do I wash a wool sweater").startswith("Washing wool")


def test_wool_dryer_balls_are_not_the_wool_in_the_dryer_route():
    assert "house_fix" not in _routes("can I put wool dryer balls in the dryer")
