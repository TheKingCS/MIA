"""A two-hundred-and-fourteenth mixed day (2026-12-19): planning the week.

What it is: sweep 214 found a day of the month never read on the calendar: "add haircut on the 30th at 2pm" and
"what's on the 30th" went to the model, as did "what are my reminders for tomorrow".
What it does: checks a spoken event takes a day of the month (and a weekday still), the calendar listing reads "the
30th" and "January 5th", and those questions and a day's reminders reach the calendar. How: `_ADD_EVENT` and the
list_calendar_events route in core/assistant_turn, and core/calendar_move._month_day.
"""

from datetime import date

from core import assistant_turn as turn
from core import calendar_move


def _routes(words):
    """The own-tool routes whose patterns find these words."""
    return [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]


def test_an_event_said_on_a_day_of_the_month_is_read():
    found = turn._ADD_EVENT.match("add haircut on the 30th at 2pm")
    assert found.group("what") == "haircut" and found.group("date") == "the 30th"
    assert turn._ADD_EVENT.match("schedule the vet for january 5th at noon").group("date") == "january 5th"
    assert turn._ADD_EVENT.match("add dentist appointment on tuesday at 10am").group("date") is None


def test_the_calendar_reads_a_day_of_the_month():
    today = date(2026, 12, 19)
    assert calendar_move._month_day("what's on the 30th", today) == [date(2026, 12, 30)]
    assert calendar_move._month_day("what do I have on january 5th", today) == [date(2027, 1, 5)]
    assert calendar_move._month_day("the 2 of us", today) is None


def test_a_day_of_the_month_and_a_days_reminders_reach_the_calendar():
    for words in ("what's on the 30th", "what do I have on january 5th", "am I free on the 28th",
                  "what are my reminders for tomorrow"):
        assert "list_calendar_events" in _routes(words), words
