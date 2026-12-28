"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_two.py — mixed day sweep 482, bugs in the house.

What it is: the fixes from putting a day of household bugs through whole turns. What it does: checks that pantry
moths and carpenter ants reach core/house_fixes' older rows (no route reached them), mosquitoes its widened row,
boxelder bugs a new row, and gnats in houseplants core/crop_growing; mosquitoes near chickens or in a tank, and bites,
stay off the yard's row. How: the route list, house_fixes.house_fix and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_house_bugs_reach_their_rows():
    for said, start in (("there are moths in my pantry", "Pantry moths"),
                        ("there are boxelder bugs everywhere", "Boxelder bugs"),
                        ("how do I keep mosquitoes away", "Fewer mosquitoes in a yard"),
                        ("there are carpenter ants in the porch", "Carpenter ants")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "how do I get rid of gnats in my houseplants"
    assert _routes(said)[0] == "grow_rule"
    assert crop_growing.grow_rule(None, said).startswith("Bugs on houseplants")


def test_mosquitoes_near_animals_or_bites_are_not_the_yards():
    for said in ("how do I keep mosquitoes away from my chickens", "how do I treat mosquito bites",
                 "how do I keep mosquitoes out of the stock tank"):
        assert not (house_fixes.house_fix(None, said) or "").startswith("Fewer mosquitoes"), said
