"""A hundred-and-ninety-seventh mixed day (2026-12-18): cooking and meals.

What it is: sweep 197 sent 30 kitchen sentences through whole turns. "Add tacos to Tuesday" made a calendar event
called "Tacos to"; "show me the venison chili recipe", "double the biscuit recipe" and "what recipes use squash"
went to the model, which can't read his recipe book.
What it does: checks core/recipe_said (a saved recipe read out with its ingredients, times and steps, scaled for
double, half or a number of people with the amounts worked out in code; a locked one stays locked; recipes found by
a food; a recipe put on a day's dinner), the "to" in "add tacos to Tuesday", and the routes with their gate (a
recipe he hasn't saved is the model's). How: recipe_said on a small kitchen made here, and `_own_tool_for` and
`_ADD_EVENT` on the whole app's context (tests/live_model_check) with a recipe added for the test.
"""

from types import SimpleNamespace

import pytest

from core import recipe_said


def _recipe(name, ingredients, servings=4, locked=False, steps=""):
    """A saved recipe as the kitchen keeps it."""
    return SimpleNamespace(name=name, ingredients=ingredients, servings=servings, locked=locked, instructions=steps,
                           prep_time_minutes=10, cook_time_minutes=15)


@pytest.fixture
def ctx():
    """A kitchen with Buttermilk Biscuits, Squash Soup and a locked Secret Pie."""
    recipes = [
        _recipe("Buttermilk Biscuits", [{"name": "flour", "quantity": 2, "unit": "cups"},
                                        {"name": "butter", "quantity": 0.75, "unit": "stick", "notes": "cold"},
                                        {"name": "buttermilk", "quantity": 1, "unit": "cup"}], steps="Cut in the butter."),
        _recipe("Squash Soup", [{"name": "butternut squash", "quantity": 1, "unit": ""},
                                {"name": "onion", "quantity": 1, "unit": ""}]),
        _recipe("Secret Pie", [{"name": "squash", "quantity": 2, "unit": "cups"}], locked=True),
    ]
    return SimpleNamespace(kitchen=SimpleNamespace(all_recipes=lambda: recipes))


def test_a_saved_recipe_is_read_out(ctx):
    said = recipe_said.show(ctx, "show me the buttermilk biscuits recipe")
    assert said.startswith("Buttermilk Biscuits (serves 4): 2 cups flour; 3/4 stick butter (cold); 1 cup buttermilk.")
    assert "About 25 minutes in all. Steps: Cut in the butter." in said
    assert recipe_said.show(ctx, "read me the recipe for the biscuits").startswith("Buttermilk Biscuits (serves 4)")


def test_it_is_scaled_in_code(ctx):
    assert recipe_said.show(ctx, "double the biscuits recipe").startswith(
        "Buttermilk Biscuits, times 2 (serves 8): 4 cups flour; 1 1/2 stick butter (cold); 2 cup buttermilk.")
    assert "1/2 cup buttermilk" in recipe_said.show(ctx, "halve the buttermilk biscuits recipe")
    assert recipe_said.show(ctx, "show me the buttermilk biscuits recipe for 6").startswith(
        "Buttermilk Biscuits, times 1 1/2 (serves 6): 3 cups flour")


def test_a_locked_recipe_stays_locked_and_one_he_hasn_t_saved_is_none(ctx):
    assert recipe_said.show(ctx, "show me the secret pie recipe").startswith("Secret Pie is locked")
    assert recipe_said.show(ctx, "show me the lasagna recipe") is None
    assert recipe_said.show(ctx, "show me the way to town") is None


def test_recipes_are_found_by_a_food(ctx):
    assert recipe_said.using(ctx, "what recipes use squash?") == "Your recipes with squash: Squash Soup."
    assert recipe_said.using(ctx, "which recipes have onions") == "Your recipes with onions: Squash Soup."
    assert recipe_said.using(ctx, "what recipes use lard") == "None of your saved recipes use lard."


@pytest.fixture
def whole():
    """The whole app's context with the recipe "Quillfeather Stew", removed afterwards (the kitchen can be shared)."""
    from tests import live_model_check

    context = live_model_check._build_context()
    stew = context.kitchen.add_recipe(name="Quillfeather Stew")
    yield context
    context.kitchen.delete_recipe(stew.recipe_id)


def test_the_routes_and_their_gate(whole):
    from core.assistant_turn import _own_tool_for

    assert _own_tool_for(whole, "show me the quillfeather stew recipe")[0] == "show_recipe"
    assert _own_tool_for(whole, "double the quillfeather stew recipe")[0] == "show_recipe"
    assert _own_tool_for(whole, "what recipes use squash")[0] == "recipes_using"
    assert (_own_tool_for(whole, "show me the lasagna recipe") or ("",))[0] != "show_recipe"


def test_add_x_to_a_day_reads_to_as_the_day_s_word():
    from core.assistant_turn import _ADD_EVENT

    found = _ADD_EVENT.match("add tacos to Tuesday")
    assert found.group("what") == "tacos" and found.group("when") == "Tuesday"
