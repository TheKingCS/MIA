"""Mixed day sweep two hundred and seventy-six (2026-12-21), the evening: "have I worked out this week" (no "?")
logged a workout, the quick command reading "I worked out" inside the question; "did I work out today?", "how did I
do today?", "what's my plan for tomorrow?" and "log 7 hours of sleep last night" went to the model. Now a question is
never a quick command, a workout asked about is answered from his history (the week's from its summary), and the
other three reach the day's done list, tomorrow's due list and the sleep log.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_six.py
"""
from types import SimpleNamespace

from core import assistant_turn, quick_commands, reminders_view


def test_a_question_is_never_a_quick_command():
    for said in ("have I worked out this week", "did I finish my workout today", "have we trained today",
                 "where did I lift"):
        assert quick_commands.parse(said) is None, said
    assert quick_commands.parse("I worked out") == ("fitness.training_done", {})
    assert quick_commands.parse("did my workout") is not None, "a report, never a question"


def test_a_workout_asked_about_is_read_from_his_history(monkeypatch):
    for said in ("did I work out today", "Did I go to the gym today?", "did I finish my workout today",
                 "have I worked out yet", "have I worked out this week"):
        assert assistant_turn._DID_WORK_OUT.match(said), said
    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append(n) or "the week"))
    week = assistant_turn._DID_WORK_OUT.match("have I worked out this week")
    assert assistant_turn._did_work_out(context, week) == "the week" and ran == ["get_workout_summary"]
    today = assistant_turn._DID_WORK_OUT.match("did I work out today")
    monkeypatch.setattr(reminders_view, "last_in_history",
                        lambda c, w: "You last worked out on Monday, December 21 (today).")
    assert assistant_turn._did_work_out(context, today).startswith("Yes. You last worked out")
    monkeypatch.setattr(reminders_view, "last_in_history",
                        lambda c, w: "You last worked out on Friday, December 18 (3 days ago).")
    assert assistant_turn._did_work_out(context, today).startswith("Not yet today. ")
    monkeypatch.setattr(reminders_view, "last_in_history",
                        lambda c, w: "I don't have a time you worked out logged yet. Tell me when you do, and I'll keep it.")
    assert assistant_turn._did_work_out(context, today).startswith("No workout logged yet.")


def test_the_evening_s_other_words_reach_their_answers():
    assert assistant_turn._YESTERDAY.match("how did I do today").group("when") == "today"
    assert assistant_turn._DUE_TOMORROW.match("what's my plan for tomorrow?")
    assert assistant_turn._SLEPT.match("log 7 hours of sleep last night").group("of")
    assert not assistant_turn._DID_WORK_OUT.match("how did I do today")
