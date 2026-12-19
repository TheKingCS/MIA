"""A two-hundred-and-sixth mixed day (2026-12-19): plans, events and people.

What it is: sweep 206 found "add dinner with the Smiths Saturday at 6" put on the calendar at 6 in the morning, and
"move dinner with the Smiths to Sunday" going to the model (only "move the ..." was read).
What it does: checks an evening thing at an hour without am or pm is the evening (dinner, a party, a movie night),
while breakfast and chores keep the morning, and that a named move needs no "the". How: `_reminder_reply` on a
context whose tools only record, and core/calendar_move's `_NAMED`.
"""

from types import SimpleNamespace

from core import assistant_turn as turn
from core import calendar_move


def _recorder():
    """A context whose calendar tool only records what it'd add."""
    ran = []
    actions = SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "ok", _actions={"add_calendar_event": 1})
    return ran, SimpleNamespace(assistant_actions=actions, kitchen=None)


def test_an_evening_thing_is_the_evening():
    ran, context = _recorder()
    for words, hour in (("add dinner with the Smiths Saturday at 6", "18:00"),
                        ("remind me to go to the party Friday at 7", "19:00"),
                        ("add a movie night Friday at 8:30", "20:30"),
                        ("add breakfast with dad Sunday at 7", "07:00"),
                        ("remind me to feed the hens Saturday at 6", "06:00")):
        turn._reminder_reply(context, words)
        assert ran[-1][1].get("time") == hour, words


def test_a_named_move_needs_no_the():
    found = calendar_move._NAMED.match("move dinner with the Smiths to Sunday")
    assert found and found.group("title") == "dinner with the Smiths"
    assert calendar_move._NAMED.match("move the farrier to next week").group("title") == "farrier"
