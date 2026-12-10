"""
tests.test_vehicle_sweep
==========================

A sweep of everyday vehicle and small-engine questions (2026-12-10): a truck that only clicks, tire pressure, a
battery that keeps dying, overheating, squeaking brakes, cleaning a carburetor, an oil leak, driving on a spare and a
failing alternator had gone to the model. Each now reaches core/truck_facts.py, with its safety lines; grinding
brakes keep their own answer.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, truck_facts  # noqa: E402

REACHED = (
    ("my truck won't start just clicks", "Clicking but not cranking"),
    ("how much air should be in my tires", "Tire pressure"),
    ("my tractor battery keeps dying", "A battery that keeps dying"),
    ("why is my car overheating", "Overheating"),
    ("my brakes are squeaking", "Squeaking brakes"),
    ("how do I clean a carburetor", "Cleaning a small engine's carburetor"),
    ("my truck is leaking oil", "An oil leak"),
    ("how long can I drive on a spare tire", "A temporary spare"),
    ("how do I tell if my alternator is bad", "A failing alternator"),
)


@pytest.mark.parametrize("said,opening", REACHED)
def test_each_everyday_vehicle_question_reaches_its_own_rule(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "truck_rule", (said, found)
    assert truck_facts.truck_rule(said).startswith(opening), said


def test_grinding_brakes_keep_their_own_answer():
    assert truck_facts.truck_rule("my brakes are grinding").startswith("Grinding when you brake")


def test_the_vehicle_answers_keep_their_safety_lines():
    assert "Never open the radiator cap hot" in truck_facts.truck_rule("why is my car overheating")
    assert "catch fire" in truck_facts.truck_rule("my truck is leaking oil")
    assert "spark plug wire pulled" in truck_facts.truck_rule("how do I clean a carburetor")
