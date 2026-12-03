"""
tests.test_plain_plan_answers
===============================

A plan's answer with no model (core/question_plans.Sheet.plain), as it reads while the GPU model is down (2026-12-03,
before Ollama's reinstall): "what should I work on today?" said "Compliance isn't kept on this MIA." and a bare
"Factory work -> Pay off debt -> Control over my time." Now an app this MIA doesn't keep is left out, a line with no
label of its own gets its source's ("Your goals: ..."), a long sheet stops at about PLAIN_CHARS with an offer of the
rest, and at most two missing lines are said. Its review: a warning or a caveat is never cut, and "hard
cider" said is always hard cider.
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


def test_a_warning_or_caveat_is_never_cut():
    """Tonight's frost, something unusual and an estimate's caveat are said whatever the cap (the twelfth review)."""
    from core.question_plans import ESTIMATE

    sheet = Sheet("homestead", "Homestead")
    for n in range(8):
        sheet.add(FACT, f"Status {n}: " + "x" * 80 + ".", "Homestead")
    sheet.add(FACT, "Tonight drops to 24 F: frost kills the lettuce in bed 3; cover them before dark.", "Weather")
    sheet.add(FACT, "Something unusual: the tank is low.", "Unusual")
    sheet.add(ESTIMATE, "That's before taxes and health insurance.", "Freedom")
    said = sheet.plain()
    assert "frost kills the lettuce" in said and "the tank is low" in said and "before taxes" in said
    assert said.startswith("Status 0:") and "There's more" in said


def test_hard_cider_said_is_always_hard_cider():
    """From sweet cider or pressed apples, it's still brewing; cider vinegar never is."""
    from core import making_facts

    for said in ("how do I make hard cider from sweet cider?", "how do I ferment cider from pressed apples?"):
        assert making_facts.making_rule(said).startswith("Hard cider"), said
    assert making_facts.making_rule("how do I make apple cider vinegar?") is None
