"""
tests/test_mixed_day_sweep_five_hundred_and_fifteen.py — mixed day sweep 515, lawn equipment.

What it is: the fixes from putting a day of mower and trimmer questions through whole turns. What it does: checks
that a mower cutting uneven reaches core/equipment_rules' uncut-strips row (widened), and a mower belt that came off
or keeps slipping a new belt row; a truck's or a dryer's belt stays out. How: the route list and
equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_mower_questions_reach_their_rows():
    for said, start in (("the mower is cutting uneven", "A mower leaving strips"),
                        ("the mower belt came off", "A mower belt off"),
                        ("the mower belt keeps slipping", "A mower belt off"),
                        ("how do I put the belt back on the riding mower", "A mower belt off")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_a_truck_or_dryer_belt_is_not_the_mower_belt_row():
    for said in ("the truck belt came off", "the dryer belt broke"):
        assert not (equipment_rules.equipment_rule(None, said) or "").startswith("A mower belt"), said
