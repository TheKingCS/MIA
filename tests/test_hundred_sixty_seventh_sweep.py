"""
tests.test_hundred_sixty_seventh_sweep
=======================================

A whole-turn sweep of an ordinary weekday (2026-12-09): money, the truck and the house, appointments, workouts,
learning. What fell to the model, or to the wrong answer, and is now said from his records. "When did I last go for a
run?" was told it isn't an upkeep task: it's his workout log now (assistant_life_actions.last_activity). "How many
workouts did I do this week?" the week's count, never an exercise named "workouts". "When's my next dentist
appointment?" the next one whose title says so (calendar_move.listing), never the next of anything. "How many
missions have I finished?" and "what level am I?" just that (get_character). "What did I get done today?" today's
wins (reminders_view.today). The budget left, what's left to do today and practice time reach their tools.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, calendar_move, reminders_view
from core.assistant_life_actions import exercise_total, last_activity
from core.calendar_manager import CalendarEvent

_TODAY = date(2026, 12, 9)


def _log(*sessions):
    """A workout log holding these (date, notes) sessions, newest not necessarily first."""
    made = [SimpleNamespace(date=d, notes=n, sets_logged=[]) for d, n in sessions]
    return SimpleNamespace(workout=SimpleNamespace(all_sessions=lambda: made, all_exercises=lambda: []))


def test_his_last_run_and_last_workout_come_from_the_workout_log():
    """A run is the newest session whose notes say it, with the note; a workout is the newest session; none is said
    with how to log one; words about upkeep are left to the upkeep answer."""
    ctx = _log(("2026-12-02", "ran 3 miles"), ("2026-12-07", "3x10 squats"), ("2026-11-20", "jogged 2 miles"))
    said = last_activity(ctx, "when did I last go for a run?", _TODAY)
    assert said == "Your last run was Wednesday, Dec 2 (7 days ago): ran 3 miles."
    assert last_activity(ctx, "when did I last work out?", _TODAY).startswith("Your last workout was Monday, Dec 7")
    assert "No swim logged yet" in last_activity(ctx, "when did I last go for a swim?", _TODAY)
    assert last_activity(ctx, "when did I last change the oil?", _TODAY) is None


def test_workouts_counted_are_never_an_exercise_named_workouts():
    """"How many workouts" leaves exercise_total, so the week's summary answers."""
    ctx = _log(("2026-12-07", ""))
    assert exercise_total(ctx, "how many workouts did I do this week?") is None
    assert exercise_total(ctx, "how many times did I do this week?") is None


def test_the_next_appointment_of_a_kind_is_found_by_its_title():
    """The next dentist visit, not the next event; none of that kind said as none."""
    events = [CalendarEvent("e1", "Feed store run", "2026-12-10"), CalendarEvent("e2", "Dentist cleaning", "2026-12-15", "09:30")]
    said = calendar_move.listing(events, "when is my next dentist appointment?", today=_TODAY)
    assert said.startswith("Your next dentist appointment:") and "Dentist cleaning" in said and "Feed store" not in said
    assert calendar_move.listing(events, "when's my next doctor appointment?", today=_TODAY) == \
        "No doctor appointment on your calendar."


def test_today_s_wins_counted_like_yesterday_s():
    """With nothing kept, today is said as today."""
    assert "today" in reminders_view.today(SimpleNamespace(), today=_TODAY).lower()


def test_the_weekday_s_words_reach_their_tools():
    """Each sentence of the sweep reaches the tool that answers it, and nearby words don't."""
    def tools(said):
        return [n for n, r, *_ in assistant_turn._OWN_TOOLS if r.search(said)]

    assert "budget_left" in tools("how much do I have left in my budget this month?")
    assert "budget_left" in tools("what's left in my budget?")
    assert "get_workout_summary" in tools("how many workouts did I do this week?")
    assert "get_workout_summary" in tools("how many times did I work out this week?")
    for said in ("what level am I?", "how much XP do I need for the next level?", "how many missions have I finished?"):
        assert "get_character" in tools(said), said
    assert "list_calendar_events" in tools("when is my next dentist appointment?")
    assert "list_calendar_events" in tools("what time is my appointment on Friday?")
    assert "get_today" in tools("what's left to do today?")
    assert "learning_progress" in tools("how long have I practiced guitar this week?")
    assert assistant_turn._YESTERDAY.match("what did I get done today?")
    for never in ("what level is the water tank at?", "how many times did I do the dishes?", "what's my budget?"):
        assert not {"get_character", "get_workout_summary", "budget_left"} & set(tools(never)), never
