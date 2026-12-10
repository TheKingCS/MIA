"""
tests.test_cooking_sweep
==========================

A sweep of everyday cooking and keeping questions (2026-12-10): cooked rice kept, thawing a turkey, hard-boiled
eggs, freezing milk, bread rising faster, corn on the cob, ground beef in the fridge, brown sugar, gravy, venison,
chili left out, refreezing meat, rice per person and a sourdough starter's smell had gone to the model. Each now
reaches its row in core/kitchen_making.py; the food-safety rows keep their limits.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, kitchen_making  # noqa: E402

ROWS = (
    ("how long can cooked rice stay in the fridge", "Cooked rice"),
    ("how do I thaw a turkey", "Thawing a turkey"),
    ("how long do hard boiled eggs last", "Hard-boiled eggs"),
    ("can I freeze milk", "Freezing milk"),
    ("how do I make bread rise faster", "Bread rising faster"),
    ("how long do I boil corn on the cob", "Corn on the cob"),
    ("how long is ground beef good in the fridge", "Raw meat in the fridge"),
    ("how do I keep my brown sugar soft", "Brown sugar soft"),
    ("how do I make gravy", "Gravy from drippings"),
    ("how do I cook venison so it isn't tough", "Venison tender"),
    ("how long can I leave chili out", "Cooked food left out"),
    ("can I refreeze thawed meat", "Refreezing meat"),
    ("how much rice per person", "Rice per person"),
    ("my sourdough starter smells like nail polish", "A sourdough starter"),
)


@pytest.mark.parametrize("said,opening", ROWS)
def test_each_cooking_question_reaches_its_own_row(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "making_food", (said, found)
    assert kitchen_making.making_food(None, said).startswith(opening), said


def test_the_food_safety_rows_keep_their_limits():
    assert "2 hours" in kitchen_making.making_food(None, "how long can I leave chili out")
    assert "Never on the counter" in kitchen_making.making_food(None, "how do I thaw a turkey")
    assert "165 F" in kitchen_making.making_food(None, "how do I thaw a turkey")
    assert "1 to 2 days" in kitchen_making.making_food(None, "how long is ground beef good in the fridge")


@pytest.mark.parametrize("said", ("can I leave butter out on the counter", "I left the jars out overnight to seal"))
def test_things_meant_to_sit_out_never_get_the_two_hour_rule(said):
    assert not (kitchen_making.making_food(None, said) or "").startswith("Cooked food left out"), said
