"""
tests/test_mixed_day_sweep_four_hundred_and_one.py — mixed day sweep 401, maple sugaring.

What it is: the fixes from putting a sugaring season through whole turns. What it does: checks that the taps a tree
takes, the tap hole, drinking sap and when syrup is done (it got the tapping
answer) reach core/woods_rules' new SUGARBUSH rows, each of which went to the model or another answer. How: the route
list and woods_rules.woods_rule.
"""

from core import assistant_turn, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_maple_sugaring_reaches_its_rows():
    for said, start in (("how many taps can a tree have", "Taps on a maple"),
                        ("how deep do I drill a tap hole", "Drilling a tap hole"),
                        ("can I drink maple sap", "Drinking maple sap"),
                        ("when is maple syrup done", "Maple syrup is done at 7 F")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said
