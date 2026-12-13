"""The car care sweep: everyday car upkeep questions answered in code.

What it is: the tests for the second car upkeep sweep (2026-12-13), in which 16 of 40 everyday car questions went to
the model.
What it does: checks each of those questions now has a route to truck_rule and the answer recorded (truck_facts'
`CAR_CARE`, and five older rows widened), that near misses stay out, and that the safety lines are there (a burning smell, a child locked in).
How: `_own_tool_for` picks the tool and `truck_facts.truck_rule` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import truck_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I know if I need new tires?': 'When tires need replacing: put a',
    'how do I check tread depth?': 'When tires need replacing: put ',
    'how do I add windshield washer fluid?': 'Adding washer fluid: engine off',
    'why is my car making a squealing noise?': 'A squealing car: when you start',
    'how do I know if my battery is dying?': 'A dying car battery: a slow, la',
    'how do I clean my headlights?': 'Foggy headlights: a restoration',
    'what does it mean if my car shakes when braking?': 'Shaking when you brake is usual',
    'how do I wash my car?': 'Washing a car: in the shade, on',
    'how do I wax my car?': 'Waxing a car: wash and dry it f',
    'how do I keep my windshield from freezing?': 'Keeping a windshield from freez',
    'how do I get ice off my windshield?': 'Ice off a windshield: start the',
    'how do I fix a small rock chip in the windshield?': 'A windshield chip: fix it soon,',
    'how often should I get my car serviced?': 'How often to service a car: by ',
    'how do I check my brake pads?': 'Checking brake pads: look throu',
    'what does a burning smell from my car mean?': 'A burning smell from a car: pul',
    'how do I unlock my car if I locked my keys inside?': 'Keys locked in the car: roadsid',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_car_care_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("truck_rule", True)
    assert truck_facts.truck_rule(question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", [
    "how do I wash my dog?", "how do I wax my skis?", "how do I clean my glasses?",
])
def test_near_misses_are_not_given_a_car_care_answer(question):
    """A dog, skis and glasses aren't the car."""
    answer = truck_facts.truck_rule(question)
    assert answer is None or not answer.startswith(("Washing a car", "Waxing a car", "Cloudy headlights"))


def test_a_burning_smell_says_to_pull_over_first():
    """Smoke or a hot gauge means stopping before anything else."""
    assert truck_facts.truck_rule("what does a burning smell from my car mean?").startswith(
        "A burning smell from a car: pull over safely")


def test_keys_locked_in_with_a_child_says_to_call_the_emergency_number_without_a_number():
    """A child or pet locked in on a hot or cold day is an emergency, said without a country's number."""
    answer = truck_facts.truck_rule("how do I unlock my car if I locked my keys inside?")
    assert "your emergency number" in answer and "911" not in answer
