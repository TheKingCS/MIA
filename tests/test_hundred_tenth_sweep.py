"""
tests.test_hundred_tenth_sweep
================================

His own power and projects asked plainly, probed through a whole turn (tools/turn_probe, 2026-12-03): "how full is my
battery bank?", "how much solar did I make today?" and "what projects am I working on?" went to the model. Now the
bank's charge is a new read-only tool (battery_level: core/power_picture.say_battery_level), today's solar another
(solar_made: say_solar, the day's newest reading) and his projects list_projects', each by its route. A fresh review
kept "my battery" alone for this device's battery, "what am I working on" for core/activity_watch, power usage for the
energy log, and solar's route to solar's words.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, power_picture


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_his_power_and_projects_routed():
    """Each to its tool; this device's battery, "what am I working on", power usage and power made never these."""
    for words, name in (("how full is my battery bank?", "battery_level"), ("what's my battery bank at?", "battery_level"),
                        ("how charged are my batteries?", "battery_level"),
                        ("how much solar did I make today?", "solar_made"), ("how's my solar doing?", "solar_made"),
                        ("what projects am I working on?", "list_projects"), ("what are my projects?", "list_projects")):
        assert _route(words) == (name, False), words
    for words in ("how full is my battery?", "what's my battery at?", "how full is my phone battery?",
                  "what's my car battery at?", "what am I working on?", "what's my power usage today?",
                  "how much power did I make today?"):
        assert _route(words) is None, words


class _Energy:
    """A stand-in energy store: one source of a kind, its meters and readings."""

    def __init__(self, kind, meters):
        """`meters` maps a meter's name to its (iso timestamp, value, unit) readings."""
        self.kind, self.meters = kind, meters

    def all_energy_sources(self):
        """The one source."""
        return [E(source_type=self.kind, source_id="s1")]

    def energy_source_meter_names(self, source_id):
        """Its meters' names."""
        return list(self.meters)

    def energy_source_readings(self, source_id, meter):
        """A meter's readings."""
        return [E(timestamp=t, value=v, unit=u) for t, v, u in self.meters[meter]]


def test_todays_solar():
    """The day's newest reading of an inverter's running total, never added; a lifetime count skipped; a meter in kWh
    found past one that isn't; the 30 days' average after; none logged, how."""
    today = date(2026, 12, 3)
    running = E(energy=_Energy("Solar", {"kWh": [("2026-12-03T09:00", 2, "kWh"), ("2026-12-03T13:00", 5, "kWh"),
                                                 ("2026-12-03T17:00", 9, "kWh")]}))
    assert power_picture.solar_today(running, today) == 9
    lifetime = E(energy=_Energy("Solar", {"Production": [("2026-12-03T17:00", 12345, "kWh")]}))
    assert power_picture.solar_today(lifetime, today) is None
    two = E(energy=_Energy("Solar", {"Amps": [("2026-12-03T17:00", 30, "A")],
                                     "kWh produced": [("2026-12-03T17:00", 9, "kWh")]}))
    assert power_picture.solar_today(two, today) == 9
    assert power_picture.say_solar(running, today).startswith("Today: 9 kWh logged.")
    assert power_picture.say_solar(E(energy=_Energy("Solar", {"kWh": []})), today).startswith(
        "No solar readings logged yet, so I can't say what it made. In Power, under Energy Sources, add your array as "
        "a Solar source")


def test_the_banks_charge(monkeypatch):
    """Its newest logged charge, with the hours when its size is set; never "full" when none is logged."""
    import core.person_settings as person_settings

    monkeypatch.setattr(person_settings, "get", lambda context, key, default=None: 10 if key == "power.battery_kwh"
                        else default)
    bank = E(energy=_Energy("Battery Bank", {"SOC": [("2026-12-03T08:00", 60, "%")]}))
    said = power_picture.say_battery_level(bank)
    assert said.startswith("Your battery bank was at 60% (2026-12-03 08:00). That's about 6.0 kWh of your 10 kWh")
    none = power_picture.say_battery_level(E(energy=_Energy("Battery Bank", {"SOC": []})))
    assert none.startswith("No charge logged for your battery bank yet") and "Full" not in none
