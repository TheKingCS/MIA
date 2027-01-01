"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_three.py — mixed day sweep 583, cooking.

What it is: the fix from putting a day of cooking questions through whole turns. What it does: checks that how long to
cook a steak, roast potatoes or bake bacon reaches core/kitchen_making's older rows through a new making_food route,
and that a recipe ("how do I make pancakes from scratch") is still never answered from those rows. How: the route list
and making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_how_long_for_a_steak_potatoes_and_bacon_get_the_older_rows():
    for said, start in (("how long do I cook a steak for medium rare", "Cooking a steak"),
                        ("how long should I grill a steak", "Grilling a steak"),
                        ("how long do I roast potatoes", "Roasting vegetables"),
                        ("how long do I cook bacon in the oven", "Bacon in the oven")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_recipe_is_still_not_answered_from_the_rows():
    assert not kitchen_making.making_food(None, "how do I make pancakes from scratch")
