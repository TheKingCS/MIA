"""The hundred-and-thirty-second mixed day sweep: a truck or car's troubles, said as they are.

What it is: the tests for a hundred-and-thirty-second mixed sweep (2026-12-17), in which 12 of 30 truck and car
sentences went to the model ("the windshield wipers streak", "the engine is knocking", "my tires are bald") and "the
truck smells like burning oil" got the house fire's get-out-now reply.
What it does: checks that each reaches core/truck_facts' answer through a route of vehicle statements (gated on the
table having an answer), the new rows (`TRUCK_FIVE`: the AC, an oil change due, mileage dropping, bald tires, a
rattle over bumps), that a burning smell from a vehicle gets core/calm_checks' calm answer while smoke from the hood
a person beside it, or burning rubber (which can be wiring) keeps the floor, that a door, window, key or AC with no vehicle named never gets a car's
answer (it may be the house's), and that plain statements ("the truck is in the shop") aren't routed.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import calm_checks  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.truck_facts import truck_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the windshield wipers streak': 'Wipers streaking: clean the ru',
    "the truck AC isn't cold": "A car AC that's not cold: with",
    'the engine is knocking': 'A knocking engine: check the o',
    'the windshield has a chip': 'A cracked windshield: a chip o',
    'the truck is due for an oil change': "An oil change: the manual's in",
    "the truck door won't lock": "A car door that won't lock: on",
    'the gas mileage dropped': 'Gas mileage dropping: check th',
    'the truck windows fog up': 'Clearing a fogged or frosted w',
    "the key won't turn in the ignition": 'A key stuck in the ignition: m',
    'the truck sputters when I accelerate': 'Hesitating when you accelerate',
    'my tires are bald': 'Bald tires: put a penny in the',
    'the truck rattles over bumps': 'A rattle or clunk over bumps: ',
}

# plain statements about a vehicle, and a door, window, key or AC with no vehicle named
NEARBY = ["the truck is in the shop", "my car is red", "the windows are open", "the key is on the hook",
          "the door is open", "the tires are new", "the engine is quiet now", "my truck is paid off", "the ac is on",
          "the windshield is clean", "the AC isn't cold", "the door won't lock", "the windows fog up",
          "the key won't turn"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_vehicle_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("truck_rule", True)
    assert truck_rule(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_and_the_houses_doors_never_get_a_cars_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "truck_rule"


@pytest.mark.parametrize("said", ["the truck smells like burning oil", "my car smells like burning coolant",
                                  "the truck smells like hot brakes"])
def test_a_burning_smell_from_a_vehicle_gets_the_calm_answer(said):
    assert calm_checks.answer(said).startswith("A burning smell from a car or truck, with no smoke or flames")


@pytest.mark.parametrize("said", ["the truck smells like burning oil and there's smoke from the hood",
                                  "my car smells like burning rubber",
                                  "the car smells like burning plastic and my son is inside",
                                  "the truck smells like burning oil and there's fire under it"])
def test_smoke_fire_a_person_or_burning_rubber_keeps_the_floor(said):
    assert calm_checks.answer(said) is None


def test_the_house_ac_still_gets_the_houses_answer():
    from core.house_fixes import house_fix

    assert truck_rule("the AC isn't cooling") is None
    assert house_fix(None, "the AC isn't cooling").startswith("An AC not cooling")


def test_bald_tires_give_the_penny_test():
    assert "Lincoln's head" in truck_rule("my tires are bald")


def test_no_hundred_and_thirty_second_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in truck_rule(said)
