"""
tests.test_hundred_forty_first_sweep
======================================

Growing and raising food, through a whole turn (a sweep, 2026-12-03): "what seeds should I start this month?",
"what's the incubator temperature?", "when do I need to rotate my pasture?" and "what's my food self sufficiency?"
went to the model. Now the seeds are his seed-starting dates from his frost (seed_starting), the incubator's heat is
the hatch answer (hatch_days), rotating a pasture is take-half-leave-half and the rest it needs (core/animal_care),
and his self-sufficiency is the homestead map (my_homestead).
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import animal_care, assistant_turn


def _tool(said):
    """The route his words take."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_each_food_question_reaches_its_tool():
    """Seeds this month, the incubator, the pasture and his self-sufficiency, each to its own answer."""
    for said, name in (("what seeds should I start this month?", "seed_starting"),
                       ("what seeds can we be starting next week?", "seed_starting"),
                       ("what's the incubator temperature?", "hatch_days"),
                       ("when do I need to rotate my pasture?", "animal_care"),
                       ("how often should I move my goats to new pasture?", "animal_care"),
                       ("how long should a paddock rest?", "animal_care"),
                       ("what's my food self sufficiency?", "my_homestead"),
                       ("how self sufficient is my homestead?", "my_homestead")):
        assert _tool(said) == name, said


def test_rotating_a_pasture():
    """Take half, leave half, and the rest it needs; never a lawn mowed."""
    said = animal_care.care_rule(None, "when do I need to rotate my pasture?")
    assert said.startswith("Move them by the grass, not the calendar: take half, leave half.")
    assert "30 to 45 days" in said
    assert _tool("when should I move the lawn mower?") != "animal_care"
