"""
tests.test_fifty_second_sweep
===============================

An off-grid sweep (2026-12-02): a battery's runtime from its amp-hours and a load's watts, a charge controller for
so many watts of panels, an inverter for the loads said, a bank's amp-hours for a day's use (core/power_sums); the
seeds a hole "for corn", a roof's catch said "from a 1000 sq ft roof", the water a person uses a day and the wood a
stove burns a day, each in code where the model had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, garden_facts, house_sums, power_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_a_battery_s_runtime_by_its_chemistry_voltage_and_count():
    """Lithium 90% through an inverter at 90%; lead-acid half; two batteries counted; a DC load skips the
    inverter; the assumptions said."""
    said = power_sums.battery_run(None, "how long will a 100ah battery run a 50 watt light?")
    assert said.startswith("A 100 Ah battery at 12 V holds 1,200 Wh") and "about 19.4 hours for 50 W" in said
    assert "I took 12 V and lithium" in said
    assert "2 x 100 Ah batteries at 12 V hold 2,400 Wh; as lead-acid" in power_sums.battery_run(
        None, "how long will two 100ah 12v lead acid batteries run a 60 watt fridge")
    assert "about 36.0 hours for 30 W" in power_sums.battery_run(None, "how long will a 100ah battery run a 12v dc fan "
                                                                       "of 30 watts")
    assert power_sums.battery_run(None, "how long will my battery last") is None


def test_a_controller_an_inverter_and_a_bank():
    """Watts over volts plus 25%, the next size up; running watts plus 25% with a motor's surge; a day's Wh over
    volts and usable share."""
    said = power_sums.charge_controller(None, "what size charge controller for 1200 watts of panels?")
    assert "12 V: 125 A (a 150 A controller); 24 V: 62 A (an 80 A controller); 48 V: 31 A (a 40 A controller)" in said
    assert "For 1,600 W of panels" in power_sums.charge_controller(None, "controller for 4 400 watt panels on 24v")
    assert "3 times its running watts" in power_sums.inverter_size(None, "inverter for 1500 watts and a 1000 watt well "
                                                                         "pump")
    assert "about 309 Ah" in power_sums.amp_hours_needed(None, "how many amp hours do I need for 3 kwh a day?")


def test_the_power_and_house_questions_route():
    """Each to its own tool; a phone's battery and a bank with no figures to what answered before."""
    for words, name in (("how long will a 100ah battery run a 50 watt light?", "battery_run"),
                        ("what size charge controller for 1200 watts of panels?", "charge_controller"),
                        ("what size inverter do I need?", "inverter_size"),
                        ("how many amp hours do I need?", "amp_hours_needed"),
                        ("how many gallons of water does a person need a day?", "house_rule"),
                        ("how much wood does a wood stove burn a day?", "house_rule"),
                        ("how much water can I catch from a 1000 sq ft roof?", "rain_catchment")):
        assert _route(words) == (name, True), words
    assert _route("how long will the battery last on my phone?") is None
    assert _route("how long will my battery bank last?") == ("battery_hours", False)


def test_seeds_a_hole_water_a_person_and_a_stove_s_wood():
    """The seeds a hole sown in the garden, the gallons a person, the pounds a stove burns."""
    assert _route("how many seeds per hole for corn?") == ("planting_depth", True)
    assert "corn 2 or 3 a hole" in garden_facts.SEEDS_A_CELL
    assert house_sums.house_rule("how many gallons of water does a person need a day?").startswith(
        "Water a person a day: 1 gallon")
    assert "20 to 40 lb of seasoned hardwood a day" in house_sums.house_rule("how much wood does a wood stove burn a "
                                                                             "day?")
