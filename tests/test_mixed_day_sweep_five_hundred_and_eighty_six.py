"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_six.py — mixed day sweep 586, house repairs.

What it is: the fix from putting a day of house repair questions through whole turns. What it does: checks that
hanging a picture level gets core/house_fixes' new row and unsticking a window its older painted shut row (widened),
both through a new house_fix route, while a heavy mirror keeps its own row. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_picture_hung_level_and_a_stuck_window_get_their_rows():
    for said, start in (("how do I hang a picture level", "Hanging a picture level"),
                        ("how do I hang pictures straight", "Hanging a picture level"),
                        ("how do I unstick a window", "A window that won't open")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_heavy_mirror_keeps_its_own_row():
    assert house_fixes.house_fix(None, "how do I hang a heavy mirror level").startswith("Hanging something heavy")
