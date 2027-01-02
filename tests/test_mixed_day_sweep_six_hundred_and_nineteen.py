"""
tests/test_mixed_day_sweep_six_hundred_and_nineteen.py — mixed day sweep 619, baking (recipes stay the model's), then
the calendar.

What it is: the fix from putting a day of calendar questions through whole turns. What it does: checks that
core/date_said now answers when daylight saving time starts and ends by the person's country (and gives no answer
where it doesn't know the rules), the shortest and longest days and solstices by hemisphere, and leap years (the
Gregorian rule, centuries included), while its older season countdown still works. How: date_said.answer on a fixed
day.
"""

from datetime import date

from core import date_said

_TODAY = date(2027, 1, 2)


def test_daylight_saving_follows_the_country():
    assert date_said.answer("when does daylight saving time start", _TODAY, "US").startswith(
        "Daylight saving time starts Sunday, March 14, 2027")
    assert date_said.answer("when does daylight saving end", _TODAY, "US").startswith(
        "Daylight saving time ends Sunday, November 7, 2027")
    assert "March 28, 2027" in date_said.answer("when does daylight saving time start", _TODAY, "GB")
    assert "September 26, 2027" in date_said.answer("when does daylight saving time start", _TODAY, "NZ")
    assert date_said.answer("when does daylight saving time start", _TODAY, "OTHER") is None


def test_the_solstices_follow_the_hemisphere():
    assert "December 21, 2027" in date_said.answer("what's the shortest day of the year", _TODAY, "US")
    assert "June 21, 2027" in date_said.answer("what's the shortest day of the year", _TODAY, "AU")
    assert "June 21, 2027" in date_said.answer("when is the longest day", _TODAY, "US")


def test_leap_years_use_the_whole_rule():
    assert date_said.answer("is it a leap year", _TODAY).startswith("No: 2027 isn't a leap year. The next one is 2028")
    assert date_said.answer("is 2028 a leap year", _TODAY).startswith("Yes")
    assert date_said.answer("is 2100 a leap year", _TODAY).startswith("No")
    assert date_said.answer("is 2000 a leap year", _TODAY).startswith("Yes")


def test_the_season_countdown_still_works():
    assert date_said.answer("how long until spring", _TODAY).startswith("About 77 days")
