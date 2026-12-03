"""
tests.test_hundred_second_sweep
=================================

One appliance's battery and panels (2026-12-02): "how big a battery do I need for a fridge?" and "how many solar panels
to run a freezer?" went to the model, and "how many solar panels for a fridge?" was sized as the whole house's bill;
now a battery for the appliances named is core/homestead_estimates.appliance_battery's (a day and two sunless days, in
kWh and 12 V amp-hours, with the inverter it takes), and the panels are the essentials' sizing for that appliance.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, homestead_estimates, power_picture, solar_size


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def _battery(words, context=None):
    """battery_size's answer to his words."""
    return homestead_estimates.battery_size(context or E(), words)


def test_one_appliances_battery():
    """A day and two sunless days for the appliance named, its inverter's running watts and a compressor's start-up;
    days said are used; the essentials and the house keep their own sizing."""
    for words in ("how big a battery do I need for a fridge?", "how big a battery for a freezer?",
                  "what size battery to run a fridge?", "how many batteries to run a freezer for 2 days?",
                  "how big a battery for a cpap?"):
        assert _route(words) == ("battery_size", True), words
    fridge = _battery("how big a battery do I need for a fridge?")
    assert fridge.startswith("A typical refrigerator uses about 1.5 kWh a day. For a day: about 1.9 kWh of lithium "
                             "iron phosphate (154 Ah at 12 V) or 3.3 kWh of lead-acid (278 Ah); for 2 days without sun")
    assert "a pure sine inverter of about 1,000 W or more" in fridge
    assert 'like "my refrigerator draws 150 watts for 10 hours a day"' in fridge
    two = _battery("how many batteries to run a freezer for 2 days?")
    assert "For 2 days: about 2.4 kWh" in two and "for 2 days without sun" not in two
    cpap = _battery("how big a battery for a cpap?")
    assert "carry 40 W running, with some room to spare." in cpap and "pure sine" not in cpap
    both = _battery("how big a battery for a fridge and a freezer?")
    assert both.startswith("A typical refrigerator and a typical chest freezer use about 2.5 kWh a day")
    assert "carry 230 W running" in both
    for words in ("how much battery storage do I need?", "how many batteries do I need for my essentials?",
                  "how big a battery for the house and the fridge?"):
        assert _battery(words).startswith("For a typical homestead's essentials"), words


def test_one_appliances_battery_the_review_found():
    """Days in words, nights and a week; an inverter from the load; each appliance its own best-named kind; his own
    loads called his and the typical one typical; lights take "use"."""
    for words, days in (("how big a battery for a fridge for 3 nights", "For 3 days"),
                        ("how big a battery for a fridge for three days", "For 3 days"),
                        ("battery for a freezer for a week", "For 7 days")):
        assert days in _battery(words), words
    assert "a pure sine inverter of about 3,000 W or more" in _battery("how big a battery for a well pump")
    for words, start in (("how big a battery for a heat lamp", "A typical heat lamp uses about 6 kWh"),
                         ("how big a battery for a fish tank heater", "A typical fish tank heater uses about 1.2 kWh"),
                         ("how big a battery for a mini fridge", "A typical mini fridge uses about 0.6 kWh"),
                         ("how big a battery for an upright freezer", "A typical upright freezer uses about 1.2 kWh"),
                         ("how big a battery for the lights", "Typical lights use about 0.3 kWh")):
        assert _battery(words).startswith(start), words
    assert 'like "my lights draw 60 watts' in _battery("how big a battery for the lights")


def test_his_own_freezers(monkeypatch):
    """With his own shop and house freezers: the one named, his own called his, a typical fridge beside it."""
    monkeypatch.setattr(power_picture, "loads", lambda context: (
        [{"name": "shop freezer", "watts": 80, "hours": 12, "kwh_day": 0.96},
         {"name": "house freezer", "watts": 80, "hours": 12, "kwh_day": 0.96}], True))
    mine = E(config=object())
    assert _battery("how big a battery for the freezer in the shop", mine).startswith(
        "Your shop freezer uses about 0.96 kWh a day")
    assert _battery("how big a battery for the house freezer", mine).startswith("Your house freezer uses")
    mixed = _battery("how big a battery for the shop freezer and a fridge", mine)
    assert mixed.startswith("Your shop freezer and a typical refrigerator use")
    assert 'like "my refrigerator draws 150 watts' in mixed


def test_one_appliances_panels():
    """A fridge's panels are the fridge's, never the house's bill; a freezer's said these ways reach size_solar; his
    house with a fridge in it is still the house."""
    for words in ("how many solar panels do I need for a fridge?", "how many solar panels to run a freezer?",
                  "how much solar for a chest freezer?", "how many solar panels to run a refrigerator?"):
        assert _route(words) == ("size_solar", True), words
    assert solar_size.say(E(), "", "how many solar panels do I need for a fridge?").startswith(
        "From a typical refrigerator (1.5 kWh a day")
    assert solar_size.say(E(), "", "how many solar panels to run a freezer?").startswith(
        "From a typical chest freezer (0.96 kWh a day")
    for words in ("how much solar do I need for my house with a fridge", "how much solar do I need for my house and fridge"):
        assert solar_size.say(E(), "", words).startswith("How much power does the house use?"), words
