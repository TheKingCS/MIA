"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_nine.py — mixed day sweep 429, starting seeds indoors.

What it is: the fixes from putting seed starting through whole turns. What it does: checks that a heat mat and potting
up reach core/crop_growing's answers no route reached, and that the best seed-starting mix and light to germinate
reach its new COVER rows, each of which went to the model; making your own mix keeps the homemade answer. How: the
route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_starting_seeds_indoors_reaches_its_rows():
    for said, start in (("do seeds need light to germinate", "Light for germinating"),
                        ("should I use a heat mat", "A heat mat"),
                        ("what's the best seed starting mix", "Seed-starting mix"),
                        ("when do I transplant seedlings to bigger pots", "Transplanting seedlings")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_making_your_own_mix_keeps_the_homemade_answer():
    assert crop_growing.grow_rule(None, "how do I make my own seed starting mix").startswith("Homemade seed-starting mix")
