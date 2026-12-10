"""
tests.test_water_filter
=========================

A gravity sand filter from a drum or a bucket (core/water_filter.py, DEC-0310 S5): its flow worked out in code at a
slow sand filter's proper rate; the safety stops said first and always (boil or bleach what it gives; never water
with fuel or chemicals; a food-grade container); a bucket's shallow sand said to mostly clear; the people his words
say counted; and the routes that bring his words here, never a bought filter, its cartridge or a reminder.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import water_filter as wf


def test_the_filters_flow_matches_a_slow_sand_filters_rate():
    assert wf.gallons_an_hour(wf.DRUM_IN) == pytest.approx(6.6, abs=0.1)
    assert wf.gallons_an_hour(wf.BUCKET_IN) == pytest.approx(1.6, abs=0.1)


def test_a_drum_filter_says_to_disinfect_first_and_counts_his_people():
    said = wf.rig_filter("how do I make a sand filter out of a 55 gallon drum for 4 people")
    assert said.startswith("Safety first") and "boil what it gives a full minute" in said and "8 drops" in said
    assert "No sand takes out fuel" in said and "20 in of washed fine sand" in said
    assert "about 4 gallons a day to drink and cook for 4 people" in said and "2 to 3 weeks" in said


def test_a_bucket_filters_shallow_sand_is_said_to_mostly_clear_and_charcoal_isnt_activated():
    said = wf.rig_filter("could I make a water filter from a bucket with sand and charcoal")
    assert "8 in of washed fine sand" in said and "mostly clears" in said
    assert "isn't activated carbon" in said


@pytest.mark.parametrize("words", ["remind me to change the water filter", "what water filter should I buy",
                                   "how often do I replace my fridge filter", "my furnace filter is dirty"])
def test_a_bought_filter_a_cartridge_or_a_reminder_gets_nothing_here(words):
    assert wf.rig_filter(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_filter"


@pytest.mark.parametrize("words", ["how do I make a sand filter out of a 55 gallon drum",
                                   "could I make a water filter from a bucket with sand and charcoal"])
def test_making_one_reaches_rig_filter(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_filter"
