"""The seventy-first mixed day sweep: the truck and the car said as they are.

What it is: the tests for a seventy-first mixed sweep (2026-12-15), in which 14 of 30 truck and car troubles said as
statements ("the tires are low", "the doors are frozen shut", "the spare tire is flat") went to the model, three of
them with an answer truck_facts already had (a steering wheel shaking at speed, four-wheel drive that won't engage, a
key fob) and four more once widened (a windshield fogging up, using a lot of gas, low coolant, a whining power
steering pump).
What it does: checks that each trouble has a route and its answer (new RULES rows in core/truck_facts.py for low
tires, frozen doors, a CV joint clicking when turning, a flat spare and a tailgate that won't open, kept apart from
the one that won't latch); that a house door or a clock isn't given a car's answer; that "the battery is dead" and
"the heater isn't blowing hot air" stay the model's, since either may be a phone or the house; and that nearby
everyday sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and `truck_facts.truck_rule` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its truck_rule answer, from the probe after the fix
ROUTED = {
    'the tires are low': 'Low tires: fill them to the pr',
    'the steering wheel shakes at highway speed': 'A steering wheel shaking at hi',
    'the doors are frozen shut': 'Doors frozen shut: push hard o',
    'the windshield keeps fogging up': 'Clearing a fogged or frosted w',
    'the car is making a clicking noise when I turn': 'A clicking when turning is alm',
    "the 4wd won't engage": "Four-wheel drive that won't en",
    "the tailgate won't open": "A tailgate that won't open: in",
    'the truck is using a lot of gas': 'Saving fuel: tires at the door',
    'the coolant is low': 'Coolant: only with the engine ',
    'the power steering is whining': 'Power steering fluid: many new',
    "the key fob doesn't work": 'A key fob that stopped working',
    'the spare tire is flat': 'A flat spare: check it every f',
}

# everyday sentences near the new routes, none a vehicle trouble
NEARBY = [
    'the tires are new',
    'the truck is clean',
    'the car is in the garage',
    'the doors are open',
    'the windshield is clean',
    'the dog is making a clicking noise',
    'the gas is expensive',
    'the coolant is in the garage',
    'the key fob is on the counter',
    'the spare room is ready',
    'the kids are low on energy',
    'my spirits are low',
    'the front door is frozen shut',
    'the clock is clicking when I turn it',
    'the window is fogged up in the bathroom',
    'the steering committee meets today',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_truck_or_car_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("truck_rule", True)
    assert truck_facts.truck_rule(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_vehicle_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("truck_rule", True)
    assert not truck_facts.truck_rule(said)


@pytest.mark.parametrize("said", ["the battery is dead", "the heater isn't blowing hot air"])
def test_a_sentence_that_may_be_a_phone_or_the_house_stays_with_the_model(said):
    assert _own_tool_for(SimpleNamespace(), said) is None


def test_a_tailgate_that_wont_open_is_not_given_the_one_that_wont_latch():
    assert truck_facts.truck_rule("the tailgate won't open").startswith("A tailgate that won't open")
    assert truck_facts.truck_rule("the tailgate won't latch").startswith("A tailgate that won't latch")


def test_no_seventy_first_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in truck_facts.truck_rule(said)
