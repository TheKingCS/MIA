"""A driving sweep (2026-12-13): forty everyday driving and roadside questions through whole turns; sixteen had gone to the model.

What it does: checks each now reaches its own answer in core/truck_facts.py's `DRIVING` (brakes failing,
hydroplaning, a slide on ice, the battery and oil lights, foggy headlights, after an accident, fog, water on the
road, tow straps, winching, a car that won't start, worn brake pads, saving fuel) or its older overheating and
windshield rows; that "clicks but won't start" keeps the vehicle sweeps' answer; that moving water is said to be
turned back from and the accident answer names no one country's number.
How: `_own_tool_for` for the route, `truck_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

ROUTED = {
    'what do I do if my car overheats?': 'Overheating: pull over safely a',
    'what do I do if my brakes fail?': 'Brakes failing: pump the pedal ',
    'what do I do if I hydroplane?': 'Hydroplaning: ease off the gas,',
    'what do I do if I slide on ice?': 'Sliding on ice: off the gas, do',
    'what does the battery light mean?': 'The battery light on while driv',
    'what does the oil light mean?': 'The oil light (the oil can) mea',
    'how do I clean foggy headlights?': 'Foggy headlights: a restoration',
    'how do I defrost my windshield fast?': 'Clearing a fogged or frosted wi',
    'what do I do after a car accident?': 'After an accident: stop, hazard',
    'how do I drive in fog?': 'Driving in fog: low beams and f',
    'how do I drive through water?': "Driving through water: don't, i",
    'how do I use a tow strap?': 'Using a tow or recovery strap: ',
    'how do I winch a vehicle out?': 'Winching out: a winch rated abo',
    'when should I replace my brake pads?': 'Replacing brake pads: when ther',
    "how do I fix a car that won't start?": "A car that won't start: clickin",
    'how do I save gas?': 'Saving fuel: tires at the door-',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_driving_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("truck_rule", True)
    assert (truck_rule(question) or "").startswith(ROUTED[question])


def test_clicking_but_not_starting_keeps_the_vehicle_answer():
    assert not truck_rule("my car clicks but won't start").startswith("A car that won't start")


def test_water_on_the_road_is_turned_back_from_and_the_accident_names_no_number():
    assert "Turn around" in truck_rule("how do I drive through water?")
    said = truck_rule("what do I do after a car accident?")
    assert "your emergency number" in said and "911" not in said
