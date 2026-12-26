"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_eight.py — mixed day sweep 428, maple sugaring.

What it is: the fixes from putting maple sugaring through whole turns. What it does: checks that the finishing
temperature (it got the sap-to-syrup ratio), other trees to tap and crystals in syrup reach core/woods_rules' answers
no route reached, and that pulling the taps reaches its new SUGARBUSH row, each of which went to the model; a stripped
thread tap stays out. How: the route list and woods_rules.woods_rule.
"""

from core import assistant_turn, woods_rules


def _route(said: str):
    """The first tool whose route takes these words."""
    return next((n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)), None)


def test_maple_sugaring_reaches_its_rows():
    for said, start in (("what temperature is maple syrup done", "Maple syrup is done at 7 F"),
                        ("can I tap a box elder", "Other trees to tap"),
                        ("my syrup has crystals in it", "Crystals in a jar of maple syrup"),
                        ("when do I pull the taps", "Pulling the taps")):
        assert _route(said) == "woods_rule", said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_a_stripped_tap_is_not_a_maple_spout():
    assert not (woods_rules.woods_rule(None, "how do I remove a stripped tap") or "").startswith("Pulling the taps")
