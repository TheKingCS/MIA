"""
tests/test_mixed_day_sweep_three_hundred_and_thirty_eight.py — mixed day sweep 338, house repairs.

What it is: the fixes from putting a day of fixing things around the house through whole turns. What it does: checks
that "what size furnace filter do I need" is answered from the print on the filter and routed to house_fix (it was
taken by the salvage water filter's route and given nothing), and that a water filter question still reaches that
route while a furnace, oil or air filter never does. How: house_fixes.house_fix and the route list.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words, in order."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_furnace_filters_size_is_answered_and_routed():
    said = "what size furnace filter do I need"
    assert house_fixes.house_fix(None, said).startswith("The size is printed on the edge of the filter")
    assert _routes(said)[0] == "house_fix"


def test_the_water_filter_route_keeps_to_water():
    assert "rig_filter" in _routes("how do I filter creek water")
    for said in ("what size furnace filter do I need", "when should I change the oil filter",
                 "where is the air filter on the truck"):
        assert "rig_filter" not in _routes(said), said
