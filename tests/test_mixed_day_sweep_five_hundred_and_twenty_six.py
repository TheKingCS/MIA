"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_six.py — mixed day sweep 526, house wiring.

What it is: the fixes from putting a day of household wiring questions through whole turns. What it does: checks that
a 100 watt bulb in a 60 watt fixture reaches core/house_fixes' new rating row, and what a three-way switch is its
older three-way row; a bulb's power use and a plain lamp question stay out. How: the route list and
house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_wiring_questions_reach_their_rows():
    for said, start in (("can I put a 100 watt bulb in a 60 watt fixture", "A fixture's watt rating is about heat"),
                        ("what is a three way switch", "Wiring a three-way switch")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_bulbs_power_use_is_not_the_rating_row():
    for said in ("how much power does a 100 watt bulb use", "can I put a 60 watt bulb in a lamp"):
        assert not (house_fixes.house_fix(None, said) or "").startswith("A fixture's watt rating"), said
