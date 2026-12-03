"""
tests.test_hundred_thirty_seventh_sweep
=========================================

The well, through a whole turn (a sweep, 2026-12-03): "what's my backup plan if the well pump dies?", "what do I do if
my well pump stops working?" and "how do I get water if the power is out?" went to the model. A pump down now is
core/home_trouble's urgent steps ("stops working" and "dies" too, never a plan for one); a backup plan and water in an
outage are core/fix_rules' (stored water first, a generator through a transfer switch, a hand pump).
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
