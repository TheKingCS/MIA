"""
tests/test_mixed_day_sweep_four_hundred_and_seventeen.py — mixed day sweep 417, bread in winter.

What it is: the fixes from putting a winter of bread and sourdough through whole turns. What it does: checks that a
crust "so hard" reaches core/kitchen_making's hard crust (widened; a pie crust keeps its own), and that the oven's heat
for bread and keeping a starter in the fridge reach its new BAKING_DAY rows, each of which went to the model. How:
the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bread_in_winter_reaches_its_rows():
    for said, start in (("what temperature do I bake bread at", "Baking bread, by the loaf"),
                        ("how do I store sourdough starter in the fridge", "A sourdough starter in the fridge"),
                        ("why is my crust so hard", "A crust too hard")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_pie_crust_keeps_its_own_answer():
    assert kitchen_making.making_food(None, "why is my pie crust so hard").startswith("A tough pie crust")
