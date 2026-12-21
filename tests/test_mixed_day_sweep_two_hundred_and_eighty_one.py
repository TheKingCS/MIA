"""Mixed day sweep two hundred and eighty-one (2026-12-21), groceries and meals: "add 2 pounds of butter to the list"
went to the model (its amount kept it from reading as food), "I made venison chili for dinner" was only a noted
activity though the chili is a saved recipe, "what did we have for dinner last night?" went to the model, and a meal
logged said "That's 1 time(s) you've made it." Now the amount is read past, a saved recipe said as made is logged as
a meal (yesterday's for "last night"), the day's meals are read back, and the count is said in words.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_eighty_one.py
"""
from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn


def test_an_amount_is_read_past_to_the_food():
    context = SimpleNamespace()
    assert assistant_turn._groceries(context, "2 pounds of butter")
    assert assistant_turn._groceries(context, "3 apples")
    assert not assistant_turn._groceries(context, "fix the gate")


def test_a_saved_recipe_made_is_logged_as_a_meal():
    ran = []
    recipes = [SimpleNamespace(name="Quillgoulash")]
    context = SimpleNamespace(kitchen=SimpleNamespace(all_recipes=lambda: recipes),
                              assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "logged",
                                                                _actions={"log_meal": 1}))
    assert assistant_turn._made_recipe(context, "I made quillgoulash for dinner") == "logged"
    assert assistant_turn._made_recipe(context, "we ate the quillgoulash last night") == "logged"
    assert ran[0] == ("log_meal", {"recipe_name": "Quillgoulash"})
    assert ran[1][1]["date"] == (date.today() - timedelta(days=1)).isoformat()
    assert assistant_turn._made_recipe(context, "I had a sandwich for lunch") is None, "not his recipe: a note"


def test_the_meal_questions_are_read():
    for said in ("what did we have for dinner last night", "what did I eat for lunch today", "what did we have for supper"):
        assert assistant_turn._ATE_ASKED.match(said), said
    assert not assistant_turn._ATE_ASKED.match("what did we have for dinner at the wedding")
