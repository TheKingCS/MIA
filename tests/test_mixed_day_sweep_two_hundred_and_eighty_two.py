"""Mixed day sweep two hundred and eighty-two (2026-12-21), tasks: "remove call the plumber from my list" said
"I don't have a grocery list item called 'call the plumber'", "add a task to clean the gutters by Friday" made a mission
named "Clean the gutters by Friday" with no day, and "what's
due Friday?" and "what did I finish this week?" went to the model. Now a job is never taken off the grocery list
(the model has it), "by Friday" is the day on the calendar, a weekday's due list is
read, and what he finished is the week's done list.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_eighty_two.py
"""
from datetime import date
from types import SimpleNamespace

from core import assistant_today_actions, assistant_turn, today


def test_a_job_is_never_taken_off_the_grocery_list():
    ran = []
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=lambda c, n, a: ran.append(n) or "checked"),
                              kitchen=None)
    assistant_turn._own_tool_reply(context, "remove call the quillfern from my list")
    assert "check_off_grocery_item" not in ran
    assert assistant_turn._own_tool_reply(context, "remove the milk from my grocery list") == "checked"


def test_by_a_day_is_that_day():
    found = assistant_turn._ADD_EVENT.match("add a task to clean the gutters by Friday")
    assert found.group("what") == "clean the gutters" and found.group("when") == "Friday"


def test_a_weekday_s_due_list_is_read(monkeypatch):
    def days(context, day=None, days=7):
        return [{"date": "2026-12-25", "items": [{"module_id": "calendar", "title": "Quillsledge sharpen", "when": "",
                                                  "time": ""}]}]

    monkeypatch.setattr(today, "week_days", days)
    monday = date(2026, 12, 21)
    assert assistant_today_actions.due_on_day(None, "what's due Friday", monday) == \
        assistant_today_actions.describe_week(days(None), monday)
    assert assistant_today_actions.due_on_day(None, "what's due next monday", monday) == "Nothing's due Monday, Dec 28."
    assert assistant_today_actions.due_on_day(None, "what's due this month", monday) is None


def test_the_other_task_words_reach_their_answers():
    assert assistant_turn._YESTERDAY.match("what did I finish this week").group("when") == "this week"
