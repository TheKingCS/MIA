"""
tests/test_mixed_day_sweep_five_hundred_and_eight.py — mixed day sweep 508, tools and fasteners.

What it is: the fixes from putting a day of hand tool and fastener questions through whole turns. What it does:
checks that a wall anchor that won't hold and a nail that keeps bending reach core/house_fixes' new rows, and
cutting a 2x4 straight core/craft_rules' straight-cut row (widened); an anchor bolt in concrete, a boat's anchor and
a fingernail stay out. How: the route list, house_fixes.house_fix and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_anchors_nails_and_a_straight_cut_reach_their_rows():
    for said, start in (("the wall anchor won't hold", "A wall anchor that won't hold"),
                        ("the nail keeps bending", "Nails that keep bending")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    assert "craft_rule" in _routes("how do I cut a 2x4 straight")
    assert craft_rules.craft_rule(None, "how do I cut a 2x4 straight").startswith("A straight cut with a circular saw")


def test_other_anchors_and_fingernails_are_not_these_rows():
    for said in ("the anchor bolt spins in the concrete", "the boat anchor won't hold", "my fingernail is bending"):
        assert not (house_fixes.house_fix(None, said) or "").startswith(("A wall anchor", "Nails that")), said
