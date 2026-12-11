"""A lawn and yard sweep (2026-12-11): forty lawn, yard and shade-tree questions through whole turns; thirty-three had gone to the model.

What it does: checks each now reaches core/land_rules.py's `LAWN` with its own answer (feeding, mowing and watering a
lawn, crabgrass, dandelions, bare spots, grass for shade, aerating, thatch, a yellow lawn, moss, grubs, weeds in gravel,
edging, a hedge, a tree branch, planting a tree and its depth, watering a new one, mulch and a mulch volcano, grass
seed, clippings, clover, leveling, a muddy yard, deer, a wildflower meadow, a rain garden, raking and composting
leaves), that a branch by a power line goes to an arborist, and that a pasture's mowing or a fruit tree's planting
keep their own answers.
How: `_own_tool_for` for the route, `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

ROUTED = {
    'when should I fertilize my lawn?': 'Fertilizing a lawn:',
    'how high should I mow my grass?': 'Mowing height: about',
    'how often should I water my lawn?': 'Watering a lawn:',
    'how do I get rid of crabgrass?': "Crabgrass: it's an",
    'how do I get rid of dandelions in my lawn?': 'Dandelions in a',
    'how do I fix bare spots in my lawn?': 'Fixing bare spots:',
    'what grass grows in shade?': 'Grass for shade:',
    'how do I aerate my lawn?': 'Aerating a lawn:',
    'what is dethatching?': 'Thatch is the',
    'why is my grass turning yellow?': 'A lawn turning',
    'how do I get rid of moss in my lawn?': 'Moss in a',
    'how do I get rid of grubs?': 'Grubs (beetle larvae',
    'how do I kill weeds in gravel naturally?': 'Weeds in gravel',
    'how do I edge a lawn?': 'Edging a lawn:',
    'how do I prune a hedge?': 'Pruning shrubs and',
    'how do I trim a tree branch properly?': 'Cutting a tree',
    'when should I plant trees?': 'Planting trees: fall',
    'how deep do I plant a tree?': 'Planting depth for',
    'how much should I water a new tree?': 'Watering trees: a',
    'how do I mulch around a tree?': 'Mulching around a',
    'what is a mulch volcano?': 'Mulching around a',
    'how do I plant grass seed?': 'Planting grass seed:',
    'how long does grass seed take to grow?': 'Planting grass seed:',
    'should I bag or mulch my grass clippings?': 'Grass clippings: mulch',
    'how do I get rid of clover?': 'Clover in a',
    'is clover good for a lawn?': 'Clover in a',
    'how do I level my yard?': 'Leveling a yard:',
    'how do I fix a muddy yard?': 'A muddy, soggy',
    'how do I keep deer out of my yard?': 'Keeping deer out:',
    'how do I start a wildflower meadow?': 'Starting a wildflower',
    'what is a rain garden?': 'A rain garden',
    'how do I compost leaves?': 'Composting leaves: shred',
    'should I rake my leaves?': 'Raking leaves: a',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_lawn_and_yard_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith(ROUTED[said])


def test_a_branch_by_a_power_line_goes_to_an_arborist():
    assert "arborist" in land_rule(None, "how do I trim a tree branch properly?")
    assert not (land_rule(None, "how do I cut a branch off the power line?") or "").startswith("Cutting a tree branch")


def test_a_pasture_or_a_fruit_tree_keeps_its_own_answer():
    assert not (land_rule(None, "how high should I mow my pasture?") or "").startswith("Mowing height")
    assert not (land_rule(None, "when should I plant fruit trees?") or "").startswith("Planting trees: fall")
