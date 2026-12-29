"""
tests/test_mixed_day_sweep_five_hundred_and_eighteen.py — mixed day sweep 518, pets and laundry.

What it is: the fixes from putting a day of pet and laundry questions through whole turns (the pets were all in code
already). What it does: checks that sap on clothes, a sweat stain and washing a pillow reach core/house_fixes' older
rows for them; a sap tap for syrup isn't the clothes route. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_laundry_questions_reach_their_rows():
    for said, start in (("how do I get sap out of clothes", "Sap or pitch on clothes"),
                        ("how do I remove a sweat stain", "Sweat stains"),
                        ("can I wash a pillow", "Washing pillows")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_collecting_sap_is_not_the_laundry_route():
    assert "house_fix" not in _routes("how do I get sap out of a maple tree")
