"""
tests/test_mixed_day_sweep_five_hundred_and_forty_eight.py — mixed day sweep 548, compost.

What it is: the fixes from putting a day of compost questions through whole turns. What it does: checks that weeds
gone to seed and wood ash in compost reach core/crop_growing's new rows (and ash tree leaves don't get the wood ash
answer), and chicken manure, meat, horse manure for the garden and the browns-to-greens ratio its older rows (the
manure row widened). How: the route list and grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_compost_questions_reach_their_rows():
    for said, start in (("can I compost chicken manure", "Composting manure"),
                        ("can I put meat in compost", "Meat, bones, fish"),
                        ("is horse manure good for the garden", "Composting manure"),
                        ("can I compost weeds with seeds", "Weeds with seed heads"),
                        ("what is the brown to green ratio", "Greens to browns"),
                        ("can I compost wood ash", "Wood ash in compost")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_ash_tree_leaves_are_not_wood_ash():
    assert not (crop_growing.grow_rule(None, "can I compost ash leaves") or "").startswith("Wood ash in compost")
