"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_three.py — mixed day sweep 383, planning the garden in January.

What it is: the fixes from putting the garden's winter planning through whole turns. What it does: checks that lights
for seedlings, a seed-starting mix, what to start in January and planning the garden reach new core/crop_growing rows,
and that a crop "in the same spot as last year" is read as where it was, so crop rotation answers (each went to the
model). How: the route list, reshaped, crop_growing.grow_rule and crop_rotation.crop_rule.
"""

from core import assistant_turn, crop_growing, crop_rotation


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_winter_planning_reaches_its_rows():
    for said, start in (("do I need a grow light for seedlings", "Seedlings and light"),
                        ("how do I make a seed starting mix", "Homemade seed-starting mix"),
                        ("what vegetables can I start in january", "Starting in January"),
                        ("how do I plan my garden", "Planning the garden"),
                        ("what should I plant this year", "Planning the garden")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_the_same_spot_as_last_year_is_crop_rotation():
    said = assistant_turn.reshaped("can I plant tomatoes in the same spot as last year")
    assert said == "can I plant tomatoes where they were last year"
    assert "crop_rotation" in _routes(said)
    assert crop_rotation.crop_rule(said).startswith("Better not: tomatoes")
