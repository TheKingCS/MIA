"""
tests.test_power_sweep
========================

A sweep of everyday power questions (2026-12-10): a generator's fuel and surging, a space heater on a power station,
batteries for an inverter, PWM against MPPT, wiring a 12 V light, charging a car battery from solar and wire from
the panels had gone to the model. Each now reaches core/offgrid_rules.py; the inverter's amps and batteries are
worked out in code. Storing gasoline stays the gasoline rule's.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, offgrid_rules  # noqa: E402

REACHED = (
    ("how much gas does a generator use in a day", "What a generator burns"),
    ("can I run a space heater on a power station", "A space heater draws"),
    ("why is my generator surging", "A generator surging"),
    ("how many batteries do I need for a 3000 watt inverter", "At full load a 3,000 W inverter"),
    ("what's the difference between PWM and MPPT", "PWM against MPPT"),
    ("how do I wire a 12 volt light", "Wiring a 12 V light"),
    ("can I charge a car battery with a solar panel", "Yes. A small maintainer panel"),
    ("what gauge wire from my solar panels to the charge controller", "Wire from the panels"),
)


@pytest.mark.parametrize("said,opening", REACHED)
def test_each_everyday_power_question_reaches_its_own_rule(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "offgrid_rule", (said, found)
    assert offgrid_rules.offgrid_rule(None, said).startswith(opening), said


def test_the_inverter_banks_amps_and_batteries_are_worked_out_in_code():
    said = offgrid_rules.offgrid_rule(None, "how many batteries do I need for a 3000 watt inverter")
    assert "about 278 A from a 12 V bank" in said and "139 A at 24 V" in said and "at least 3 100 Ah" in said
    assert "at least 1 100 Ah" in offgrid_rules._inverter_bank("how many batteries for a 600 watt inverter")
    assert offgrid_rules._inverter_bank("how many batteries do I need for my inverter") is None  # no watts said


def test_storing_gas_for_the_generator_stays_the_gasoline_rule():
    assert offgrid_rules.offgrid_rule(None, "how should I store gasoline for my generator").startswith(
        "Storing gasoline")


def test_the_power_answers_keep_their_safety_lines():
    said = lambda words: offgrid_rules.offgrid_rule(None, words)  # noqa: E731
    assert "off and cool" in said("why is my generator surging")
    assert "never leave the fuse out" in said("how do I wire a 12 volt light")
    assert "charge controller" in said("can I charge a car battery with a solar panel")
    assert "live in daylight" in said("what gauge wire from my solar panels to the charge controller")
