"""
tests.test_weather_sweep
==========================

A sweep of everyday weather and season questions (2026-12-10): the wind chill, how hot is too hot to work outside,
when it gets dark, rain this week, what a power outage needs, frost cover, the garden and the homestead ready for
winter, animals in a heat wave, a warm barn, winterizing the house and snow on the greenhouse had gone to the model.
The live ones reach the weather, sun and work-outside tools; the rest core/offgrid_rules.py's season rows, or the
outage plan.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, offgrid_rules, outage_plan  # noqa: E402

LIVE = (
    ("how hot is too hot to work outside", "work_outside_wind_chill_heat_index"),
    ("what's the wind chill", "work_outside_wind_chill_heat_index"),
    ("when does it get dark today", "get_sun_moon_info"),
    ("is it going to rain this week", "get_weather"),
)

SEASONS = (
    ("how do I protect my plants from frost", "Protecting plants from frost"),
    ("when should I cover my garden", "Protecting plants from frost"),
    ("how do I prepare my garden for winter", "Putting the garden to bed"),
    ("what should I do to get ready for winter", "Getting the homestead ready for winter"),
    ("how do I keep my animals cool in a heat wave", "Animals in a heat wave"),
    ("how do I keep the barn warm", "Keeping the barn or coop warm"),
    ("how do I winterize my house", "Winterizing the house"),
    ("how do I keep snow off my greenhouse", "Snow on a greenhouse"),
)


@pytest.mark.parametrize("said,tool", LIVE)
def test_each_live_weather_question_reaches_its_tool(said, tool):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == tool, (said, found)


@pytest.mark.parametrize("said,opening", SEASONS)
def test_each_season_question_reaches_its_own_row(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "offgrid_rule", (said, found)
    assert offgrid_rules.offgrid_rule(None, said).startswith(opening), said


def test_a_power_outages_needs_get_the_outage_plan():
    assert outage_plan._ASKED.search("what do I need for a power outage")


def test_the_season_answers_keep_their_safety_lines():
    assert "Heat lamps start barn and coop fires" in offgrid_rules.offgrid_rule(None, "how do I keep the barn warm")
    assert "never ice water" in offgrid_rules.offgrid_rule(None, "how do I keep my animals cool in a heat wave")


def test_readying_one_thing_for_winter_isnt_the_whole_homesteads_list():
    for said in ("how do I get my bees ready for winter", "how do I prepare my chickens for winter"):
        answer = offgrid_rules.offgrid_rule(None, said) or ""
        assert not answer.startswith("Getting the homestead ready"), said
