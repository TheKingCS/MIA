"""Mixed day sweep two hundred and sixty-eight (2026-12-21), the kitchen: "add the venison chili ingredients to my
grocery list" put those words on the list, a meal planned was said only as "Planned.", "I'm making the venison chili
tonight" went to the model, and "what's for dinner tonight" gave recipe ideas with tonight's dinner already planned.
Now "the X ingredients" is the saved recipe's, the plan says what and when, "I'm making X tonight" plans tonight's
dinner (a saved recipe only), and a planned dinner is the answer.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_eight.py
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn


def test_the_recipe_s_ingredients_said_before_the_word_are_its_own():
    context = live_model_check._build_context()
    context.kitchen.add_recipe("Quillgoulash")
    said = assistant_turn._own_tool_reply(context, "add the quillgoulash ingredients to my grocery list")
    assert said is not None and "quillgoulash ingredients" not in said.lower()
    assert not any("ingredients" in g.name.lower() for g in context.kitchen.all_grocery_items())
    said = assistant_turn._own_tool_reply(context, "add the quillpie ingredients to the grocery list")
    assert said.startswith("I don't have a recipe for quillpie saved")


def test_making_a_saved_recipe_tonight_plans_it_and_then_answers_what_s_for_dinner():
    context = live_model_check._build_context()
    if getattr(context, "fitness", None) is None:
        return
    context.kitchen.add_recipe("Quillcurry")
    said = assistant_turn._own_tool_reply(context, "I'm making the quillcurry tonight")
    assert said.startswith("Planned Quillcurry for dinner today.")
    assert context.fitness.planned(date.today().isoformat())["dinner"]
    assert assistant_turn._own_tool_for(context, "what's for dinner tonight")[0] == "get_meal_plan"
    assert assistant_turn._MAKING_TONIGHT.match("I'm making dinner tonight").group("r") == "dinner"
    assert assistant_turn._own_tool_reply(context, "I'm making quillnothing tonight") is None
