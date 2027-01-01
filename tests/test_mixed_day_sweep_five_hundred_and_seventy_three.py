"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_three.py — mixed day sweep 573, cleaning.

What it is: the fix from putting a day of cleaning questions through whole turns. What it does: checks that making
the washer smell better, or getting the smell out of it, reaches core/house_fixes' older smelly washer row (widened),
and that the clothes smelling never does. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_smelly_washer_reaches_its_row():
    for said in ("how do I make the washing machine smell better", "how do I get the smell out of my washer"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("A smelly washer"), said


def test_the_clothes_smelling_is_not_routed_to_the_washer():
    assert "house_fix" not in _routes("how do I make my clothes smell better")
