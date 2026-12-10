"""
tests.test_house_sweep
========================

A sweep of everyday home-repair questions (2026-12-10): a breaker tripping, a water heater that isn't getting hot, a
smelly sink, clicking in the walls, finding a stud, bleeding a radiator and a well pump that won't stop had gone to
the model. Each now reaches core/house_fixes.py, with its safety lines; heat or a buzz at the electrics still comes
first (`HOT_ELECTRIC`).
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, house_fixes  # noqa: E402

REACHED = (
    ("why is my breaker tripping", "A breaker that keeps tripping"),
    ("my water heater isn't getting hot", "No hot water"),
    ("why does my sink smell", "A sink or drain that smells"),
    ("what's that clicking sound in my walls", "Clicking or ticking in the walls"),
    ("how do I find a stud", "Finding a stud"),
    ("how do I bleed a radiator", "Bleeding a hot-water radiator"),
    ("why is my well pump running constantly", "A well pump that won't stop"),
)


@pytest.mark.parametrize("said,opening", REACHED)
def test_each_everyday_house_question_reaches_its_own_fix(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "house_fix", (said, found)
    assert house_fixes.house_fix(None, said).startswith(opening), said


def test_heat_or_a_buzz_at_the_electrics_still_comes_first():
    assert house_fixes.house_fix(None, "why is my breaker panel buzzing") == house_fixes.HOT_ELECTRIC
    assert "electrician" in house_fixes.house_fix(None, "what's that clicking sound in my walls")


def test_the_well_pump_answer_says_to_turn_it_off_before_it_burns_out():
    assert "doesn't burn out" in house_fixes.house_fix(None, "why is my well pump running constantly")
