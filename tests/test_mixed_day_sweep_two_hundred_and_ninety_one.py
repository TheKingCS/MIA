"""A two-hundred-and-ninety-first mixed day (2026-12-21): reminders and alarms.

What it is: sweep 291 found "cancel my 6 am alarm" listing his reminders instead of cancelling it (a time names no
words of a title), and times said on a 24-hour clock: "it goes off at 15:52", "Cancelled the timer for 15:52",
"Call Sarah (tomorrow at 12:00)" and "Moved 'Call Sarah' to ... at 15:00".
What it does: checks an alarm said by its time is found (only that one; AM or PM both when neither is said), and
those times are said in words. How: core/reminders_view._alarms_at and _when on stand-ins, and clock_said.
"""

from datetime import date, timedelta
from types import SimpleNamespace

from core import reminders_view


def _context(*alarms):
    """His alarms, each on."""
    return SimpleNamespace(alarms=SimpleNamespace(all_alarms=lambda: list(alarms)))


def _alarm(alarm_id, time, label="Alarm"):
    """An alarm that's on."""
    return SimpleNamespace(alarm_id=alarm_id, time=time, label=label, enabled=True)


def test_an_alarm_said_by_its_time_is_that_one():
    six, seven, six_pm = _alarm("a", "06:00"), _alarm("b", "07:00", "Wake Up"), _alarm("c", "18:00")
    context = _context(six, seven, six_pm)
    assert reminders_view._alarms_at(context, "cancel my 6 am alarm") == [six]
    assert reminders_view._alarms_at(context, "delete the 7:00 alarm") == [seven]
    assert reminders_view._alarms_at(context, "cancel my 6 alarm") == [six, six_pm]
    assert reminders_view._alarms_at(context, "cancel my 8 am alarm") == []
    assert reminders_view._alarms_at(context, "cancel the oven reminder") is None


def test_a_reminder_s_time_is_said_in_words():
    today = date(2026, 12, 21)
    event = SimpleNamespace(recurrence="", date=(today + timedelta(days=1)).isoformat(), time="12:00")
    assert reminders_view._when(event, today) == "tomorrow at noon"
    event.time = "15:00"
    assert reminders_view._when(event, today) == "tomorrow at 3 PM"
