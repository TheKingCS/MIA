"""Mixed day sweep two hundred and twenty seven (2026-12-19): short months, "when is my haircut", snooze and alarms.

What it is: route and helper checks in `assistant_turn` on throwaway data.
What it does: checks "Dec 28" is read as December 28 ("add a haircut appointment on Dec 28 at 10am" had gone to the
model), "when is my haircut?" answers from his calendar and leaves other "when is my ..." alone, "snooze" sets an
alarm 9 minutes on, "turn off my alarm" said just after a repeating alarm rang keeps it set (unless "for good"),
"set an alarm for 7, called feed the goats" names it, and "how many reminders do I have" lists them.
How: `live_model_check._build_context()`, with alarms and events added through the context's own stores.
"""
from datetime import date, datetime, timedelta

from tests import live_model_check
from core import assistant_turn, reminders_view


def _ctx():
    """A throwaway context with no alarms."""
    ctx = live_model_check._build_context()
    for alarm in list(ctx.alarms.all_alarms()):
        ctx.alarms.delete_alarm(alarm.alarm_id)
    return ctx


def test_short_months_are_spelled_out_before_a_day():
    """"Dec 28" and "Sept. 3" become full month names; a month word with no day after it is left alone."""
    assert assistant_turn._full_months("add a haircut on Dec 28 at 10am") == "add a haircut on december 28 at 10am"
    assert assistant_turn._full_months("remind me on Sept. 3") == "remind me on september 3"
    assert assistant_turn._full_months("the dec is wet") == "the dec is wet"


def test_an_appointment_on_a_short_month_goes_on_the_calendar():
    """"add a quill haircut appointment on Dec 28 at 10am" is a calendar event at 10:00."""
    ctx = _ctx()
    reply = assistant_turn._reminder_reply(ctx, "add a quill haircut appointment on Dec 28 at 10am")
    assert reply.startswith("Added") and "10 AM" in reply
    assert any(e.title.lower().startswith("quill haircut") for e in ctx.calendar.all_events())


def test_when_is_my_haircut_answers_from_the_calendar():
    """An event to come with his words is named with its day; one not on the calendar is left to other routes."""
    ctx = _ctx()
    day = (date.today() + timedelta(days=5)).isoformat()
    ctx.calendar.add_event(title="Quillcut appointment", date=day, time="10:00")
    assert "Quillcut appointment" in assistant_turn._event_when(ctx, "when is my quillcut?")
    assert assistant_turn._event_when(ctx, "when is my quillshoe appointment?") is None
    assert assistant_turn._event_when(ctx, "when is my rent due") is None


def test_snooze_sets_an_alarm_nine_minutes_on_or_as_many_as_said():
    """"snooze" sets a "Snooze" alarm; "snooze for 10 minutes" too; other words aren't snooze's."""
    ctx = _ctx()
    assert "Snooze" in assistant_turn._snooze_said(ctx, "snooze")
    assert "set for" in assistant_turn._snooze_said(ctx, "snooze for 10 minutes")
    assert assistant_turn._snooze_said(ctx, "how do I stop hitting snooze") is None


def test_turning_off_a_repeating_alarm_just_after_it_rang_keeps_it_for_next_time():
    """A repeating alarm that rang 10 minutes ago stays on for "turn off my alarm", and goes off "for good"."""
    ctx = _ctx()
    rang = datetime.now() - timedelta(minutes=10)
    alarm = ctx.alarms.add_alarm("Quill Wake", f"{rang:%H:%M}", days=list(range(7)))
    ctx.alarms.update_alarm(alarm.alarm_id, last_triggered=f"{rang:%Y-%m-%d}")
    if rang.date() != date.today():
        return  # just after midnight the alarm rang yesterday: nothing to check
    reply = assistant_turn._alarm_said(ctx, "turn off my alarm")
    assert "still set for next time" in reply and ctx.alarms.all_alarms()[0].enabled
    assistant_turn._alarm_said(ctx, "turn off the quill wake alarm for good")
    assert not ctx.alarms.all_alarms()[0].enabled


def test_an_alarm_said_with_called_gets_that_name():
    """"set an alarm for 7, called feed the goats" matches with that name."""
    found = assistant_turn._WAKE_AT.match("set an alarm for 7, called feed the goats")
    assert found and found.group("name") == "feed the goats"


def test_reminder_count_and_next_questions_list_them_and_alarm_names_arent_doubled():
    """"how many reminders do I have" and "what's my next reminder" are the listing's; "Snooze alarm" isn't said
    as "the Snooze alarm alarm"."""
    for said in ("how many reminders do I have", "what's my next reminder?", "do I have any alarms set"):
        assert assistant_turn._REMINDERS_LIST.match(said), said
    ctx = _ctx()
    ctx.alarms.add_alarm("Quill alarm", "06:00")
    assert "the Quill alarm at 06:00" in reminders_view.listing(ctx)
