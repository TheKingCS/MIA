"""A hundred-and-eighty-fifth mixed day (2026-12-18): weather and outdoor work.

What it is: of thirty weather sentences, fourteen went to the model, among them the farm's own questions ("is it safe
to cut hay this week?", "is it a good day to mow?", "is it too wet to till?", "is it warm enough to plant tomatoes?",
"will the ground be frozen tomorrow?", "should I bring the hoses in?"), which no tool answered. What it does: checks
core/farm_weather on a made-up forecast (three dry days for hay, today's rain for mowing, nights at 50 F for
tomatoes, a hard freeze for the ground, the next freeze for the hoses), the town asked for without a forecast, the
days to a season (core/date_said), and the new weather routes. How: through the modules and `_own_tool_for`.
"""

from datetime import date
from types import SimpleNamespace

import pytest

from core import date_said, farm_weather
from core.assistant_turn import _own_tool_for

TODAY = date(2026, 12, 18)


def _days(rows):
    """A forecast of (low, rain %) rows from today, each with a high of 60 F."""
    return [{"date": f"2026-12-{18 + i}", "high": 60, "low": low, "rain": rain, "gust": 10}
            for i, (low, rain) in enumerate(rows)]


MIXED = _days([(45, 10), (30, 60), (52, 10), (55, 5), (55, 0), (56, 10)])
WARM = _days([(60, 5)] * 5)


def test_hay_needs_three_dry_days_and_names_the_first_run():
    assert farm_weather.hay(MIXED, "°F", TODAY).startswith(
        "Not today; the first good stretch starts Sunday: Sunday through Tuesday are dry")
    assert farm_weather.hay(WARM, "°F", TODAY).startswith("Yes: today through Sunday are dry")
    assert farm_weather.hay(_days([(50, 60)] * 4), "°F", TODAY).startswith("No three dry days in a row")


def test_mowing_tomatoes_the_ground_and_the_hoses_read_the_forecast():
    assert farm_weather.mow(MIXED, "°F", TODAY).startswith("Yes: 10% chance of rain today.")
    assert farm_weather.tomatoes(MIXED, "°F", TODAY).startswith("Not yet: frost tomorrow (a low of 30 F).")
    assert farm_weather.tomatoes(WARM, "°F", TODAY).startswith("Yes: every night in the forecast stays at 50 F")
    assert farm_weather.frozen(MIXED, "°F", TODAY, "will the ground be frozen tomorrow").startswith(
        "Probably not: tomorrow's low is 30 F")
    assert farm_weather.frozen(MIXED, "°F", TODAY, "should I bring the hoses in").startswith("Yes, before tomorrow")


def test_without_a_forecast_the_town_is_asked_for_and_tilling_is_the_squeeze_test():
    context = SimpleNamespace()
    assert farm_weather.answer(context, "is it safe to cut hay this week").startswith("Tell me your town")
    assert farm_weather.answer(context, "is it too wet to till").startswith("The ground decides")
    assert farm_weather.answer(context, "is it a good day to fish") is None


def test_the_days_to_a_season_are_counted_from_today():
    assert date_said.answer("how long until spring", TODAY) == (
        "About 92 days, about 13 weeks: spring starts around March 20, 2027.")
    assert date_said.answer("how long until winter", date(2026, 12, 21)) == "It's the first day of winter today."


@pytest.mark.parametrize("said, tool", [("how cold is it right now", "get_weather"),
                                        ("what's the high tomorrow", "get_weather"),
                                        ("is there a storm coming", "get_weather"),
                                        ("is it too windy to burn brush", "burn_ok")])
def test_each_weather_question_goes_to_its_tool(said, tool):
    assert _own_tool_for(SimpleNamespace(), said)[0] == tool
