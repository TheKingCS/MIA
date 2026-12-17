"""The hundred-and-twenty-fourth mixed day sweep: reminders and the calendar, said as they are.

What it is: the tests for a hundred-and-twenty-fourth mixed sweep (2026-12-17), in which 7 of 20 reminder and
calendar sentences went to the model: "remind me every week to call my mom", "every other week", "every weekday at
7", "every year on March 1", "what's tomorrow look like", "what's on this weekend" (left to the weekend plan, as
designed) and "cancel the reminder to call
my mom".
What it does: checks that each repeat goes on the calendar with its own repeat and first day
(core/assistant_turn._period_reminder_reply), that "every weekday" says plainly it can't and how to set one up, that
cancelling deletes only the one event every word names (and says so when none or several do), that the day questions
reach the calendar listing ("what's on this weekend?" stays the weekend plan's, with its forecast), and that nearby sentences (a monthly bill, a weekday reminder, cancelling a subscription)
are left to their own replies.
How: the reply is called with a stand-in context that records the calendar call it makes; nothing touches the model.
"""

from datetime import date, timedelta
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for, _period_reminder_reply  # noqa: E402


def _context(titles=()):
    """A stand-in context: a calendar holding `titles`, and actions that record each call and answer in words."""
    calls = []

    def execute(context, name, args):
        """Records the call and says it was done."""
        calls.append((name, args))
        return f"{name} {args}"

    events = [SimpleNamespace(title=t) for t in titles]
    context = SimpleNamespace(assistant_actions=SimpleNamespace(execute=execute),
                              calendar=SimpleNamespace(all_events=lambda: events))
    return context, calls


@pytest.mark.parametrize("said, recurrence, what", [
    ("remind me every week to call my mom", "weekly", "Call my mom"),
    ("remind me once a week to check the fence", "weekly", "Check the fence"),
    ("remind me every other week to clean the coop", "biweekly", "Clean the coop"),
    ("remind me every two weeks to change the bedding", "biweekly", "Change the bedding"),
    ("remind me to clean the coop every other week", "biweekly", "Clean the coop"),
])
def test_a_repeat_with_no_day_named_starts_today(said, recurrence, what):
    context, calls = _context()
    _period_reminder_reply(context, said)
    assert calls == [("add_calendar_event", {"title": what, "date": date.today().isoformat(),
                                             "recurrence": recurrence})]


def test_a_yearly_reminder_starts_on_the_next_one_of_its_day():
    context, calls = _context()
    _period_reminder_reply(context, "remind me every year on march 1 to do taxes")
    name, args = calls[0]
    assert (name, args["recurrence"], args["title"]) == ("add_calendar_event", "yearly", "Do taxes")
    first = date.fromisoformat(args["date"])
    assert (first.month, first.day) == (3, 1) and date.today() <= first < date.today() + timedelta(days=367)


def test_a_time_said_with_the_repeat_is_kept():
    context, calls = _context()
    _period_reminder_reply(context, "remind me every other week at 7pm to clean the coop")
    assert calls[0][1]["time"] == "19:00"


def test_every_weekday_says_plainly_how_to_set_one_up():
    context, calls = _context()
    answer = _period_reminder_reply(context, "remind me every weekday at 7 to check the waterers")
    assert not calls
    assert answer.startswith("I can't repeat a reminder on weekdays only yet")
    assert '"remind me every Monday to check the waterers"' in answer


def test_cancelling_a_reminder_deletes_the_one_it_names():
    context, calls = _context(["Call my mom", "Clean the coop"])
    _period_reminder_reply(context, "cancel the reminder to call my mom")
    assert calls == [("delete_calendar_event", {"title": "Call my mom"})]


def test_cancelling_one_that_isnt_there_changes_nothing():
    context, calls = _context(["Clean the coop"])
    answer = _period_reminder_reply(context, "stop reminding me to feed the dog")
    assert not calls and answer.startswith("There's no reminder to feed the dog")


def test_cancelling_when_several_match_asks_which():
    context, calls = _context(["Call my mom", "Call my mom about Sunday"])
    answer = _period_reminder_reply(context, "cancel the reminder to call my mom")
    assert not calls and answer.endswith("Say which one to cancel.")


@pytest.mark.parametrize("said", ["remind me every month to pay rent", "remind me every Monday to check the filter",
                                  "cancel my subscription to the streaming service",
                                  "remind me every week, is that too much?"])
def test_nearby_sentences_are_left_to_their_own_replies(said):
    context, calls = _context(["Call my mom"])
    assert _period_reminder_reply(context, said) is None and not calls


@pytest.mark.parametrize("said", ["what's tomorrow look like", "what does saturday look like",
                                  "what's on friday", "what's on tomorrow?"])
def test_a_days_question_reaches_the_calendar(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("list_calendar_events", True)


def test_the_weekend_stays_the_weekend_plans():
    assert _own_tool_for(SimpleNamespace(), "what's on this weekend?") != ("list_calendar_events", True)
