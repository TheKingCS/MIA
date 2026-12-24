"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_eight.py — mixed day sweep 378, Christmas Day.

What it is: the fixes from putting the holiday itself through whole turns. What it does: checks that gravy without
drippings gets its own answer (it got the drippings recipe), that carving, resting the ham, keeping food warm and
the leftover ham reach core/kitchen_making's new HOLIDAY_TABLE, that freezing leftover turkey and reheating a ham
reach answers that had no route, that the cat in the tree reaches a new pet row, and that cleaning up the wrapping
paper reads as what to do with it. How: the route list, reshaped, making_food, cook_time and pet_answer.
"""

from core import animal_facts, assistant_turn, kitchen_making, kitchen_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_gravy_without_drippings_is_not_the_drippings_recipe():
    assert kitchen_making.making_food(None, "how do I make gravy without drippings").startswith("Gravy without drippings")
    assert kitchen_making.making_food(None, "how do I make gravy").startswith("Gravy from drippings")


def test_the_holiday_meal_reaches_its_rows():
    for said, start in (("how do I carve a turkey", "Carving a turkey"),
                        ("how long should the ham rest", "Resting:"),
                        ("how do I keep the food warm until dinner", "Keeping food warm until dinner"),
                        ("what do I do with leftover ham", "Leftovers from the big meal"),
                        ("can I freeze leftover turkey", "Freezing cooked food")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
    said = "how do I reheat ham without drying it out"
    assert "cook_time" in _routes(said)
    assert kitchen_sums.cook_time(None, said).startswith("To keep a ham moist")


def test_the_cat_and_the_tree_and_the_wrapping_paper():
    said = "how do I keep the cat out of the tree"
    assert "pet_care" in _routes(said)
    assert animal_facts.pet_answer(said).startswith("Keeping the cat out of the tree")
    assert assistant_turn.reshaped("how do I clean up all this wrapping paper") == "what do I do with the wrapping paper"
