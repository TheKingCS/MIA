"""The hundred-and-thirty-fifth mixed day sweep: wood heat, said as it is.

What it is: the tests for a hundred-and-thirty-fifth mixed sweep (2026-12-17), in which 15 of 30 wood stove and
firewood sentences went to the model ("the chimney needs cleaning", "there's creosote in the chimney", "the fire
smolders") and "the stove is burning through wood too fast" got the house fire's get-out-now reply.
What it does: checks that each reaches core/offgrid_rules' answer through a route of wood heat statements (gated on the
table having an answer), the new rows (`WOODHEAT_TWO`, some reusing an older row's answer through `_same_as`), that
a stove burning fast gets the calm answer (core/calm_checks) while one glowing or roaring keeps the floor, that a
real fire ("the chimney is on fire", "the house smells like smoke") never gets a wood heat answer, that "I need to
stack firewood" stays a job, and that plain statements ("the wood is in the barn") and ones that may be the kitchen's or
outside ("the stove is too hot", "the fire is smoldering", older sweeps' decisions) aren't routed.
How: `_own_tool_for` picks the tool and the tables are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, calm_checks  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import BURNING_FAST, offgrid_rule  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the chimney needs cleaning': 'Cleaning a chimney yourself: t',
    'the house is still cold with the stove going': 'A cold house with the stove go',
    "there's creosote in the chimney": 'Creosote: tar from wood smoke ',
    'the stove door gasket is worn': "Replacing a wood stove's door ",
    "I'm running low on firewood": 'Running low on firewood: a typ',
    'the wood pile is full of bugs': 'Keeping bugs out of the house ',
    'the fire is hard to start in the morning': 'Lighting a wood stove: open th',
    'the splitter is hard to start': "A log splitter that's hard to ",
    'the stove is making a ticking noise': 'A wood stove rattling or ticki',
    'the wood just smolders': "A fire that smolders: it's sta",
    'the chimney is drafting backwards': 'A chimney drafting backwards: ',
    'the stove smells when I light it': 'A stove that smells when lit: ',
    'the logs are too long for the stove': 'Firewood too long for the stov',
    'the wood is moldy': 'Moldy firewood: surface mold o',
    'the wood stove is too hot': 'A wood stove running too hot (',
    'the kindling is all gone': 'Out of kindling: split a dry p',
}

# plain statements about wood heat, and real fires (the floor's), none routed here
NEARBY = ["the fire is nice tonight", "the wood is in the barn", "the stove is new", "my chimney is brick",
          "the firewood is stacked", "the kindling is in the box", "the fire department came by", "the logs are split",
          "the wood stove is on fire", "the chimney is on fire", "the house smells like smoke",
          "the stove pipe is glowing red", "I'm low on gas", "the stove is too hot",
          "the kitchen stove is rattling", "the fire is smoldering"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wood_heat_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_and_real_fires_never_get_a_wood_heat_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "offgrid_rule"


def test_a_stove_burning_through_wood_fast_gets_the_calm_answer():
    assert calm_checks.answer("the stove is burning through wood too fast") == BURNING_FAST


@pytest.mark.parametrize("said", ["the stove is burning through wood too fast and the pipe is glowing red",
                                  "the stove is burning through wood too fast and the chimney is roaring"])
def test_a_stove_burning_fast_and_glowing_or_roaring_keeps_the_floor(said):
    assert calm_checks.answer(said) is None


def test_burning_fast_says_what_to_do_if_the_chimney_roars():
    assert "emergency number" in BURNING_FAST and "{" not in BURNING_FAST


def test_needing_to_stack_firewood_stays_a_job():
    assert assistant_turn._COMMAND_FIRST.match("I need to stack firewood")


def test_no_hundred_and_thirty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in offgrid_rule(None, said)
