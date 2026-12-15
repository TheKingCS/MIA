"""The fifty-ninth mixed day sweep: irrigation, hose and rain barrel troubles said as they are.

What it is: the tests for a fifty-ninth mixed sweep (2026-12-15), in which 24 of 30 irrigation and outdoor water
troubles said as statements ("the drip line is clogged", "the sprinkler zone won't come on", "the stock tank float is
stuck") went to the model, nine of them with an answer water_system, shop_facts or offgrid_rules already had.
What it does: checks that each trouble has a route and its answer (new rows in core/crop_growing.py for clogged drip
lines and emitters, a spraying soaker hose, a kinking hose, a sprinkler that won't turn, a broken head, a timer, a
valve or zone, pooling in raised beds, split drip tape, a stuck nozzle or leaky reel and low garden pressure; new
rows in core/water_system.py for a stuck stock tank float and a leaking tank; older rows widened for a leaking
hydrant, a pump that won't prime, a spigot that won't turn off, a downspout flooding the garden and a garden flooding when
it rains); that a hydrant answer warns against a hose left on in winter; and that nearby everyday sentences aren't
routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, offgrid_rules, shop_facts, water_system  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"grow_rule": lambda w: crop_growing.grow_rule(None, w), "water_rule": water_system.water_rule,
         "shop_rule": shop_facts.shop_rule, "offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the drip line is clogged': ('grow_rule', 'A clogged drip line or emitter'),
    "the drip emitters aren't dripping": ('grow_rule', 'A clogged drip line or emitter'),
    'the soaker hose is spraying': ('grow_rule', 'A soaker hose spraying instead'),
    'the garden hose keeps kinking': ('grow_rule', 'A hose that keeps kinking: unc'),
    "the sprinkler won't turn": ('grow_rule', "A sprinkler that won't turn: l"),
    'the sprinkler head is broken': ('grow_rule', 'A broken sprinkler head: turn '),
    "the timer isn't turning the water on": ('grow_rule', "A water timer that won't turn "),
    'the rain barrel water smells': ('water_rule', 'Keeping rain barrel water fres'),
    "the irrigation pump won't prime": ('water_rule', 'A pump that runs but gives no '),
    'the water pressure in the garden is low': ('grow_rule', 'Low water pressure in the gard'),
    'the hose bib froze and cracked': ('water_rule', 'A frozen hose bib: unhook the '),
    'the hose reel leaks': ('grow_rule', 'A stuck hose nozzle or a leaky'),
    "the sprinkler valve won't shut off": ('grow_rule', "A sprinkler valve that won't s"),
    "the sprinkler zone won't come on": ('grow_rule', "A sprinkler zone that won't co"),
    'the water tank is leaking': ('water_rule', 'A leaking water tank: find whe'),
    'the stock tank float is stuck': ('water_rule', 'A stuck stock tank float: shut'),
    'the garden is flooding when it rains': ('shop_rule', 'Standing water in a yard: find'),
    'the water is pooling in the raised beds': ('grow_rule', 'Water pooling in raised beds: '),
    'the drip tape split': ('grow_rule', 'Split drip tape: the pressure '),
    'the hose nozzle is stuck': ('grow_rule', 'A stuck hose nozzle or a leaky'),
    "the spigot won't turn off": ('water_rule', 'A leaking outdoor faucet: from'),
    'the hydrant in the pasture is leaking': ('water_rule', 'A frost-free hydrant keeps its '),
    'the IBC tote turned green inside': ('offgrid_rule', 'Water turning green means ligh'),
    'the gutter downspout is flooding the garden': ('shop_rule', 'Extending a downspout: the wat'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the drip line is installed',
    'the soaker hose is in the bed',
    'the garden hose is green',
    'the sprinkler is on',
    'the timer is set',
    'the rain barrel is full',
    'the pump is running',
    'the water pressure is fine',
    'the hose reel is new',
    'the sprinkler zone is on',
    'the raised beds are planted',
    'the hose nozzle is new',
    'the spigot is on',
    'the stock tank is full',
    'the garden is growing',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_irrigation_or_outdoor_water_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_irrigation_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_leaking_hydrant_answer_warns_against_a_hose_left_on_in_winter():
    assert "no hose attached in winter" in water_system.water_rule("the hydrant in the pasture is leaking")


def test_no_fifty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
