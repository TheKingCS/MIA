"""The forty-fourth mixed day sweep: kitchen and laundry appliances said as they are.

What it is: the tests for a forty-fourth mixed sweep (2026-12-15), in which 17 of 30 appliance troubles said as
statements ("the dryer is too hot", "the vacuum lost suction", "the washer is shaking") went to the model, eight
with an answer in core/house_fixes.py that no route reached.
What it does: checks each of those 17 now has a route to house_fix and its answer (new APPLIANCES rows for a dryer
running too hot, a fridge or freezer too cold, a range hood that isn't pulling, a vacuum without suction, a full
dehumidifier, a small appliance that won't turn on and a softener's brine tank; the dirty dishes, uneven oven and
slow coffee maker rows widened); that a dryer running hot is told to stop and unplug; and that nearby sentences (a
hair dryer, a full bucket, a phone that won't turn on) aren't routed or answered as appliances; a cold house gets
the heating answer (the hundred-and-fifteenth sweep), never an appliance's.
How: `_own_tool_for` picks the tool and `house_fixes.house_fix` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import house_fixes  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of house_fix's answer, from the probe after the fix
ROUTED = {
    'the washer is shaking': 'A washer shaking or walking: o',
    'the washer smells': 'A smelly washer (front-loaders',
    'the dryer is too hot': 'A dryer running too hot: stop ',
    "the dishes aren't getting clean": 'A dishwasher leaving dishes di',
    'the freezer is too cold': 'A fridge or freezer too cold: ',
    'the ice maker stopped working': 'An ice maker not working: the ',
    "the oven isn't heating evenly": 'An oven that bakes unevenly: p',
    "the stove burner won't light": "A gas burner that won't light:",
    "the microwave isn't heating": "A microwave that runs but won'",
    "the range hood isn't pulling": "A range hood that isn't pullin",
    "the toaster isn't working": 'A small kitchen appliance that',
    'the vacuum lost suction': 'A vacuum that lost suction, in',
    'the water softener is full': "A water softener's salt tank f",
    'the dehumidifier is full': "A dehumidifier that's full: em",
    'the coffee maker is slow': 'Descaling a coffee maker: fill',
    "the blender won't turn on": 'A small kitchen appliance that',
    "the washing machine won't spin": "A washer that won't spin: most",
}

# everyday sentences near the new routes, none an appliance trouble
NEARBY = ["the dog is shaking", "the baby smells", "the weather is too hot", "the coffee is too hot",
          "my hands are too cold", "the kids aren't getting clean", "the candle won't light",
          "the fire won't light", "the hood of the truck is dented", "the TV isn't working", "my phone won't turn on",
          "the computer won't turn on", "the pool is full", "the bucket is full", "the internet is slow",
          "the hair dryer is too hot"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_appliance_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fixes.house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_appliance_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("house_fix", True)


@pytest.mark.parametrize("said", ["the hair dryer is too hot", "my phone won't turn on", "the bucket is full",
                                  "the TV isn't working"])
def test_a_hair_dryer_a_phone_a_bucket_or_the_house_never_gets_an_appliance_answer(said):
    assert house_fixes.house_fix(None, said) is None


def test_a_cold_house_gets_the_heating_answer_never_an_appliances():
    """A cold house is the furnace's (the hundred-and-fifteenth sweep gave it HOUSE_THREE's answer), never a freezer's."""
    assert house_fixes.house_fix(None, "the house is too cold").startswith("A house that won't warm up")


def test_a_dryer_running_too_hot_is_stopped_and_unplugged():
    assert "stop it and unplug it" in house_fixes.house_fix(None, "the dryer is too hot")


def test_no_forty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fixes.house_fix(None, said)
