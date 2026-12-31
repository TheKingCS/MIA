"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_three.py — mixed day sweep 563, seed starting.

What it is: the fixes from putting a day of seed starting questions through whole turns. What it does: checks that
a heat mat, seed-starting mix and seeds that aren't sprouting reach core/crop_growing's older rows (the last widened),
and that bean sprouts in the kitchen never get the seed answer. How: the route list and grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_seed_questions_reach_their_rows():
    for said, start in (("how do I use a heat mat", "A heat mat"),
                        ("why aren't my seeds sprouting", "Seeds that didn't come up"),
                        ("what is seed starting mix", "Seed-starting mix")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_kitchen_sprouts_are_not_the_seed_answer():
    said = "why aren't my mung bean sprouts crunchy"
    assert not (crop_growing.grow_rule(None, said) or "").startswith("Seeds that didn't come up")
