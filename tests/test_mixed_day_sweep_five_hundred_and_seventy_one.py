"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_one.py — mixed day sweep 571, garden pests.

What it is: the fixes from putting a day of garden pest questions through whole turns. What it does: checks that
"what is neem oil" and "what eats my tomato leaves overnight" get past core/garden_trouble's asking gate (widened)
to its older neem and hornworm rows, and that neem for the skin is never the garden's. How: the route list and
trouble.
"""

from core import assistant_turn, garden_trouble


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_neem_and_hornworms_reach_their_rows():
    for said, start in (("what is neem oil", "A neem oil spray"),
                        ("what eats my tomato leaves overnight", "Big bites gone from tomato leaves")):
        assert "garden_trouble" in _routes(said), said
        assert garden_trouble.trouble(said).startswith(start), said


def test_neem_for_the_skin_is_not_routed_to_the_garden():
    assert "garden_trouble" not in _routes("is neem oil good for my skin")
