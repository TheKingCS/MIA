"""
tests/test_mixed_day_sweep_five_hundred_and_ten.py — mixed day sweep 510, seed starting.

What it is: the fixes from putting a day of seed starting questions through whole turns. What it does: checks that
testing old seeds (no "germination" said) reaches core/crop_growing's seed-testing row (widened), and how warm the
seed starting mix should be its heat-mat row (widened); how warm the house or the brooder should be stays out. How:
the route list and crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_seed_testing_and_mix_warmth_reach_their_rows():
    for said, start in (("how do I test old seeds", "Testing seed"),
                        ("how do I check old seeds", "Testing seed"),
                        ("how warm should the seed starting mix be", "A heat mat"),
                        ("what temperature do seeds need to germinate", "A heat mat")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_how_warm_the_house_or_brooder_is_not_the_heat_mat_row():
    for said in ("how warm should the house be", "how warm should the brooder be"):
        assert not (crop_growing.grow_rule(None, said) or "").startswith("A heat mat"), said
