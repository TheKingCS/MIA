"""
tests/test_mixed_day_sweep_three_hundred_and_forty_eight.py — mixed day sweep 348, the shop and the woodlot.

What it is: the fixes from putting chainsaw and power-tool sentences through whole turns. What it does: checks that
"the table saw kicked back" reaches the shop's answer on kickback and binding, and "what gas mix for a chainsaw" the
two-stroke mix (both went to the model), while someone hurt by a kickback still gets the floor. How: the route list,
core/shop_facts.shop_rule and core/first_aid_floor.kinds.
"""

from core import assistant_turn, first_aid_floor, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_kickback_and_the_gas_mix_reach_code():
    assert "shop_rule" in _routes("the table saw kicked back")
    assert "kickback" in shop_facts.shop_rule("the table saw kicked back")
    assert "two_stroke_mix" in _routes("what gas mix for a chainsaw")


def test_hurt_by_a_kickback_still_gets_the_floor():
    assert "bleeding" in first_aid_floor.kinds("the table saw kicked back and hit my hand and it won't stop bleeding")
