"""The sixty-eighth mixed day sweep: the wood stove and winter heating said as they are.

What it is: the tests for a sixty-eighth mixed sweep (2026-12-15), in which 14 of 30 wood stove and winter heating
troubles said as statements ("the firebox is cracked", "the pellet stove keeps jamming", "the floors are cold") went
to the model, four of them with an answer MIA already had (a stove that won't draw, a loose gasket, bugs in the wood
pile, a stove smelling of burning paint).
What it does: checks that each trouble has a route and its answer (new WINTER rows in core/offgrid_rules.py for cold
back rooms, a cracked firebox, an overfiring wood stove, a propane tank running low, a baseboard heater that stopped,
cold floors, a pellet stove jamming, an outdoor wood boiler smoking and firewood too long for the stove); that a cracked
kitchen stove top isn't taken for a firebox; that "the stove is too hot" and "the thermostat is set too high" stay
the model's, since either could mean something else; and that nearby everyday sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import fix_rules, offgrid_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said),
    "fix_rule": lambda said: fix_rules.fix_rule(None, said),
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the wood stove won't draw": ('fix_rule', 'A stove smoking into the house'),
    'the house is cold in the back rooms': ('offgrid_rule', 'Back rooms cold with a wood st'),
    'the stove gasket is loose': ('offgrid_rule', "Replacing a wood stove's door "),
    'the firebox is cracked': ('offgrid_rule', 'A cracked firebox: first, whic'),
    'the wood pile has bugs in it': ('offgrid_rule', 'Keeping bugs out of the house '),
    'the propane tank is low': ('offgrid_rule', 'A propane tank running low: ca'),
    "the baseboard heater isn't working": ('offgrid_rule', 'A baseboard heater not working'),
    'the floors are cold': ('offgrid_rule', 'Cold floors: the cold is comin'),
    'the pellet stove keeps jamming': ('offgrid_rule', 'A pellet stove jamming: usuall'),
    'the outdoor wood boiler is smoking a lot': ('offgrid_rule', 'An outdoor wood boiler smoking'),
    'the woodstove smells like burning paint': ('offgrid_rule', 'A wood stove that smells: the '),
    'the firewood is too long for the stove': ('offgrid_rule', 'Firewood too long for the stov'),
}

# everyday sentences near the new routes, none a heating trouble
NEARBY = [
    'the stove top is cracked',
    'the floors are clean',
    'the floors are new',
    'the back rooms are painted',
    'the propane tank is in the yard',
    'the pellet stove is new',
    'the firewood is stacked',
    'the firewood is too heavy',
    'the stove is on',
    'the gasket is in the drawer',
    'the boiler room is clean',
    'the baseboard is white',
    'my phone is too hot',
    'the coffee is cold',
    'the wood pile is big',
    'the kids are cold',
    'the floors are slippery',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wood_stove_or_heating_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_heating_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert not offgrid_rules.offgrid_rule(None, said)


@pytest.mark.parametrize("said", ["the stove is too hot", "the thermostat is set too high"])
def test_a_heating_sentence_that_could_mean_something_else_stays_with_the_model(said):
    assert _own_tool_for(SimpleNamespace(), said) is None


def test_an_overfiring_wood_stove_is_told_to_close_the_air_and_never_use_water():
    answer = offgrid_rules.offgrid_rule(None, "the wood stove is overfiring")
    assert "close the air control" in answer and "never throw water" in answer


def test_no_sixty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
