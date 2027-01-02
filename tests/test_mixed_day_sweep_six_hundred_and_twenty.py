"""
tests/test_mixed_day_sweep_six_hundred_and_twenty.py — mixed day sweep 620, small house repairs.

What it is: the fix from putting a day of small house repairs through whole turns. What it does: checks that a loose
door knob said adjective first gets core/house_fixes' loose doorknob row (widened) and a sliding glass door that sticks
its new row (it got the barn door answer), through a route, while a barn door, a bare "sliding door" (sweep 489's, on a
homestead) and replacing a knob keep their own.
How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_loose_knob_and_a_sticking_patio_door_get_their_rows():
    for said, start in (("how do I fix a loose door knob", "A loose doorknob"),
                        ("how do I fix a sliding glass door that sticks", "A sliding glass door that sticks"),
                        ("the patio door is hard to open", "A sliding glass door that sticks")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_barn_door_and_a_new_knob_keep_their_own_rows():
    assert house_fixes.house_fix(None, "the barn door is stuck").startswith("A sliding barn door stuck")
    assert house_fixes.house_fix(None, "how do I fix a sliding door that sticks").startswith("A sliding barn door")
    assert house_fixes.house_fix(None, "how do I replace a door knob").startswith("Replacing a door knob")
