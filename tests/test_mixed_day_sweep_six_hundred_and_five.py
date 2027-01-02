"""
tests/test_mixed_day_sweep_six_hundred_and_five.py — mixed day sweep 605, kitchen care.

What it is: the fix from putting a day of kitchen care questions through whole turns. What it does: checks that rust
off cast iron reaches core/kitchen_making's rusty cast iron row and that storing knives gets core/equipment_rules' new
row, both through new routes, while keeping knives sharp and the dishwasher keep their own row and guns aren't read as knives. How: the
route list, kitchen_making.making_food and equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_rust_and_knife_storage_get_their_rows():
    said = "how do I get rust off cast iron"
    assert "making_food" in _routes(said)
    assert kitchen_making.making_food(None, said).startswith("Rusty cast iron")
    for said in ("what's the best way to store knives", "how should I store my knives"):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith("Storing kitchen knives"), said


def test_sharp_knives_and_guns_keep_their_own_answers():
    for said in ("how do I keep my knives sharp", "can I put my knives in the dishwasher"):
        assert equipment_rules.equipment_rule(None, said).startswith("Keeping knives sharp"), said
    said = "where should I store my guns"
    assert "equipment_rule" not in _routes(said)
    assert not (equipment_rules.equipment_rule(None, said) or "").startswith("Storing kitchen knives")
