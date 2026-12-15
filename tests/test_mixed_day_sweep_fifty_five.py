"""The fifty-fifth mixed day sweep: workshop troubles said as they are.

What it is: the tests for a fifty-fifth mixed sweep (2026-12-15), in which 14 of 30 workshop and tool troubles said as
statements ("the circular saw is cutting crooked", "the screws keep stripping out of the wood", "my vise won't hold
tight") went to the model, eight of them with an answer shop_facts or equipment_rules already had.
What it does: checks that each trouble has a route and its answer (new RULES rows in core/shop_facts.py for a crooked
circular saw, a chattering hand plane, an impact driver stripping screws, a screw spinning in a stripped hole, a vise
and a miter saw's square; equipment_rules' shovel handle row and shop_facts' rusting tools row widened); that the
circular saw answer warns of kickback; and that nearby everyday sentences (the drill battery is charged, the plane is
landing) aren't routed. "The router is burning the edge" meets first_aid_floor's fire answer, a question for Zac.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"shop_rule": shop_facts.shop_rule, "equipment_rule": lambda w: equipment_rules.equipment_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the drill bit keeps slipping in the chuck': ('shop_rule', 'A drill bit slipping in the ch'),
    'the bench grinder wheel is wobbling': ('shop_rule', 'A grinder vibrating: turn it o'),
    'the circular saw is cutting crooked': ('shop_rule', 'A circular saw cutting crooked'),
    'the hand plane is chattering': ('shop_rule', 'A hand plane chattering: the i'),
    'the welder keeps sticking to the metal': ('shop_rule', 'A welding rod sticking: too li'),
    "the drill battery won't hold a charge": ('equipment_rule', 'A cordless tool battery that w'),
    'the impact driver is stripping screws': ('shop_rule', 'An impact driver stripping scr'),
    'the screws keep stripping out of the wood': ('shop_rule', 'A screw spinning in a stripped'),
    'the board is warped': ('shop_rule', 'A cupped board: let it sit to '),
    "my vise won't hold tight": ('shop_rule', "A vise that won't hold: clean "),
    "the miter saw cuts aren't square": ('shop_rule', 'Miter saw cuts not square: unp'),
    'the shovel handle broke': ('equipment_rule', 'Replacing a shovel handle: dri'),
    'the wheelbarrow tire is flat': ('equipment_rule', "A wheelbarrow's flat: find the"),
    'the tools are rusting in the shop': ('shop_rule', 'Keeping tools from rusting: st'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the drill bit is in the chuck',
    'the grinder wheel is new',
    'the circular saw is in the truck',
    'the hand plane is sharp',
    'the welder is plugged in',
    'the impact driver is charged',
    'the screws are in the drawer',
    'the board is cut',
    'my vise is on the bench',
    'the miter saw is set up',
    'the tools are in the shop',
    'the drill battery is charged',
    'the shovel handle is new',
    'the wheelbarrow is full',
    'the plane is landing',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_workshop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_workshop_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_crooked_circular_saw_answer_warns_of_kickback():
    assert "kicks it back" in shop_facts.shop_rule("the circular saw is cutting crooked")


def test_a_screw_stripped_in_its_hole_is_not_given_the_stripped_head_answer():
    assert shop_facts.shop_rule("the screws keep stripping out of the wood").startswith("A screw spinning in a stripped hole")


def test_no_fifty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
