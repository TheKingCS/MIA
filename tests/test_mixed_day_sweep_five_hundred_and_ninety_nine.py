"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_nine.py — mixed day sweep 599, baking bread.

What it is: the fix from putting a day of bread-baking questions through whole turns. What it does: checks that a
too-sour sourdough, the temperature to bake bread and all-purpose flour for bread flour reach core/kitchen_making's
rows through the new making_food route (kitchen_swap's tables lack the flour, so that one fell through), and that a
recipe ("how do I make bread from scratch") stays the model's. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_baking_question_gets_its_row():
    for said, start in (("why is my sourdough so sour", "Sourdough too sour"),
                        ("what temperature to bake bread", "Baking bread, by the loaf"),
                        ("can I use all purpose flour instead of bread flour", "All-purpose flour for bread")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_bread_recipe_is_not_one_of_these_rows():
    said = "how do I make bread from scratch"
    assert kitchen_making.making_food(None, said) is None
