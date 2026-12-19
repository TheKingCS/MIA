"""Mixed day sweep two hundred and twenty nine (2026-12-19): calendar moves to a date or a time, and past days.

What it is: checks of `core/calendar_move` and the turn routes on throwaway data.
What it does: checks "move my haircut to December 30" and "to Dec 31 at 9am" and "to 2pm" move the event (each went
to the model), "what's on my calendar on Dec 30" reads the short month, "what did I do last Saturday" names that
day, and "when was my last dentist appointment?" answers from a past event and leaves the rest alone.
How: `live_model_check._build_context()`, events added through the context's own calendar.
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, calendar_move, reminders_view


def _ctx():
    """A throwaway context with a Quillcut appointment ten days ahead at 10:00."""
    ctx = live_model_check._build_context()
    ctx.calendar.add_event(title="Quillcut appointment", date=(date.today() + timedelta(days=10)).isoformat(),
                           time="10:00")
    return ctx


def test_a_day_of_the_month_is_read_in_full_or_short():
    """"December 30", "Dec 30" and "the 30th" are days; plain words aren't."""
    today = date(2026, 12, 19)
    assert calendar_move.day_of("move it to December 30", today) == "2026-12-30"
    assert calendar_move.day_of("move it to Dec 30", today) == "2026-12-30"
    assert calendar_move.day_of("move it to the 30th", today) == "2026-12-30"
    assert calendar_move.day_of("move it later", today) is None


def test_a_time_said_alone_is_read():
    """"to 2pm" is 14:00, "at 9am" 09:00, "at 3" the afternoon's; "to the 30th" is no time."""
    assert calendar_move._said_time("move the haircut to 2pm") == "14:00"
    assert calendar_move._said_time("move the haircut to Dec 31 at 9am") == "09:00"
    assert calendar_move._said_time("move it to Friday at 3") == "15:00"
    assert calendar_move._said_time("move it to the 30th") == ""


def test_moving_to_a_date_and_then_a_time_changes_the_event():
    """The move tool with his words moves the day, then the time, keeping the other."""
    ctx = live_model_check._build_context()  # its own event: the context's calendar is shared between tests
    ctx.calendar.add_event(title="Quillmove appointment", date=(date.today() + timedelta(days=10)).isoformat(),
                           time="10:00")
    target = date.today() + timedelta(days=12)
    said = f"move my quillmove to {target:%B} {target.day}"
    assert "Moved" in ctx.assistant_actions.execute(ctx, "move_calendar_event", {"question": said})
    moved = next(e for e in ctx.calendar.all_events() if e.title == "Quillmove appointment")
    assert moved.date == target.isoformat()
    ctx.assistant_actions.execute(ctx, "move_calendar_event", {"question": "move the quillmove to 2pm"})
    moved = next(e for e in ctx.calendar.all_events() if e.title == "Quillmove appointment")
    assert moved.date == target.isoformat() and moved.time == "14:00"


def test_the_move_route_takes_dates_and_times():
    """The code route for move_calendar_event matches a month day and a time alone."""
    pattern = next(p for n, p, w in assistant_turn._OWN_TOOLS if n == "move_calendar_event")
    for said in ("move my haircut to December 30", "move the haircut to Dec 31 at 9am", "move the haircut to 2pm",
                 "move the haircut to the 29th"):
        assert pattern.search(said), said


def test_what_did_i_do_on_a_past_weekday_names_that_day():
    """"last Saturday" said on a Saturday is a week ago; "on Tuesday" the latest Tuesday before today."""
    ctx = live_model_check._build_context()
    saturday = date(2026, 12, 19)
    assert "Saturday, December 12" in reminders_view.past_weekday(ctx, "last saturday", saturday)
    assert "Tuesday, December 15" in reminders_view.past_weekday(ctx, "on tuesday", saturday)
    assert assistant_turn._YESTERDAY.match("what did I do last Saturday")


def test_when_was_my_last_appointment_answers_from_a_past_event():
    """A past Quillteeth appointment is named with its day; with none, the route steps aside."""
    ctx = _ctx()
    past = date.today() - timedelta(days=20)
    ctx.calendar.add_event(title="Quillteeth appointment", date=past.isoformat())
    reply = assistant_turn._event_last(ctx, "when was my last quillteeth appointment?")
    assert "20 days ago" in reply and str(past.day) in reply
    assert assistant_turn._event_last(ctx, "when was my last quillshoe appointment?") is None
