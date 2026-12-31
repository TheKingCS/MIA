"""
tests/test_mixed_day_sweep_five_hundred_and_sixty_nine.py — mixed day sweep 569, the car.

What it is: the fixes from putting a day of car questions through whole turns. What it does: checks that what a
squealing belt means (the belt row, widened) and changing a cabin air filter reach core/truck_facts' older rows, and
that a dryer's squeak keeps its own answer. How: the route list and truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_car_questions_reach_their_rows():
    for said, start in (("what does a squealing belt mean", "A squealing belt"),
                        ("how do I change a cabin air filter", "Changing the cabin air filter")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_a_dryer_belt_is_not_routed_to_the_truck():
    assert "truck_rule" not in _routes("my dryer belt squeaks")
