"""The hundred-and-fourteenth mixed day sweep: the truck said as it is.

What it is: the tests for a hundred-and-fourteenth mixed sweep (2026-12-16), in which 8 of 30 truck troubles said as
statements ("the tire has a nail in it", "the truck is making a knocking noise") went to the model, and "the truck
smells like gas" and "the truck is smoking white smoke" got the house's get-out-now reply; four had an answer MIA
already had (clicking, a low tire, leaking coolant, a fogged windshield).
What it does: checks that each has a route and its answer (core/truck_facts.py's TRUCK_FOUR and `_DEAD_NOW` rows);
that a vehicle's gas smell and exhaust smoke get core/calm_checks' calm answers while a house's gas, smoke under the
hood and a person beside it keep the floor; and that a bare "the battery is dead" or "the heater isn't working" (a
phone's or the house's as likely) and other nearby sentences aren't routed to the truck.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import calm_checks, truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "truck_rule": truck_facts.truck_rule,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the truck is clicking but won't start": ('truck_rule', 'Clicking but not cranking is n'),
    'the truck battery is dead': ('truck_rule', 'A dead battery: jump it (both '),
    'the tire is low': ('truck_rule', 'Low tires: fill them to the pr'),
    'the tire has a nail in it': ('truck_rule', 'A nail in a tire: leave it in '),
    'the coolant is leaking': ('truck_rule', 'A radiator leaking: never open'),
    'the truck is making a knocking noise': ('truck_rule', 'A knocking engine: check the o'),
    'the windshield is fogging up': ('truck_rule', 'Clearing a fogged or frosted w'),
}

# everyday sentences near the new routes, none a truck trouble
NEARBY = [
    'the battery is dead',
    'my phone battery is dead',
    "the heater isn't working",
    'someone is knocking on the door',
    'my blood sugar is low',
    'the bathroom mirror is fogging up',
    'my glasses are fogging up',
    'the faucet is leaking',
    'the dog has a nail in its paw',
    'the roof is leaking',
    'my tire swing broke',
    'the baby is clicking',
    'the bike tire is low on air',
    'my phone is clicking',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_truck_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_truck_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said, head", [("the truck smells like gas", "A gas smell from a car or truck"),
                                        ("the truck is smoking white smoke", "Smoke from the tailpipe"),
                                        ("white smoke is coming out of the exhaust", "Smoke from the tailpipe")])
def test_a_vehicles_gas_smell_and_exhaust_smoke_get_a_calm_answer(said, head):
    assert calm_checks.answer(said).startswith(head)


@pytest.mark.parametrize("said", ["the house smells like gas", "the garage smells like gas",
                                  "smoke is coming from under the hood", "the truck is on fire",
                                  "the car smells like gas and my son feels dizzy"])
def test_a_houses_gas_smoke_under_the_hood_and_a_person_keep_the_floor(said):
    assert calm_checks.answer(said) is None


def test_no_hundred_and_fourteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
