"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_eight.py — mixed day sweep 328, the calendar.

What it is: the fix from putting a week's calendar sentences through whole turns (thirteen of fourteen already
answered in code). What it does: checks that "do I have anything on the 30th" (or on December 30) reaches
list_calendar_events (it went to the model), and that "clear my calendar for friday" stays the model's, since it
would delete. How: the route list.
"""

from core import assistant_turn


def _routes(said):
    """Every own-tool route the sentence matches, by name."""
    return {n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)}


def test_anything_on_a_day_of_the_month_is_the_calendar():
    for said in ("do I have anything on the 30th", "do I have anything on December 30", "do we have plans for the 2nd"):
        assert "list_calendar_events" in _routes(said), said
    assert "list_calendar_events" not in _routes("clear my calendar for friday")
