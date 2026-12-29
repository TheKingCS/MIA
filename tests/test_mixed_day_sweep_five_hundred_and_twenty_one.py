"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_one.py — mixed day sweep 521, the well and the water.

What it is: the fix from putting a day of well, pump and water questions through whole turns. What it does: checks
that sand in the water reaches core/water_system's older sand row, and that this sweep's route leaves a bare "the pump
keeps cycling" alone (a sump, pool or heat pump as likely as the well's). How: the route list and
water_system.water_rule.
"""

from core import assistant_turn, water_system


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sand_in_the_water_reaches_its_row():
    for said in ("there is sand in the water", "why is there sand in my water"):
        assert "water_rule" in _routes(said), said
        assert water_system.water_rule(said).startswith("Sand in the water"), said


def test_the_sand_route_leaves_a_bare_cycling_pump_alone():
    sand = next(p for n, p, *_ in assistant_turn._OWN_TOOLS if n == "water_rule" and "grit" in p.pattern)
    assert not sand.search("the pump keeps cycling")
