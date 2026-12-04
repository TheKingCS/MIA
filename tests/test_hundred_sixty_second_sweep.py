"""
tests.test_hundred_sixty_second_sweep
=======================================

"How long can I go off grid?" (a whole-turn sweep, 2026-12-04: it went to the model) is core/offgrid_runway: the
days his battery, his stored water and his propane each carry him, from what he has logged, the first to run out
named, and each part with nothing logged said as not counted with how to add it; never a guessed figure.
"""

from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace as E

from core import offgrid_runway, water_budget, winter_house


def test_the_words():
    """His ways of asking; "how long can I go to the store?" isn't this."""
    for said in ("how long can I go off grid?", "how many days could we last without power?",
                 "how long would we last if the power went out?", "how off-grid am I?"):
        assert offgrid_runway.ASK.match(said), said
    for said in ("how long can I go to the store?", "how do I go off grid?", "how long is the grid down?"):
        assert not offgrid_runway.ASK.match(said), said


def test_each_store_s_days_and_the_first_to_run_out(monkeypatch):
    """Power, water and propane each said with what it's worked from; the shortest named; nothing invented."""
    monkeypatch.setattr(offgrid_runway, "power_days", lambda c, t=None: {
        "days": 1.5, "kwh": 10, "pct": 60, "need": 6, "solar": 2, "typical": False, "read": True})
    monkeypatch.setattr(offgrid_runway, "water_days", lambda c: {"days": 18.0, "gallons": 900, "a_day": 50})
    monkeypatch.setattr(offgrid_runway, "propane_days", lambda c: {"days": 40.0, "pct": 60, "per_day": 1.5})
    said = offgrid_runway.say(E())
    assert said.startswith("Off grid, from what you've logged: power about 1.5 days (10 kWh at 60%, 6 kWh a day of "
                           "your essentials, less 2 kWh of sun)")
    assert "water about 18 days (900 gallons stored" in said and "propane about 40 days to empty" in said
    assert "Power runs out first, in about 2 days." in said and "Not counted" not in said


def test_a_part_not_logged_is_said_with_how(monkeypatch):
    """No battery size and no propane readings: water alone, the other two said as not counted with how to add
    them; with nothing at all, how to start."""
    monkeypatch.setattr(offgrid_runway, "power_days", lambda c, t=None: None)
    monkeypatch.setattr(offgrid_runway, "water_days", lambda c: {"days": 18.0, "gallons": 900, "a_day": 50})
    monkeypatch.setattr(offgrid_runway, "propane_days", lambda c: None)
    said = offgrid_runway.say(E())
    assert "water about 18 days" in said and "runs out first" not in said
    assert "Not counted: power (tell me your battery's size" in said and "propane (tell me the tank's percent" in said
    monkeypatch.setattr(offgrid_runway, "water_days", lambda c: None)
    assert offgrid_runway.say(E()).startswith("I can't say yet: nothing I'd count is logged. Tell me for power,")


def test_water_and_propane_from_his_records(monkeypatch):
    """Water: the tanks' gallons over every use a day; propane: the fall since the last refill, to empty; one
    propane reading isn't enough."""
    monkeypatch.setattr(water_budget, "stored", lambda c: [{"tank": "cistern", "gallons": 900, "on": "Dec 1"}])
    monkeypatch.setattr(water_budget, "uses", lambda c: [{"use": "the house", "gal_day": 40, "how": ""},
                                                          {"use": "the garden", "gal_day": 20, "how": ""}])
    assert offgrid_runway.water_days(E()) == {"days": 15.0, "gallons": 900, "a_day": 60}
    readings = [(datetime(2026, 11, 1), 40.0), (datetime(2026, 11, 10), 90.0), (datetime(2026, 11, 20), 70.0),
                (datetime(2026, 11, 30), 50.0)]  # a refill on Nov 10, then 2% a day
    monkeypatch.setattr(winter_house, "_percent_readings", lambda c: readings)
    found = offgrid_runway.propane_days(E())
    assert round(found["per_day"], 1) == 2.0 and round(found["days"]) == 25
    monkeypatch.setattr(winter_house, "_percent_readings", lambda c: readings[-1:])
    assert offgrid_runway.propane_days(E()) is None
