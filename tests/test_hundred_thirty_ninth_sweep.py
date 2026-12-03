"""
tests.test_hundred_thirty_ninth_sweep
=======================================

The day's power and the water tank, through a whole turn (a sweep, 2026-12-03): "how much power am I using today?",
"is my water tank full?" and "the cistern is at 800 gallons" went to the model. Now the day's power is his loads'
(core/power_picture.use_today, with today's solar when logged), a tank's level asked is its last reading and the days
it carries (core/water_budget.tank_said, the model's with none logged), and a level said is kept (log_water_level,
never a fuel or septic tank). Its review: a tank's size is never its level, and a question about someone needs a
verb after its subject.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, power_picture, water_budget


def test_the_days_power(monkeypatch):
    """His loads' kWh a day and the biggest three; no loads, the ask."""
    rows = [{"name": "well pump", "kwh_day": 1.0}, {"name": "freezer", "kwh_day": 0.96}, {"name": "lights", "kwh_day": 0.5},
            {"name": "fridge", "kwh_day": 1.5}]
    monkeypatch.setattr(power_picture, "loads", lambda context: (rows, True))
    monkeypatch.setattr(power_picture, "solar_today", lambda context, today: 4.2)
    said = power_picture.use_today(E())
    assert said.startswith("From your loads, about 4.0 kWh a day; the biggest: fridge 1.5; well pump 1.0; freezer 1.0.")
    assert "Your solar has made 4.2 kWh so far today." in said
    assert assistant_turn._POWER_TODAY.match("how much power am I using today?")


def test_the_tanks_level(monkeypatch):
    """Its last reading and the days it carries; none logged, the model's."""
    monkeypatch.setattr(water_budget, "stored", lambda context: [{"tank": "cistern", "gallons": 800.0, "on": "2026-12-03"}])
    monkeypatch.setattr(water_budget, "uses", lambda context: [{"use": "the house", "gal_day": 80.0}])
    assert water_budget.tank_said(E()).startswith("The cistern was at 800 gallons on 2026-12-03. That carries everything "
                                                  "about 10 days with no rain.")
    monkeypatch.setattr(water_budget, "stored", lambda context: [])
    assert water_budget.tank_said(E()) is None
    for said in ("is my water tank full?", "how full is the cistern?", "what's my tank level?"):
        assert assistant_turn._TANK_FULL.match(said), said


def test_a_level_said():
    """The cistern or a barrel's gallons are kept; a fuel or septic tank never is."""
    ran = []
    context = E(assistant_actions=E(_actions={"log_water_level": 1}, execute=lambda c, n, a: ran.append((n, a)) or "ok"))
    assert assistant_turn._told_reply(context, "the cistern is at 800 gallons") == "ok"
    assert ran == [("log_water_level", {"tank": "cistern", "gallons": 800.0})]
    assert assistant_turn._told_reply(context, "the septic tank has 900 gallons") is None


def test_the_nineteenth_reviews_cases():
    """Any subject needs a verb after it to be a question ("Did Christmas shopping" is done); a tank's size is never
    its level (a fresh review of a2653731 and 737ece8e)."""
    from core import did_it

    for said in ("Did Christmas shopping", "did the mail today", "did the customer orders"):
        assert did_it.activities(said)[0], said
    for said in ("did my wife buy milk", "did Sarah buy eggs", "did mom call"):
        assert did_it.activities(said) == ([], False), said
    assert not assistant_turn._TANK_SAID.match("the cistern is 1500 gallons")
    assert assistant_turn._TANK_SAID.match("the tank is down to 200 gallons")
