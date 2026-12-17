"""The hundred-and-thirty-sixth mixed day sweep: the well and the house's water, said as they are.

What it is: the tests for a hundred-and-thirty-sixth mixed sweep (2026-12-17), in which 11 of 30 well and water system
sentences went to the model ("the pump keeps cycling on and off", "the tap water is cloudy", "the well cap is loose"), six
of them with an answer core/water_system already had.
What it does: checks that each reaches core/water_system's answer through a route of water statements (gated on the
table having an answer), the new rows (`WELL_FOUR`: a pump that won't come on or grinds, black stuff in the toilet
tank, a chlorine taste, cold well water), that a sump, pool or fuel pump never gets a well pump's answer, that "I
need to test my well water" stays a job, and that plain statements ("the water is fine", "the water broke") and a bare "the water is cloudy" (a fish tank's?,
sweep eighty-four) aren't routed.
How: `_own_tool_for` picks the tool and the table is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.water_system import water_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the pump keeps cycling on and off': 'A well pump that keeps turning',
    'the tap water is cloudy': 'Cloudy water: fill a clear gla',
    'the water tastes like metal': 'A metallic taste in water: iro',
    "the pump won't turn on": "A well pump that won't come on",
    'the water leaves white spots on the dishes': 'White scale is hard water: cal',
    'the toilet tank has black stuff in it': 'Black stuff in the toilet tank',
    'the well cap is loose': 'A cracked well cap lets in ins',
    'the water tastes like chlorine': 'Water tasting of chlorine: on ',
    'the water pressure drops when the sprinkler is on': 'Weak water pressure on a well,',
    'the pump is making a grinding noise': 'A well pump grinding or squeal',
    'the well water is cold': 'Well water is cold all year, a',
}

# other pumps, and plain statements about water, none routed here
NEARBY = ["the water is in the fridge", "the sump pump won't turn on", "the pool pump is loud", "the water is fine",
          "the well is 200 feet deep", "my water bottle is empty", "the pump is new", "the fuel pump is grinding",
          "the water is boiling", "the water broke", "the water is cloudy"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_water_system_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("water_rule", True)
    assert water_rule(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_other_pumps_and_plain_statements_never_get_a_water_system_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "water_rule"


def test_a_pump_that_wont_start_has_the_power_off_before_looking_at_the_switch():
    assert "with the power OFF at the breaker" in water_rule("the pump won't turn on")


def test_needing_to_test_the_well_water_stays_a_job():
    assert assistant_turn._COMMAND_FIRST.match("I need to test my well water")


def test_no_hundred_and_thirty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in water_rule(said)
