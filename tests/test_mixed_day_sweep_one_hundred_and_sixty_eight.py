"""A hundred-and-sixty-eighth mixed day (2026-12-18): everyday questions about the day.

What it is: questions that went to the model though a tool had the answer: tomorrow's sunrise and the moon
(get_sun_moon_info, which now reads "tomorrow"), the forecast, the week's cold and the wind (get_weather, whose
say_days gives each day's gusts), what to do first today (get_today), and how long to cook a pork chop (making_food,
a new row). What it does: checks each reaches its tool, that the sun tool answers for tomorrow, that the pork chop
answer is done by its safe temperature, and that nearby sentences ("the forecast is wrong", smoked pork chops kept,
what to do first when the power goes out) aren't routed there. How: through `_own_tool_for`, the tool's handler with
a stand-in town, and `kitchen_making.making_food`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.kitchen_making import making_food

ROUTES = {
    "when is sunrise tomorrow": "get_sun_moon_info",
    "when does the sun come up tomorrow": "get_sun_moon_info",
    "when is the next full moon": "get_sun_moon_info",
    "what phase is the moon": "get_sun_moon_info",
    "how windy is it today": "get_weather",
    "is it windy today": "get_weather",
    "what's the wind speed today": "get_weather",
    "how cold will it get this week": "get_weather",
    "how cold is it going to get this week": "get_weather",
    "what's the forecast this week": "get_weather",
    "what should I do first today": "get_today",
    "how long do I cook a pork chop": "making_food",
    "how long to cook pork chops": "making_food",
}

NEARBY = [
    "the forecast is wrong",
    "what's the wind doing to the barn",
    "how long do smoked pork chops last",
    "what should I do first when the power goes out",
    "I don't know what to do first",
]


@pytest.mark.parametrize("said, tool", sorted(ROUTES.items()))
def test_each_everyday_question_about_the_day_reaches_its_tool(said, tool):
    found = _own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == tool


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_those_tools(said):
    found = _own_tool_for(SimpleNamespace(), said)
    assert not found or found[0] not in set(ROUTES.values())


def test_the_sun_and_moon_answer_is_for_tomorrow_when_asked(monkeypatch):
    pytest.importorskip("astral")
    from core import weather
    from core.assistant_tools import AssistantTools

    monkeypatch.setattr(weather, "place", lambda c: {"lat": 39.8, "lon": -89.65, "name": "Springfield, Illinois"})
    context = SimpleNamespace(waypoints=SimpleNamespace(all_waypoints=lambda: []))
    tomorrow = AssistantTools._action_get_sun_moon_info(context, {"question": "when is sunrise tomorrow"})
    today = AssistantTools._action_get_sun_moon_info(context, {"question": "when is sunset today"})
    assert tomorrow.startswith("For Springfield, Illinois, tomorrow: Sunrise:")
    assert today.startswith("For Springfield, Illinois: Sunrise:") and "full moon" in today


def test_a_pork_chop_is_done_by_its_safe_temperature_not_the_clock():
    said = making_food(None, "how long do I cook a pork chop")
    assert said.startswith("Pork chops:") and "145 F" in said
