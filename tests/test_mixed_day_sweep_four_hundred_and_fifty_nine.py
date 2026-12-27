"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_nine.py — mixed day sweep 459, broth and soup.

What it is: the fixes from putting a day of broth and soup through whole turns. What it does: checks that broth's
fridge time, simmering, skimming and stock from a carcass reach the bone broth row (widened), a less salty soup the
salty row (widened), freezing soup in jars (it got the canning answer), broth that didn't gel and vegetable stock new
BAKING_DAY rows, and homemade soup's keeping time the cooked dish row; canning soup still gets the canning answer.
How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_broth_and_soup_reach_their_rows():
    for said, start in (("how long does broth last in the fridge", "Bone broth"),
                        ("how do I make stock from a chicken carcass", "Bone broth"),
                        ("how long do I simmer beef broth", "Bone broth"),
                        ("should I skim the fat off broth", "Bone broth"),
                        ("how do I make soup less salty", "Too much salt"),
                        ("can I freeze soup in mason jars", "Freezing soup in mason jars"),
                        ("my broth didn't gel", "Broth that didn't gel"),
                        ("what goes in vegetable stock", "Vegetable stock"),
                        ("how long is homemade soup good for", "A cooked dish in the fridge")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_canning_soup_still_gets_the_canning_answer():
    assert kitchen_making.making_food(None, "how do I can chicken soup").startswith("Canning soup")
