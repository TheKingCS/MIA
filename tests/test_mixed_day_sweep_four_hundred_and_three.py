"""
tests/test_mixed_day_sweep_four_hundred_and_three.py — mixed day sweep 403, seed starting indoors.

What it is: the fixes from putting late-winter seed starting through whole turns. What it does: checks that grow light
hours and distance, damping off ("fell over and died") and watering seedlings reach core/crop_growing answers no route
reached, and that a heat mat, seed-starting soil, thinning and onions from seed reach its new SEEDLINGS_THREE rows,
each of which went to the model. How: the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_seed_starting_indoors_reaches_its_rows():
    for said, start in (("how long under grow lights", "Grow light hours"),
                        ("how close should the grow light be", "Grow lights: LED"),
                        ("my seedlings fell over and died", "Seedlings falling over at the soil line"),
                        ("do I need a heat mat", "A heat mat"),
                        ("what soil for seed starting", "Seed-starting soil"),
                        ("should I thin my seedlings", "Thinning seedlings"),
                        ("how often do I water seedlings", "Watering seedlings"),
                        ("can I start onions from seed", "Onions from seed")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said
