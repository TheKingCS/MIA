"""
tests/test_mixed_day_sweep_three_hundred_and_seven.py — mixed day sweep 307, learning and goals.

What it is: the fix from putting everyday learning sentences through whole turns. What it does: checks that "what's
my homework" and its other ways are recognised, and that the answer is this week's homework missions from his
learning paths with each objective's progress (or that he's on no path). How: _HOMEWORK_ASK directly, and
_homework_said with core/paths.ensure_homework stood in.
"""

from types import SimpleNamespace

from core import assistant_turn, paths


def test_homework_questions_are_recognised():
    for said in ("what's my homework", "what is my homework this week?", "do I have any homework",
                 "what homework do I have"):
        assert assistant_turn._HOMEWORK_ASK.match(said), said
    assert not assistant_turn._HOMEWORK_ASK.match("what's the homework for a sixth grader")


def test_the_weeks_homework_with_its_progress(monkeypatch):
    mission = SimpleNamespace(name="Quillfern homework: First sounds", status="active", objectives=[
        SimpleNamespace(description="Practise on 5 days", progress=1.0, target=5.0),
        SimpleNamespace(description="Practise 75 minutes in all", progress=30.0, target=75.0)])
    context = SimpleNamespace(paths=object(), missions=object())
    monkeypatch.setattr(paths, "ensure_homework", lambda c: [mission])
    assert assistant_turn._homework_said(context) == (
        "This week's homework: Quillfern homework: First sounds: Practise on 5 days: 1 of 5; Practise 75 minutes in "
        "all: 30 of 75.")
    monkeypatch.setattr(paths, "ensure_homework", lambda c: [])
    assert assistant_turn._homework_said(context).startswith("No homework")
