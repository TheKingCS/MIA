"""The twenty-second mixed day sweep: 30 car troubles said as they are, each to its answer.

What it is: the tests for a twenty-second mixed sweep (2026-12-14), in which 21 of 30 everyday car troubles said as
statements ("the AC is blowing warm air", "the transmission is slipping", "the belt is squealing") went to the
model, and "the car is burning oil" got the fire floor's get-out answer.
What it does: checks each has a route and its answer, from new rows in core/truck_facts.py (heater blowing cold, AC
warm, tire wear by where, a cracked windshield, streaking wipers, a loud exhaust, the wheel off center, a slipping
transmission, a stuck key, a leaking radiator, a squealing belt, hesitating, the fuel gauge, the horn, a window, a
door, an engine burning oil) and the 4WD and shaking rows widened; that an engine burning oil is no fire while a pan,
oil on the stove or a burning car still is; that a house door or window isn't the car answer; and that "the truck
smells like gas" stays the floor's.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; the floor's `detect` is
called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules, first_aid_floor, truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"truck_rule": truck_facts.truck_rule,
         "equipment_rule": lambda w: equipment_rules.equipment_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the check engine light is on': ('equipment_rule', 'A check engine light: a flashi'),
    'the battery keeps dying': ('truck_rule', 'A battery that keeps dying: so'),
    'the AC is blowing warm air': ('truck_rule', 'A car AC blowing warm: with th'),
    'the heater blows cold air': ('truck_rule', 'A car heater blowing cold: che'),
    'the truck pulls to the right': ('truck_rule', 'A car pulling to one side: che'),
    'the tires are wearing on the edges': ('truck_rule', 'Tires wearing by where: both e'),
    'the windshield is cracked': ('truck_rule', 'A cracked windshield: a chip o'),
    'the wipers are streaking': ('truck_rule', 'Wipers streaking: clean the ru'),
    'the exhaust is loud': ('truck_rule', 'A loud exhaust is a leak: a ru'),
    'the car shakes at idle': ('truck_rule', 'A shaking truck or car, by whe'),
    'the steering wheel is off center': ('truck_rule', 'A steering wheel off center wh'),
    "the truck door won't lock": ('truck_rule', "A car door that won't lock: on"),
    "the tailgate won't latch": ('truck_rule', "A tailgate that won't latch: o"),
    "the truck won't go into four wheel drive": ('truck_rule', "Four-wheel drive that won't en"),
    'the transmission is slipping': ('truck_rule', 'A slipping transmission (the e'),
    'the car is burning oil': ('truck_rule', 'An engine burning oil: check t'),
    'the tire pressure light is on': ('truck_rule', 'Tire pressure: the figure on t'),
    'the key is stuck in the ignition': ('truck_rule', 'A key stuck in the ignition: m'),
    "the fuel gauge doesn't work": ('truck_rule', "A fuel gauge that doesn't work"),
    "the horn doesn't work": ('truck_rule', "A horn that doesn't work: chec"),
    'the radiator is leaking': ('truck_rule', 'A radiator leaking: never open'),
    'the belt is squealing': ('truck_rule', 'A squealing belt: worn, glazed'),
    'the truck hesitates when I accelerate': ('truck_rule', 'Hesitating when you accelerate'),
    "the window won't roll up": ('truck_rule', "A window that won't roll up: l"),
}

# everyday sentences near the new routes, none a car trouble
NEARBY = ["the truck is clean", "the heater is on", "the AC is new", "my phone battery keeps dying",
          "the house door won't lock", "the front door won't lock", "the window is open", "the horn is loud",
          "the belt is too tight", "the radiator is warm", "the key is on the counter", "the transmission is new",
          "the bedroom window won't close"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_car_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_car_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["the car is burning oil", "the truck is burning oil", "the engine's burning oil",
                                  "how much oil burning is normal?"])
def test_an_engine_burning_oil_is_not_a_fire(said):
    assert first_aid_floor.detect(said) != "fire"


@pytest.mark.parametrize("said", ["the car is burning", "the oil is burning", "the pan is burning",
                                  "there's oil burning on the stove", "there's grease burning in the pan",
                                  "the truck is burning oil and there are flames"])
def test_a_real_fire_still_gets_the_fire_floor(said):
    assert first_aid_floor.detect(said) == "fire"


def test_a_gas_smell_in_the_truck_stays_with_the_floor():
    assert _own_tool_for(SimpleNamespace(), "the truck smells like gas") is None


def test_no_twenty_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
