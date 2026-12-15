"""The fifty-second mixed day sweep: solar, battery and generator troubles said as they are.

What it is: the tests for a fifty-second mixed sweep (2026-12-15), in which 22 of 30 solar, battery and generator
troubles said as statements ("the batteries are draining overnight", "the generator is smoking", "the solar breaker
tripped") went to the model, three of them with an answer offgrid_rules already had.
What it does: checks that each trouble has a route and its answer (new POWER rows in core/offgrid_rules.py for a
night drain, battery water, shaded panels, a smoking generator, a well pump on a generator, flicker, cold
lithium, solar output down, a wind turbine, a transfer switch, a bank at half, chewed solar wire, low oil, frozen
batteries, a solar breaker, a power bank and an empty propane tank; the panel cleaning and truck_facts' battery terminal rows widened); that
chewed solar wire is shut down before it's touched; that fence panels in the shade aren't solar's; and that nearby
everyday sentences (the batteries are charged, the propane tank is full) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import offgrid_rules, truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w), "truck_rule": truck_facts.truck_rule}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the batteries are draining overnight': ('offgrid_rule', 'Batteries draining overnight: '),
    'the inverter keeps beeping': ('offgrid_rule', 'An inverter that keeps shuttin'),
    'the batteries are low on water': ('offgrid_rule', 'Flooded batteries low on water'),
    'the solar panels are dirty': ('offgrid_rule', 'Cleaning solar panels: rain do'),
    'the generator is smoking': ('offgrid_rule', 'A generator smoking: shut it o'),
    "the generator won't power the well pump": ('offgrid_rule', "A generator that won't run the"),
    'the battery terminals are corroded': ('truck_rule', 'Cleaning battery terminals: en'),
    'the lights flicker on the inverter': ('offgrid_rule', 'Lights flickering on an invert'),
    "the lithium battery won't charge in the cold": ('offgrid_rule', "A lithium battery that won't c"),
    'the solar output dropped': ('offgrid_rule', 'Solar output dropping: compare'),
    "the wind turbine isn't spinning": ('offgrid_rule', "A wind turbine that isn't spin"),
    "the transfer switch won't switch": ('offgrid_rule', "A transfer switch that won't s"),
    "the deep cycle battery won't hold a charge": ('offgrid_rule', 'Batteries not holding a charge'),
    'the battery monitor says 50 percent': ('offgrid_rule', 'A battery bank at 50 percent: '),
    'the panels are shaded in the afternoon': ('offgrid_rule', 'Panels shaded in the afternoon'),
    'the solar wire got chewed': ('offgrid_rule', 'Chewed solar wire: shut it dow'),
    'the inverter shuts off when the microwave starts': ('offgrid_rule', 'An inverter that keeps shuttin'),
    'the generator ran out of oil': ('offgrid_rule', 'A generator that ran out of oi'),
    'the batteries froze': ('offgrid_rule', "A frozen battery: don't charge"),
    'the solar breaker tripped': ('offgrid_rule', 'A solar breaker that tripped: '),
    "the power bank won't charge": ('offgrid_rule', 'A power bank or power station '),
    'the propane tank is empty': ('offgrid_rule', 'An empty propane tank: close t'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the batteries are charged',
    'the inverter is new',
    'the batteries are in the shed',
    'the solar panels are installed',
    'the generator is running',
    'the generator is in the barn',
    'the battery terminals are tight',
    'the lights are on',
    'the lithium battery is great',
    'the solar output is great',
    'the wind turbine is spinning',
    'the transfer switch is installed',
    'the battery monitor says full',
    'the fence panels are in the shade',
    'the solar wire is in the truck',
    'the microwave is new',
    'the generator has oil',
    'the batteries are cold',
    'the power bank is full',
    'the propane tank is full',
    'the propane truck came',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_solar_battery_or_generator_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_solar_battery_or_generator_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_chewed_solar_wire_is_shut_down_before_it_is_touched():
    assert "shut it down before touching it" in offgrid_rules.offgrid_rule(None, "the solar wire got chewed")


def test_fence_panels_in_the_shade_are_not_solar_panels():
    assert offgrid_rules.offgrid_rule(None, "the fence panels are in the shade") is None


def test_no_fifty_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
