"""
tests/test_mixed_day_sweep_five_hundred_and_seven.py — mixed day sweep 507, dairy and fencing.

What it is: the fixes from putting a day of dairy questions (all already in code, ice cream left to the model) and
fencing questions through whole turns. What it does: checks that tightening a sagging fence and a sagging wire fence
reach core/shop_facts' sagging woven wire row (widened), while a wooden fence and a bare "the fence is sagging" stay
out of it. How: the route list and shop_facts.shop_rule.
"""

from core import assistant_turn, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_sagging_wire_fence_reaches_the_woven_wire_row():
    for said in ("how do I tighten a sagging fence", "my wire fence is sagging"):
        assert "shop_rule" in _routes(said), said
        assert shop_facts.shop_rule(said).startswith("Sagging woven wire"), said


def test_a_wooden_fence_and_a_bare_sag_are_not_this_row():
    for said in ("how do I tighten a sagging wooden fence", "the fence is sagging"):
        assert not (shop_facts.shop_rule(said) or "").startswith("Sagging woven wire"), said
