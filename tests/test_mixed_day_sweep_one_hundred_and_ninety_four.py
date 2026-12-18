"""A hundred-and-ninety-fourth mixed day (2026-12-18): cancelling and removing things by name, in code.

What it is: sweep 194 sent 30 ways of cancelling through whole turns; appointments, missions, tasks and projects all
went to the model, "I changed my mind about the dentist" was kept as done, and "delete the reminder about the trash"
was answered "no reminder to the trash".
What it does: checks core/calendar_move's cancel (the one upcoming event named, on the day said; never a past one,
never two at once), delete_calendar_event's day, core/drop_said (a mission, task or project deleted by name; a
project given up is asked about, never deleted), and the two wording fixes. How: on the whole app's context
(tests/live_model_check) with records named for this test only, removed afterwards, and through whole turns.
"""

from datetime import date, timedelta

import pytest

from core import calendar_move, did_it

TODAY = date.today()


def _turn(ctx, prompt):
    """The reply a whole turn gives in code (`_period_reminder_reply`, where cancelling is read)."""
    from core.assistant_turn import _period_reminder_reply

    return _period_reminder_reply(ctx, prompt)


@pytest.fixture()
def ctx():
    """The whole app's context with a past and an upcoming "Quillfeather dentist", an upcoming "Quillfeather oil
    change", the mission "Quillfeather fence", and the project "Quillfeather barn" with the task "Quillfeather
    pour"; all removed afterwards (the stores can be shared between tests)."""
    from tests import live_model_check

    context = live_model_check._build_context()
    cal = context.calendar
    cal.add_event("Quillfeather dentist", (TODAY - timedelta(days=30)).isoformat())
    cal.add_event("Quillfeather dentist", (TODAY + timedelta(days=3)).isoformat(), time="09:00")
    cal.add_event("Quillfeather oil change", (TODAY + timedelta(days=1)).isoformat())
    context.missions.add_mission("Quillfeather fence")
    project = context.projects.add_project("Quillfeather barn")
    context.tasks.add_task(project.project_id, "Quillfeather pour")
    yield context
    for event in [e for e in cal.all_events() if e.title.startswith("Quillfeather")]:
        cal.delete_event(event.event_id)
    for mission in [m for m in context.missions.all_missions() if m.name.startswith("Quillfeather")]:
        context.missions.delete_mission(mission.mission_id)
    for task in [t for t in context.tasks.all_tasks() if t.title.startswith("Quillfeather")]:
        context.tasks.delete_task(task.task_id)
    for project in [p for p in context.projects.all_projects() if p.name.startswith("Quillfeather")]:
        context.projects.delete_project(project.project_id)


def _dentists(ctx):
    """The test's dentist events' days, oldest first."""
    return sorted(e.date for e in ctx.calendar.all_events() if e.title == "Quillfeather dentist")


def test_how_a_cancel_is_said_and_what_it_names(ctx):
    events = ctx.calendar.all_events()
    what, named, day = calendar_move.cancel_said("cancel my quillfeather dentist appointment", events, TODAY)
    assert what == "quillfeather dentist appointment" and day is None
    assert [e.date for e in named] == [(TODAY + timedelta(days=3)).isoformat()]  # never the past one
    assert calendar_move.cancel_said("take the quillfeather oil change off my calendar", events, TODAY)[1]
    assert calendar_move.cancel_said("I don't need the quillfeather dentist appointment anymore", events, TODAY)[1]
    for not_one in ("cancel my subscription", "delete the event", "clear my calendar for Saturday",
                    "cancel the reminder to call mom", "what appointments do I have?"):
        assert calendar_move.cancel_said(not_one, events, TODAY) is None, not_one


def test_cancelling_an_appointment_deletes_the_upcoming_one_and_keeps_the_past(ctx):
    said = _turn(ctx, "cancel my Quillfeather dentist appointment")
    assert said == "Deleted the calendar event 'Quillfeather dentist'."
    assert _dentists(ctx) == [(TODAY - timedelta(days=30)).isoformat()]


def test_a_day_said_must_be_the_event_s_day(ctx):
    wrong = (TODAY + timedelta(days=10)).isoformat()
    said = _turn(ctx, f"cancel the quillfeather oil change appointment on {wrong}")
    assert said.startswith("I don't see your quillfeather oil change appointment on your calendar on ")
    assert _turn(ctx, "take the quillfeather oil change off my calendar") == \
        "Deleted the calendar event 'Quillfeather oil change'."


def test_delete_calendar_event_takes_the_day_and_else_the_upcoming_one(ctx):
    from core import core_runtime

    past = (TODAY - timedelta(days=30)).isoformat()
    core_runtime._action_delete_calendar_event(ctx, {"title": "Quillfeather dentist", "date": past})
    assert _dentists(ctx) == [(TODAY + timedelta(days=3)).isoformat()]
    assert "YYYY-MM-DD" in core_runtime._action_delete_calendar_event(ctx, {"title": "Quillfeather dentist",
                                                                          "date": "Friday"})


def test_a_mission_task_or_project_deleted_by_name(ctx):
    assert _turn(ctx, "delete the mission Quillfeather fence") == "Deleted the mission 'Quillfeather fence'."
    assert _turn(ctx, "remove the task Quillfeather pour") == "Deleted the task 'Quillfeather pour'."
    assert _turn(ctx, "drop the mission Quillfeather gate").startswith(
        "I don't have a mission called 'Quillfeather gate'.")
    asked = _turn(ctx, "I'm not doing the Quillfeather barn anymore")
    assert asked.startswith("Should I delete Quillfeather barn, or pause it")
    assert any(p.name == "Quillfeather barn" for p in ctx.projects.all_projects())  # asked, never deleted
    assert _turn(ctx, "cancel the Quillfeather barn project").startswith("Should I delete Quillfeather barn")
    assert "Quillfeather barn" in _turn(ctx, "delete the Quillfeather barn project")
    assert not any(p.name == "Quillfeather barn" for p in ctx.projects.all_projects())
    assert _turn(ctx, "I'm not doing the Quillfeather silo anymore") is None  # not one of his: the model's


def test_the_wording_fixes():
    assert did_it.activities("I changed my mind about the dentist") == ([], False)
    assert did_it.activities("I made up my mind about the truck") == ([], False)
