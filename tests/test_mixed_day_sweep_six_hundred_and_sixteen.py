"""
tests/test_mixed_day_sweep_six_hundred_and_sixteen.py — mixed day sweep 616, chainsaws and small engines.

What it is: the fix from putting a day of chainsaw, trimmer and mower questions through whole turns. What it does:
checks that a flooded chainsaw gets core/equipment_rules' flooded engine row and "change the string on a weed eater"
its restringing row (widened), through a new route, while a mower's oil keeps its own row and a flooded basement is
never a small engine. How: the route list and equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_flooded_saw_and_trimmer_string_get_their_rows():
    for said, start in (("how do I start a flooded chainsaw", "A flooded small engine"),
                        ("how do I change the string on a weed eater", "Restringing a string trimmer")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_mower_oil_keeps_its_row_and_a_flooded_basement_is_no_engine():
    assert equipment_rules.equipment_rule(None, "how do I change the oil in my mower").startswith("Changing oil")
    assert not equipment_rules.equipment_rule(None, "my basement flooded")
