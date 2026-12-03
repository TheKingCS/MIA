"""
tests.test_hundred_thirty_second_sweep
========================================

"How many pushups did I do this week?" and "what can I make with chicken and rice?" went to the model (a whole-turn
sweep, 2026-12-03). Now an exercise's reps over a period come from his logged sessions
(core/assistant_life_actions.exercise_total, "none logged" for one he hasn't), and foods named are his saved recipes
that use them all (core/assistant_domain_actions.recipes_with), left to the model when none of his do. Its review:
a word of an exercise's name finds it, "reps" is every exercise's, foods match whole words, his pantry is no food.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_domain_actions, assistant_life_actions, assistant_turn


def _workout():
    """Pushups twice this week and once last week."""
    pushups = E(name="Pushups", exercise_id="p")
    sessions = [E(date="2026-12-02", sets_logged=[{"exercise_id": "p", "reps": 30}, {"exercise_id": "p", "reps": 20}]),
                E(date="2026-11-25", sets_logged=[{"exercise_id": "p", "reps": 40}])]
    return E(workout=E(all_exercises=lambda: [pushups], all_sessions=lambda: sessions))


def test_an_exercises_reps_over_a_period():
    """This week's, last week's, and none for one he hasn't logged."""
    context = _workout()
    today = date(2026, 12, 3)
    assert assistant_life_actions.exercise_total(context, "how many pushups did I do this week?", today) == (
        "50 Pushups this week, in 2 sets.")
    assert assistant_life_actions.exercise_total(context, "how many push-ups did I do last week?", today) == (
        "40 Pushups last week, in 1 set.")
    assert assistant_life_actions.exercise_total(context, "how many squats did I do today?", today) == (
        "No squats logged today.")


def test_recipes_with_the_foods_named():
    """His recipes using every food named, with what the pantry lacks; none of them, the model's."""
    fried = E(name="Chicken Fried Rice", locked=False, ingredients=[{"name": "chicken breast"}, {"name": "rice"},
                                                                     {"name": "eggs"}])
    chili = E(name="Chili", locked=False, ingredients=[{"name": "ground beef"}])
    context = E(kitchen=E(all_recipes=lambda: [fried, chili], recipes_makeable_now=lambda: [(fried, ["eggs"]), (chili, [])]))
    assert assistant_domain_actions.recipes_with(context, "what can I make with chicken and rice?") == (
        "With chicken and rice, from your recipes: Chicken Fried Rice (needs eggs).")
    assert assistant_domain_actions.recipes_with(context, "what can I make with tofu?") is None
    assert assistant_turn.found_words_need_recipes(context, "what can I make with tofu?") is False


def test_the_routes():
    """Each question's route."""
    for said, name in (("how many pushups did I do this week?", "get_workout_summary"),
                       ("what can I make with chicken and rice?", "suggest_recipes")):
        assert name in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said


def test_the_thirteenth_reviews_cases():
    """A word of an exercise's name finds it, "reps" is every exercise's; foods match whole words, a plural either way;
    his pantry is never a food (a fresh review of 3fe87d79)."""
    exercises = [E(name="Bicep Curls", exercise_id="c"), E(name="Pushups", exercise_id="p")]
    sessions = [E(date="2026-12-02", sets_logged=[{"exercise_id": "c", "reps": 10}, {"exercise_id": "p", "reps": 20}])]
    context = E(workout=E(all_exercises=lambda: exercises, all_sessions=lambda: sessions))
    today = date(2026, 12, 3)
    assert assistant_life_actions.exercise_total(context, "how many curls did I do this week", today) == (
        "10 Bicep Curls this week, in 1 set.")
    assert assistant_life_actions.exercise_total(context, "how many reps did I do this week", today) == (
        "30 reps this week, in 2 sets across your exercises.")
    recipes = [E(name="Eggplant Parm", locked=False, ingredients=[{"name": "eggplant"}]),
               E(name="Licorice", locked=False, ingredients=[{"name": "licorice"}]),
               E(name="Salsa", locked=False, ingredients=[{"name": "tomato"}, {"name": "onion"}])]
    kitchen = E(kitchen=E(all_recipes=lambda: recipes, recipes_makeable_now=lambda: []))
    assert assistant_domain_actions.recipes_with(kitchen, "what can I make with eggs?") is None
    assert assistant_domain_actions.recipes_with(kitchen, "what can I make with rice?") is None
    assert assistant_domain_actions.recipes_with(kitchen, "what can I make with tomatoes?") == (
        "With tomatoes, from your recipes: Salsa.")
    assert assistant_turn.found_words_need_recipes(kitchen, "what can I make with my pantry") is None
