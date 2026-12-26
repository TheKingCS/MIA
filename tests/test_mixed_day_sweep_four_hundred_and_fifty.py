"""
tests/test_mixed_day_sweep_four_hundred_and_fifty.py — mixed day sweep 450, seed starting indoors.

What it is: the fixes from putting a seed-starting day through whole turns. What it does: checks that a heat mat for
peppers and the mix for seed starting reach core/crop_growing's answers (no route reached them), and how long pepper
seeds take to germinate the peppers-won't-germinate row (widened). How: the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_seed_starting_reaches_its_rows():
    for said, start in (("do I need a heat mat for peppers", "A heat mat"),
                        ("what potting mix for seed starting", "Seed-starting soil"),
                        ("how long do pepper seeds take to germinate", "Peppers are slow and want heat")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said
