"""
tests.test_land_options
=========================

What his land could give him (core/land_options.py, DEC-0310): each resource MIA keeps (his well, his creek's fall and
flow, his wind, his roof) said in numbers from the salvage builds' own sums; the ones she doesn't know asked for; the
sun always; read from his own records; and the routes that bring "what could my land give me?" here, never how many
acres he needs or his free time.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import land_options as lo


def test_each_resource_he_has_given_is_said_in_numbers():
    said = lo.land_options({"well_depth_ft": 30, "creek_fall_ft": 12, "creek_gpm": 80, "average_wind_mph": 10,
                            "elevation_ft": 1200}, 1500)
    assert "beyond any surface pump" in said and "about 41 W day and night" in said
    assert "ram pump sends about 8,294 gallons a day 50 ft up" in said
    assert "about 24 kWh a month" in said and "748 gallons from each inch of rain" in said
    assert "And the sun" in said and "To say more" not in said


def test_what_she_doesnt_know_is_asked_for_and_a_weak_wind_is_told_straight():
    said = lo.land_options({}, 0)
    assert said.startswith("I don't know your land yet") and "how far down your well's water stands" in said
    said = lo.land_options({"well_depth_ft": 15, "creek_fall_ft": 6, "average_wind_mph": 5}, 0)
    assert "within a surface pump's reach" in said and "once its flow is known" in said
    assert "makes little" in said and "your creek's flow in its driest month" in said


def test_his_land_is_read_from_his_own_records(monkeypatch):
    from core import person_settings

    kept = {"land.creek_fall_ft": 20, "land.creek_gpm": 30, "water.roof_sqft": 1000}
    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: kept.get(key, default))
    said = lo.say(SimpleNamespace())
    assert "Your creek (20 ft of fall, 30 gallons a minute)" in said and "1,000 sq ft roof" in said


@pytest.mark.parametrize("words", ["what could my land give me", "what can I do with my land?",
                                   "what resources does my land have", "how can I use my creek and wind"])
def test_asking_what_his_land_could_give_reaches_land_options(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "land_options"


@pytest.mark.parametrize("words", ["how many acres do I need", "what can I do with my free time",
                                   "what can I plant on my land"])
def test_other_questions_about_land_or_time_never_reach_land_options(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "land_options"
