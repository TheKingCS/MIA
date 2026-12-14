"""The thirty-fourth mixed day sweep: 30 wood stove, chimney and firewood troubles said as they are.

What it is: the tests for a thirty-fourth mixed sweep (2026-12-14), in which 24 of 30 wood heat troubles said as
statements ("the damper is stuck", "the pellet stove won't light", "the firewood is moldy") went to the model, seven
of them with an answer in core/offgrid_rules.py, core/woods_rules.py or core/craft_rules.py that no route reached.
What it does: checks each has a route and its answer: new WINTER rows in offgrid_rules (a fire that won't stay
lit, poor draft, a drafty fireplace, a stove's smell, a pellet stove not lighting or shutting off, a stuck damper, a
rusty stove pipe, wood that won't split, a stuck maul, moldy firewood, a lost chimney cap, a rattling stove, a fire
burning too fast, a stove fan), and creosote, bugs and a full ash pan widened. A stove burning too hot, smoke
smelled in the house and a smoldering fire are left to the fire floor or the model, never routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, first_aid_floor, offgrid_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w),
         "woods_rule": lambda w: woods_rules.woods_rule(None, w),
         "craft_rule": lambda w: craft_rules.craft_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the fire won't stay lit": ('offgrid_rule', "A fire that won't stay lit: we"),
    'the wood is hissing': ('woods_rule', 'Wood too wet to burn well: it '),
    'the chimney is drafting poorly': ('offgrid_rule', 'A chimney drafting poorly: a c'),
    'the firewood is wet': ('woods_rule', 'Wood too wet to burn well: it '),
    'the fire keeps going out overnight': ('offgrid_rule', 'Keeping a wood stove going all'),
    'the gasket on the stove door is loose': ('offgrid_rule', "Replacing a wood stove's door "),
    'the creosote is building up': ('offgrid_rule', 'Creosote: tar from wood smoke '),
    'the woodstove smells': ('offgrid_rule', 'A wood stove that smells: the '),
    'the firewood has bugs': ('offgrid_rule', 'Keeping bugs out of the house '),
    'the splitting maul is stuck in the round': ('offgrid_rule', "A maul stuck in a round: don't"),
    'the chainsaw is cutting crooked': ('craft_rule', 'A chainsaw cutting crooked: th'),
    "the pellet stove won't light": ('offgrid_rule', "A pellet stove that won't ligh"),
    'the pellet stove keeps shutting off': ('offgrid_rule', 'A pellet stove shutting off: m'),
    'the fireplace is drafty': ('offgrid_rule', 'A drafty fireplace: close the '),
    'the damper is stuck': ('offgrid_rule', 'A stuck damper: the stove or f'),
    'the stovepipe is rusty': ('offgrid_rule', 'A rusty stove pipe: surface ru'),
    'the ash pan is full': ('offgrid_rule', 'Wood stove ashes: let the stov'),
    "the wood won't split": ('offgrid_rule', "Wood that won't split: split i"),
    'the firewood is moldy': ('offgrid_rule', 'Moldy firewood: surface mold o'),
    'the chimney cap blew off': ('offgrid_rule', 'A chimney cap that blew off: d'),
    'the stove is rattling': ('offgrid_rule', 'A wood stove rattling or ticki'),
    'the fire burns too fast': ('offgrid_rule', 'A fire burning too fast: too m'),
    'the wood stove fan stopped': ('offgrid_rule', 'A stove top fan that stopped: '),
}

# everyday sentences near the new routes, none a wood heat trouble
NEARBY = ["the woodstove is new", "the fire is going", "the chimney is brick", "the firewood is stacked",
          "the kitchen stove is rattling", "the pellet stove is on", "the damper is open", "the ash pan is empty",
          "the wood is oak", "the chimney cap is on", "the fire is smoldering", "the pilot light won't stay lit"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wood_heat_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_wood_heat_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["the stove is burning too hot", "the house smells like smoke", "the stove smells like gas"])
def test_a_hot_stove_smoke_in_the_house_or_gas_stays_the_fire_floors(said):
    assert first_aid_floor.detect(said) is not None


def test_a_gas_smell_never_gets_the_wood_stove_smell_answer():
    answer = offgrid_rules.offgrid_rule(None, "the wood stove smells like gas") or ""
    assert not answer.startswith("A wood stove that smells")


def test_no_thirty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
