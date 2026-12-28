"""
tests/test_mixed_day_sweep_five_hundred_and_one.py — mixed day sweep 501, the well and the water.

What it is: the fixes from putting a day of well and household water questions through whole turns. What it does:
checks that sediment (widened), cloudy well water and changing the filter reach core/water_system's older rows (no
route reached them), and checking the pressure tank and a softener using too much salt new rows; replacing a tank
and a waterlogged one keep theirs, and a bare "the water is cloudy" stays the model's. How: the route list and water_system.water_rule.
"""

from core import assistant_turn, water_system


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_water_reaches_its_rows():
    for said, start in (("the water has sediment", "Sand in the water"),
                        ("the well water is cloudy", "Cloudy water"),
                        ("how do I change the whole house filter", "Changing water filters"),
                        ("the water softener is using too much salt", "A water softener using too much salt"),
                        ("how do I check the pressure tank", "Checking a well's pressure tank")):
        assert "water_rule" in _routes(said), said
        assert water_system.water_rule(said).startswith(start), said


def test_replacing_and_waterlogged_tanks_keep_their_rows():
    assert water_system.water_rule("how do I replace a pressure tank").startswith("Installing a well pressure tank")
    assert water_system.water_rule("the pressure tank is waterlogged").startswith("A waterlogged pressure tank")
    assert "water_rule" not in _routes("the water is cloudy")
