"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_seven.py — mixed day sweep 577, compost.

What it is: the fixes from putting a day of compost questions through whole turns. What it does: checks that worm
compost, coffee grounds, chicken manure and a dog's poop reach core/crop_growing's older rows (the manure row now
skipping a pet's, so the pet waste row answers), that using finished compost and a pile too wet get their new rows,
and that compost tea never gets the new using-compost row. How: the route list and grow_rule.
"""

from core import assistant_turn, crop_growing

_SIX = (
    ("how do I make worm compost", "Vermicomposting"),
    ("can I put coffee grounds in the garden", "Coffee grounds in the garden"),
    ("how do I use compost", "Using finished compost"),
    ("is my compost too wet", "A compost pile that's too wet"),
    ("can chicken manure go on the garden", "Chicken manure is hot"),
    ("can I compost dog poop", "Dog and cat waste"),
)


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_six_compost_questions_reach_their_rows():
    for said, start in _SIX:
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_horse_manure_keeps_the_manure_row_and_compost_tea_is_not_using_compost():
    assert crop_growing.grow_rule(None, "can I compost horse manure").startswith("Composting manure")
    assert not (crop_growing.grow_rule(None, "how do I use compost tea") or "").startswith("Using finished compost")
