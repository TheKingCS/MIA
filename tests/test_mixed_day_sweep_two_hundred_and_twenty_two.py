"""A two-hundred-and-twenty-second mixed day (2026-12-19): the weather.

What it is: sweep 222 found "what's the weather today", "what's the humidity", "how much snow are we getting",
"should I bring the plants in" and "how much rain this month" going to the model while the rest of the forecast was
answered, and a logged inch of rain said back as "That's 1 this week" (no unit) and "1 inches".
What it does: checks the plain weather questions reach the forecast, bringing plants in reaches tonight's frost
check, the short rain question reads his gauge, and the rain is said with its unit. How: the get_weather and
frost_tonight routes, core/weather_watch's `_RAIN_ASK`, and log_rain's reply.
"""

from types import SimpleNamespace

from core import assistant_today_actions, weather_watch
from core import assistant_turn as turn


def _routes(words):
    """The routes whose pattern takes the words."""
    return [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]


def test_the_plain_weather_questions_reach_the_forecast():
    for words in ("what's the weather today", "what's the weather tomorrow?", "how's the weather", "what's the humidity", "how much snow are we getting",
                  "what's it like outside"):
        assert "get_weather" in _routes(words), words


def test_bringing_plants_in_is_tonight_s_frost_check():
    for words in ("should I bring the plants in", "do I need to bring my potted plants inside tonight"):
        assert "frost_tonight" in _routes(words), words


def test_the_short_rain_question_reads_the_gauge():
    found = weather_watch._RAIN_ASK.match("how much rain this month")
    assert found.group("when3") == "this month"


def test_rain_is_said_with_its_unit():
    class Logger:
        """A data logger that keeps nothing."""

        def readings_for(self, series):
            """None yet."""
            return []

        def add_reading(self, series, value, **kwargs):
            """Keeps nothing."""

    context = SimpleNamespace(data_logger=Logger())
    real = weather_watch.rain_this_week
    try:
        weather_watch.rain_this_week = lambda c: 1.0
        assert assistant_today_actions._action_log_rain(context, {"amount": "an inch"}) == (
            "Logged 1 inch of rain, the first this week.")
        weather_watch.rain_this_week = lambda c: 1.5
        assert assistant_today_actions._action_log_rain(context, {"amount": "half an inch"}) == (
            "Logged 0.5 inches of rain. That's 1.5 inches this week.")
    finally:
        weather_watch.rain_this_week = real
