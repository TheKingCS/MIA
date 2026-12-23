"""
tests/test_mixed_day_sweep_three_hundred_and_forty_nine.py — mixed day sweep 349, the house in winter.

What it is: the fixes from putting a winter house through whole turns. What it does: checks that ice along the roof's
edge is read as ice dams and a cold house said by its temperature or "freezing" as a house that won't warm up (both
went to the model), that a warm house is left as said, and that "how much propane is left in the tank" reaches his
tank's reading. How: reshaped and the route list.
"""

from core import assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_ice_on_the_roof_and_a_cold_house_are_read_as_their_answers():
    assert assistant_turn.reshaped("there's ice on the roof edge") == "there are ice dams on my roof"
    assert assistant_turn.reshaped("there are icicles hanging off the gutters") == "there are ice dams on my roof"
    assert assistant_turn.reshaped("the house is 55 degrees") == "the house is cold"
    assert assistant_turn.reshaped("my house is freezing") == "the house is cold"
    assert assistant_turn.reshaped("the house is 72 degrees") == "the house is 72 degrees"


def test_propane_left_in_the_tank_is_routed():
    assert "get_energy" in _routes("how much propane is left in the tank")
