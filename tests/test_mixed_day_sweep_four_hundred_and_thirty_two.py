"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_two.py — mixed day sweep 432, laundry in winter.

What it is: the fixes from putting winter laundry through whole turns. What it does: checks that the dryer vent, musty
towels and work-clothes stains reach core/house_fixes' answers no route reached, and that line-drying in winter, no
dryer, drying by the stove, a washer leaving clothes wet and the dryer at night reach its new WINTER_HOUSE rows, each
of which went to the model. (The smell of smoke in clothes, which got the house-fire reply, is checked in
tests/test_calm_checks.py with the floors' other narrowings.) How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_laundry_in_winter_reaches_its_rows():
    for said, start in (("can I hang clothes outside in winter", "Line-drying in winter"),
                        ("how do I dry clothes without a dryer", "Drying clothes without a dryer"),
                        ("how often should I clean the dryer vent", "Cleaning a dryer vent"),
                        ("how do I get the musty smell out of towels", "Smelly towels"),
                        ("can I use the wood stove to dry clothes", "Drying clothes by the wood stove"),
                        ("my clothes come out of the washer still wet", "Clothes still soaking after the wash"),
                        ("how do I get stains out of work clothes", "Stains out of work clothes"),
                        ("is it cheaper to run the dryer at night", "Running the dryer at night")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
