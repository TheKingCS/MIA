"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_eight.py — mixed day sweep 478, bread.

What it is: the fixes from putting a day of bread and sourdough through whole turns. What it does: checks that hooch,
dense sourdough and a loaf spread flat reach core/kitchen_making's older rows (no route reached them), feeding a
starter and a loaf's done temperature its widened rows, and dough proofed, a crisp crust and all-purpose flour for
bread new rows; a pie's or a pizza's crust stays off the bread's crust row. How: the route list and
kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bread_reaches_its_rows():
    for said, start in (("there's liquid on top of my starter", "Liquid on top of a starter is hooch"),
                        ("how often do I feed my starter", "Feeding a sourdough starter"),
                        ("my sourdough is too dense", "Dense bread"),
                        ("how do I know when the dough is proofed", "Dough proofed and ready to bake"),
                        ("how do I get a crispy crust", "A crisp bread crust"),
                        ("can I use all purpose flour for bread", "All-purpose flour for bread"),
                        ("why did my loaf spread flat", "A loaf that spread flat"),
                        ("what temperature should bread be done at", "Bread is done when")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_pie_or_pizza_crust_is_not_the_breads():
    for said in ("my pie crust is too soft", "how do I get a crispy pizza crust"):
        assert not (kitchen_making.making_food(None, said) or "").startswith("A crisp bread crust"), said
