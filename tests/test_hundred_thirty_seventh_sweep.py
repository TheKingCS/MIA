"""
tests.test_hundred_thirty_seventh_sweep
=========================================

The well, through a whole turn (a sweep, 2026-12-03): "what's my backup plan if the well pump dies?", "what do I do if
my well pump stops working?" and "how do I get water if the power is out?" went to the model. A pump down now is
core/home_trouble's urgent steps ("stops working" and "dies" too, never a plan for one); a backup plan and water in an
outage are core/fix_rules' (stored water first, a generator through a transfer switch, a hand pump). Its review:
an urgent message with "plan" in it stays urgent; propane's refills, gallons and LP tanks; "did the barn roof".
"""

from __future__ import annotations

from core import fix_rules, home_trouble


def test_a_pump_down_now_is_the_urgent_steps():
    """Stops working or dies: fill what you can first."""
    for said in ("what do I do if my well pump stops working?", "the well pump dies every time it rains"):
        assert (home_trouble.reply(said) or "").startswith("First, fill what you can"), said
    assert home_trouble.reply("what's my backup plan if the well pump dies?") is None


def test_a_plan_and_water_in_an_outage():
    """The backup in order, never the urgent steps."""
    for said in ("what's my backup plan if the well pump dies?", "how do I get water if the power is out?"):
        assert fix_rules.fix_rule(None, said).startswith("A backup for the well, in order"), said


def test_the_seventeenth_reviews_cases():
    """An urgent well message with "plan" in it is still urgent; a refill, gallons and an "LP tank"; statements with
    a noun after the subject, and "did UPS come" (a fresh review of 9c44a8c4, 282a0b23 and f1480a14)."""
    from datetime import datetime
    from types import SimpleNamespace as E

    from core import did_it, winter_house

    for said in ("the well pump died, what's the plan", "my well pump died and I have no backup"):
        assert (home_trouble.reply(said) or "").startswith("First, fill what you can"), said

    def tank(name, kind, readings, unit="%"):
        """A propane source with these readings."""
        source = E(source_id="p", name=name, source_type=kind)
        found = [E(timestamp=at, value=v, unit=unit) for at, v in readings]
        return E(energy=E(all_energy_sources=lambda: [source], energy_source_meter_names=lambda s: ["Level"],
                          energy_source_readings=lambda s, m: found))

    now = datetime(2026, 12, 3)
    refilled = winter_house.propane_order(tank("Propane", "Propane", [("2026-11-01", 90), ("2026-11-15", 40),
                                                                      ("2026-11-30", 85)]), "", now)
    assert refilled.startswith("Your propane read 85% on Nov 30. Order when it reaches about 20%")
    slow = winter_house.propane_order(tank("Propane", "Propane", [("2026-11-15", 90), ("2026-11-30", 85)]), "", now)
    assert "Jun 13, 2027" in slow
    assert winter_house.propane_order(tank("Propane", "Propane", [("2026-11-15", 300), ("2026-11-30", 250)], "gal"),
                                      "", now) is None
    assert "about Dec 19" in winter_house.propane_order(tank("LP tank", "Other", [("2026-11-20", 60),
                                                                                  ("2026-12-01", 45)]), "", now)
    for said in ("did the fence posts today", "did the barn roof"):
        assert did_it.activities(said)[0], said
    assert did_it.activities("did UPS come") == ([], False)
