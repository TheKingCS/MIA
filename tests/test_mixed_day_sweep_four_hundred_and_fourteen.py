"""
tests/test_mixed_day_sweep_four_hundred_and_fourteen.py — mixed day sweep 414, the truck in winter.

What it is: the fixes from putting a cold morning with the truck through whole turns. What it does: checks that the
block heater and a battery dead in the cold reach core/equipment_rules' answers no route reached, and that tire
pressure in winter, snow tires and winter diesel reach its new rows, each of which went to the model; a bike's tires
stay out of the truck's. How: the route list and equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_truck_in_winter_reaches_its_rows():
    for said, start in (("should I plug in the block heater", "A block heater is"),
                        ("my battery died in the cold", "A car battery and the cold"),
                        ("what tire pressure in winter", "Tire pressure in winter"),
                        ("do I need snow tires", "Snow tires:"),
                        ("should I use winter diesel", "Winter diesel:")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_gelled_diesel_and_a_bike_keep_their_own_answers():
    assert equipment_rules.equipment_rule(None, "my diesel gelled").startswith("Keeping diesel from gelling")
    assert not (equipment_rules.equipment_rule(None, "what tire pressure for my bike in winter") or "").startswith("Tire pressure in winter")
