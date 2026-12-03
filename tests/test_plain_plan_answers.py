"""
tests.test_plain_plan_answers
===============================

A plan's answer with no model (core/question_plans.Sheet.plain), as it reads while the GPU model is down (2026-12-03,
before Ollama's reinstall): "what should I work on today?" said "Compliance isn't kept on this MIA." and a bare
"Factory work -> Pay off debt -> Control over my time." Now an app this MIA doesn't keep is left out, a line with no
label of its own gets its source's ("Your goals: ..."), a long sheet stops at about PLAIN_CHARS with an offer of the
rest, and at most two missing lines are said.
"""

from __future__ import annotations

from core import question_plans
from core.question_plans import FACT, MISSING, Sheet


def test_an_app_not_kept_is_left_out_and_a_goal_is_labelled():
    """The notice is dropped; the goals line is said as goals; labelled lines stay as they are."""
    sheet = Sheet("today", "Today")
    sheet.add(FACT, "Overdue: Pay Electric.", "Today")
    sheet.add(FACT, "Compliance isn't kept on this MIA.", "Compliance")
    sheet.add(FACT, "Factory work -> Pay off debt -> Control over my time.", "your goals")
    assert sheet.plain() == "Overdue: Pay Electric. Your goals: Factory work -> Pay off debt -> Control over my time."


def test_only_a_notice_is_still_said():
    """With nothing else on the sheet, the notice is all there is to say."""
    sheet = Sheet("today", "Today")
    sheet.add(FACT, "Compliance isn't kept on this MIA.", "Compliance")
    assert sheet.plain() == "Compliance isn't kept on this MIA."


def test_a_long_sheet_offers_the_rest_and_missing_is_two_lines():
    """Past PLAIN_CHARS the rest is offered, never read out; at most two missing lines."""
    sheet = Sheet("week", "Week")
    for n in range(12):
        sheet.add(FACT, f"Line {n}: " + "x" * 80 + ".", "Week")
    for n in range(4):
        sheet.add(MISSING, f"Missing {n}.", "Week")
    said = sheet.plain()
    assert "There's more: ask about any one of these." in said
    assert len(said.split(" There's more")[0]) <= question_plans.PLAIN_CHARS
    assert said.endswith("Not recorded yet: Missing 0. Missing 1.")
