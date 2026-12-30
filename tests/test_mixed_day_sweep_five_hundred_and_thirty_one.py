"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_one.py — mixed day sweep 531, the house in winter.

What it is: the fixes from putting a winter evening's house questions through whole turns. What it does: checks that
fogged windows, the heat while away and a baseboard heater's smell reach core/house_fixes' condensation, thermostat
and burning-dust rows (each widened), and a cold room, insulating a window and the thermostat at night its older
rows; a truck's fogged windows and leaving the house stay out. How: the route list and house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_house_questions_reach_their_rows():
    for said, start in (("the windows are fogging up inside", "Condensation on windows"),
                        ("how warm should I keep the house when I'm gone", "A thermostat in winter"),
                        ("the baseboard heater smells", "A burning-dust smell"),
                        ("why is one room colder than the others", "One room colder"),
                        ("how do I insulate a window", "A drafty window"),
                        ("what temperature should the thermostat be at night", "Thermostat settings")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_truck_window_and_leaving_the_house_are_not_these_rows():
    for said in ("the truck windows are fogging up", "what time should I leave the house"):
        assert not (house_fixes.house_fix(None, said) or "").startswith(("Condensation", "A thermostat")), said
