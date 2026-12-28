"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_seven.py — mixed day sweep 487, heating and cooling.

What it is: the fixes from putting a day of furnace, heat pump and thermostat trouble through whole turns. What it
does: checks that a furnace "cycling" on and off reaches core/house_fixes' short-cycling row (widened), a cold room
its older row (no route reached it), and ice on a heat pump a new row; a heat pump blowing cold air and a frosty
freezer keep their rows. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_heating_reaches_its_rows():
    for said, start in (("the furnace keeps cycling on and off", "A furnace short cycling"),
                        ("one room is always cold", "One room colder than the rest"),
                        ("there's ice on the heat pump", "Ice on a heat pump")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_the_near_misses_keep_their_rows():
    assert house_fixes.house_fix(None, "the heat pump is blowing cold air").startswith("A heat pump blowing cool air")
    assert house_fixes.house_fix(None, "the freezer has ice build up").startswith("A freezer frosting up")
