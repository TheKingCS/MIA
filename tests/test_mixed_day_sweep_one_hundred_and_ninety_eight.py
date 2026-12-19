"""A hundred-and-ninety-eighth mixed day (2026-12-19): the meal plan read by voice.

What it is: sweep 197 found "what's for supper tomorrow" and "what's on the meal plan this week" going to the model,
which can't read his meal plan (core/fitness_manager keeps it; core/meal_plan reads it).
What it does: checks core/meal_plan.say (a day's meal, the week's plan, nothing planned said so with a sentence
that plans one) and the get_meal_plan route with its gate ("what's for dinner?" with nothing planned today stays
what he can make). How: say() on a small plan made here, and `_own_tool_for` on the whole app's context.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import meal_plan

SAT = date(2026, 12, 19)  # a Saturday


class _Fitness:
    """The meal plan's store: Sunday's dinner is the Stew."""

    plan = {"targets": {}}

    def planned(self, day):
        """A day's planned meals."""
        return {"dinner": {"recipe_id": "s1", "servings": 1}} if day == (SAT + timedelta(days=1)).isoformat() else {}

    def eaten_planned(self, day):
        """Nothing eaten."""
        return set()

    def prep_sessions(self, first, last):
        """No prep sessions."""
        return []


@pytest.fixture
def ctx():
    """A plan with the Stew on Sunday's dinner."""
    stew = SimpleNamespace(recipe_id="s1", name="Stew", locked=False, ingredients=[], servings=4)
    kitchen = SimpleNamespace(get_recipe=lambda rid: stew if rid == "s1" else None, all_recipes=lambda: [stew])
    return SimpleNamespace(fitness=_Fitness(), kitchen=kitchen)


def test_a_day_s_meal_is_read(ctx, monkeypatch):
    monkeypatch.setattr(meal_plan, "_facts", lambda c, rid, s: {})
    assert meal_plan.say(ctx, "what's for supper tomorrow?", SAT) == "Tomorrow, dinner: Stew."
    assert meal_plan.say(ctx, "what's for dinner Sunday", SAT) == "Tomorrow, dinner: Stew."
    assert meal_plan.say(ctx, "what's for lunch tomorrow", SAT).startswith(
        "Nothing's planned for lunch tomorrow. Say \"add stew for tomorrow\"")
    assert "add stew for tonight" in meal_plan.say(ctx, "what's for dinner tonight", SAT)


def test_the_week_is_read(ctx, monkeypatch):
    monkeypatch.setattr(meal_plan, "_facts", lambda c, rid, s: {})
    assert meal_plan.say(ctx, "what's on the meal plan this week", SAT) == "The meal plan for this week: Sunday: dinner: Stew."
    assert meal_plan.say(ctx, "what's on the meal plan next week", SAT) == "Nothing's on the meal plan for next week yet."
    assert meal_plan.say(ctx, "what's the weather this week", SAT) is None


@pytest.fixture(scope="module")
def whole():
    """The whole app's context."""
    from tests import live_model_check

    return live_model_check._build_context()


def test_the_route_and_its_gate(whole):
    from core.assistant_turn import _own_tool_for

    assert _own_tool_for(whole, "what's for supper tomorrow")[0] == "get_meal_plan"
    assert _own_tool_for(whole, "what's on the meal plan this week")[0] == "get_meal_plan"
    if not whole.fitness.planned(date.today().isoformat()).get("dinner"):
        assert (_own_tool_for(whole, "what's for dinner") or ("",))[0] != "get_meal_plan"
