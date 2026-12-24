"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_nine.py — mixed day sweep 369, the truck in winter.

What it is: the fix from putting a winter day with the truck through whole turns. What it does: checks that a car's or
truck's heater not blowing hot reaches core/truck_facts' cold-heater row (it went to the model, or to the house
heater's answer), and that a heater with no vehicle named is left alone. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_vehicle_heater_not_blowing_hot_reaches_its_row():
    for said in ("the heater in the truck isn't blowing hot", "the heater isn't putting out heat in my car",
                 "the truck's heater won't get warm"):
        assert _routes(said)[0] == "truck_rule", said
        assert truck_facts.truck_rule(said).startswith("A car heater blowing cold"), said


def test_a_heater_with_no_vehicle_is_not_the_cars():
    assert "truck_rule" not in _routes("the heater isn't blowing hot")
    assert not (truck_facts.truck_rule("the heater isn't blowing hot") or "").startswith("A car heater")
