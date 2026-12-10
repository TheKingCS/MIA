"""
tests.test_garden_sweep
=========================

A sweep of everyday garden questions (2026-12-10): watering the garden, faster compost, what's eating the cabbage,
a squash wilting, what to plant next to tomatoes, the last frost "here", store-bought potatoes, starting a raised bed
and what grows in shade had gone to the model. Each now reaches her own garden tables (core/crop_growing.py,
core/garden_trouble.py) or the frost tool.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, crop_growing, garden_trouble  # noqa: E402

REACHED = (
    ("how often should I water my garden", "grow_rule", "about an inch of water a week"),
    ("how do I make compost faster", "grow_rule", "3 parts brown"),
    ("what's eating my cabbage", "garden_trouble", "Cabbage worms"),
    ("my squash plants are wilting", "garden_trouble", "squash vine borer"),
    ("what should I plant next to tomatoes", "grow_rule", "Good neighbors"),
    ("can I plant potatoes from the grocery store", "grow_rule", "Certified seed potatoes"),
    ("how do I start a raised bed", "grow_rule", "railroad"),
    ("what grows well in shade", "grow_rule", "part shade"),
)


@pytest.mark.parametrize("said,tool,words", REACHED)
def test_each_everyday_garden_question_reaches_its_own_answer(said, tool, words):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == tool, (said, found)
    answer = crop_growing.grow_rule(None, said) if tool == "grow_rule" else garden_trouble.trouble(said)
    assert words in answer, said


def test_the_last_frost_here_reaches_the_frost_tool():
    assert assistant_turn._own_tool_for(SimpleNamespace(), "when is the last frost here")[0] == "garden_numbers"


def test_the_raised_beds_soil_question_it_names_reaches_a_tool():
    assert "how much soil a bed needs" in crop_growing.grow_rule(None, "how do I start a raised bed")
    assert assistant_turn._own_tool_for(SimpleNamespace(), "how much soil do I need for a 4 by 8 raised bed")


@pytest.mark.parametrize("said", ("what should I plant in the shade of the barn for the goats",
                                  "my squash soup is too thin", "how often should I water my chickens"))
def test_near_misses_stay_out_of_the_garden_answers(said):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is None or found[0] not in ("grow_rule", "garden_trouble"), (said, found)
