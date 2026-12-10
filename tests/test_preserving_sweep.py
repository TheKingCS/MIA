"""
tests.test_preserving_sweep
=============================

A sweep of everyday food-preservation questions (2026-12-10): telling a jar gone bad had got the pressure canner's
venting lesson, canning without a pressure canner the same lesson, and headspace and honey's shelf life went to the
model. Each now reaches core/kitchen_making.py's own answer; the canner's lesson still answers its own questions.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, kitchen_making, lesson_answer  # noqa: E402

REACHED = (
    ("how do I know if canned food is bad", "Signs a jar has gone bad"),
    ("can I can without a pressure canner", "Yes, for high-acid foods"),
    ("what's the headspace for jam", "jams and jellies 1/4 inch"),
    ("how long does honey last", "Honey keeps for years"),
)


@pytest.mark.parametrize("said,opening", REACHED)
def test_each_preservation_question_reaches_its_own_answer_not_the_canners_lesson(said, opening):
    assert lesson_answer.find(said) is None, said
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "making_food", (said, found)
    assert opening in kitchen_making.making_food(None, said), said


def test_the_answers_keep_their_safety_lines():
    bad = kitchen_making.making_food(None, "how do I know if canned food is bad")
    assert "Never taste" in bad and "emergency care" in bad
    assert "botulism" in kitchen_making.making_food(None, "can I can without a pressure canner")
    assert "under a year old" in kitchen_making.making_food(None, "how long does honey last")


def test_the_canners_lesson_still_answers_its_own():
    assert lesson_answer.find("how do I pressure can green beans") == ("preserving", "canner")
