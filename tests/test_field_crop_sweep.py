"""A field crop sweep (2026-12-11): forty hay, grain and field crop questions through whole turns; thirty-two had gone to the model.

What it does: checks each now reaches core/land_rules.py's `FIELD` with its own answer (hay dried before baling, a
hay fire, storing hay, bales an acre, grass hay against alfalfa, moldy hay, haylage and silage, seed corn an acre,
small grains and winter wheat, harvesting, threshing and winnowing by hand, sorghum, buckwheat, alfalfa, hemp,
popcorn and flax, cover crops, nitrogen for corn, storing grain and weevils, no-till, a broadcast seeder, a grain
drill, grain moisture); that a hot hay stack says call the fire department and never pull it apart, and that hemp says
a license.
How: `_own_tool_for` for the route, `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

ROUTED = {
    'how long does hay need to dry before baling?': 'Drying hay before',
    'why does wet hay catch fire?': 'Wet hay catches',
    'how do I store hay bales?': 'Storing hay: dry',
    'how many bales of hay per acre?': 'Bales an acre:',
    'what is the difference between grass hay and alfalfa?': 'Grass hay against',
    'how do I tell if hay is moldy?': 'Telling moldy hay:',
    'what is haylage?': 'Haylage (baleage) and',
    'how much seed corn per acre?': 'Field corn: plant',
    'how do I grow wheat?': 'Growing small grains',
    'when do I plant winter wheat?': 'Growing small grains',
    'how do I harvest wheat by hand?': 'Harvesting grain by',
    'how do I thresh grain?': 'Threshing and winnowing',
    'how do I winnow grain?': 'Threshing and winnowing',
    'how do I grow oats?': 'Growing small grains',
    'how do I grow sorghum?': 'Growing these grain',
    'how do I grow buckwheat?': 'Growing these grain',
    'what is a cover crop?': 'A cover crop',
    'how do I plant clover as a cover crop?': 'A cover crop',
    'how do I grow alfalfa?': 'Growing these grain',
    'how much nitrogen does corn need?': 'Nitrogen for corn:',
    'how do I store grain?': 'Storing grain: dry',
    'how do I keep weevils out of grain?': 'Storing grain: dry',
    'how do I grow hemp?': 'Growing these grain',
    'what is no till farming?': 'No-till farming plants',
    'how do I use a broadcast seeder?': 'A broadcast seeder:',
    'how do I calibrate a seed spreader?': 'A broadcast seeder:',
    'what is a grain drill?': 'A grain drill',
    'how do I grow barley?': 'Growing small grains',
    'how do I make silage?': 'Haylage (baleage) and',
    'how do I test grain moisture?': 'Testing grain moisture:',
    'how do I grow popcorn?': 'Growing these grain',
    'how do I grow flax?': 'Growing these grain',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_field_crop_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith(ROUTED[said])


def test_a_hot_hay_stack_calls_the_fire_department_and_hemp_needs_a_license():
    said = land_rule(None, "why does wet hay catch fire?")
    assert "call the fire department" in said and "Don't open or pull apart a hot stack" in said
    assert "license" in land_rule(None, "how do I grow hemp?")
