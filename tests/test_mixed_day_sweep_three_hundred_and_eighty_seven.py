"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_seven.py — mixed day sweep 387, a baking day.

What it is: the fixes from putting a day of baking through whole turns. What it does: checks that freezing bread dough
(which got freezing baked bread), a flaky pie crust and bread flour against all-purpose reach core/kitchen_making's new
BAKING_DAY rows, each of which went to the model, that freezing baked bread and making bread flour keep their own
answers, and that a whole recipe (biscuits, a pie crust, cinnamon rolls) stays the model's, as earlier sweeps decided. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_baking_day_reaches_its_rows():
    for said, start in (("can I freeze bread dough", "Freezing bread dough"),
                        ("how do I make pie crust flaky", "A flaky pie crust"),
                        ("what's the difference between bread flour and all purpose", "Bread flour has more protein")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_freezing_bread_and_making_bread_flour_keep_their_answers():
    assert kitchen_making.making_food(None, "can I freeze bread").startswith("Freezing bread:")
    assert not kitchen_making.making_food(None, "how do I make bread flour from all purpose").startswith("Bread flour has")


def test_a_whole_recipe_stays_the_models():
    for said in ("how do I make biscuits", "how do I make a pie crust", "how do I make cinnamon rolls"):
        assert kitchen_making.making_food(None, said) is None, said
