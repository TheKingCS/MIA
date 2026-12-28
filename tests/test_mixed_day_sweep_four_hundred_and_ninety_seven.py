"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_seven.py — mixed day sweep 497, sharpening.

What it is: the fix from putting a day of sharpening questions through whole turns (13 of 14 already answered in
code). What it does: checks that "my knife is dull" reaches core/kitchen_making's knife sharpening row, widened,
while a dull pocket knife stays out of it. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_dull_kitchen_knife_gets_the_sharpening_answer():
    for said in ("my knife is dull", "my knives are dull"):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith("Sharpening a kitchen knife"), said


def test_a_dull_pocket_knife_is_not_the_kitchen_answer():
    assert not (kitchen_making.making_food(None, "my pocket knife is dull") or "").startswith("Sharpening a kitchen knife")
