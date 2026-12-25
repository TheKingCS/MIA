"""
tests/test_mixed_day_sweep_four_hundred.py — mixed day sweep 400, the orchard in late winter.

What it is: the fixes from putting late-winter orchard work through whole turns. What it does: checks that collecting
scion wood and keeping rabbits off young trees reach core/land_rules answers no route reached, and that cankers on a
fruit tree reach its new ORCHARD row, each of which went to the model. How: the route list and land_rules.land_rule.
"""

from core import assistant_turn, land_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_orchard_in_late_winter_reaches_its_rows():
    for said, start in (("when do I take scion wood", "Collecting scion wood"),
                        ("how do I protect trees from rabbits in winter", "Keeping rabbits and voles off young trees"),
                        ("my fruit tree has cankers", "Cankers on a fruit tree")):
        assert "land_rule" in _routes(said), said
        assert land_rules.land_rule(None, said).startswith(start), said
