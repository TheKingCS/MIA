"""A hundred-and-seventy-ninth mixed day (2026-12-18): the day planned.

What it is: twelve of thirty planning sentences went to the model, and once routed, "move the farrier to next week"
showed two faults in core/calendar_move: "next week" read as its first day (today), and with no title passed the
newest event (the electric bill) was moved in the farrier's place. What it does: checks a weekday's date, a date's
weekday and the days to the weekend (core/date_said), a reminder on a day of the month (`_REMIND_ON_DATE`), a span
moving a named event a week on or asking which day, a named event not on the calendar moving nothing, and the routes
for what's next, being free and the weekend's weather (moving stays the model's call, its tool fixed). How: through core/date_said, the tools on the whole
app's context (tests/live_model_check) and `_own_tool_for`.
"""

from datetime import date
from types import SimpleNamespace

import pytest

from core import date_said
from core.assistant_turn import _REMIND_ON_DATE, _own_tool_for

FRIDAY = date(2026, 12, 18)


@pytest.mark.parametrize("said, answer", [
    ("what's the date next Tuesday", "Next Tuesday is Tuesday, December 22, 2026."),
    ("what day of the week is January 1", "January 1, 2027 is a Friday."),
    ("what day is July 4th", "July 4, 2027 is a Sunday."),
    ("how long until the weekend", "1 day until the weekend (Saturday, December 19).")])
def test_a_date_question_is_worked_out_from_today(said, answer):
    assert date_said.answer(said, FRIDAY) == answer


def test_a_date_that_does_not_exist_and_the_weekend_itself_are_said_right():
    assert date_said.answer("what day of the week is February 30", FRIDAY) is None
    assert date_said.answer("how long until the weekend", date(2026, 12, 19)) == "It's the weekend now."


def test_a_reminder_on_a_day_of_the_month_reads_the_task_and_the_day():
    found = _REMIND_ON_DATE.match("remind me to pay the electric bill on the 25th")
    assert (found.group("what"), found.group("day")) == ("pay the electric bill", "the 25th")
    assert _REMIND_ON_DATE.match("remind me to call Sam on December 28 at 10").group("time") == "10"


@pytest.mark.parametrize("said, tool", [("what's my next task", "get_today"), ("plan my day", "get_today"),
                                        ("am I free Friday afternoon", "list_calendar_events"),
                                        ("when is the farrier coming", "list_calendar_events"),
                                        ("what's the weather this weekend", "get_weather")])
def test_each_planning_sentence_goes_to_its_tool(said, tool):
    assert _own_tool_for(SimpleNamespace(), said)[0] == tool


def test_a_named_event_moves_a_week_on_and_one_not_on_the_calendar_moves_nothing():
    from tests import live_model_check

    context = live_model_check._build_context()
    run = context.assistant_actions.execute
    run(context, "add_calendar_event", {"title": "Pay the electric bill", "date": "2026-12-25"})
    said = run(context, "move_calendar_event", {"question": "move the farrier to next week"})
    assert said.startswith("I don't see 'farrier' on your calendar, so nothing was moved.")
    run(context, "add_calendar_event", {"title": "Farrier", "date": "2026-12-22", "time": "10:00"})
    assert run(context, "move_calendar_event", {"question": "move the farrier to next week"}) == (
        "Moved 'Farrier' a week later, to Tuesday, December 29.")
    assert run(context, "move_calendar_event", {"question": "move the farrier to the week after"}).startswith(
        "Which day?")
    bill = next(e for e in context.calendar.all_events() if e.title == "Pay the electric bill")
    assert bill.date == "2026-12-25"
