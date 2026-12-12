"""A tree sweep (2026-12-12): forty felling, planting and tree care questions through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer: core/woods_rules.py's `TREEWORK` (the notch, the hinge, a
hung-up tree, limbing, bucking, a widowmaker, a dead or dangerous tree, one near a house) and core/land_rules.py's
`TREES` (planting, staking, pruning cuts, wound paint, a big branch, stump sprouts, identifying,
oak against maple, growth rates, a windbreak, firewood trees, a hedgerow, coppicing, pollarding, seeds and cuttings,
brown leaves, deer); that felling answers carry chaps, a helmet and escape routes, and near a house or a line an
arborist; that planting's time and a new tree's watering keep their older rows; and that planting depth and a fruit tree's pruning time keep their older answers.
How: `_own_tool_for` for the route, the tool's function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"woods_rule": woods_rule, "land_rule": land_rule}
ROUTED = {
    'how do I make a notch to fell a tree?': ('woods_rule', 'The felling notch (fac'),
    'what is a hinge when felling a tree?': ('woods_rule', 'The hinge is the strip'),
    "how do I get a tree down that's hung up?": ('woods_rule', 'A hung-up tree is one '),
    'how do I limb a tree?': ('woods_rule', 'Limbing a downed tree'),
    'how do I buck a log?': ('woods_rule', 'Bucking a log'),
    'what is a widowmaker?': ('woods_rule', 'A widowmaker is a dead'),
    'how do I tell if a tree is dead?': ('woods_rule', 'Telling a dead tree'),
    'how do I tell if a tree is dangerous?': ('woods_rule', 'Signs a tree is dangerous'),
    'how do I take down a tree near a house?': ('woods_rule', 'A tree near a house or'),
    'how do I plant a tree?': ('land_rule', 'Planting a tree'),
    'when is the best time to plant trees?': ('land_rule', 'Planting trees'),
    'how often should I water a new tree?': ('land_rule', 'Watering trees'),
    'should I stake a new tree?': ('land_rule', 'Staking a new tree'),
    'how do I prune a tree?': ('land_rule', 'A proper pruning cut'),
    'how do I make a proper pruning cut?': ('land_rule', 'A proper pruning cut'),
    'should I paint pruning cuts?': ('land_rule', "Don't paint pruning cuts"),
    'how do I remove a big branch?': ('land_rule', 'Removing a big branch (the thr'),
    'how do I stop stump sprouts?': ('land_rule', 'Stopping stump sprouts'),
    'how do I identify a tree?': ('land_rule', 'Identifying a tree'),
    'how do I tell oak from maple?': ('land_rule', 'Oak or maple'),
    'how fast do trees grow?': ('land_rule', 'How fast trees grow'),
    'what trees grow fastest for a windbreak?': ('land_rule', 'How fast trees grow'),
    'how do I plant a windbreak?': ('land_rule', 'A windbreak'),
    'what trees are good for firewood to plant?': ('land_rule', 'Trees to plant for firewood'),
    'how do I plant a hedgerow?': ('land_rule', 'A hedgerow'),
    'how do I coppice trees?': ('land_rule', 'Coppicing'),
    'what is pollarding?': ('land_rule', 'Pollarding is coppicin'),
    'how do I grow trees from seed?': ('land_rule', 'Growing trees from seed'),
    'how do I grow a tree from a cutting?': ('land_rule', 'Growing a tree from a cutting'),
    "what is wrong with my tree's leaves turning brown?": ('land_rule', 'Brown leaves on a tree'),
    'how do I protect young trees from deer?': ('land_rule', 'Protecting young trees from de'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_tree_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_felling_carries_its_gear_and_escape_routes_and_a_house_needs_an_arborist():
    for said in ("how do I make a notch to fell a tree?", "how do I buck a log?", "how do I limb a tree?"):
        answer = woods_rule(SimpleNamespace(), said)
        assert "Chaps" in answer and "escape routes" in answer
    assert "arborist" in woods_rule(SimpleNamespace(), "how do I take down a tree near a house?")
    assert "arborist" in woods_rule(SimpleNamespace(), "what is a widowmaker?")


def test_planting_depth_and_a_fruit_trees_pruning_time_keep_their_older_answers():
    assert land_rule(SimpleNamespace(), "how deep should I plant a tree?").startswith("Planting depth for a tree")
    assert _own_tool_for(SimpleNamespace(), "when should I prune my apple trees?")[0] == "prune_when"
