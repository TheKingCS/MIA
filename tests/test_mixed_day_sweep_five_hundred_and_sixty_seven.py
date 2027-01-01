"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_seven.py — mixed day sweep 567, house repairs.

What it is: the fixes from putting a day of house repair questions through whole turns. What it does: checks that a
loose or squeaky stair tread reaches core/house_fixes' new row, taping drywall and hanging something heavy their
older rows, and that porch steps (core/shop_facts') and a squeaky floor keep their own rows. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_repair_questions_reach_their_rows():
    for said, start in (("how do I fix a loose stair tread", "A loose or squeaky stair tread"),
                        ("how do I fix squeaky stairs", "A loose or squeaky stair tread"),
                        ("how do I tape drywall seams", "Taping and mudding drywall"),
                        ("how do I hang a heavy picture", "Hanging something heavy")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_porch_steps_and_a_squeaky_floor_keep_their_rows():
    assert not (house_fixes.house_fix(None, "my porch steps are loose") or "").startswith("A loose or squeaky stair")
    assert house_fixes.house_fix(None, "how do I fix a squeaky floor").startswith("A squeaky floor")
