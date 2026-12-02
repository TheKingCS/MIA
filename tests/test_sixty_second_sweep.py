"""
tests.test_sixty_second_sweep
===============================

A health sweep (2026-12-02): what an hour of the homestead's work burns at his weight (core/body_sums.work_burn, the
Compendium's METs: splitting wood, shoveling snow, digging...), "an hour of shoveling snow" never sent to the food
table, and water a day, sleep and how much exercise (body_rule), each where the model had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, body_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_what_work_burns_by_its_met_his_weight_and_the_hours():
    """Splitting wood 6.3 MET at 180 lb assumed, two hours twice that; his own weigh-in when he has one."""
    assert body_sums.work_burn(None, "how many calories does chopping wood burn?").startswith(
        "Splitting wood by hand burns about 514 calories in 1 hour for a 180 lb person")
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
