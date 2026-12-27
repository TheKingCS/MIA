"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_six.py — mixed day sweep 476, mice and rats.

What it is: the fixes from putting a day of mice and rats through whole turns. What it does: checks that
mouse-proofing, sealing holes, droppings found in a drawer and the best bait reach core/house_fixes' older rows
(widened, or no route reached them), mothballs and peppermint oil its new rows, and rats in the coop core/animal_care's
row; a camper stays off the house's rows. How: the route list, house_fixes.house_fix and animal_care.care_rule.
"""

from core import animal_care, assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_mice_and_rats_reach_their_rows():
    for said, start in (("how do I mouse-proof the garage", "Mice: seal the way in first"),
                        ("how do I seal mouse holes", "Mice: seal the way in first"),
                        ("there are droppings in the drawer", "Cleaning up after mice safely"),
                        ("what bait works best for mouse traps", "The best mouse trap"),
                        ("are mothballs safe", "Mothballs: not safe"),
                        ("is peppermint oil good for mice", "Peppermint oil for mice")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "rats are in the chicken coop"
    assert _routes(said)[0] == "animal_care"
    assert animal_care.care_rule(None, said).startswith("Mice or rats in the barn or coop")


def test_a_camper_stays_off_the_house():
    assert house_fixes.house_fix(None, "how do I keep mice out of the camper") is None
