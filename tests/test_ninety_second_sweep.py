"""
tests.test_ninety_second_sweep
================================

A power sweep (2026-12-02): "how many watts does a cpap use?", a space heater's cost to run, "how long will a 100ah
battery run a fridge?", "how big a battery bank for a cabin?" and "how many batteries do I need for solar?" each
went to the model; now a common appliance not among his loads has its typical draw (core/power_picture.COMMON), a
battery's runtime takes an appliance's average draw when no watts are said (core/power_sums.battery_run), and the
battery bank's questions reach battery_size. A typical fridge and chest freezer now cycle (1.5 and 0.96 kWh a day),
as Energy Star's figures have them, where they had run all 24 hours.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, power_picture, power_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_common_appliances_at_their_typical_draw():
    """A CPAP, a space heater and a heat lamp by the common table, each routed to load_cost; his car never."""
    assert power_picture.common_named("how many watts does a cpap use?")["watts"] == 40
    assert power_picture.common_named("how much does it cost to run a space heater?")["watts"] == 1500
    for words in ("how many watts does a cpap use?", "how much does it cost to run a space heater?",
                  "how much does a heat lamp cost to run?"):
        assert _route(words) == ("load_cost", True), words
    assert power_picture.common_named("how much does it cost to run my car?") is None


def test_a_battery_runs_an_appliance_and_the_banks_size():
    """A 100 Ah battery runs a typical fridge at its day's average (1.5 kWh, about 62 W): about 15.7 hours; a 50 W
    light as before; the battery bank's questions reach battery_size."""
    fridge = power_sums.battery_run(E(), "how long will a 100ah battery run a fridge?")
    assert "for the refrigerator at its average of about 62 W (1.5 kWh a day, a typical one)" in fridge
    assert "about 15.7 hours" in fridge
    assert "about 19.4 hours for 50 W" in power_sums.battery_run(E(), "how long will a 100ah battery run a 50 watt light?")
    for words, route in (("how long will a 100ah battery run a fridge?", "battery_run"),
                         ("how long will a 200 ah battery bank run my chest freezer?", "battery_run"),
                         ("how big a battery bank for a cabin?", "battery_size"),
                         ("how many batteries do I need for solar?", "battery_size")):
        assert _route(words) == (route, True), words
    rows = {n: w * h / 1000 for n, w, h in power_picture.TYPICAL}
    assert rows["refrigerator"] == 1.5 and rows["chest freezer"] == 0.96
