"""
tests.test_sixty_third_sweep
==============================

A weather sweep (2026-12-02): frost tonight and what to cover, the next freeze, the next rain, whether today suits
burning brush or spraying, and whether the hens need bringing in, each from his town's forecast in its own unit
(core/weather_calls), where the model had answered; his town asked for without a forecast; and a fresh review's
cases (missing figures, tomorrow's rain, Celsius, trash burning).
"""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

from core import assistant_turn, weather, weather_calls


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def _card():
    """A three-day forecast: windy today, a freeze and rain tomorrow, a hard freeze the day after."""
    today = date.today()
    day = lambda n: (today + timedelta(days=n)).isoformat()  # noqa: E731
    return {"unit": "°F", "low": 40, "tomorrow": {"low": 30},
            "days": [{"date": day(0), "high": 50, "low": 40, "rain": 10, "gust": 22},
                     {"date": day(1), "high": 45, "low": 30, "rain": 70, "gust": 8},
                     {"date": day(2), "high": 40, "low": 25, "rain": 20, "gust": 5}]}


def test_the_calls_from_the_forecast(monkeypatch):
    """Each call from the same forecast; tonight's freeze said as tonight's."""
    monkeypatch.setattr(weather, "card", lambda context: _card())
    assert weather_calls.frost_tonight(None).startswith("Yes, a freeze: tonight's low is about 30°F")
    assert weather_calls.next_freeze(None) == "Tonight: a low of about 30°F."
    assert weather_calls.next_rain(None) == "Rain is likely tomorrow: a 70% chance."
    assert "Not today: gusts to 22 mph carry embers" in weather_calls.burn_ok(None)
    assert weather_calls.spray_ok(None).startswith("Not today: gusts to 22 mph would drift it")
    assert "don't need bringing in" in weather_calls.hens_tonight(None)


def test_no_forecast_asks_for_his_town(monkeypatch):
    """Without a forecast, every call asks for his town."""
    monkeypatch.setattr(weather, "card", lambda context: {"status": "PLANNED", "set": True})
    for call in (weather_calls.frost_tonight, weather_calls.next_freeze, weather_calls.burn_ok,
                 weather_calls.spray_ok, weather_calls.hens_tonight):
        assert call(None) == weather_calls.NO_FORECAST, call.__name__


def test_the_weather_questions_route():
    """Each to its own call; the build planner's concrete stays its own."""
    for words, name in (("will it frost tonight?", "frost_tonight"), ("should I cover my plants tonight?", "frost_tonight"),
                        ("when is the next freeze?", "next_freeze"), ("when is it going to rain next?", "next_rain"),
                        ("is it a good day to burn brush?", "burn_ok"), ("is it too windy to spray?", "spray_ok"),
                        ("should I bring the chickens in tonight?", "hens_tonight")):
        assert _route(words) == (name, True), words
    assert _route("is it a good day to pour concrete?") is None


def test_the_review_s_cases(monkeypatch):
    """Days without a low never crash, an unknown wind is never "light", today's rain said as today's, tomorrow's rain
    stops spraying, a forecast without today never asks for his town, Celsius in km/h, trash burning and a daytime
    "bring the chickens in" never routed (the review, 2026-12-02)."""
    today = date.today()
    day = lambda n: (today + timedelta(days=n)).isoformat()  # noqa: E731
    cards = {
        "no_low": {"unit": "°F", "days": [{"date": day(0), "high": 50, "low": None}, {"date": day(1), "high": 50}]},
        "no_gust": {"unit": "°F", "days": [{"date": day(0), "high": 50, "low": 40, "rain": 80}]},
        "rain_tomorrow": {"unit": "°F", "days": [{"date": day(0), "high": 60, "low": 40, "rain": 0, "gust": 6},
                                                 {"date": day(1), "high": 60, "low": 40, "rain": 90, "gust": 5}]},
        "not_today": {"unit": "°F", "days": [{"date": day(3), "high": 60, "low": 40, "rain": 0, "gust": 6}]},
        "celsius": {"unit": "°C", "days": [{"date": day(0), "high": 10, "low": 2, "rain": 0, "gust": 22}]},
    }
    use = lambda name: monkeypatch.setattr(weather, "card", lambda context: cards[name])  # noqa: E731
    use("no_low")
    assert weather_calls.next_freeze(None) == "The forecast I have doesn't give the coming nights' lows yet."
    use("no_gust")
    assert "I don't have today's wind" in weather_calls.burn_ok(None)
    use("rain_tomorrow")
    assert "a 90% chance of rain tomorrow would wash it off" in weather_calls.spray_ok(None)
    use("not_today")
    assert weather_calls.burn_ok(None) == weather_calls.NOT_TODAY
    use("celsius")
    assert "5 to 16 km/h" in weather_calls.spray_ok(None)
    for words in ("is it a good day to burn trash?", "should I bring the chickens in", "should we put the birds in"):
        assert _route(words) is None, words
