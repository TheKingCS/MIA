"""A two-hundred-and-twenty-fifth mixed day (2026-12-19): the calendar, the clock and alarms.

What it is: sweep 225 found "what appointments do I have this week", "what's my schedule look like next week", "what's
coming up this weekend", "schedule a haircut in 4 weeks" and "how long until my next appointment" going to the model,
an empty week said as "Nothing on your calendar for then", and an unnamed alarm listed as "the Alarm alarm".
What it does: checks the span questions reach the calendar, an event booked a stretch away lands that many weeks on
(a list is never an event), an empty span is named as he said it, and an unnamed alarm is "an alarm at". How: the
list_calendar_events routes, the turn's `_ADD_LATER` and `_reminder_reply`, core/calendar_move.listing and
core/reminders_view.listing.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from core import assistant_turn as turn
from core import calendar_move, reminders_view


@pytest.fixture()
def context():
    """The whole app's context; the Quill events made here taken back after, so they never reach another test's
    calendar (sweep 328: sweep 191's "I don't see your haircut appointment" found this one's haircut)."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    yield ctx
    for event in list(ctx.calendar.all_events()):
        if str(event.title).lower().startswith("quill"):
            ctx.calendar.delete_event(event.event_id)


def test_span_questions_reach_the_calendar():
    for words in ("what appointments do I have this week", "what's my schedule look like next week",
                  "what's coming up this weekend", "how long until my next appointment"):
        assert "list_calendar_events" in [n for n, p, _w in turn._OWN_TOOLS if p.search(words)], words


def test_an_event_booked_a_stretch_away_lands_that_far_on(context):
    said = turn._reminder_reply(context, "schedule a quill haircut in 4 weeks")
    day = date.today() + timedelta(weeks=4)
    assert said.startswith(f"Added \"Quill haircut\" to your calendar for {day:%A, %b} {day.day}")
    assert turn._ADD_LATER.match("add milk to my list next week") is None


def test_an_empty_span_is_named_as_he_said_it():
    other = SimpleNamespace(title="Quill fair", date="2099-01-01", time="", recurrence="")
    said = calendar_move.listing([other], "what appointments do I have this week", today=date(2026, 12, 19))
    assert said.startswith("Nothing on your calendar for this week.")


def test_an_unnamed_alarm_is_an_alarm_at():
    alarms = [SimpleNamespace(label="Alarm", time="05:30", enabled=True),
              SimpleNamespace(label="Wake Up", time="07:00", enabled=True)]
    context = SimpleNamespace(alarms=SimpleNamespace(all_alarms=lambda: alarms), calendar=None)
    said = reminders_view.listing(context, today=date(2026, 12, 19))
    assert "an alarm at 5:30 AM" in said and "the Wake Up alarm at 7 AM" in said and "Alarm alarm" not in said
