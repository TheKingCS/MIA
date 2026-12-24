"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_six.py — mixed day sweep 366, Christmas Eve's kitchen.

What it is: the fixes from putting Christmas Eve through whole turns. What it does: checks that "how long will
leftovers keep" reaches the leftovers answer core/kitchen_making already had, and that keeping a ham from drying out
gets its own ham row in core/kitchen_sums (each went to the model), without changing the ham's cooking time. How: the
route list, kitchen_sums.cook_time and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making, kitchen_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_how_long_leftovers_keep_is_routed():
    for said in ("how long will leftovers keep", "how long do leftovers last in the fridge?"):
        assert "making_food" in _routes(said), said
    assert kitchen_making.making_food(None, "how long will leftovers keep").startswith("Leftovers in the fridge")


def test_a_ham_kept_moist_has_its_own_answer():
    assert "cook_time" in _routes("how do I keep the ham from drying out")
    assert kitchen_sums.cook_time(None, "how do I keep the ham from drying out").startswith("To keep a ham moist")
    assert kitchen_sums.cook_time(None, "how long to cook a 10 pound ham").startswith("Most store hams")
