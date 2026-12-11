"""A planting sweep (2026-12-11): forty everyday garden questions put through whole turns.

What it does: checks that how to grow seventeen more crops (lettuce to sunflowers) and the
crop-free planting questions (seed depth, saving and testing seed, pruning tomatoes, trellising,
fertilizing, N-P-K) are answered in code by crop_growing, and that look-alikes stay with the
model. How: `_own_tool_for` for the route, `grow_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core import crop_growing
from core.assistant_turn import _own_tool_for

ROUTED = [
    "how deep do I plant seeds?",
    "how do I save seeds?",
    "how do I test seed germination?",
    "how do I grow lettuce?",
    "how do I grow beans?",
    "how do I grow corn?",
    "how do I grow squash?",
    "how do I grow zucchini?",
    "how do I grow cucumbers?",
    "how do I grow pumpkins?",
    "how do I grow watermelon?",
    "how do I grow herbs?",
    "how do I grow basil?",
    "how do I grow kale?",
    "how do I grow broccoli?",
    "how do I grow spinach?",
    "how do I grow peas?",
    "how do I grow beets?",
    "how do I grow radishes?",
    "how do I grow sunflowers?",
    "how do I prune tomatoes?",
    "should I pinch off tomato suckers?",
    "how do I trellis cucumbers?",
    "how often should I fertilize my garden?",
    "what does NPK mean?"
]
AWAY = [
    "what can I plant in March?",
    "what's for dinner with beans and corn?",
    "how much does a bag of corn cost?",
    "should I eat more spinach?"
]


@pytest.mark.parametrize("said", ROUTED)
def test_each_planting_question_is_answered_by_the_garden_table(said):
    assert _own_tool_for(SimpleNamespace(), said)[0] == "grow_rule"
    assert crop_growing.grow_rule(SimpleNamespace(), said)


@pytest.mark.parametrize("said", AWAY)
def test_a_look_alike_is_not_given_a_crop_guide(said):
    assert _own_tool_for(SimpleNamespace(), said) is None or _own_tool_for(SimpleNamespace(), said)[0] != "grow_rule"


def test_zucchini_gets_its_own_guide_not_winter_squash():
    assert crop_growing.grow_rule(SimpleNamespace(), "how do I grow zucchini?").startswith("Zucchini")


def test_basil_gets_its_own_guide_not_the_herb_one():
    assert crop_growing.grow_rule(SimpleNamespace(), "how do I grow basil?").startswith("Basil")
