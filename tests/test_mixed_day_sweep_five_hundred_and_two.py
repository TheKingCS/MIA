"""
tests/test_mixed_day_sweep_five_hundred_and_two.py — mixed day sweep 502, after the holidays.

What it is: the fixes from putting a day of after-Christmas and New Year's questions through whole turns. What it
does: checks that taking the tree down, the needles and the ornaments get new core/house_fixes rows, the old tree
its older row (no route reached it), and hoppin' John a new core/kitchen_making row; a dead tree in the yard and the
goats eating needles stay out of them. How: the route list, house_fixes.house_fix and kitchen_making.making_food.
"""

from core import assistant_turn, house_fixes, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_after_the_holidays_reaches_its_rows():
    for said, start in (("how do I take down the christmas tree", "Taking the tree down"),
                        ("what do I do with the old christmas tree", "An old Christmas tree"),
                        ("how do I clean up pine needles", "Pine needles off the floor"),
                        ("how do I store ornaments", "Storing ornaments")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "how do I make hoppin john"
    assert "making_food" in _routes(said)
    assert kitchen_making.making_food(None, said).startswith("Hoppin' John")


def test_a_dead_tree_and_goats_are_not_the_christmas_rows():
    for said in ("how do I take down a dead tree", "the goats ate the pine needles"):
        reply = house_fixes.house_fix(None, said) or ""
        assert not reply.startswith(("Taking the tree down", "Pine needles off the floor")), said
