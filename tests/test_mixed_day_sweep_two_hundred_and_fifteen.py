"""A two-hundred-and-fifteenth mixed day (2026-12-19): cooking and the kitchen.

What it is: sweep 215 found "what recipes do I have" and "what's in my chili recipe" going to the model though his
recipes are kept, "You have 2 recipe(s)" said, and "how long does chili last in the fridge", "can I freeze cooked
rice" and "can I freeze chili" going to the model.
What it does: checks his recipes are listed and one read back by route, the count said in plain words, and a cooked
dish's keeping and freezing answered and routed. How: the list_recipes and show_recipe routes in core/assistant_turn,
core/assistant_domain_actions._action_list_recipes, and `COOKING` and the making_food route.
"""

from types import SimpleNamespace

from core import assistant_domain_actions, kitchen_making
from core import assistant_turn as turn


def _routes(words):
    """The own-tool routes whose patterns find these words."""
    return [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]


def test_his_recipes_are_listed_and_read_back():
    for words in ("what recipes do I have", "list my recipes", "show me my recipes"):
        assert "list_recipes" in _routes(words), words
    assert "show_recipe" in _routes("what's in my chili recipe")


def test_the_recipe_count_is_said_plainly():
    recipe = SimpleNamespace(name="Quill Chili", category="Dinner", locked=False)
    kitchen = SimpleNamespace(all_recipes=lambda: [recipe])
    assert assistant_domain_actions._action_list_recipes(SimpleNamespace(kitchen=kitchen), {}) == (
        "You have 1 recipe: Quill Chili.")


def test_a_cooked_dish_kept_or_frozen_is_answered():
    for words in ("how long does chili last in the fridge", "can I freeze cooked rice", "can I freeze chili"):
        assert "making_food" in _routes(words), words
    assert kitchen_making.making_food(None, "how long does chili last in the fridge").startswith("A cooked dish")
    assert kitchen_making.making_food(None, "can I freeze cooked rice").startswith("Freezing cooked food")
    assert kitchen_making.making_food(None, "how long do leftovers last in the fridge").startswith("Leftovers")
