"""
tests.test_pedal_power
========================

Electricity from a bicycle and a salvaged generator (core/pedal_power.py, DEC-0310 S5): the legs' watts and the
wheel's speed worked out in code; the safety stops said first (a guard, a diode, a fuse, never past the battery's
full voltage for its volts, a treadmill motor's high voltage when it's named); each generator judged honestly with
the roller or pulley it needs; what an hour gives and that a fridge is beyond it; and the routes that bring his words
here, never a bike's pump, a bike's repair or a question about bikes.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import pedal_power as pp


def test_the_legs_and_the_wheel_match_the_usual_figures():
    assert pp.hour_wh() == pytest.approx(45)
    assert pp.roller_in(755) == pytest.approx(8.6, abs=0.1)


def test_a_treadmill_motor_gets_its_drive_and_its_high_voltage_warning_first():
    said = pp.rig_pedal("could I make a bike generator with a treadmill motor")
    assert said.startswith("Safety first") and "guard" in said and "blocking diode" in said
    assert "60 V or more" in said and "581 rpm" in said and "about 9 in on the motor" in said
    assert "45 Wh" in said and "a laptop charge about once" in said and "hours of pedalling" in said


def test_a_car_alternator_and_a_dynamo_are_told_straight_and_a_24_volt_bank_gets_its_own_full_voltage():
    assert "poor pedal generator" in pp.rig_pedal("can I charge a battery with my bike and a car alternator")
    dynamo = pp.rig_pedal("pedal power generator with a bike dynamo")
    assert "about 3 W" in dynamo and "45 Wh" not in dynamo
    washer = pp.rig_pedal("I want to build a pedal generator with a fisher and paykel smart drive, 24 volt")
    assert "28.8 V" in washer and "rectifier" in washer


@pytest.mark.parametrize("words", ["could I pump water from the well with my bike", "my bike chain broke",
                                   "how much does a bike generator cost", "what bike should I buy"])
def test_words_that_arent_pedal_power_get_nothing(words):
    assert pp.rig_pedal(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_pedal"


@pytest.mark.parametrize("words", ["could I make a bike generator with a treadmill motor",
                                   "can I charge a battery with my bike and a car alternator",
                                   "how do I build a pedal powered generator"])
def test_pedal_power_reaches_rig_pedal(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_pedal"
