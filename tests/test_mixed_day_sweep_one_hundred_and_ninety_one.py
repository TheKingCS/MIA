"""A hundred-and-ninety-first mixed day (2026-12-18): planning the day and the week.

What it is: of thirty planning sentences, nineteen went to the model, and "move the doctor appointment to Friday"
said on a Friday would have moved it to that same day. What it does: checks an event said as one ("add a meeting
with the bank on Tuesday at 2", "schedule an oil change for next Thursday morning", `_ADD_EVENT`) read as the
reminder it is and never a list's item, one event found by its words with the days to it (core/calendar_move
`_ASKED_FOR`), a same-weekday move going to next week, and the routes for "this weekend", "anything due tomorrow",
a move, and the tasks left. How: through the turn's own replies on the whole app's context (tests/live_model_check)
with the tools' writes caught, and `listing` and `move` on fixed days.
"""

from datetime import date

import pytest

from core import assistant_turn as turn
from core import calendar_move

FRIDAY = date(2026, 12, 18)


@pytest.fixture()
def context():
    """The whole app's context with a dentist appointment, a vacation and a doctor appointment on the calendar."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    ctx.calendar.add_event(title="Dentist Appointment", date="2026-12-22", time="10:30")
    ctx.calendar.add_event(title="Vacation", date="2027-01-10")
    ctx.calendar.add_event(title="Doctor Appointment", date="2026-12-21", time="09:00")
    return ctx


def test_an_event_said_as_one_goes_on_the_calendar(context):
    made = []
    context.assistant_actions.execute = lambda ctx, name, args: made.append((name, args)) or "ok"
    turn._reminder_reply(context, "add a meeting with the bank on Tuesday at 2")
    turn._reminder_reply(context, "put the vet on the calendar for friday")
    assert made[0][0] == "add_calendar_event"
    assert made[0][1]["title"] == "Meeting with the bank" and made[0][1]["time"] == "14:00"
    assert made[1][1]["title"] == "Vet"
    assert turn._reminder_reply(context, "add mow the lawn to my to do list") is None
    assert turn._reminder_reply(context, "add eggs to the shopping list tomorrow") is None


def test_one_event_is_found_by_its_words_with_the_days_to_it(context):
    """Said in words since sweep 280."""
    events = context.calendar.all_events()
    assert calendar_move.listing(events, "what time is my dentist appointment", FRIDAY) == (
        "'Dentist Appointment' is Tuesday, Dec 22 at 10:30 AM, in 4 days.")
    assert calendar_move.listing(events, "how many days until my vacation", FRIDAY).endswith("in 23 days.")
    assert calendar_move.listing(events, "what time is my haircut appointment", FRIDAY) == (
        "I don't see your haircut appointment on your calendar.")


def test_a_move_to_the_same_weekday_is_next_weeks(context):
    assert calendar_move.move(context, "doctor appointment", "to Friday", today=FRIDAY) == (
        "Moved 'Doctor Appointment' to Friday, December 25.")
    assert calendar_move.move(context, "doctor appointment", "to this friday", today=FRIDAY) == (
        "Moved 'Doctor Appointment' to Friday, December 18.")


def test_the_planning_questions_reach_their_tools(context):
    for said, tool in (("what's happening this weekend", "list_calendar_events"),
                       ("is anything due tomorrow", "list_calendar_events"),
                       ("what time is my dentist appointment", "list_calendar_events"),
                       ("how many days until my vacation", "list_calendar_events"),
                       ("move the doctor appointment to Friday", "move_calendar_event"),
                       ("how many tasks do I have left", "get_today"),
                       ("what's next on my list", "get_today")):
        assert turn._own_tool_for(context, said)[0] == tool, said
