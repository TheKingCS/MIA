"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_seven.py — mixed day sweep 527, hand tools.

What it is: the fixes from putting a day of hand and garden tool questions through whole turns. What it does: checks
that oiling garden tools reaches core/equipment_rules' winter tools row (widened), a rusty wheelbarrow its older row,
fixing a hose leak core/shop_facts' older hose row, and cleaning rusty tools core/house_fixes' rust row (widened); a
radiator hose stays out of the garden hose route. How: the route list and each module's answer.
"""

from core import assistant_turn, equipment_rules, house_fixes, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_hand_tool_questions_reach_their_rows():
    for said, start in (("how do I oil garden tools", "Putting garden tools away for winter"),
                        ("the wheelbarrow is rusty", "A rusty wheelbarrow")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said
    assert "shop_rule" in _routes("how do I fix a hose leak")
    assert shop_facts.shop_rule("how do I fix a hose leak").startswith("A leaking garden hose")
    assert "house_fix" in _routes("how do I clean rusty tools")
    assert house_fixes.house_fix(None, "how do I clean rusty tools").startswith("Rust off tools")


def test_a_radiator_hose_is_not_the_garden_hose_route():
    hose = next(p for n, p, *_ in assistant_turn._OWN_TOOLS if n == "shop_rule" and "that leaks" in p.pattern)
    assert not hose.search("how do I fix the radiator hose")
