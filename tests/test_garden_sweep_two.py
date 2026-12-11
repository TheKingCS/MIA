"""A garden sweep two (2026-12-11): forty vegetable garden questions through whole turns; eight had gone to the model.

What it does: checks each now reaches code with its own answer: core/garden_trouble.py (what blossom end rot and
squash bugs are, now heard by their names; lettuce bolting; peppers that won't turn red) and core/crop_growing.py
(pruning tomatoes, making compost, watering morning or evening, mulching). Also that "what is a good tomato variety?"
or "what is crop rotation?" is never taken for a trouble. How: `_own_tool_for` for the route, each module's own
function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ANSWER = {"garden_trouble": garden_trouble.trouble, "grow_rule": lambda said: crop_growing.grow_rule(None, said)}

ROUTED = {
    "what is blossom end rot?": ("garden_trouble", "Blossom end rot"),
    "should I prune my tomato plants?": ("grow_rule", "Pruning tomatoes: suckers"),
    "what are squash bugs?": ("garden_trouble", "Squash bugs: every"),
    "why is my lettuce bolting?": ("garden_trouble", "Bitter lettuce: heat"),
    "why aren't my peppers turning red?": ("garden_trouble", "Peppers that won't"),
    "how do I make compost?": ("grow_rule", "Making compost: a"),
    "should I water in the morning or evening?": ("grow_rule", "A vegetable garden"),
    "how do I mulch a garden?": ("grow_rule", "Mulching the garden:")
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_garden_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


def test_what_a_variety_or_crop_rotation_is_never_a_trouble():
    for said in ("what is a good tomato variety?", "what is crop rotation?", "what are the best beans to grow?"):
        assert garden_trouble.trouble(said) is None
