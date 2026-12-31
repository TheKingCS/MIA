"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_three.py — mixed day sweep 553, bread.

What it is: the fixes from putting a day of bread questions through whole turns. What it does: checks that bread
in a Dutch oven reaches core/kitchen_making's new row, bread without yeast, the bread-done temperature and a proofed
dough their older rows, and that a biscuit recipe stays the model's. How: the route list and making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_bread_questions_reach_their_rows():
    for said, start in (("how do I bake bread without yeast", "Bread with no yeast"),
                        ("how do I make bread in a dutch oven", "Bread in a Dutch oven"),
                        ("what temperature should bread be when it's done", "Bread is done when"),
                        ("how do I know if my dough has proofed enough", "Dough proofed and ready")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_biscuit_recipe_stays_the_models():
    assert kitchen_making.making_food(None, "how do I make biscuits") is None
