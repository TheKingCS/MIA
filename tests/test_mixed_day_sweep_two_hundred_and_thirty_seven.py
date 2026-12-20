"""Mixed day sweep two hundred and thirty seven (2026-12-20): the kitchen said in everyday words.

What it is: checks of the turn's kitchen routes in `assistant_turn._own_tool_reply` (planning a meal, clearing the
grocery list, a food's count kept, "used the last of"), the meal plan's week asked as "what's planned for dinner",
and `get_eggs` with no flock, each of which had gone to the model or answered wrongly.
What it does: checks "we have 2 dozen eggs" keeps 24 in the pantry and "how many eggs do we have" reads them (it was
"No flock in MIA yet"); "we have 3 kids" is left alone; "I used the last of the X" puts it on the grocery list;
"plan X for breakfast tomorrow" plans a saved recipe and a dish that isn't one is said so; "clear the grocery list"
checks every open line off; "what do we have planned this week" stays the calendar's.
How: `live_model_check._build_context()`, foods and recipes of its own per test (the stores are shared between
tests).
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, meal_plan


def _ctx():
    """A throwaway context with every store."""
    return live_model_check._build_context()


def test_a_food_count_said_is_kept_and_read_back():
    """"We have 2 dozen quillnuts" keeps 24; "how many eggs" with no flock reads the pantry's eggs."""
    ctx = _ctx()
    ctx.kitchen.add_grocery_item("Quillnuts")  # a food of his, so the words are groceries
    assert assistant_turn._own_tool_reply(ctx, "we have 2 dozen quillnuts") == "Added 24 Quillnuts to the pantry."
    assert assistant_turn._own_tool_reply(ctx, "we have 3 kids") is None
    eggs = next((p for p in ctx.kitchen.all_pantry_items() if p.name.lower() == "eggs"), None)
    if eggs is None:
        ctx.kitchen.add_pantry_item("Eggs", quantity=18, unit="")
    else:
        ctx.kitchen.update_pantry_item(eggs.item_id, quantity=18, unit="")
    reply = ctx.assistant_actions.execute(ctx, "get_eggs", {"question": "how many eggs do we have"})
    if not list(getattr(getattr(ctx, "flock", None), "flocks", None) or []):
        assert reply == "Eggs: 18 in the pantry."


def test_the_last_of_a_food_goes_on_the_grocery_list():
    """"I used the last of the quillbeans" puts them on the list."""
    ctx = _ctx()
    ctx.kitchen.add_pantry_item("Quillbeans", quantity=1, unit="cans")
    reply = assistant_turn._own_tool_reply(ctx, "I used the last of the quillbeans")
    assert "quillbeans" in reply.lower() and "grocery list" in reply
    assert any(g.name.lower() == "quillbeans" and not g.checked for g in ctx.kitchen.all_grocery_items())


def test_a_meal_is_planned_from_his_recipes_only():
    """A saved recipe goes on tomorrow's breakfast; a dish that isn't a recipe is said so, nothing planned."""
    ctx = _ctx()
    ctx.kitchen.add_recipe(name="Quill Hash")
    assert "Planned" in assistant_turn._own_tool_reply(ctx, "plan quill hash for breakfast tomorrow")
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    assert ctx.fitness.planned(tomorrow)["breakfast"]["recipe_id"]
    reply = assistant_turn._own_tool_reply(ctx, "plan quilltacos for dinner tomorrow")
    assert reply == "I don't see a recipe called quilltacos. Only your saved recipes go on the meal plan."


def test_clearing_the_grocery_list_checks_every_line_off():
    """Every open line is checked off; an empty list is said so."""
    ctx = _ctx()
    ctx.kitchen.add_grocery_item("Quillchips")
    assert assistant_turn._own_tool_reply(ctx, "clear the grocery list").startswith("Checked off")
    assert not [g for g in ctx.kitchen.all_grocery_items() if not g.checked]
    assert assistant_turn._own_tool_reply(ctx, "clear the grocery list") == "The grocery list is already empty."


def test_whats_planned_for_dinner_is_the_meal_plan_and_a_bare_plan_the_calendar():
    """"What's planned for dinner this week" is the meal plan; "what do we have planned this week" isn't."""
    routes = lambda s: [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(s)]  # noqa: E731
    assert routes("what's planned for dinner this week")[0] == "get_meal_plan"
    assert routes("what's for dinner this week")[0] == "get_meal_plan"
    assert "get_meal_plan" not in routes("what do we have planned this week")
    assert meal_plan._ASK_WEEK.match("what's planned for dinner this week")
    assert not meal_plan._ASK_WEEK.match("what do we have planned this week")
