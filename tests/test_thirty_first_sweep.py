"""
tests.test_thirty_first_sweep
===============================

A sweep of power and maple (2026-12-01): "how many watts does my well pump use?" to the load's answer (its watts and
cost), "how many gallons of sap for a gallon of syrup?" to the maple answer, and the hours a generator takes to
charge his battery bank (core/power_picture.charge_time). Placeholder figures only.
"""

from __future__ import annotations

from core import assistant_turn, power_picture


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_the_routes_and_what_they_leave():
    for words, name in (("how many watts does my well pump use?", "load_cost"),
                        ("how much power does the chest freezer use?", "load_cost"),
                        ("how many gallons of sap for a gallon of syrup?", "maple_syrup"),
                        ("how long will it take my generator to charge my batteries?", "battery_charge_time"),
                        ("how long will my batteries last?", "battery_hours")):
        assert _route(words) == name, words
    for words in ("how long does it take to charge my phone battery?", "how long does it take to charge my car battery?"):
        assert _route(words) != "battery_charge_time", words


def test_the_charge_from_the_bank_its_charge_and_the_charger():
    said = power_picture.charge_time(None, "how long will it take my generator to charge my 10 kWh batteries from 30% "
                                           "with a 40 amp charger on a 48 volt bank?")
    assert said.startswith("Putting back 7.0 kWh (30% to full on a 10 kWh bank) at 1,920 W in: about 4.3 hours")
    assert power_picture.charge_time(None, "how long to charge my 10 kWh battery?").startswith(
        "A 10 kWh bank from 0% needs 10.0 kWh put back. How much does the charger put in?")
    assert power_picture.charge_time(None, "how long to charge my batteries?").startswith("How big is the battery bank?")
