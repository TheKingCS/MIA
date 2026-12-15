"""The sixty-ninth mixed day sweep: fences and gates said as they are.

What it is: the tests for a sixty-ninth mixed sweep (2026-12-15), in which 17 of 30 fence and gate troubles said as
statements ("the fence is down after the storm", "the gate hinge broke", "the polywire is tangled") went to the model,
four of them with an answer shop_facts already had (deer jumping a fence or a fence too short for them, a dog digging
under one, a dragging gate) and three more once widened (wire rusted through, a corner post pulling out, a loose
ground rod).
What it does: checks that each trouble has a route and its answer (new SPRING_LAND rows in core/land_rules.py for a
fence down after a storm, cattle leaning on a fence, bent T-posts, a broken gate hinge, bent chain link, horses
chewing the fence, cracked insulators, pigs rooting under the fence, tangled polywire and broken wooden rails); that
a broken gate hinge isn't given the latch answer; that train or deck rails aren't fence rails; and that nearby
everyday sentences aren't routed or answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import land_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "shop_rule": shop_facts.shop_rule,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the fence is down after the storm': ('land_rule', 'A fence down after a storm: ge'),
    'the cattle are leaning on the fence': ('land_rule', 'Cattle leaning on the fence: t'),
    'the wire is rusted through': ('land_rule', 'Fixing a broken fence wire: an'),
    'the corner post is pulling out': ('shop_rule', 'An H brace for a fence corner:'),
    'the t-posts are bent': ('land_rule', 'Bent T-posts: pull them with a'),
    'the deer are jumping the fence': ('shop_rule', 'Fencing out deer: 8 ft tall is'),
    'the gate hinge broke': ('land_rule', 'A broken gate hinge: prop the '),
    'the dog is digging under the fence': ('shop_rule', 'Stopping a dog digging under a'),
    'the chain link is bent': ('land_rule', 'Bent chain link: unhook the ti'),
    'the horses are chewing the fence': ('land_rule', 'Horses chewing the fence: usua'),
    'the fence insulators are cracked': ('land_rule', 'Cracked insulators leak the fe'),
    'the ground rod is loose': ('shop_rule', 'Grounding an electric fence: m'),
    'the gate is dragging on the ground': ('shop_rule', "A gate that won't sag: a stout"),
    'the pigs are rooting under the fence': ('land_rule', 'Pigs rooting under the fence: '),
    'the polywire is tangled': ('land_rule', 'Tangled polywire: a geared ree'),
    'the fence is too short for the deer': ('shop_rule', 'Fencing out deer: 8 ft tall is'),
    'the wooden rails are broken': ('land_rule', 'Broken wooden fence rails: tak'),
}

# everyday sentences near the new routes, none a fence or gate trouble
NEARBY = [
    'the fence is new',
    'the gate is open',
    'the cattle are in the barn',
    'the horses are eating hay',
    'the pigs are sleeping',
    'the rails are on sale',
    'the stock market is down after the storm',
    'the power is down after the storm',
    'the kids are leaning on the car',
    'the dog is digging in the yard',
    'the deer are in the field',
    'the chain link is new',
    'the wire is in the truck',
    'the gate code is 1234',
    'the corner store is closed',
    'the post office is closed',
    'the hinge on the cabinet broke',
    'the train rails are broken',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fence_or_gate_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_fence_or_gate_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert not land_rules.land_rule(None, said) and not shop_facts.shop_rule(said)


def test_a_broken_gate_hinge_is_not_given_the_latch_answer():
    assert land_rules.land_rule(None, "the gate hinge broke").startswith("A broken gate hinge")


@pytest.mark.parametrize("said", ["the train rails are broken", "the deck rails are broken"])
def test_rails_that_are_not_a_fence_get_no_fence_rail_answer(said):
    assert not (land_rules.land_rule(None, said) or "").startswith("Broken wooden fence rails")


def test_no_sixty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
