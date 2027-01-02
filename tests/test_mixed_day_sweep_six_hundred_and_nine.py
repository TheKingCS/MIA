"""
tests/test_mixed_day_sweep_six_hundred_and_nine.py — mixed day sweep 609, house repairs and appliances.

What it is: the fix from putting a day of repair and appliance questions through whole turns. What it does: checks
that "why does my outlet not work" reaches core/house_fixes' dead-outlet row (widened), that "why won't my washer
spin" reaches its washer row (widened), and that the ice maker reaches its row, through a new route. How: the route
list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_appliance_question_gets_its_row():
    for said, start in (("why does my outlet not work", "An outlet with no power"),
                        ("why won't my washer spin", "A washer that won't spin"),
                        ("why does my ice maker not work", "An ice maker not working")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_washer_that_spins_fine_is_not_the_trouble():
    assert not (house_fixes.house_fix(None, "how long does a washer spin cycle take") or "").startswith(
        "A washer that won't spin")
