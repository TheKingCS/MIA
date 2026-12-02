"""
tests.test_sixty_second_sweep
===============================

A health sweep (2026-12-02): what an hour of the homestead's work burns at his weight (core/body_sums.work_burn, the
Compendium's METs: splitting wood, shoveling snow, digging...), "an hour of shoveling snow" never sent to the food
table, and water a day, sleep and how much exercise (body_rule), each where the model had answered; and a fresh
review's cases (spoken durations, each activity by its own words, real foods kept on the food table).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, body_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_what_work_burns_by_its_met_his_weight_and_the_hours():
    """Splitting wood at a steady pace, 6.3 MET at 180 lb assumed, two hours twice that; his own weigh-in when he has
    one."""
    assert body_sums.work_burn(None, "how many calories does chopping wood burn?").startswith(
        "Splitting wood by hand at a steady pace burns about 514 calories in 1 hour for a 180 lb person")
    assert "about 1,029 calories in 2 hours" in body_sums.work_burn(None, "splitting wood for 2 hours")
    assert "30 minutes" in body_sums.work_burn(None, "shoveling snow for 30 minutes")
    fitness = SimpleNamespace(weight_trend=lambda today: {"latest": 220}, plan={"units": "lb"})
    assert "at your 220 lb" in body_sums.work_burn(SimpleNamespace(fitness=fitness), "an hour of shoveling snow")
    assert body_sums.work_burn(None, "how many calories does a cheeseburger burn?") is None


def test_the_body_questions_route():
    """Each to its own tool; a food's calories stay the food table's."""
    for words, name in (("how many calories does chopping wood burn?", "work_burn"),
                        ("how many calories in an hour of shoveling snow?", "work_burn"),
                        ("how much water should I drink a day?", "body_rule"),
                        ("how much sleep do I need?", "body_rule"),
                        ("how often should I work out?", "body_rule")):
        assert _route(words) == (name, True), words
    assert _route("how many calories in a dozen eggs?") == ("nutrition_in", True)


def test_the_review_s_cases():
    """Spoken and mixed durations, a distance or "all day" asked about, the activity matched by its own words (mowing
    hay a tractor's, bucking hay the bales', errands and a pool pump and the sport of fencing none), his day's total
    left alone, and real foods with "minute" or "burnt" still the food table's (the review, 2026-12-02)."""
    for words, said in (("splitting wood for two hours", "about 1,029 calories in 2 hours"),
                        ("splitting wood for an hour and a half", "about 772 calories in 1.5 hours"),
                        ("splitting wood for 2 hours and 30 minutes", "in 2.5 hours"),
                        ("shoveling snow for half an hour", "in 30 minutes"),
                        ("mowing hay", "Driving a tractor"), ("bucking hay", "Loading and stacking hay bales")):
        assert said in body_sums.work_burn(None, words), words
    for words in ("splitting wood all day", "walking 3 miles"):
        assert body_sums.work_burn(None, words).startswith("How long, in hours or minutes?"), words
    for words in ("running errands", "cycling the pool pump", "swimming pool chores", "fencing the sport",
                  "building a fire", "how many calories did I burn running today?",
                  "how many calories do I burn walking a day?"):
        assert body_sums.work_burn(None, words) is None, words
    for words in ("how many calories in a cup of minute rice", "how many calories in a burnt toast",
                  "how many calories in a 5 hour energy"):
        assert _route(words) == ("nutrition_in", True), words
    assert _route("how many calories in two hours of shoveling snow?") == ("work_burn", True)
    assert _route("how much working out should I do") == ("body_rule", True)
