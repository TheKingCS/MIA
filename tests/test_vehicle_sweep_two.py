"""A second vehicle sweep (2026-12-11): forty car and truck questions through whole turns; sixteen had gone to the model.

What it does: checks each now reaches core/truck_facts.py's `TRUCK_HOW` with its own answer (checking the oil, power
steering fluid, a clicking car, replacing a battery, a trailer bearing, a truck's air filter, a shaking steering
wheel, a windshield chip, fogged glass, rotating tires, worn tires, a door that won't latch, storing a car, DEF), that
adding transmission fluid reaches equipment_rules' row beside checking it, that the safety lines are said (jack
stands, DEF never in the fuel tank), and that a house's fogged windows stay the model's. How:
`_own_tool_for` for the route, `truck_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

ROUTED = {
    "how do I check my oil?": "Checking the oil",
    "my car clicks but won't start": "Clicking but not cranking",
    "how do I replace a car battery?": "Replacing a car battery",
    "how do I grease a trailer bearing?": "Greasing trailer bearings",
    "how do I change a truck's air filter?": "Changing an engine air filter",
    "why does my steering wheel shake?": "A shaking truck or car",
    "how do I fix a rock chip in a windshield?": "A windshield chip",
    "how do I defrost my windshield faster?": "Clearing a fogged or frosted windshield",
    "my car windows keep fogging up": "Clearing a fogged or frosted windshield",
    "how do I check power steering fluid?": "Power steering fluid",
    "how do I rotate my tires?": "Rotating tires",
    "how do I tell if my tires need replacing?": "When tires need replacing",
    "how do I fix a car door that won't close?": "A car door that won't latch",
    "how do I store a car for the winter?": "Storing a car for months",
    "how do I fill up a diesel truck with def?": "DEF (diesel exhaust fluid)"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_vehicle_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("truck_rule", True)
    assert truck_rule(said).startswith(ROUTED[said])


def test_the_safety_lines_are_said():
    assert "never get under a car held only by a jack" in truck_rule("how do I rotate my tires?")
    assert "never in the fuel tank" in truck_rule("how do I fill up a diesel truck with def?")


def test_adding_transmission_fluid_is_the_equipment_answer():
    assert _own_tool_for(SimpleNamespace(), "how do I add transmission fluid?") == ("equipment_rule", True)


def test_a_house_window_fogging_up_is_never_a_car_answer():
    assert _own_tool_for(SimpleNamespace(), "my windows keep fogging up") != ("truck_rule", True)
