"""A two-hundred-and-twenty-third mixed day (2026-12-19): breakfast, the kitchen and the meal plan.

What it is: sweep 223 found "add the ingredients for venison chili to the grocery list" putting the words "the
ingredients for venison chili" on the list, "add the venison chili to Thursday's dinner" going to the model, "make the
garden omelette for breakfast on Saturday" made a calendar event, and "do I have eggs" going to the model.
What it does: checks a dish's ingredients are its saved recipe's (one he has no recipe for is asked about, never
listed as words), a saved recipe said with a day's meal goes on the meal plan (a meeting stays a calendar event),
and "do I have ...?" is his pantry's line when he has one. How: the turn's own replies (`_own_tool_reply`,
`_reminder_reply`) on the whole app's context (tests/live_model_check) with two recipes of its own.
"""

import pytest

from core import assistant_turn as turn


@pytest.fixture()
def context():
    """The whole app's context, with a Quill Chili (a pound of quill beans) and a Quill Omelette saved."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    names = {r.name for r in ctx.kitchen.all_recipes()}
    if "Quill Chili" not in names:
        chili = ctx.kitchen.add_recipe(name="Quill Chili", category="Dinner")
        ctx.kitchen.add_ingredient(chili.recipe_id, "quill beans", quantity=1, unit="lb")
    if "Quill Omelette" not in names:
        ctx.kitchen.add_recipe(name="Quill Omelette", category="Breakfast")
    return ctx


def test_a_dish_s_ingredients_are_its_recipe_s(context):
    said = turn._own_tool_reply(context, "add the ingredients for quill chili to the grocery list")
    assert said == "Added what you need for Quill Chili: quill beans."
    said = turn._own_tool_reply(context, "add the ingredients for quill lasagna to the grocery list")
    assert said.startswith("I don't have a recipe for quill lasagna saved")
    assert not any("ingredients" in g.name.lower() for g in context.kitchen.all_grocery_items())


def test_a_recipe_said_with_a_day_s_meal_goes_on_the_meal_plan(context):
    said = turn._own_tool_reply(context, "add the quill chili to Thursday's dinner")
    assert said.startswith("Quill Chili is on Thursday's dinner in the meal plan.")
    said = turn._reminder_reply(context, "make the quill omelette for breakfast on Saturday")
    assert said.startswith("Quill Omelette is on Saturday's breakfast in the meal plan.")
    assert turn._MEAL_DAY_SAID.match("add a meeting with the bank to Tuesday's calendar") is None


def test_do_i_have_is_the_pantry_s_line(context):
    context.assistant_actions.execute(context, "add_pantry_item", {"name": "Quillberry jam", "quantity": 3,
                                                                    "unit": "jars"})
    said = turn._own_tool_reply(context, "do we have any quillberry jam left")
    assert said == "Yes, in the pantry: Quillberry jam, 3 jars."
    assert turn._PANTRY_HAVE.match("do I have quillwhatsits") is not None
    assert turn._own_tool_reply(context, "do I have quillwhatsits") is None  # nothing of his: never a "no"
