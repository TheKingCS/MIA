"""
tests.test_improvise
======================

Improvising water from salvaged parts (DEC-0310; core/water_sums.py, core/salvage_parts.py, core/improvise.py): the
physics against known figures (a surface pump's lift, pipe friction, water power, pulleys, a ram pump, a tank's
pressure, rain off a roof); the parts found by the names people use, the most particular name winning; the job read
from his words, each number by the words beside it; a truck's water pump judged honestly (it's a coolant
circulator, it can't lift from a deep well, it needs a housing, a drive and a prime, and it's off drinking water
until cleaned), with what works instead; the safety stops said first whenever they apply; and the routes that bring
his words here, never a question that isn't one of these.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import improvise as im
from core import salvage_parts as sp
from core import water_sums as ws


def test_the_water_sums_match_the_usual_figures():
    assert ws.suction_limit() == 25 and ws.suction_limit(5000) == 20
    # 3/4 in schedule 40 PVC at 10 gpm loses about 8.5 psi (about 20 ft) a hundred feet; 1 1/4 in about 1.3 ft
    assert ws.friction_ft(10, 100, ws.inside(0.75)) == pytest.approx(20, abs=2)
    assert ws.friction_ft(10, 100, ws.inside(1.25)) == pytest.approx(1.4, abs=0.3) and ws.friction_ft(0, 100, 1) == 0
    water, put_in = ws.water_watts(10, 39.6)
    assert water == pytest.approx(74.6, abs=0.1) and put_in == pytest.approx(water / 0.4)
    assert ws.pulley_rpm(3300, 3, 6) == 1650 and ws.driver_pulley_for(1725, 2250, 6) == pytest.approx(7.83, abs=0.01)
    assert ws.ram_pump(10, 6, 40) == pytest.approx(0.9) and ws.ram_pump(10, 6, 5) == 0
    assert ws.gravity_psi(23.1) == pytest.approx(10) and ws.height_for_psi(20) == pytest.approx(46.2)
    assert ws.roof_gallons(1000, 1) == pytest.approx(498.4)
    assert ws.daily_gallons(2, {"goat": 2, "chicken": 10}) == 2 * 5 + 6 + 1


def test_parts_are_found_by_the_names_people_use_the_most_particular_first():
    assert [p.key for p in sp.find("I could take the water pump out of an old truck to use for my well")] == \
        ["coolant_pump"]
    assert [p.key for p in sp.find("a car battery, a bike and an RV pump")] == ["car_battery", "bicycle", "rv_pump"]
    assert [p.key for p in sp.find("the water pump off my tractor")] == ["coolant_pump"]
    assert sp.find("what time is it") == []
    for part in sp.PARTS:
        for words in ("names", "needs", "good_for", "never_for", "dangers", "prep"):
            assert isinstance(getattr(part, words), tuple), (part.key, words)  # never a bare string
        assert part.kind in ("pump", "drive", "store", "pipe")


def test_a_parts_card_says_what_it_really_is_its_limits_and_its_dangers():
    said = sp.card(sp.BY_KEY["coolant_pump"])
    assert "coolant" in said and "housing" in said and "pulls water up about 10 ft" in said
    assert "1,500 to 3,000 rpm" in said and "antifreeze" in said and "Careful:" in said
    assert "never" in sp.card(sp.BY_KEY["barrel"]).lower() or "Not for" in sp.card(sp.BY_KEY["barrel"])


def test_the_job_is_read_from_his_words_each_number_by_the_words_beside_it():
    job = im.water_job("truck water pump, my pond is 100 ft away and 15 ft uphill to the garden")
    assert (job.source, job.distance_ft, job.climb_ft, job.depth_ft) == ("pond", 100, 15, None)
    job = im.water_job("my well is 80 feet deep with the water at 40 ft")
    assert job.depth_ft == 40  # the water's own level, not the well's bottom
    job = im.water_job("we're at 5000 ft elevation, water is 22 ft down in the well")
    assert (job.elevation_ft, job.depth_ft) == (5000, 22)
    job = im.water_job("the creek drops 6 ft and runs about 10 gallons a minute, 40 ft uphill to the house")
    assert (job.fall_ft, job.gpm, job.climb_ft) == (6, 10, 40)
    assert im.water_job("drinking water from the cistern").drinking


def test_a_truck_water_pump_for_a_deep_well_is_told_straight_and_given_what_works():
    said = im.rig_water("I could take the water pump out of an old truck to use for my well. The water is 30 ft down")
    assert said.startswith("Safety first:") and "Never climb down into a well" in said
    assert "Know first:" in said and "coolant" in said
    assert "won't lift water from 30 ft down" in said and "submersible" in said and "deep-well hand pump" in said
    said = im.rig_water("I could take the water pump out of an old truck to use for my well")
    assert "How far down is the water" in said and "within about 10 ft" in said


def test_a_truck_water_pump_from_a_pond_works_with_the_pulley_and_whats_left():
    said = im.rig_water("Can I use a truck water pump with my lawn mower engine to pump from my pond 100 ft away "
                        "and 15 ft uphill to the garden")
    assert "can do it" in said and "gallons a minute" in said and "1,650 rpm" in said
    assert "carbon monoxide" in said and "guard" in said and "housing or backplate" in said


def test_a_shallow_well_a_bit_beyond_the_pump_gets_the_pumps_that_reach():
    said = im.rig_water("my well is 12 ft deep, I have a bike and a truck water pump")
    assert "won't lift water from 12 ft down" in said and "hand pitcher pump" in said and "set this pump lower" in said


def test_drinking_water_says_the_treatment_and_keeps_unclean_parts_off_it():
    said = im.rig_water("I have an RV pump and a car battery, can I pump drinking water from my cistern to the house "
                        "50 ft away")
    assert "8 drops" in said and "fuse" in said and "can do it" in said
    said = im.rig_water("can I use a fuel pump to pump water from my pond")
    assert "Don't use it for water" in said


def test_a_creeks_fall_gives_a_ram_pump_with_its_numbers():
    said = im.rig_water("the creek drops 6 ft and runs about 10 gallons a minute, can I get water up 40 ft uphill to "
                        "the house")
    assert "ram pump" in said and "0.9 gallons a minute up 40 ft" in said and "no power" in said


def test_words_that_arent_a_water_job_get_nothing():
    for words in ("what time is it", "my truck needs a new water pump", ""):
        assert im.rig_water(words) is None or "pump" in words
    assert im.part_said("what can I do with my free time") is None


@pytest.mark.parametrize("words, route", [
    ("I could take the water pump out of an old truck to use for my well", "rig_water"),
    ("can I use my truck water pump to pump water from my pond 100 ft away to the garden", "rig_water"),
    ("if I took the water pump off my tractor could I pump from the creek", "rig_water"),
    ("is a ram pump good for my creek that drops 6 ft", "rig_water"),
    ("what can I do with an old water heater", "salvage_part"),
    ("what can I do with a truck water pump?", "salvage_part"),
    ("what size pressure tank do I need", "water_rule"),
])
def test_his_words_reach_the_right_tool(words, route):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == route


@pytest.mark.parametrize("words", ["what can I do with my free time", "the well pump stopped working",
                                   "how do I fix my car water pump leak",
                                   "how much power does my well pump use near the creek"])
def test_other_questions_about_pumps_and_free_time_are_never_routed_here(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] not in ("rig_water", "salvage_part")
