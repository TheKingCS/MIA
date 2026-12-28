"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_eight.py — mixed day sweep 498, starting the garden.

What it is: the fix from putting a day of seed starting and soil questions through whole turns (13 of 14 already
answered in code). What it does: checks that "what should I add to clay soil" reaches core/crop_growing's clay soil
row, which no route reached, and that adding something to clay for pottery isn't sent there. How: the route list and
crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_adding_to_clay_soil_reaches_its_row():
    said = "what should I add to clay soil"
    assert "grow_rule" in _routes(said)
    assert crop_growing.grow_rule(None, said).startswith("Improving clay soil")


def test_clay_for_pottery_is_not_sent_to_the_garden():
    assert "grow_rule" not in _routes("what should I add to clay to make it stronger for pottery")
