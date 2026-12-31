"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_one.py — mixed day sweep 551, the well.

What it is: the fixes from putting a day of well and water-system questions through whole turns. What it does:
checks that drinking well water after a flood reaches core/water_system's new row (don't drink it until it's shocked
and tested), changing a whole-house filter its older filter row, and insulating a pump house core/house_fixes' row.
How: the route list, water_rule and house_fix.
"""

from core import assistant_turn, house_fixes, water_system


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_well_questions_reach_their_rows():
    for said, start in (("can I drink water from my well after a flood", "A well after a flood"),
                        ("how do I change a whole house water filter", "Changing water filters")):
        assert "water_rule" in _routes(said), said
        assert water_system.water_rule(said).startswith(start), said
    assert "coliform" in water_system.water_rule("can I drink water from my well after a flood")


def test_insulating_a_pump_house_is_house_fix():
    said = "how do I insulate a pump house"
    assert "house_fix" in _routes(said)
    assert house_fixes.house_fix(None, said).startswith("Insulating a pump house")
