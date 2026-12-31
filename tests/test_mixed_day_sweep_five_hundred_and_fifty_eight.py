"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_eight.py — mixed day sweep 558, soil.

What it is: the fixes from putting a day of soil questions through whole turns. What it does: checks that starting a
garden from scratch, a raised bed's soil and how much lime (never lime juice) reach core/crop_growing's older rows,
widened. How: the route list and grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soil_questions_reach_their_rows():
    for said, start in (("how do I start a garden from scratch", "Starting a garden: pick"),
                        ("what soil should I put in a raised bed", "Filling a raised bed"),
                        ("how much lime should I add", "Raising soil pH")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_lime_juice_is_not_the_soil():
    assert not (crop_growing.grow_rule(None, "how much lime juice for a margarita") or "").startswith("Raising soil")
