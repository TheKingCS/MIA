"""Mixed day sweep two hundred and eighty (2026-12-21), the calendar: "what time is the dentist?", "push the meeting
with Sarah back an hour", "add church every Sunday at 10", "what's my first thing tomorrow?" and "how busy am I this
week?" went to the model, and an event asked for was said as "'Dentist' on 2026-12-24 at 14:00". Now each reaches the
calendar: the time asked only for an event he has by that name, a shift in hours or minutes on the same day, a weekly
event, that day's list and the week's; one event is said in words ("'Dentist' is Thursday, Dec 24 at 2 PM").
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_eighty.py
"""
from datetime import date
from types import SimpleNamespace

from core import assistant_turn, calendar_move

MONDAY = date(2026, 12, 21)


def _event(title, day, time="", recurrence=""):
    """A calendar event as the store keeps one."""
    return SimpleNamespace(event_id=title, title=title, date=day, time=time, recurrence=recurrence)


def _calendar(events):
    """A calendar over these events whose updates change them in place."""
    def update_event(event_id, **fields):
        for e in events:
            if e.event_id == event_id:
                e.__dict__.update(fields)
    return SimpleNamespace(all_events=lambda: events, update_event=update_event)


def test_an_event_asked_is_said_in_words():
    events = [_event("Quillfern visit", "2026-12-24", "14:00")]
    assert calendar_move.listing(events, "what time is the quillfern visit", MONDAY) == \
        "'Quillfern visit' is Thursday, Dec 24 at 2 PM, in 3 days."
    context = SimpleNamespace(calendar=_calendar(events))
    assert assistant_turn._event_time_asked(context, "when is the quillfern visit?") is not None
    assert assistant_turn._event_time_asked(context, "what time is the game") is None, "never one he doesn't have"


def test_a_shift_moves_its_time_on_the_same_day():
    events = [_event("Quillmeal", "2026-12-22", "10:00")]
    context = SimpleNamespace(calendar=_calendar(events))
    assert calendar_move.move(context, "quillmeal", "push the quillmeal back an hour", today=MONDAY) == \
        "Moved 'Quillmeal' to 11 AM, the same day."
    assert calendar_move.move(context, "quillmeal", "move the quillmeal up 30 minutes", today=MONDAY) == \
        "Moved 'Quillmeal' to 10:30 AM, the same day."
    assert events[0].date == "2026-12-22"
    events.append(_event("Quillgrove checkup", "2026-12-23"))
    assert "has no time to move" in calendar_move.move(context, "quillgrove checkup", "push it back an hour",
                                                       today=MONDAY)
    assert calendar_move._NAMED.match("push the quillmeal back an hour").group("title") == "quillmeal"


def test_the_calendar_s_other_words_reach_it():
    found = assistant_turn._REMIND_EVERY.match("add church every Sunday at 10")
    assert found.group("what4") == "church" and found.group("day3") == "Sunday" and found.group("h") == "10"
    assert not assistant_turn._REMIND_EVERY.match("add milk to the grocery list every sunday")
    for said, route in (("push the meeting with Sarah back an hour", "move_calendar_event"),
                        ("what's my first thing tomorrow", "list_calendar_events"),
                        ("how busy am I this week", "get_week")):
        assert route in [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said
