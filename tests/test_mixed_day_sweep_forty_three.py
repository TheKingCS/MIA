"""The forty-third mixed day sweep: car and truck troubles said as they are.

What it is: the tests for a forty-third mixed sweep (2026-12-15), in which 12 of 30 car and truck troubles said as
statements ("my tire is flat", "the truck won't start", "the key fob isn't working") went to the model, several with
an answer in core/truck_facts.py that only a "why" or "how" question reached.
What it does: checks each routed one reaches truck_rule and its answer (new TRUCK_HOW rows for a puddle under the car
and a key fob; the trailer lights, flat tire, won't start, steering wheel shake, shaking when braking, heater, fogging
windows and headlight bulb rows widened; one headlight out reaches the bulb row, not the headlights-out-while-driving
one); that a TV remote, a house key, a puddle under the sink and a bike tire never get a car's answer; and that
nearby sentences aren't routed. A truck stuck in the mud keeps shelter_floor's stranded answer and isn't routed here.
How: `_own_tool_for` picks the tool and `truck_facts.truck_rule` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of truck_rule's answer, from the probe after the fix
ROUTED = {
    'my tire is flat': 'Changing a tire: on flat, firm',
    "the truck won't start": "A car that won't start, by wha",
    'the steering wheel shakes': 'A shaking truck or car, by whe',
    "the heater isn't working in the truck": 'A car heater blowing cold: che',
    "there's a puddle under the truck": 'A puddle under a car or truck,',
    'the oil light is on': 'The oil light (the oil can) me',
    'the headlight is out': 'Replacing a headlight bulb: th',
    "the key fob isn't working": 'A key fob that stopped working',
    'the windows are fogging up': 'Clearing a fogged or frosted w',
    'the car is shaking when I brake': 'Shaking when you brake is usua',
    "the trailer lights aren't working": "Wiring trailer lights (a 4-pin ",
}

# everyday sentences near the new routes, none a car or truck trouble
NEARBY = ["the TV remote isn't working", "my key isn't working in the door", "there's a puddle under the sink",
          "there's a leak under the house", "the tire is flat on the wheelbarrow", "my bike tire is flat",
          "the mower won't start", "the heater isn't working", "the light is out", "the porch light is out",
          "my phone is shaking", "the dog is shaking", "my glasses are fogging up", "the trailer is ready"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_car_or_truck_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("truck_rule", True)
    assert truck_facts.truck_rule(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_car_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("truck_rule", True)


@pytest.mark.parametrize("said", ["the TV remote isn't working", "my key isn't working in the door",
                                  "there's a puddle under the sink", "the tire is flat on the wheelbarrow"])
def test_a_remote_a_house_key_a_sink_or_a_wheelbarrow_never_gets_a_cars_answer(said):
    assert truck_facts.truck_rule(said) is None


@pytest.mark.parametrize("said", ["the headlight is out", "my left headlight is out"])
def test_one_headlight_out_is_a_bulb_to_change(said):
    assert truck_facts.truck_rule(said).startswith("Replacing a headlight bulb")


def test_headlights_going_out_while_driving_keep_the_driving_answer():
    assert truck_facts.truck_rule("my headlights went out while driving").startswith("Headlights out while driving")


def test_no_forty_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in truck_facts.truck_rule(said)
