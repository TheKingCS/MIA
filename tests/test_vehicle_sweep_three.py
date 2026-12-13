"""The third vehicle sweep (2026-12-13): everyday truck upkeep questions answered in code.

11 of 40 went to the model before (changing the oil, reading a code, coolant, the alternator, a dying battery, the
cabin filter, four-wheel drive, trailer lights, rust, washing underneath, when to replace tires). Each question here
must reach truck_rule through its route and start with the answer core/truck_facts gives; a mower's or a saw's oil
stays away from the truck's.
"""

from types import SimpleNamespace

import pytest

from core import truck_facts
from core.assistant_turn import _own_tool_for

ANSWERS = {
    "how do I change my truck's oil?": "Changing a truck's oil: engine ",
    'what oil does my truck take?': "Your truck's oil is on the oil ",
    'what tire pressure should I run?': 'Tire pressure: the figure on th',
    'how do I rotate my tires?': 'Rotating tires: about every 5,0',
    'how do I change a flat tire?': 'Changing a tire: on flat, firm ',
    'how do I plug a tire?': 'Plugging a tire (a nail or scre',
    'how do I jump start a truck?': 'Jump-starting: both off, red cl',
    "why won't my truck start?": "A car that won't start, by what",
    'how do I read a check engine code?': 'Reading a check engine code: an',
    'how do I replace my brake pads?': 'Changing disc brake pads: on le',
    'why are my brakes squealing?': 'Squeaking brakes: a high squeal',
    'how do I bleed brakes?': 'Bleeding brakes, the two-person',
    'how do I change my coolant?': 'Changing coolant: engine cold (',
    'why is my truck overheating?': 'Overheating: pull over safely a',
    'how do I replace a car battery?': 'Replacing a car battery: buy on',
    'how do I test my alternator?': 'Testing an alternator with a mu',
    'why is my battery dying?': 'A battery that keeps dying: som',
    'how do I replace my headlight bulb?': 'Replacing a headlight bulb: the',
    'how do I replace wiper blades?': 'Replacing wiper blades: get the',
    'how do I change the cabin air filter?': 'Changing the cabin air filter: ',
    'why is my truck shaking when I brake?': 'Shaking when you brake is usual',
    'why does my steering wheel shake?': 'A shaking truck or car, by when',
    'how do I get unstuck from mud?': 'Getting unstuck: stop spinning ',
    'how do I put on tire chains?': 'Putting on tire chains: practic',
    'how do I winterize my truck?': 'Getting a truck or car ready fo',
    'how do I use four wheel drive?': 'Using four-wheel drive: 2H for ',
    'how do I back up a trailer?': 'Backing a trailer: hold the ste',
    'how do I hook up a trailer?': 'Hooking up and towing a trailer',
    'how much can my truck tow?': 'What a truck can tow is on its ',
    'how do I wire trailer lights?': 'Wiring trailer lights (a 4-pin ',
    'how do I fix rust on my truck?': 'Fixing rust on a truck: surface',
    'how do I wash under my truck?': 'Washing under a truck: after sa',
    'when should I replace my tires?': 'When to replace tires: tread at',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_vehicle_question_is_answered_in_code(question):
    """Each sweep question routes to truck_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("truck_rule", True)
    assert truck_facts.truck_rule(question).startswith(ANSWERS[question])


def test_a_mowers_oil_is_not_the_trucks():
    """Changing a mower's or a chainsaw's oil never gets the truck's oil change."""
    for question in ("how do I change the oil in my mower?", "how do I change my chainsaw oil?"):
        assert not (truck_facts.truck_rule(question) or "").startswith("Changing a truck's oil")


def test_old_coolant_warns_about_pets():
    """The coolant answer warns that old coolant is sweet and kills pets."""
    assert "kills pets" in truck_facts.truck_rule("how do I change my coolant?")
