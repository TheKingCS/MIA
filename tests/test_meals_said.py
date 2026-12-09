"""
tests.test_meals_said
=======================

The seventeenth live sweep (2026-12-01): "had 2 eggs and toast for breakfast" is logged in his food log by name
(core/meals_said.py), with calories only as he says them or from his own recipe, "I had a great time for lunch" is
never food, and "what have I eaten today?" reads his day back. Placeholder numbers only (DEC-0002).
"""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

import core.config_manager as config_module
from core import assistant_turn, fitness_manager as fm, meals_said
from core.config_manager import ConfigManager

TODAY = date.today()


@pytest.fixture(autouse=True)
def _today_when_it_runs():
    """Sets TODAY to the day each test runs, not the day the file was loaded: a suite that started before midnight
    and ran this after it (the MIA OS VM, run 48154618218) compared yesterday's date with the code's today."""
    global TODAY
    TODAY = date.today()


@pytest.fixture
def context(tmp_path, monkeypatch):
    """A context with one person's fitness store and one recipe; the food action applied straight to the store."""
    monkeypatch.setattr(config_module, "_CONFIG_FILE", tmp_path / "config.json")
    ctx = SimpleNamespace(config=ConfigManager())
    ctx.fitness = fm.FitnessManager(ctx, data_dir=tmp_path / "fit")
    stew = SimpleNamespace(recipe_id="r1", name="Venison Stew")
    ctx.kitchen = SimpleNamespace(all_recipes=lambda: [stew])
    ran = []

    def run(context, kind, params):
        """Stands in for the screen's action: logs the food by name, or the recipe's placeholder numbers."""
        ran.append((kind, params))
        if params.get("recipe_id"):
            context.fitness.log_food(params["meal"], "Venison Stew", {"kcal": 500, "protein_g": 40})
            return "Logged Venison Stew for " + params["meal"] + ". (Say \"undo that\" to take it back.)"
        nutrients = {k: params[k] for k in ("kcal", "protein_g") if k in params}
        context.fitness.log_food(params["meal"], params["name"], nutrients)
        return f"Logged {params['name']} for {params['meal']}. (Say \"undo that\" to take it back.)"

    import core.assistant_correction_actions as correction

    monkeypatch.setattr(correction, "_run", run)
    ctx.ran = ran
    return ctx


def test_a_meal_said_is_read_with_the_counts_he_gives():
    assert meals_said.meal_said("had 2 eggs and toast for breakfast") == {
        "meal": "breakfast", "what": "2 eggs and toast", "kcal": None, "protein_g": None}
    assert meals_said.meal_said("had a burger for lunch, about 700 calories and 35 g protein")["kcal"] == 700
    assert meals_said.meal_said("for lunch I had a turkey sandwich")["what"] == "a turkey sandwich"
    for words in ("I had a fight for lunch", "I had a great time for lunch", "had my lunch", "had a meeting for lunch"):
        assert meals_said.meal_said(words) is None, words


def test_logged_by_name_or_by_his_recipe_never_an_estimate(context):
    said = meals_said.log_said(context, "had 2 eggs and toast for breakfast")
    assert said.startswith("Logged 2 eggs and toast for breakfast.")
    assert context.ran[-1] == ("fitness.food", {"meal": "breakfast", "name": "2 eggs and toast"})
    meals_said.log_said(context, "I ate venison stew for dinner")
    assert context.ran[-1][1] == {"meal": "dinner", "recipe_id": "r1", "servings": 1}
    meals_said.log_said(context, "had a burger for lunch, about 700 calories")
    assert context.ran[-1][1] == {"meal": "lunch", "name": "Burger", "kcal": 700}
    day = meals_said.eaten_on(context, "what have I eaten today?", TODAY)
    assert day == ("Today: breakfast 2 eggs and toast; lunch Burger (700 kcal); dinner Venison Stew (500 kcal). "
                   "1,200 calories counted (1 without a count). Protein: 40 g.")
    assert meals_said.eaten_on(context, "what did I eat yesterday?", TODAY) == "Nothing logged yesterday."


def test_the_review_s_cases_guests_two_meals_a_recipe_s_servings_and_yesterday(context):
    """The review (2026-12-01): guests and a day are never food, two meals in one sentence aren't one entry, "rice
    cakes" isn't a recipe called Rice, "2 bowls of" is 2 servings, and the model's call for last night logs yesterday."""
    for words in ("had the kids over for dinner", "had a lot of work for lunch", "had a long day for lunch",
                  "had a sandwich for lunch and a shake for dinner"):
        assert meals_said.meal_said(words) is None, words
    rice = SimpleNamespace(recipe_id="r2", name="Rice")
    context.kitchen = SimpleNamespace(all_recipes=lambda: [rice, SimpleNamespace(recipe_id="r1", name="Venison Stew")])
    meals_said.log_said(context, "had rice cakes for a snack")
    assert context.ran[-1][1] == {"meal": "snack", "name": "Rice cakes"}
    meals_said.log_said(context, "had 2 bowls of venison stew for lunch")
    assert context.ran[-1][1] == {"meal": "lunch", "recipe_id": "r1", "servings": 2.0}
    meals_said._log_tool(context, {"question": "I had pizza for dinner last night", "food": "pizza", "meal": "dinner"})
    assert context.ran[-1][1]["date"] == (date.today() - timedelta(days=1)).isoformat()


def test_a_meal_route_takes_food_and_leaves_the_rest_to_the_model():
    routes = {name: pattern for name, pattern, _ in assistant_turn._OWN_TOOLS}
    assert routes["log_meal_eaten"].search("had 2 eggs and toast for breakfast")
    assert routes["food_today"].search("how many calories have I had today?")
    assert not routes["log_meal_eaten"].search("what did you have for dinner?")
