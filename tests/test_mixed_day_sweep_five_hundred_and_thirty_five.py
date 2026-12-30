"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_five.py — mixed day sweep 535, appliances.

What it is: the fix from putting a day of appliance troubles through whole turns. What it does: checks that frost
building up in the freezer reaches core/house_fixes' freezer frost row (widened for "frost in the freezer"), and
that freezer-burned meat stays out of it. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_frost_in_the_freezer_reaches_its_row():
    for said in ("the freezer has frost buildup", "there is frost in the freezer"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("A freezer frosting up"), said


def test_frost_on_the_meat_in_the_freezer_is_not_the_frost_row():
    said = "there is frost on the meat in the freezer"
    assert not (house_fixes.house_fix(None, said) or "").startswith("A freezer frosting up")
