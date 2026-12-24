"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_two.py — mixed day sweep 372, the garden in winter.

What it is: the fixes from putting winter garden planning through whole turns. What it does: checks that covering the
strawberries for winter reaches the winterizing answer core/crop_growing had (no route reached it), and that garlic
kept from freezing or mulched reaches a new crop_growing row (each went to the model), while planting depth and growing
garlic keep their own rows. How: the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_strawberries_and_garlic_in_winter_reach_their_rows():
    for said, start in (("should I cover the strawberries for winter", "Winterizing strawberries"),
                        ("how do I keep the garlic from freezing", "Garlic in winter"),
                        ("do I need to mulch my garlic", "Garlic in winter"),
                        ("will the garlic freeze", "Garlic in winter")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_planting_garlic_keeps_its_rows():
    assert crop_growing.grow_rule(None, "how do I grow garlic").startswith("Growing garlic")
    assert not crop_growing.grow_rule(None, "how deep do I plant garlic").startswith("Garlic in winter")
