"""The second bike sweep: everyday bicycle questions answered in code.

What it is: the tests for the second bike sweep (2026-12-13), in which 24 of 40 everyday bike questions went to the
model and "how often should I service my bike?" got the upkeep tool's question back.
What it does: checks each of those questions now has a route to equipment_rule and the answer recorded
(equipment_rules' `BIKE_TWO`, and older rows for squeaky brakes, oiling, a chain that falls off, and gears), that
an answer which takes a wheel off or touches the bars ends with the brake test, and that the traffic answer doesn't
assume which side of the road the person drives on.
How: `_own_tool_for` picks the tool and `equipment_rules.equipment_rule` is called with the question; nothing
touches the model.
"""

from types import SimpleNamespace

import pytest

from core import equipment_rules
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'why are my bike brakes squeaking?': 'Squeaky bike brakes: on rim bra',
    'how do I oil my bike chain?': 'Oil a bike chain every 100 to 2',
    'my bike chain keeps falling off': 'A chain that falls off: on the ',
    'how do I adjust my bike gears?': 'Adjusting a rear derailleur: sh',
    'why does my bike chain skip?': 'Adjusting a rear derailleur: sh',
    'how do I fit a bike helmet?': 'Fitting a bike helmet: level on',
    'how do I put a chain back on my bike?': 'Putting a chain back on: shift ',
    'how do I change gears on a bike?': 'Shifting gears on a bike: shift',
    'how do I ride a bike in the rain?': 'Riding in the rain: brakes take',
    'how do I ride a bike safely in traffic?': 'Riding safely in traffic: ride ',
    'how do I teach an adult to ride a bike?': 'Teaching an adult to ride: lowe',
    'what should I carry on a bike ride?': 'What to carry on a bike ride: w',
    'how do I take the front wheel off my bike?': "Taking a bike's front wheel off",
    'how do I put a bike on a car rack?': 'Putting a bike on a car rack: f',
    'how do I clean my bike?': 'Washing a bike: a bucket of war',
    'why is my bike so hard to pedal?': 'A bike hard to pedal: tires low',
    'how do I tighten bike handlebars?': 'Tightening handlebars: a bar th',
    'how do I wrap handlebar tape?': 'Wrapping handlebar tape: start ',
    'what are tubeless tires?': 'Tubeless tires: no inner tube; ',
    'how do I ride a bike up a hill?': 'Riding up hills: shift to an ea',
    'how do I use clipless pedals?': 'Using clipless pedals: set the ',
    'how do I start bike commuting?': 'Starting bike commuting: ride t',
    "what's a good cadence for cycling?": 'A good cycling cadence: about 8',
    'how often should I service my bike?': 'Servicing a bike: a check befor',
    'how do I check my bike before a ride?': 'A check before a ride (the ABC)',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_bike_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("equipment_rule", True)
    assert equipment_rules.equipment_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", [
    "how do I take the front wheel off my bike?",
    "how do I tighten bike handlebars?",
    "how do I check my bike before a ride?",
])
def test_a_job_on_the_wheel_or_bars_ends_with_the_brake_test(question):
    """A wheel put back wrong or a loose bar can throw a rider, so these answers end with testing the brakes."""
    assert equipment_rules.equipment_rule(SimpleNamespace(), question).endswith(equipment_rules._BRAKE_TEST)


def test_riding_in_traffic_assumes_no_side_of_the_road():
    """Countries drive on different sides, so the answer speaks of cars turning across the rider's path."""
    answer = equipment_rules.equipment_rule(SimpleNamespace(), "how do I ride a bike safely in traffic?")
    assert "turning across your path" in answer
    assert "right hook" not in answer
