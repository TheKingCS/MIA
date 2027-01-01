"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_one.py — mixed day sweep 581, cleaning.

What it is: the fix from putting a day of cleaning questions through whole turns. What it does: checks that mildew
asked about "out of" or "off" the shower or tub reaches core/house_fixes' older shower mildew row (widened), and that
mold out of the shower keeps its own fix-the-water-first row. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_mildew_out_of_the_shower_gets_the_shower_mildew_row():
    for said in ("how do I get mildew out of the shower", "how do I get mildew off the tub"):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith("Mildew in the shower"), said


def test_mold_out_of_the_shower_keeps_its_own_row():
    assert house_fixes.house_fix(None, "how do I get mold out of the shower").startswith("Mold: fix the water first")
