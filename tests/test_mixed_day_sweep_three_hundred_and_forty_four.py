"""
tests/test_mixed_day_sweep_three_hundred_and_forty_four.py — mixed day sweep 344, the weather on a named day.

What it is: the fix for forecast questions that name a day ("will it snow on christmas", "will it rain on saturday",
"what's the weather on december 25"), which went to the model: no route read a day, and the day reader knew weekdays
but not holidays or written dates. What it does: checks the routes, that core/weather.days_meant reads a holiday and
a written date as their next date (and a date already past as next year's), and that say_days answers for that day
from a stand-in forecast. How: the route list, days_meant with a fixed day, say_days with a monkeypatched card.
"""

from datetime import date

from core import assistant_turn, weather

_TODAY = date(2026, 12, 23)


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_forecast_questions_naming_a_day_are_routed():
    for said in ("will it snow on christmas", "Will it rain on Saturday?", "what's the weather on december 25",
                 "is it going to be cold on new year's eve", "what's the forecast for saturday"):
        assert "get_weather" in _routes(said), said
    assert "get_weather" not in _routes("will it rain on the parade")


def test_a_holiday_or_a_written_date_is_its_next_date():
    assert weather.days_meant("will it snow on christmas", _TODAY) == [date(2026, 12, 25)]
    assert weather.days_meant("christmas eve", _TODAY) == [date(2026, 12, 24)]
    assert weather.days_meant("december 31", _TODAY) == [date(2026, 12, 31)]
    assert weather.days_meant("december 2", _TODAY) == [date(2027, 12, 2)]
    assert weather.days_meant("february 30", _TODAY) is None
    assert weather.days_meant("saturday", _TODAY) == [date(2026, 12, 26)]


def test_that_days_forecast_is_said(monkeypatch):
    days = [{"date": f"2026-12-{d}", "words": "Snow", "high": 30, "low": 20, "rain": 70} for d in range(23, 30)]
    monkeypatch.setattr(weather, "card", lambda context: {"place": "Quillton", "unit": "F", "days": days})
    said = weather.say_days(None, "will it snow on christmas", _TODAY)
    assert said.startswith("In Quillton: ") and "30 and 20" in said and said.count(";") == 0
