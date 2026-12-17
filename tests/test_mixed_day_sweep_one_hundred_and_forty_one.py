"""The hundred-and-forty-first mixed day sweep: the yard and lawn, said as they are.

What it is: the tests for a hundred-and-forty-first mixed sweep (2026-12-17), in which 11 of 30 yard and lawn
sentences went to the model ("the lawn is full of crabgrass", "the hedges are overgrown", "the mower deck is clogged"),
8 of them with answers already written that no route reached.
What it does: checks that each reaches its answer through routes of yard statements (gated on the table having an
answer): core/land_rules' older rows and its new `YARD_FOUR` (overgrown hedges reusing the older shrub answer, grass
too long to mow, ground too hard to dig), and core/equipment_rules' clogged deck and riding mower battery; and that
plain statements ("the grass is long", "the ground is hard", "the yard is muddy") aren't routed.
How: `_own_tool_for` picks the tool and the table is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

TOOLS = {"land_rule": land_rule, "equipment_rule": equipment_rule}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the lawn is full of crabgrass': ('land_rule', "Crabgrass: it's an annual from"),
    'there are bare spots in the yard': ('land_rule', 'Fixing bare spots: find the ca'),
    'the moss is taking over the lawn': ('land_rule', 'Moss in a lawn means the grass'),
    'there are grubs in the lawn': ('land_rule', 'Grubs (beetle larvae eating th'),
    'the yard is all mud by the gate': ('land_rule', 'Mud around the barn: first mov'),
    'the gravel driveway has potholes': ('land_rule', 'Potholes in a gravel drive: fi'),
    'the hedges are overgrown': ('land_rule', 'An overgrown shrub: renew it o'),
    'the grass is too long to mow': ('land_rule', 'Grass too long to mow: raise t'),
    'the ground is too hard to dig': ('land_rule', 'Ground too hard to dig: soak i'),
    'the bushes are overgrown': ('land_rule', 'An overgrown shrub: renew it o'),
    'the soil is too hard to dig': ('land_rule', 'Ground too hard to dig: soak i'),
    'the mower deck is clogged': ('equipment_rule', 'Before clearing any jam: PTO o'),
    'the riding mower battery is dead': ('equipment_rule', "Jumping a riding mower: it's a"),
}

# plain statements about the yard, none routed to these tools
NEARBY = ["the hedges are trimmed", "the grass is long", "the ground is hard", "the driveway is gravel",
          "the yard is muddy", "there are grubs in the compost", "the lawn is green"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_yard_trouble_said_as_it_is_gets_its_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_plain_yard_statements_are_never_given_a_yard_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] not in TOOLS


def test_overgrown_hedges_get_the_older_overgrown_shrub_answer():
    assert land_rule(None, "the hedges are overgrown") == land_rule(None, "trim the overgrown hedge")
