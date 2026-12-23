"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_five.py — mixed day sweep 365, chores around the house.

What it is: the fix from putting a day's chores through whole turns. What it does: checks that "remind me to clean the
gutters this weekend" (the model's) is read as a reminder on Saturday, or today when it's already the weekend. How:
reshaped, with the day pinned.
"""

import datetime

from core import assistant_turn


class _Day(datetime.date):
    """A date whose today() is pinned, so the weekday is known."""
    pinned = datetime.date(2026, 12, 23)

    @classmethod
    def today(cls):
        """The pinned day."""
        return cls.pinned


def test_this_weekend_is_saturday_on_a_weekday(monkeypatch):
    monkeypatch.setattr(datetime, "date", _Day)
    _Day.pinned = datetime.datetime(2026, 12, 23).date()  # a Wednesday
    assert assistant_turn.reshaped("remind me to clean the gutters this weekend") == \
        "remind me to clean the gutters on Saturday"


def test_this_weekend_is_today_on_a_weekend_day(monkeypatch):
    monkeypatch.setattr(datetime, "date", _Day)
    _Day.pinned = datetime.datetime(2026, 12, 27).date()  # a Sunday
    assert assistant_turn.reshaped("remind me to call mom this weekend") == "remind me to call mom today"
