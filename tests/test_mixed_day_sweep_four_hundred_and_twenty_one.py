"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_one.py — mixed day sweep 421, a winter's heating bill.

What it is: the fixes from putting a winter's heating bill through whole turns. What it does: checks that finding air
leaks, a ceiling fan in winter, sealing doors and thermal curtains reach core/house_fixes' answers no route reached,
and that plastic on the windows and a heat pump in the cold reach its new WINTER_HOUSE rows, each of which went to the
model; a car's window stays out. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_winters_heating_bill_reaches_its_rows():
    for said, start in (("should I put plastic on my windows", "Plastic on the windows"),
                        ("how do I find drafts in my house", "Finding air leaks"),
                        ("is a heat pump good in the cold", "A heat pump in the cold"),
                        ("should I run my ceiling fan in winter", "A ceiling fan's direction"),
                        ("how do I seal around my doors", "Weatherstripping a door"),
                        ("do thermal curtains work", "Curtains do keep heat in")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_a_cars_window_is_not_the_houses():
    assert not (house_fixes.house_fix(None, "the plastic on my car window") or "").startswith("Plastic on the windows")
