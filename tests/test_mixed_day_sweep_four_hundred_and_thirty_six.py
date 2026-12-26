"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_six.py — mixed day sweep 436, planning next year's garden.

What it is: the fixes from putting New Year's garden planning through whole turns. What it does: checks that planning
the garden reaches core/crop_growing's answer no route reached, that what to plant first reaches a new COVER row,
that "garden beds" reaches the rotation route, and that a crop's plants with no family said reach
core/garden_facts.plants_for, each of which went to the model. How: the route list and each module's function.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_planning_next_years_garden_reaches_code():
    for said, start in (("how do I plan my garden for next year", "Planning the garden"),
                        ("what should I plant first in spring", "First in spring")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said
    assert "crop_rotation" in _routes("how do I rotate my garden beds")
    assert "crop_plants_for" in _routes("how many tomato plants do I need")


def test_a_plant_that_needs_water_first_is_not_spring_planting():
    assert not (crop_growing.grow_rule(None, "which plants need water first") or "").startswith("First in spring")
