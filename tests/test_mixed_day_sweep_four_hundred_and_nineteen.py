"""
tests/test_mixed_day_sweep_four_hundred_and_nineteen.py — mixed day sweep 419, a winter outage.

What it is: the fixes from putting a winter power outage through whole turns. What it does: checks that a gas stove
for heat reaches core/fix_rules' answer no route reached, and that a propane heater indoors and the power coming back
reach its new OUTAGE rows, each of which went to the model; a greenhouse's heater and a gas smell stay out of the
heater's row. How: the route list and fix_rules.fix_rule.
"""

from core import assistant_turn, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_winter_outage_reaches_its_rows():
    for said, start in (("can I use my gas stove for heat", "No: never heat a house with a gas stove"),
                        ("can I use a propane heater indoors", "A propane heater indoors"),
                        ("what should I do when the power comes back", "When the power comes back")):
        assert "fix_rule" in _routes(said), said
        assert fix_rules.fix_rule(None, said).startswith(start), said


def test_a_greenhouse_heater_and_a_gas_smell_are_not_the_indoor_heaters():
    for said in ("can I use a propane heater in the greenhouse", "I smell gas when the propane heater is on inside"):
        assert not (fix_rules.fix_rule(None, said) or "").startswith("A propane heater indoors"), said
