"""
tests.test_ninety_second_sweep
================================

A power sweep (2026-12-02): "how many watts does a cpap use?", a space heater's cost to run, "how long will a 100ah
battery run a fridge?", "how big a battery bank for a cabin?" and "how many batteries do I need for solar?" each
went to the model; now a common appliance not among his loads has its typical draw (core/power_picture.COMMON), a
battery's runtime takes an appliance's average draw when no watts are said (core/power_sums.battery_run), and the
battery bank's questions reach battery_size. A typical fridge and chest freezer now cycle (1.5 and 0.96 kWh a day),
as Energy Star's figures have them, where they had run all 24 hours. And its fresh review's cases: a space heater
at its running watts, appliances summed, "a lamp" the lights, a camper's battery never the homestead's.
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
    """A 100 Ah battery runs a typical fridge at its day's average (1.5 kWh, about 62 W): about 15.6 hours; a 50 W
    light as before; the house's battery bank questions reach battery_size."""
    fridge = power_sums.battery_run(E(), "how long will a 100ah battery run a fridge?")
    assert "for the refrigerator at its average of about 62 W (1.5 kWh a day, a typical one;" in fridge
    assert "about 15.6 hours" in fridge
    assert "about 19.4 hours for 50 W" in power_sums.battery_run(E(), "how long will a 100ah battery run a 50 watt light?")
    for words, route in (("how long will a 100ah battery run a fridge?", "battery_run"),
                         ("how long will a 200 ah battery bank run my chest freezer?", "battery_run"),
                         ("how big a battery bank for my house?", "battery_size"),
                         ("how many batteries do I need for solar?", "battery_size")):
        assert _route(words) == (route, True), words
    rows = {n: w * h / 1000 for n, w, h in power_picture.TYPICAL}
    assert rows["refrigerator"] == 1.5 and rows["chest freezer"] == 0.96


def test_the_review_of_the_power_round():
    """The fresh review's cases (2026-12-02): a space heater runs at its 1,500 W, never a day's average (0.6 hours, and
    the current a 12 V battery can't give said); a fridge and a freezer together; a fridge beside a 50 watt light; a
    CPAP's nights; "a lamp" is the lights, never the heat lamp; a fish tank heater and a hot water tank heater their
    own; amps said; a fridge's hours never cut; a camper's battery never the homestead's essentials."""
    heater = power_sums.battery_run(E(), "how long will a 100ah battery run a space heater?")
    assert "about 0.6 hours for the space heater at its 1500 W while it runs" in heater
    assert "pulls about 139 A from a 12 V bank" in heater and "days at its" not in heater
    both = power_sums.battery_run(E(), "how long will a 100ah battery run a fridge and a freezer?")
    assert "about 9.5 hours for the refrigerator" in both and "and the chest freezer" in both
    beside = power_sums.battery_run(E(), "how long will a 100ah battery run a fridge and a 50 watt light?")
    assert "about 8.6 hours for the refrigerator" in beside and beside.count("and 50 W") == 1
    assert "about 3.0 days at its 8 hours a day" in power_sums.battery_run(E(), "how long will a 100ah battery run a "
                                                                               "cpap?")
    assert power_picture.common_named("how much does it cost to run a lamp?")["name"] == "lights"
    assert power_picture.common_named("how many watts does a fish tank heater use?")["watts"] == 100
    assert power_picture.common_named("how much does it cost to run my hot water tank heater?")["watts"] == 4500
    assert "about 12.5 A while it runs" in power_picture.say_load_cost(E(), "how many amps does a space heater draw?")
    assert power_picture.cycles("refrigerator") and not power_picture.cycles("space heater")
    assert _route("how big a battery bank for a camper?") is None
    assert _route("how big a battery bank for my house?") == ("battery_size", True)
