"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_nine.py — mixed day sweep 579, plumbing.

What it is: the fix from putting a day of plumbing questions through whole turns. What it does: checks that a wobbly
or loose toilet, said before the word "toilet", reaches core/house_fixes' older rocking toilet row, and a loose toilet
seat its own seat row (both widened), never each other's. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_wobbly_toilet_and_a_loose_seat_get_their_own_rows():
    for said, start in (("how do I fix a wobbly toilet", "A rocking toilet"),
                        ("how do I tighten a loose toilet", "A rocking toilet"),
                        ("how do I fix a loose toilet seat", "A loose toilet seat")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
