"""
tests/test_mixed_day_sweep_five_hundred_and_nineteen.py — mixed day sweep 519, house repairs and the car in winter.

What it is: the fixes from putting a day of house repair and winter driving questions through whole turns (the house
repairs were all in code already). What it does: checks that whether to warm up the truck reaches core/truck_facts'
warm-up row (widened), a defroster that isn't working a new row, and whether to get snow tires core/equipment_rules'
older row; a freezer's defrost stays out. How: the route list, truck_rule and equipment_rule.
"""

from core import assistant_turn, equipment_rules, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_winter_car_questions_reach_their_rows():
    for said, start in (("should I warm up the truck", "Modern engines need"),
                        ("the defroster isn't working", "A defroster not working"),
                        ("the rear defrost stopped working", "A defroster not working")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said
    assert "equipment_rule" in _routes("should I get snow tires")
    assert equipment_rules.equipment_rule(None, "should I get snow tires").startswith("Snow tires")


def test_a_freezers_defrost_is_not_the_cars():
    assert not (truck_facts.truck_rule("the freezer defrost isn't working") or "").startswith("A defroster")
