"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_six.py — mixed day sweep 376, a power and water outage.

What it is: the fixes from putting an outage through whole turns. What it does: checks that what to do when the power goes out
reaches the answer core/offgrid_rules had (no route reached it), and that flushing with no water, water to store,
unplugging during the outage, reporting it and keeping a phone charged reach new offgrid rows (each went to the model,
or unplugging got standby power's answer), while a phone that won't charge is left alone and "the power is out" stays
the model's for its outage clock (sweeps 21, 45, 129). How: the route list
and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_outage_questions_reach_their_rows():
    for said, start in (("what do I do when the power goes out", "The power's out"),
                        ("how do I flush the toilet with no water", "Flushing with no water"),
                        ("how much water do I need stored", "Emergency water"),
                        ("should I unplug things during the outage", "During an outage, unplug"),
                        ("how do I report a power outage", "Reporting a power outage"),
                        ("how do I keep my phone charged", "Keeping a phone charged")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said


def test_a_phone_that_wont_charge_is_not_the_outages():
    assert offgrid_rules.offgrid_rule(None, "my phone isn't charging") is None


def test_the_power_going_out_stays_the_models():
    assert "offgrid_rule" not in _routes("the power is out")
