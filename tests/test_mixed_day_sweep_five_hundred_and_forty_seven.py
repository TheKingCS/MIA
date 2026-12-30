"""
tests/test_mixed_day_sweep_five_hundred_and_forty_seven.py — mixed day sweep 547, starting seeds.

What it is: the fixes from putting a day of seed-starting questions through whole turns. What it does: checks that
light for seedlings reaches core/crop_growing's new row, saving tomato seed its older seed-saving row, and the last
frost date core/garden_facts' garden_numbers (which says how to find it when it isn't known). How: the route list,
grow_rule and garden_numbers.
"""

from core import assistant_turn, crop_growing, garden_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_seed_questions_reach_their_rows():
    for said, start in (("how much light do seedlings need", "Light for seedlings"),
                        ("can I save seeds from my tomatoes", "Saving seed")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said


def test_the_last_frost_date_is_garden_numbers():
    said = "what is the last frost date"
    assert "garden_numbers" in _routes(said)
    assert "last frost date" in garden_facts.garden_numbers(None, said)
