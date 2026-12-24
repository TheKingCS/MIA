"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_nine.py — mixed day sweep 389, sharpening day in the shop.

What it is: the fixes from putting a day of sharpening and tool care through whole turns. What it does: checks that a
plane iron's angle reaches core/equipment_rules' answer no route reached, and that honing a knife, cleaning saw blades
and waxing a table saw top reach new TOOLCARE rows, each of which went to the model. How: the route list and
equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_sharpening_day_reaches_its_rows():
    for said, start in (("what angle should I sharpen a plane iron", "Sharpening a plane iron"),
                        ("how do I hone a knife", "Honing a knife"),
                        ("how do I clean saw blades", "Cleaning saw blades"),
                        ("how do I wax a table saw top", "Waxing a table saw top")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said
