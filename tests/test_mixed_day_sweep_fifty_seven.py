"""The fifty-seventh mixed day sweep: tree and woodlot troubles said as they are.

What it is: the tests for a fifty-seventh mixed sweep (2026-12-15), in which 24 of 30 tree and woodlot troubles said
as statements ("the pine needles are turning brown", "the ash trees are dying", "there's a dead branch over the
driveway") went to the model, seven of them with an answer land_rules, woods_rules, craft_rules or offgrid_rules
already had.
What it does: checks that each trouble has a route and its answer (new TREES rows in core/land_rules.py for tar spot,
a dead branch overhead, browning needles, a cedar yellow inside, peeling bark, roots lifting a sidewalk, a birch dying
from the top, woodpecker holes, a willow dropping branches, a cracked trunk, a new tree wilting, a buck rub, ash trees
dying, a hollow trunk and eaten seedlings; older rows widened for mushrooms on the trunk, sap from the tree, a hedge
bare at the bottom, a tree too close to the power line and firewood too wet to split); that a dead branch overhead
sends big work to an arborist; and that nearby everyday sentences aren't routed. "The vine is choking the tree" meets
first_aid_floor's choking answer, a question for Zac.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, land_rules, offgrid_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"land_rule": lambda w: land_rules.land_rule(None, w), "woods_rule": lambda w: woods_rules.woods_rule(None, w),
         "craft_rule": lambda w: craft_rules.craft_rule(None, w), "offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the oak tree is losing its leaves in summer': ('land_rule', 'A tree dropping leaves in summ'),
    'the maple has black spots on the leaves': ('land_rule', 'Black spots on maple leaves ar'),
    "there's a dead branch over the driveway": ('land_rule', 'A dead branch over a driveway,'),
    'the pine needles are turning brown': ('land_rule', 'Pine needles turning brown: lo'),
    'the tree bark is peeling off': ('land_rule', 'Bark peeling off a tree: on a '),
    'there are mushrooms growing on the tree trunk': ('land_rule', 'Fungus on a tree: on the leave'),
    'the tree roots are lifting the sidewalk': ('land_rule', 'Tree roots lifting a sidewalk:'),
    'the birch tree is dying from the top': ('land_rule', 'A birch dying from the top dow'),
    'the woodpeckers are making holes in the tree': ('land_rule', 'Woodpeckers making holes in a '),
    'the willow is dropping branches': ('land_rule', 'A willow dropping branches: wi'),
    "there's sap oozing from the tree": ('land_rule', 'A tree oozing or dripping sap:'),
    'the tree has a big crack in the trunk': ('land_rule', "A crack in a tree's trunk: a l"),
    'the young tree I planted is wilting': ('land_rule', 'A newly planted tree wilting: '),
    'the deer rubbed the bark off my sapling': ('land_rule', 'A deer rubbing the bark off a '),
    'the ash trees are dying': ('land_rule', 'Ash trees dying, thinning from'),
    'the cedar is turning yellow inside': ('land_rule', 'A cedar or arborvitae turning '),
    'the tree is too close to the power line': ('woods_rule', 'A tree near a house or power l'),
    'the walnut tree is killing my garden': ('land_rule', 'Nothing grows under a black wa'),
    'the hedge is bare at the bottom': ('land_rule', 'Bare spots in a hedge: most of'),
    'the tree has a hollow trunk': ('land_rule', 'A hollow tree: many live for d'),
    'the tree seedlings got eaten': ('land_rule', 'Tree seedlings eaten: look at '),
    'the chainsaw got pinched in the cut': ('craft_rule', 'A pinched log or stuck bar: st'),
    'the firewood is too wet to split': ('offgrid_rule', "Wood that won't split: split i"),
    'the tree fell across the fence': ('offgrid_rule', 'A tree down on the fence: get '),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the oak tree is beautiful',
    'the maple is turning red',
    "there's a branch on the driveway",
    'the pine needles make good mulch',
    'the tree bark is rough',
    'the tree roots are deep',
    'the birch tree is white',
    'the woodpeckers are back',
    'the willow is pretty',
    'the tree has a swing',
    'the tree I planted is growing',
    'the ash trees are tall',
    'the hedge is trimmed',
    'the firewood is stacked',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_tree_or_woodlot_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_tree_or_woodlot_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_dead_branch_overhead_sends_big_work_to_an_arborist():
    assert "arborist" in land_rules.land_rule(None, "there's a dead branch over the driveway")


def test_no_fifty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
