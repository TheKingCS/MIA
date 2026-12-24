"""
tests/test_mixed_day_sweep_three_hundred_and_seventy.py — mixed day sweep 370, the house heater and furnace.

What it is: the fixes from putting a cold house through whole turns. What it does: checks that heat not blowing warm,
a furnace banging, leaking, the thermostat's setting, a burning-dust smell and one cold room reach new
core/house_fixes furnace rows, and a pilot that "went out" the pilot row (each went to the model); and that a truck's
heater, the water heater, a coop's heater a cold fridge and a bare "heater" (a car's or the house's: sweep 71) stay off them. A furnace that "keeps turning on and off" reaches the older short-cycling row. How: house_fixes.house_fix and
the routes.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_furnace_troubles_reach_their_rows():
    for said, start in (("the furnace isn't blowing hot air", "Heat running but not warm"),
                        ("the house won't get warm", "Heat running but not warm"),
                        ("the furnace keeps turning on and off", "A furnace short cycling"),
                        ("the furnace is making a banging noise", "Furnace noises"),
                        ("what should I set the thermostat to", "A thermostat in winter"),
                        ("it smells like burning dust when the heat comes on", "A burning-dust smell"),
                        ("one room is colder than the rest", "One room colder"),
                        ("the furnace is leaking water", "Water under the furnace")):
        assert house_fixes.house_fix(None, said).startswith(start), said
    for said in ("the heat isn't blowing warm", "the house won't get warm", "what should I set the thermostat to",
                 "it smells like burning dust when the heat comes on", "one room is colder than the rest"):
        assert "house_fix" in _routes(said), said


def test_a_pilot_that_went_out_is_the_pilot_row():
    assert "Relighting a pilot" in house_fixes.house_fix(None, "the pilot light went out")


def test_others_heaters_stay_off_the_furnace_rows():
    assert house_fixes.house_fix(None, "the heater isn't blowing hot air") is None  # a car's or the house's: sweep 71
    assert house_fixes.house_fix(None, "the heater in the truck isn't blowing hot") is None
    assert house_fixes.house_fix(None, "the coop heater isn't getting warm") is None
    assert house_fixes.house_fix(None, "the water heater is making a popping noise").startswith("A water heater")
    assert house_fixes.house_fix(None, "the beer in the fridge is cold") is None
