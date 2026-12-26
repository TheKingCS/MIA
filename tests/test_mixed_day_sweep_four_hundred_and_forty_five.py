"""
tests/test_mixed_day_sweep_four_hundred_and_forty_five.py — mixed day sweep 445, the well and plumbing in winter.

What it is: the fixes from putting a winter of well water and pipes through whole turns. What it does: checks that the
water heater's temperature reaches core/house_fixes' answer no route reached, and insulating the pump house a new
WINTER_HOUSE row, each of which went to the model. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_pump_house_and_water_heater_reach_their_rows():
    for said, start in (("how do I insulate the pump house", "Insulating a pump house"),
                        ("what temperature should my water heater be", "Water heater temperature")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
