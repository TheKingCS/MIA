"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_eight.py — mixed day sweep 588, a garden.

What it is: the fix from putting a day of garden questions through whole turns. What it does: checks that "how do I
make my soil better" (or richer) and "how do I improve my soil" reach core/crop_growing's older healthy soil row
(widened) through a new grow_rule route. How: the route list and grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_better_soil_gets_the_healthy_soil_row():
    for said in ("how do I make my soil better", "how do I improve my soil", "how can I make my garden soil richer"):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith("Building healthy soil"), said
