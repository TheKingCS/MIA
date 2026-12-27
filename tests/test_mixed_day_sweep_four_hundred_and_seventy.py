"""
tests/test_mixed_day_sweep_four_hundred_and_seventy.py — mixed day sweep 470, seed starting.

What it is: the fixes from putting a seed-starting day through whole turns. What it does: checks that "what's damping off"
reaches the garden trouble answer (its route took only "what is") and soil for seeds its seed-starting mix row (widened; the
potting mix row leaves seeds to it), while houseplants and succulents still get the potting mix answer. How: the
route list, garden_trouble.trouble and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing
from core.garden_trouble import trouble


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_damping_off_and_soil_for_seeds_reach_their_rows():
    said = "what's damping off"
    assert _routes(said)[0] == "garden_trouble"
    assert trouble(said).startswith("Seedlings falling over")
    said = "what soil should I use for seeds"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("Seed-starting mix")


def test_houseplants_and_succulents_still_get_potting_mix():
    for said in ("what soil should I use for my houseplants", "what potting mix for succulents"):
        assert crop_growing.grow_rule(None, said).startswith("Potting mix"), said
