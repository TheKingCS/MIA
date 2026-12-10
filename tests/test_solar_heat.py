"""
tests.test_solar_heat
=======================

Hot water from the sun out of salvaged parts (core/solar_heat.py, DEC-0310 S5): the heat worked out in code against
the usual figures; the safety stops said first (a relief valve on a tank, scalding, the weight for his gallons,
frost, tempered glass when he names glass); "solar water heater" never read as an old water heater's tank; a drum is
a solar shower and a radiator a poor collector, never for drinking water; and the routes that bring his words here,
never a question about a bought heater's cost, a repair or whether it's worth it.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import solar_heat as sh


def test_the_suns_heat_in_a_day_matches_the_usual_figures():
    assert sh.rise_f(40, 16, "summer") == pytest.approx(41, abs=1)
    assert sh.rise_f(40, 16, "winter") == pytest.approx(sh.rise_f(40, 16, "summer") / 2)
    assert sh.rise_f(55, 8, "summer", "drum") == pytest.approx(10, abs=1)


def test_a_batch_heater_from_an_old_tank_and_a_glass_door_says_its_safety_first_and_how_warm():
    said = sh.rig_hot_water("could I make a solar water heater out of an old water heater tank and a sliding glass door")
    assert said.startswith("Safety first") and "relief valve" in said and "120°F" in said
    assert "tempered" in said and "drain it before a hard frost" in said
    assert "warms about 41°F on a clear summer day" in said and "overnight" in said


def test_solar_water_heater_alone_isnt_read_as_an_old_tank_and_the_weight_is_his_gallons():
    said = sh.rig_hot_water("could I use a radiator for a solar water heater")
    assert "relief valve" not in said and "Never use one for drinking water" in said
    said = sh.rig_hot_water("can I make a solar shower with a black 55 gallon drum")
    assert "55 gallons are about 459 lb" in said and "solar shower" in said


@pytest.mark.parametrize("words", ["how much does a solar water heater cost", "my solar water heater is leaking",
                                   "is solar water heating worth it", "what time is it"])
def test_words_that_arent_making_one_get_nothing(words):
    assert sh.rig_hot_water(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_hot_water"


@pytest.mark.parametrize("words", ["could I make a solar water heater out of an old water heater tank",
                                   "can I make a solar shower with a black drum",
                                   "how would I build a batch heater from a 50 gallon water heater"])
def test_making_one_reaches_rig_hot_water(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_hot_water"
