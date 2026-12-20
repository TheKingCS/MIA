"""Mixed day sweep two hundred and fifty-nine (2026-12-20), the kitchen: "I used 2 cups of flour" went to the model, and
on a Sunday "what's on the meal plan this week" missed tomorrow's planned dinner (the plan's week had ended that
day). Pantry food used comes off what's left, in its own unit or by the cup for a food kept by the pound, and the
meal plan's "this week" is the seven days from today. Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_nine.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, meal_plan


def test_pantry_food_used_comes_off_whats_left_by_the_cup_or_the_pound():
    context = live_model_check._build_context()
    context.kitchen.add_pantry_item("Quill cornmeal", quantity=5, unit="lb")
    said = assistant_turn._pantry_used(context, "I used 2 cups of quill cornmeal")
    assert said == "Took 2 cups (about 0.61 lb) of Quill cornmeal off the pantry: 4.39 lb left."
    assert assistant_turn._pantry_used(context, "I used 8 ounces of quill cornmeal").endswith(": 3.89 lb left.")
    assert assistant_turn._pantry_used(context, "I used 2 cups of quillnothing") is None


def test_this_weeks_meal_plan_is_the_seven_days_from_today():
    context = live_model_check._build_context()
    sunday = date(2026, 12, 20)
    recipe = context.kitchen.add_recipe("Quill stew")
    context.fitness.plan_meal((sunday + timedelta(days=1)).isoformat(), "dinner", recipe.recipe_id)
    said = meal_plan.say(context, "what's on the meal plan this week", sunday)
    assert said.startswith("The meal plan for this week: Monday: ") and "dinner: Quill stew" in said  # shared plan
