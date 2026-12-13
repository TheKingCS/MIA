"""A tree and shrub sweep (2026-12-13): forty everyday questions on yard trees and shrubs through whole turns; twenty-six had gone to the model, and pruning shrubs or hydrangeas asked "which fruit?".

What it does: checks each now reaches its own answer in core/land_rules.py's `SHRUBS` (boxwoods, hydrangeas, roses,
lilacs, crepe myrtles, an overgrown bush, summer leaf drop, a dying tree, small trees and roots, distance from the
house, fast shade and privacy trees, arborvitae, moving and planting shrubs, feeding and wrapping trees, a split
trunk, fungus, bagworms, ivy, felling a small tree, wound paint, a weeping willow) or its older pruning, growth and
branch rows; that a fruit tree's pruning stays core/orchard.prune_when's and feeding fruit trees, planting trees
and grafting keep their own answers.
How: `_own_tool_for` for the route, `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

ROUTED = {
    'how do I trim boxwoods?': 'Trimming boxwoods: late spring ',
    'how do I prune roses?': 'Pruning roses: in late winter o',
    'how do I prune lilacs?': 'Pruning lilacs: right after the',
    'how do I prune a crepe myrtle?': 'Pruning a crepe myrtle: late wi',
    'how do I trim an overgrown bush?': 'An overgrown shrub: renew it ov',
    'why is my tree losing leaves in summer?': 'A tree dropping leaves in summe',
    'how do I save a dying tree?': 'Saving a dying tree: find the c',
    'how do I remove a small tree?': 'Removing a small tree (trunk un',
    'how do I get rid of tree roots in my yard?': 'Tree roots in a yard: on a livi',
    'how close can I plant a tree to my house?': 'How close to plant a tree to a ',
    'what trees grow fast for shade?': 'Fast shade trees (2 ft or more ',
    'what trees are good for privacy?': 'Privacy trees and hedges: everg',
    'how do I plant a privacy hedge?': 'Privacy trees and hedges: everg',
    'how far apart should I plant arborvitae?': 'Spacing arborvitae: Emerald Gre',
    'how do I transplant a shrub?': 'Moving a shrub: in early spring',
    'when is the best time to plant shrubs?': 'The best time to plant shrubs: ',
    'how do I fertilize trees?': 'Fertilizing trees: most yard tr',
    'how do I wrap a tree for winter?': 'Wrapping a tree for winter: onl',
    'how do I fix a split tree trunk?': 'A split tree trunk: a split whe',
    'what is this fungus on my tree?': 'Fungus on a tree: on the leaves',
    'how do I get rid of bagworms?': 'Bagworms (little brown bags han',
    'how do I get rid of ivy on a tree?': 'Ivy on a tree: cut every vine a',
    'how do I trim a tree branch safely?': 'Cutting a tree branch properly:',
    'how do I cut down a small tree?': 'Felling a small tree (under abo',
    'should I paint a tree wound?': 'Painting a tree wound: no: rese',
    'how do I care for a weeping willow?': 'A weeping willow: full sun and ',
    'when should I prune shrubs?': 'Pruning shrubs and hedges: thos',
    'when should I prune hydrangeas?': 'Pruning hydrangeas depends on t',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_tree_and_shrub_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert (land_rule(None, question) or "").startswith(ROUTED[question])


def test_a_fruit_trees_pruning_stays_the_orchards():
    assert _own_tool_for(SimpleNamespace(), "when should I prune my apple trees?") == ("prune_when", True)


def test_fruit_tree_feeding_tree_planting_and_grafting_keep_their_answers():
    for question in ("how do I fertilize fruit trees?", "when is the best time to plant trees?",
                     "when is the best time to graft fruit trees?"):
        said = land_rule(None, question) or ""
        assert not said.startswith(("Fertilizing trees: most yard", "The best time to plant shrubs")), question
