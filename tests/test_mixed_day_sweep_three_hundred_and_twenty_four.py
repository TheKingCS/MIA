"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_four.py — mixed day sweep 324, firewood, heat and power.

What it is: the fixes from putting a winter's heat and power sentences through whole turns. What it does: checks that
"how much did the solar make today" reaches solar_made (it had been read as sales "that say solar"), and that "is it
cheaper to heat with wood or propane" reaches heat_cost, while "is it cheaper to buy or rent" stays buy_or_rent's.
How: the route list.
"""

from core import assistant_turn


def _routes(said):
    """Every own-tool route the sentence matches, by name."""
    return {n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)}


def test_the_solar_asked_is_the_solars():
    for said in ("how much did the solar make today", "how much did my solar panels produce this week"):
        assert "solar_made" in _routes(said), said


def test_cheaper_to_heat_with_one_or_the_other_is_the_comparison():
    for said in ("is it cheaper to heat with wood or propane", "would it be cheaper to heat with pellets or oil"):
        assert "heat_cost" in _routes(said), said
    assert "heat_cost" not in _routes("is it cheaper to buy or rent")
