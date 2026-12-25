"""
tests/test_mixed_day_sweep_four_hundred_and_nine.py — mixed day sweep 409, the canning shelf.

What it is: the fixes from putting a winter's canning shelf through whole turns. What it does: checks that a jar that
didn't seal and jars losing liquid (core/kitchen_making's siphoning row, widened) reach answers no route reached, and
that storing canned goods and canning at altitude reach new STORE_UP rows, each of which went to the model. How: the
route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_canning_shelf_reaches_its_rows():
    for said, start in (("is it safe if a jar didn't seal", "Jars that didn't seal"),
                        ("how do I store canned goods", "Storing home-canned food"),
                        ("why did my jars lose liquid", "Liquid lost from jars"),
                        ("what altitude adjustment for canning", "Canning above 1,000 ft")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
