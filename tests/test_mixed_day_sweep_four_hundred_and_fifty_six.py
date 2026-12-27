"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_six.py — mixed day sweep 456, winterizing the house.

What it is: the fixes from putting a day of winterizing the house through whole turns. What it does: checks that
attic insulation, finding air leaks and closing vents reach core/house_fixes' answers (no route reached them), a good
temperature at night and insulating a basement older rows (widened), a cold floor core/offgrid_rules' cold floors,
and pipes in a crawlspace a new WINTER_HOUSE row. How: the route list, house_fixes.house_fix and
offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, house_fixes, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winterizing_the_house_reaches_its_rows():
    for said, start in (("how much insulation should my attic have", "Insulation R-values"),
                        ("where do I find air leaks in my house", "Finding air leaks"),
                        ("should I close the vents in unused rooms", "Closing vents in unused rooms"),
                        ("what's a good indoor temperature at night", "A thermostat in winter"),
                        ("how do I insulate my basement", "Insulating a basement wall"),
                        ("how do I insulate pipes in the crawlspace", "Pipes in a crawlspace")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said



def test_a_cold_floor_reaches_the_cold_floors_answer():
    said = "the floor is cold"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("Cold floors")
