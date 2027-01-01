"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_eight.py — mixed day sweep 568, homemade food.

What it is: the fixes from putting a day of homemade food questions through whole turns. What it does: checks that
keeping bone broth in the fridge reaches core/kitchen_making's bone-broth row (widened), that chicken stock in the
fridge gets that row and no longer the raw meat one, and that raw chicken and ground beef keep the raw meat row.
How: the route list and making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_keeping_broth_reaches_the_broth_row():
    said = "how long can I keep bone broth in the fridge"
    assert "making_food" in _routes(said)
    assert kitchen_making.making_food(None, said).startswith("Bone broth")


def test_chicken_stock_is_the_broth_not_raw_meat():
    assert kitchen_making.making_food(None, "how long does chicken stock last in the fridge").startswith("Bone broth")


def test_raw_chicken_and_ground_beef_keep_the_raw_meat_row():
    for said in ("how long does raw chicken last in the fridge", "how long does ground beef last in the fridge"):
        assert kitchen_making.making_food(None, said).startswith("Raw meat in the fridge"), said
