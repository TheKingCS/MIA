"""
tests.test_improvise
======================

Improvising water from salvaged parts (DEC-0310; core/water_sums.py, core/salvage_parts.py, core/improvise.py): the
physics against known figures (a surface pump's lift, pipe friction, water power, pulleys, a ram pump, a tank's
pressure, rain off a roof); the parts found by the names people use, the most particular name winning; the job read
from his words, each number by the words beside it; a truck's water pump judged honestly (it's a coolant
circulator, it can't lift from a deep well, it needs a housing, a drive and a prime, and it's off drinking water
until cleaned), with what works instead; the safety stops said first whenever they apply; and the routes that bring
his words here, never a question that isn't one of these. The windmill (S3, core/wind_sums.py): the wind's power,
the rotor's speed, where a generator starts charging, the step-up it needs, the wire to the battery, and each
junkyard generator judged honestly. His land (S4): his records fill only what his words left out, said as his
records, and setting them keeps each number in range. Junk that can kill (a microwave's transformer, lithium
cells) says its dangers first, and questions that name the part first reach its card. Each build's answer ends
with where to read more offline, naming only the packs on his shelf.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import improvise as im
from core import salvage_parts as sp
from core import water_sums as ws
from core import wind_sums as wd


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


def test_parts_are_found_by_the_names_people_use_the_most_particular_first_of_every_kind_panels_too():
    assert [p.key for p in sp.find("I could take the water pump out of an old truck to use for my well")] == \
        ["coolant_pump"]
    assert [p.key for p in sp.find("a car battery, a bike and an RV pump")] == ["car_battery", "bicycle", "rv_pump"]
    assert [p.key for p in sp.find("the water pump off my tractor")] == ["coolant_pump"]
    assert sp.find("what time is it") == []
    for part in sp.PARTS:
        for words in ("names", "needs", "good_for", "never_for", "dangers", "prep"):
            assert isinstance(getattr(part, words), tuple), (part.key, words)  # never a bare string
        assert part.kind in ("pump", "drive", "store", "pipe", "generator", "panel", "material")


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


def test_the_wind_sums_match_the_usual_figures():
    assert wd.wind_watts(6, 20) == pytest.approx(287, abs=5)
    assert wd.wind_watts(6, 20) / wd.wind_watts(6, 10) == pytest.approx(8, rel=0.01)
    assert wd.air_density(5000) < wd.air_density(0)
    assert wd.rotor_rpm(6, 10) == pytest.approx(233, abs=3)
    assert wd.cut_in_rpm(0.026, 12) == pytest.approx(581, abs=2)
    assert wd.month_kwh(6, 12) == pytest.approx(43, abs=1)
    assert wd.wire_for(25, 100, 12) is None
    assert wd.wire_for(10, 20, 48) is not None


def test_a_windmill_says_its_safety_stops_first_every_time():
    for words in ("could I build a windmill out of a treadmill motor", "can I use a car alternator for a wind turbine"):
        said = im.rig_wind(words)
        assert said.startswith("Safety first")
        assert "never climb" in said and "dump load" in said and "furling" in said


def test_a_treadmill_motor_gets_its_step_up_and_diode_and_a_long_12_volt_run_is_told_straight():
    said = im.rig_wind("could I build a windmill out of a treadmill motor and some pvc pipe, battery 80 ft away, 12 volt")
    assert "2.5 to 1" in said and "blocking diode" in said
    assert "PVC pipe makes" in said
    assert "battery near the tower" in said or "48 V" in said


def test_a_car_alternator_is_called_a_poor_wind_generator():
    said = im.rig_wind("can I use a car alternator for a wind turbine")
    assert "poor wind generator" in said and "1,500 rpm" in said


def test_a_direct_drive_washer_motor_with_his_numbers_gets_the_month_and_the_wire():
    said = im.rig_wind("I want to build a wind turbine with a washing machine smart drive, average wind 9 mph, "
                       "6 ft rotor, 24 volt battery 50 ft away")
    assert "kWh a month" in said and "rectifier" in said and "4 AWG" in said


@pytest.mark.parametrize("words", ["could I build a windmill out of a treadmill motor and some pvc pipe",
                                   "can I use a car alternator for a wind turbine",
                                   "I want to build a wind turbine with a fisher and paykel smart drive"])
def test_building_a_windmill_reaches_rig_wind(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_wind"


@pytest.mark.parametrize("words", ["how much power does a 1000 watt wind turbine make at 12 mph",
                                   "how much power does my wind turbine make", "what is a windmill"])
def test_questions_about_a_bought_turbine_or_windmills_in_general_never_reach_rig_wind(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_wind"


def test_his_land_records_fill_only_what_his_words_left_out_and_are_said_as_his_records():
    records = {"well_depth_ft": 30, "average_wind_mph": 11, "battery_volts": 24, "elevation_ft": 1200}
    said = im.rig_water("I could take the water pump out of an old truck to use for my well", records)
    assert "From your records: the water 30 ft down your well and about 1,200 ft above sea level." in said
    assert "won't lift water from 30 ft down" in said
    said = im.rig_water("I could take the water pump out of an old truck to use for my well, the water is 12 ft down",
                        records)
    assert "30 ft down your well" not in said
    said = im.rig_wind("could I build a windmill out of a treadmill motor", records)
    assert "an average wind of 11 mph, a 24 V battery bank" in said and "24 V battery" in said
    assert "From your records" not in im.rig_wind("could I build a windmill out of a treadmill motor")


def test_land_records_come_from_his_own_settings_and_nothing_without_a_context(monkeypatch):
    from core import person_settings

    kept = {"land.well_depth_ft": 40, "power.battery_volts": 48}
    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: kept.get(key, default))
    got = im.land_records(SimpleNamespace())
    assert got["well_depth_ft"] == 40 and got["battery_volts"] == 48 and "average_wind_mph" not in got
    assert im.land_records(None) == {}


def test_setting_his_land_keeps_each_number_in_range_and_a_bank_only_at_12_24_or_48_volts(monkeypatch):
    from core import assistant_today_actions as ta
    from core import person_settings

    kept = {}
    monkeypatch.setattr(person_settings, "put", lambda context, key, value: kept.__setitem__(key, value))
    said = ta._action_set_preparedness(SimpleNamespace(), {"well_depth_ft": 30, "creek_fall_ft": 6,
                                                           "average_wind_mph": 11, "battery_volts": 24})
    assert kept == {"land.well_depth_ft": 30, "land.creek_fall_ft": 6, "land.average_wind_mph": 11,
                    "power.battery_volts": 24}
    assert "battery bank 24 V" in said
    kept.clear()
    said = ta._action_set_preparedness(SimpleNamespace(), {"battery_volts": 36, "average_wind_mph": 90})
    assert kept == {} and "12, 24 or 48" in said


def test_junk_that_can_kill_says_its_dangers_right_after_what_it_is():
    microwave = im.part_said("what can I do with an old microwave oven")
    assert microwave.index("Careful first") < microwave.index("Good for")
    assert "lethal charge" in microwave and "beryllium" in microwave and "2,000 V" in microwave
    cells = im.part_said("what can I use laptop batteries for")
    assert cells.index("Careful first") < cells.index("Good for") and "BMS" in cells
    assert [p.key for p in sp.find("a fridge compressor, a satellite dish and old solar panels")] == \
        ["fridge_compressor", "satellite_dish", "solar_panel"]
    assert sp.find("what can I do with my sourdough starter") == []


@pytest.mark.parametrize("words", ["what can I use laptop batteries for", "is an old satellite dish good for anything",
                                   "are golf cart batteries worth keeping", "what could I make with a fridge compressor"])
def test_naming_the_junk_first_or_last_reaches_its_card(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "salvage_part"


@pytest.mark.parametrize("words", ["what can I do with my sourdough starter", "what can I use my free time for",
                                   "what can I make with a dish"])
def test_a_starter_a_dish_or_free_time_never_reach_a_parts_card(words):
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "salvage_part"


def test_each_build_points_to_the_offline_packs_he_has_and_never_one_he_hasnt(monkeypatch):
    from core import offline_library

    shelf = {"energypedia_en_all": "energypedia.zim"}
    monkeypatch.setattr(offline_library, "_root", lambda context: "/library")
    monkeypatch.setattr(offline_library, "installed", lambda root: dict(shelf))
    said = im.read_more(SimpleNamespace(), "rocket")
    assert said == 'To read more offline: Energypedia on your shelf covers it; ask me to look up "rocket stove" offline.'
    assert im.read_more(SimpleNamespace(), "filter") == ""  # the water packs aren't on his shelf
    assert im.read_more(None, "rocket") == "" and im.read_more(SimpleNamespace(), "nuclear") == ""
    assert im._with_more("An answer.", SimpleNamespace(), "wind").startswith("An answer. To read more offline")
    assert im._with_more(None, SimpleNamespace(), "wind") is None
