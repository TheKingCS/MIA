"""
tests/test_mixed_day_sweep_six_hundred_and_four.py — mixed day sweep 604, soil and compost.

What it is: the fix from putting a day of soil and compost questions through whole turns. What it does: checks that
what stays out of compost, soil less acidic (the pH row, widened), the best mulch and which mulch (the mulch row,
widened) and filling a raised bed cheaply reach core/crop_growing's rows, that compost or manure and a fall cover crop
get its new rows, all through a new route, and that a cow or a steer isn't read as compost. How: the route list and
crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_soil_question_gets_its_row():
    for said, start in (("what can't go in compost", "What stays out of compost"),
                        ("how do I make my soil less acidic", "Raising soil pH"),
                        ("what is the best mulch for a garden", "Mulching the garden"),
                        ("what mulch should I use", "Mulching the garden"),
                        ("how do I fill a raised bed cheaply", "Filling a raised bed"),
                        ("what's the difference between compost and manure", "Compost or manure"),
                        ("what cover crop should I plant this fall", "A cover crop for fall")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_a_difference_between_animals_is_not_compost():
    said = "what's the difference between a cow and a steer"
    assert "grow_rule" not in _routes(said)
    assert not (crop_growing.grow_rule(None, said) or "").startswith("Compost or manure")
