"""A two-hundred-and-ninety-second mixed day (2026-12-21): the kitchen.

What it is: sweep 292 found "we're low on quillbran" setting the pantry's 10 lb of flour to none (as "we're out of flour"
does), and "add venison chili to the meal plan for Thursday" made a calendar event titled "Venison chili to the meal
plan" instead of planning the meal.
What it does: checks "low on" puts it on the grocery list and keeps the pantry's count, "out of" still sets it to
none, and a saved recipe added to the meal plan for a day is that day's dinner (or the meal said), never an event.
How: `_own_tool_reply` on the whole app's context, and `_MEAL_PLAN_ADD`.
"""

from core import assistant_turn
from tests import live_model_check


def _context(name):
    """The whole app's context with 10 lb of the named flour in the pantry (a name of each test's own: the grocery
    list is shared)."""
    context = live_model_check._build_context()
    context.kitchen.add_pantry_item(name, 10, "lbs")
    return context


def _flour(context, name):
    """The pantry's item by that name."""
    return next(i for i in context.kitchen.all_pantry_items() if i.name.lower() == name.lower())


def test_low_on_keeps_the_pantry_s_count():
    """Its pantry item a name of its own (Quillbran: sweep 261's Quillmeal shares the grocery list)."""
    context = _context("Quillbran")
    had = float(_flour(context, "Quillbran").quantity)
    said = assistant_turn._own_tool_reply(context, "we're low on quillbran")
    assert said and "grocery list" in said and "set it to none" not in said
    assert float(_flour(context, "Quillbran").quantity) == had


def test_out_of_still_sets_it_to_none():
    context = _context("Quillgrits")
    said = assistant_turn._own_tool_reply(context, "we're out of quillgrits")
    assert said and "set it to none" in said
    assert float(_flour(context, "Quillgrits").quantity) == 0


def test_a_recipe_added_to_the_meal_plan_is_that_day_s_meal():
    found = assistant_turn._MEAL_PLAN_ADD.match("add venison chili to the meal plan for Thursday")
    assert found and found.group("r") == "venison chili" and found.group("day") == "Thursday" and not found.group("meal")
    found = assistant_turn._MEAL_PLAN_ADD.match("put garden omelette on the meal plan for tomorrow breakfast")
    assert found and found.group("meal") == "breakfast"
    assert assistant_turn._MEAL_PLAN_ADD.match("add the dentist to my calendar for Thursday") is None
