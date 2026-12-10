"""
tests.test_hydro_power
========================

Power from a creek built from salvage (core/hydro_power.py, DEC-0310): the water's power, the pipe and the wheel's
speed worked out in code; half the creek left in it; the safety stops said first (never unloaded, the water's rights,
working in a creek, the pipe's pressure only where there's a pipe, wire near water); his creek's fall and flow from
his records when his words leave them out; each generator judged at the wheel's speed; and the routes that bring
building one here, leaving "how much power can my creek give?" to core/power_sums.micro_hydro.
"""

from types import SimpleNamespace

import pytest

from core import assistant_turn
from core import hydro_power as hp


def test_the_creeks_power_the_pipe_and_the_wheel_match_the_usual_figures():
    assert hp.watts(30, 40) == pytest.approx(113, abs=1)
    assert hp.kwh_a_day(100) == pytest.approx(2.4)
    size, loss = hp.pipe_for(30, 160, 40)
    assert size == 2.0 and loss < 4
    assert hp.wheel_rpm(40) == pytest.approx(668, abs=2)


def test_a_steep_creek_with_a_treadmill_motor_says_its_safety_first_and_takes_half_the_creek():
    said = hp.rig_hydro("could I get power from my creek, it drops 40 ft and runs 60 gpm, with a treadmill motor")
    assert said.startswith("Safety first") and "dump load" in said and "water-rights" in said
    assert "about 17 psi" in said and "half the creek (30 of its 60" in said
    assert "2 in pipe" in said and "cup wheel" in said and "treadmill motor starts charging" in said


def test_a_low_fall_gets_a_water_wheel_and_no_pipe_and_an_unknown_fall_says_what_to_measure():
    said = hp.rig_hydro("can I make a water wheel for my creek, 6 ft of fall and 200 gallons a minute, washer smart drive")
    assert "psi" not in said and "in pipe" not in said and "water wheel" in said and "step-up of about" in said
    said = hp.rig_hydro("could I build micro hydro on my creek")
    assert "Two numbers decide everything" in said and "2.31 ft" in said


def test_his_creeks_fall_and_flow_come_from_his_records_when_his_words_leave_them_out():
    said = hp.rig_hydro("could I build micro hydro on my creek", {"creek_fall_ft": 30, "creek_gpm": 40})
    assert "From your records: your creek's 30 ft fall and its 40 gallons a minute." in said
    assert "half the creek (20 of its 40" in said


@pytest.mark.parametrize("words", ["how much power can I get from my creek?", "can I make power from my creek?",
                                   "how much does a hydro turbine cost?", "can I fish in my creek?"])
def test_how_much_a_creek_gives_cost_or_fishing_never_reach_rig_hydro(words):
    assert hp.rig_hydro(words) is None
    assert (assistant_turn._own_tool_for(SimpleNamespace(), words) or ("",))[0] != "rig_hydro"


@pytest.mark.parametrize("words", ["could I get power from my creek, it drops 40 ft and runs 60 gpm, with a treadmill motor",
                                   "could I build a water wheel with a washer motor"])
def test_building_one_reaches_rig_hydro(words):
    assert assistant_turn._own_tool_for(SimpleNamespace(), words)[0] == "rig_hydro"
