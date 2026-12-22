"""
tests/test_mixed_day_sweep_three_hundred_and_five.py — mixed day sweep 305, people and the calendar.

What it is: the fixes from putting everyday calendar sentences through whole turns. What it does: checks that "what
time is lunch with Quillwen" (no "my" or "the") is answered from the calendar, that "who am I meeting tomorrow"
reaches list_calendar_events, that the calendar's list says each event's day and time in words, and that "cancel the
dentist" cancels the one Dentist appointment (only kind words left over) while "cancel the team meeting" still asks
before touching "Team lunch". How: calendar_move.listing and reminders_view's cancel with stand-in events, the route
list and _EVENT_TIME_ASKED directly.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, calendar_move
from core.calendar_manager import CalendarEvent

TODAY = date(2026, 12, 22)


def _reaches(name, said):
    """Whether one of a tool's route patterns matches the sentence."""
    return any(n == name and p.search(said) for n, p, *_ in assistant_turn._OWN_TOOLS)


def test_an_event_asked_without_my_is_found():
    events = [CalendarEvent("1", "Lunch with Quillwen", "2026-12-23", "12:00")]
    assert assistant_turn._EVENT_TIME_ASKED.match("what time is lunch with Quillwen")
    assert calendar_move.listing(events, "what time is lunch with Quillwen", TODAY) == \
        "'Lunch with Quillwen' is tomorrow (Wednesday, Dec 23) at noon."


def test_who_am_i_meeting_reaches_the_calendar_and_its_lines_are_in_words():
    assert _reaches("list_calendar_events", "who am I meeting tomorrow?")
    events = [CalendarEvent("1", "Lunch with Quillwen", "2026-12-23", "12:00"),
              CalendarEvent("2", "Quillgrove checkup", "2027-01-05", "09:30")]
    assert calendar_move.listing(events, "who am I meeting tomorrow", TODAY) == \
        "On your calendar:\n- 'Lunch with Quillwen' tomorrow (Wednesday, Dec 23) at noon"
    assert "- 'Quillgrove checkup' on Tuesday, Jan 5, 2027 at 9:30 AM" in calendar_move.listing(events, "", TODAY)


def test_cancelling_by_the_name_without_its_kind_word():
    from core import reminders_view

    ran = []
    dentist = SimpleNamespace(title="Dentist appointment", date="2026-12-28", time="14:00", recurrence="",
                              event_id="e1")
    lunch = SimpleNamespace(title="Team lunch", date="2026-12-29", time="12:00", recurrence="", event_id="e2")
    context = SimpleNamespace(calendar=SimpleNamespace(all_events=lambda: [dentist, lunch]), alarms=None,
                              reminders=None)
    original = reminders_view._delete
    reminders_view._delete = lambda c, kind, params, title, when: ran.append((kind, params)) or f"Cancelled {title}."
    try:
        assert reminders_view.cancel(context, "cancel the dentist", TODAY) == "Cancelled Dentist appointment."
        said = reminders_view.cancel(context, "cancel the team meeting", TODAY)
    finally:
        reminders_view._delete = original
    assert ran == [("event.delete", {"event_id": "e1"})]
    assert said is None or "Team lunch" not in said or "?" in said
