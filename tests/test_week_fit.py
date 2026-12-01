"""
tests.test_week_fit
=====================

"I only have 10 hours free this week" (the twenty-first live sweep, 2026-12-01: the model had looked for a recipe
called breakfast) is his week fitted to his hours in code (core/week_fit.py): overdue first, then the soonest due,
then his missions, at typical times said as typical; what doesn't fit left for later; the calendar said apart.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, week_fit

TODAY = date(2026, 12, 1)


def _week(monkeypatch, days):
    """His week's list as core/today.week_days gives it."""
    monkeypatch.setattr("core.today.week_days", lambda context, today=None: days)


def test_his_hours_are_read_and_his_words_reach_it():
    assert week_fit.hours_in("I only have 10 hours free") == 10.0
    assert week_fit.hours_in("a few hours this week") == 3.0
    assert week_fit.hours_in("I have 6 hrs") == 6.0 and week_fit.hours_in("I'm busy") is None
    routes = {name: pattern for name, pattern, _ in assistant_turn._OWN_TOOLS}
    for words in ("I only have 10 hours free", "what can I get done in 3 hours this week?", "plan my week in 6 hours",
                  "but I only have 5 hours this weekend"):
        assert routes["week_fit"].search(words), words
    for words in ("I've been working 10 hours a day", "I have 3 hours left on my shift", "how many hours did I work?"):
        assert not routes["week_fit"].search(words), words


def test_the_week_is_fitted_overdue_first_and_the_rest_left_for_later(monkeypatch):
    _week(monkeypatch, [
        {"date": "2026-12-01", "items": [
            {"when": "overdue", "title": "Pay Electric", "module_id": "budget"},
            {"when": "today", "title": "Dentist", "module_id": "calendar", "time": "09:00"},
            {"when": "today", "title": "Oil Change (Truck)", "module_id": "maintenance"}]},
        {"date": "2026-12-03", "items": [{"when": "today", "title": "Clean the coop", "module_id": "toolbox"}]}])
    context = E(missions=E(all_missions=lambda: [E(name="Build the cold frame", status="active"),
                                                  E(name="Done one", status="completed")]))
    said = week_fit.say(context, "I only have 2 hours free", TODAY)
    assert said.startswith("With 2 hours: 1. Pay Electric (overdue, about 10 minutes); 2. Oil Change (Truck) (today, "
                           "about an hour); 3. Clean the coop (Thursday, about 45 minutes).")
    assert "Left for later: Build the cold frame." in said and "Already set on your calendar: Dentist (today 09:00)." in said
    assert week_fit.say(context, "I'm busy", TODAY).startswith("How many hours do you have free this week?")


def test_an_empty_week_leaves_his_hours_his():
    _context = E(missions=None)
    import core.today as today_module

    real = today_module.week_days
    try:
        today_module.week_days = lambda context, today=None: [{"date": "2026-12-01", "items": []}]
        assert week_fit.say(_context, "I have 4 hours", TODAY).startswith("Nothing on your list needs your time")
    finally:
        today_module.week_days = real


def test_the_review_s_cases_a_mission_counted_once_and_what_isn_t_free_time(monkeypatch):
    """The review (2026-12-01): a mission for a task already on the list is that task once; wallet, pantry and inbox
    lines aren't fitted; "I have 40 hours a week" (his work) and "next week" aren't this week's free time; "half an
    hour" and "90 minutes" are read; used and spare add up."""
    _week(monkeypatch, [{"date": "2026-12-01", "items": [
        {"when": "overdue", "title": "Fix fence", "module_id": "toolbox", "record_id": "t1"},
        {"when": "waiting", "title": "Driver's license", "module_id": "id_wallet"},
        {"when": "today", "title": "Use up soon", "module_id": "kitchen"}]}])
    context = E(missions=E(all_missions=lambda: [E(name="Fix fence", status="active", task_id="t1"), E(name="Odd")]))
    said = week_fit.say(context, "I only have 3 hours free", TODAY)
    assert said.count("Fix fence") == 1 and "Driver's license" not in said and "Use up soon" not in said
    assert "2. Odd (a mission" in said
    routes = {name: pattern for name, pattern, _ in assistant_turn._OWN_TOOLS}
    for words in ("I have 40 hours a week", "I have 10 hours next week", "I have 3 hours"):
        assert not routes["week_fit"].search(words), words
    assert week_fit.hours_in("half an hour") == 0.5 and week_fit.hours_in("90 minutes") == 1.5
    assert week_fit._time(70) == "about 1 hour 10 minutes" and week_fit._time(50) == "about 50 minutes"
