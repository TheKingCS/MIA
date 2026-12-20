"""Mixed day sweep two hundred and forty-three (2026-12-20), the kitchen: "how do I make the garden omelette" gave
the general omelet answer instead of his saved recipe, and "plan tacos for Thursday dinner" and "what's expiring
soon" went to the model. A saved recipe named is read back (ingredients, then steps; with no steps, the usual way
after it), a meal planned day-first is planned, and what's expiring is read from the pantry's own dates.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_forty_three.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, kitchen_making


def _routes(said):
    """The names of the code routes whose pattern reads `said`."""
    return [name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(said)]


def test_his_saved_recipe_is_read_back_by_name_with_its_steps():
    context = live_model_check._build_context()
    recipe = context.kitchen.add_recipe("Quillstew", instructions="Brown the meat, add the roots, simmer 2 hours.")
    context.kitchen.add_ingredient(recipe.recipe_id, "venison", 2, "lb")
    assert "making_food" in _routes("how do I make quillstew?")
    said = kitchen_making.making_food(context, "how do I make the quillstew?")
    assert said == "Quillstew: 2 lb venison. Brown the meat, add the roots, simmer 2 hours."


def test_a_saved_recipe_with_no_steps_is_followed_by_the_usual_way():
    context = live_model_check._build_context()
    context.kitchen.add_recipe("Quillloaf bread")
    said = kitchen_making.making_food(context, "how do I make quillloaf bread")
    assert said == "Your Quillloaf bread recipe has no ingredients or steps saved yet: add them in the Kitchen."
    context.kitchen.add_recipe("Quillfarm omelette")
    said = kitchen_making.making_food(context, "how do I make the quillfarm omelette")
    assert said.startswith("Your Quillfarm omelette recipe has no ingredients or steps saved yet: add them in the "
                           "Kitchen. The usual way: An omelet:")


def test_a_dish_that_isnt_his_keeps_the_general_answer():
    context = live_model_check._build_context()
    assert kitchen_making.making_food(context, "how do I make an omelette").startswith("An omelet:")
    assert kitchen_making.his_recipe(context, "how do I make a quillnothing") is None


def test_whats_expiring_is_read_from_the_pantrys_own_dates():
    context = live_model_check._build_context()
    soon = (date.today() + timedelta(days=2)).isoformat()
    context.kitchen.add_pantry_item("Quillcream", 1, "pint", expiration_date=soon)
    context.kitchen.add_pantry_item("Quillrice", 5, "lb", expiration_date=(date.today() + timedelta(days=90)).isoformat())
    assert assistant_turn._EXPIRING.match("what's expiring soon?")
    assert assistant_turn._EXPIRING.match("what should I use up first")
    said = assistant_turn._expiring(context)
    assert said.startswith("Use these first: ") and "Quillcream (in 2 days)" in said and "Quillrice" not in said


def test_a_meal_said_day_first_is_read_as_that_days_meal():
    import re

    said = re.sub(r"\b(for|on) (thursday)(?:'s)? (dinner)\b", r"for \3 \2", "plan tacos for Thursday dinner", flags=re.I)
    found = assistant_turn._PLAN_MEAL_SAID.match(said)
    assert found and found.group("meal") == "dinner" and found.group("day") == "Thursday"
