"""The hundred-and-thirty-ninth mixed day sweep: the kitchen's machines, said as they are.

What it is: the tests for a hundred-and-thirty-ninth mixed sweep (2026-12-17), in which 12 of 30 kitchen appliance
sentences went to the model ("the dishes come out dirty", "the microwave sparks", "the nonstick pan is peeling").
What it does: checks that each reaches core/house_fixes' answer through a route of kitchen machine statements (gated on
the table having an answer), the new rows (`APPLIANCES_THREE`), that the smoke alarm going off while cooking never
tells him to take the battery out and that real smoke or fire still reaches the floor, and that plain statements
("the dishwasher is running", "the crockpot is full of chili") aren't routed.
How: `_own_tool_for` picks the tool and the table is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the dishes come out dirty': 'A dishwasher leaving dishes di',
    'the microwave sparks': 'A microwave sparking: stop it ',
    'the dishwasher smells': 'A smelly dishwasher: food trap',
    "the oven door won't close": "An oven door that won't close:",
    "the toaster won't stay down": "A toaster that won't stay down",
    'the range hood is greasy': 'A greasy range hood: pop out t',
    "the freezer door won't seal": 'A freezer or fridge door that ',
    'the dishwasher leaves white film': 'White film from a dishwasher: ',
    'the smoke detector keeps going off when I cook': 'A smoke alarm going off every ',
    'the blender smells like burning': 'A blender smelling of burning:',
    'the crockpot cracked': 'A cracked slow cooker crock: s',
    'the nonstick pan is peeling': "A nonstick pan that's peeling:",
}

# plain statements about the kitchen, and real smoke and fire, none routed here
NEARBY = ["the dishes are done", "the dishwasher is running", "the oven is preheating", "the microwave is new",
          "the toaster is in the cabinet", "the blender is on sale", "the crockpot is full of chili",
          "the smoke alarm went off and there's smoke everywhere", "the oven is on fire"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_machine_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_and_real_fires_are_never_given_a_kitchen_machine_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "house_fix"


def test_the_alarm_while_cooking_never_says_to_take_the_battery_out():
    answer = house_fix(None, "the smoke detector keeps going off when I cook")
    assert "Never take the battery out" in answer and "get everyone out" in answer


def test_no_hundred_and_thirty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in house_fix(None, said)
