"""
tests.test_hundred_ninth_sweep
================================

His own commands, probed through a whole turn on throwaway data (2026-12-03): "remind me to feed the chickens at 6pm"
and "remind me at 6 to feed the chickens" went to the model (a time with no day), "... at 6 tonight" made an event at
8 pm called "Feed the chickens at 6", "add eggs to my shopping list" went to the model and "put eggs on my shopping
list" was kept as a thing done. Now a time with no day is a one-shot alarm at the next time that hour comes
(core/reminders_view.at_time), the hour before the day is read, the list's items are read from his words into
add_grocery_item, and core/did_it steps aside for anything said onto a list.
"""

from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace as E

from core import assistant_turn, did_it, reminders_view


class _Actions:
    """A stand-in for the action registry: keeps each call and says what it did."""

    def __init__(self):
        """No calls yet."""
        self.calls = []

    def execute(self, context, name, arguments):
        """Keeps the call; the alarm's or list's own kind of reply."""
        self.calls.append((name, arguments))
        if name == "add_alarm":
            return f"Alarm '{arguments['label']}' set for {arguments['time']}."
        if name == "add_grocery_item":
            return f"Added {', '.join(arguments['items'])} to the grocery list."
        return "done"


def test_a_time_with_no_day_is_the_next_one():
    """Am or pm as said; tonight or this evening the evening's; else the hour's next morning or evening; tomorrow's
    when today's has passed, said so; an hour that can't be, none."""
    afternoon = datetime(2026, 12, 3, 15, 0)
    context = E(assistant_actions=_Actions())
    said = reminders_view.at_time(context, 6, 0, "", "", "feed the chickens", now=afternoon)
    assert said == "Alarm 'Feed the chickens' set for 18:00."
    assert reminders_view.at_time(context, 6, 0, "pm", "", "x", now=afternoon) == "Alarm 'X' set for 18:00."
    assert reminders_view.at_time(context, 9, 30, "am", "", "call the vet", now=afternoon) == (
        "Alarm 'Call the vet' set for 09:30. That's tomorrow.")
    assert reminders_view.at_time(context, 7, 0, "", "this evening", "x", now=afternoon).endswith("19:00.")
    early = datetime(2026, 12, 3, 1, 0)
    assert reminders_view.at_time(context, 6, 0, "", "", "x", now=early).endswith("06:00.")
    assert reminders_view.at_time(context, 25, 0, "", "", "x", now=early) is None
    assert reminders_view.at_time(context, 13, 0, "pm", "", "x", now=early) is None


def test_the_turn_reads_a_time_and_a_list(monkeypatch):
    """The turn's own-tool step reads "at 6pm" and "at 6 to ..." into at_time and a list's items into
    add_grocery_item; a day said stays the calendar's."""
    seen = []
    monkeypatch.setattr(reminders_view, "at_time", lambda c, h, m, ap, part, what, now=None: seen.append(
        (h, m, ap, part, what)) or "set")
    context = E(assistant_actions=_Actions())
    for words in ("remind me to feed the chickens at 6pm", "remind me at 6 to feed the chickens",
                  "remind me to call the vet at 9:30 this morning"):
        assert assistant_turn._own_tool_reply(context, words) == "set", words
    assert seen == [(6, 0, "pm", "", "feed the chickens"), (6, 0, "", "", "feed the chickens"),
                    (9, 30, "", "this morning", "call the vet")]
    assert assistant_turn._own_tool_reply(context, "add milk and eggs to the shopping list") == (
        "Added milk, eggs to the grocery list.")
    assert context.assistant_actions.calls[-1] == ("add_grocery_item", {
        "items": ["milk", "eggs"], "question": "add milk and eggs to the shopping list"})
    assert assistant_turn._own_tool_reply(context, "put some eggs on my grocery list").startswith("Added eggs")


def test_the_hour_before_the_day_is_read(monkeypatch):
    """"Feed the chickens at 6 tonight": the event is "Feed the chickens" at 18:00, never "... at 6" at 20:00."""
    context = E(assistant_actions=_Actions())
    monkeypatch.setattr(assistant_turn, "with_his_day", lambda tool, args, words: dict(args, date="2026-12-03"))
    assistant_turn._reminder_reply(context, "remind me to feed the chickens at 6 tonight")
    name, arguments = context.assistant_actions.calls[-1]
    assert name == "add_calendar_event" and arguments["title"] == "Feed the chickens" and arguments["time"] == "18:00"


def test_a_list_is_never_a_thing_done():
    """Said onto any list, never kept as done; something put away still is."""
    assert did_it.activities("put eggs on my shopping list") == ([], False)
    assert did_it.activities("I put the eggs in the fridge")[0]


def test_what_the_review_found():
    """A day or date said anywhere is never an alarm today; "12 tonight" sets none; 1 to 5 is the afternoon; "mac and
    cheese" and "half-and-half" stay whole; "that" is the conversation's; a to-do list done is still done."""
    context = E(assistant_actions=_Actions())
    for words in ("remind me to pay rent on the 5th at 9", "remind me to call the vet on December 5 at 9",
                  "remind me to call mom next week at 6", "remind me to call mom this weekend at 6",
                  "remind me to call mom in 3 days at 6", "remind me to renew the tags in January at 9",
                  "remind me to pay rent on the first of the month at 9"):
        assert assistant_turn._own_tool_reply(context, words) is None, words
    assert not any(name == "add_alarm" for name, _ in context.assistant_actions.calls)
    assert reminders_view.at_time(context, 12, 0, "", "tonight", "lock the coop", now=datetime(2026, 12, 3, 20)) is None
    assert reminders_view.at_time(context, 3, 0, "", "", "call bob", now=datetime(2026, 12, 3, 1)).endswith("15:00.")
    for words, items in (("add mac and cheese to the shopping list", ["mac and cheese"]),
                         ("add half-and-half to the grocery list", ["half-and-half"]),
                         ("add salt, pepper, and olive oil to the grocery list", ["salt", "pepper", "olive oil"])):
        assistant_turn._own_tool_reply(context, words)
        assert context.assistant_actions.calls[-1][1]["items"] == items, words
    for words in ("add that to my shopping list", "add it to my shopping list"):
        assert assistant_turn._own_tool_reply(context, words) is None, words
    assert did_it.activities("I put away the dishes") == (["put away the dishes"], True)
