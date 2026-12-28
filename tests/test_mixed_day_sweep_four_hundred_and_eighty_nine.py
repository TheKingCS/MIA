"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_nine.py — mixed day sweep 489, doors and windows.

What it is: the fixes from putting a day of doors and windows through whole turns. What it does: checks that a
drafty window reaches core/house_fixes' older row (no route reached it), a storm door closing too fast its widened
row, and a window that won't open, a beeping garage opener, a key that won't turn and a sliding glass or patio door
new rows; a barn or shed door, a bare "sliding door" and a car's ignition key keep theirs. How: the route list and
house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_doors_and_windows_reach_their_rows():
    for said, start in (("the window won't open", "A window that won't open"),
                        ("there's a draft from the window", "A drafty window"),
                        ("the garage door opener beeps", "A garage door opener beeping"),
                        ("my key won't turn in the lock", "A key that won't turn"),
                        ("the storm door closes too fast", "A storm door that's broken"),
                        ("the patio door is hard to slide", "A sliding glass door")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    assert house_fixes.house_fix(None, "the sliding glass door sticks").startswith("A sliding glass door")


def test_barn_doors_and_car_keys_keep_their_own():
    for said in ("the barn door is stuck", "the shed door is stuck", "the sliding door is hard to open"):
        assert house_fixes.house_fix(None, said).startswith("A sliding barn door"), said
    assert not (house_fixes.house_fix(None, "my car key won't turn in the ignition") or "").startswith("A key that")
