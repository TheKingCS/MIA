"""
tests/test_mixed_day_sweep_three_hundred_and_forty_three.py — mixed day sweep 343, the days before Christmas.

What it is: the fix from putting holiday questions through whole turns. What it does: checks that "what's on for
christmas eve" and "do I have anything on new year's day" are read as the calendar on that holiday's next date (they
went to the model), and that a weekday or a meal ("what's on for dinner") is left as said. How: reshaped with a fixed
day, then the route list.
"""

from datetime import datetime

from core import assistant_turn

_NOW = datetime(2026, 12, 23, 9, 0)


def test_the_calendar_on_a_holiday_is_its_date():
    assert assistant_turn.reshaped("what's on for christmas eve", _NOW) == "what's on my calendar on December 24"
    assert (assistant_turn.reshaped("Do I have anything on New Year’s Day?", _NOW)
            == "what's on my calendar on January 1")
    said = assistant_turn.reshaped("what's on for christmas eve", _NOW)
    assert "list_calendar_events" in [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_weekday_or_a_meal_is_left_as_said():
    assert assistant_turn.reshaped("what's on for tuesday", _NOW) == "what's on for tuesday"
    assert assistant_turn.reshaped("what's on for dinner", _NOW) == "what's on for dinner"
