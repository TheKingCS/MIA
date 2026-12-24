"""
tests/test_mixed_day_sweep_three_hundred_and_eighty_six.py — mixed day sweep 386, the truck on a cold morning.

What it is: the fixes from putting a cold morning with the truck through whole turns. What it does: checks that the
truck's dead battery and the tire pressure light reach core/truck_facts answers no route reached, that a frozen gas line
and a block heater reach new rows (each went to the model), and that "the battery is dead" with no vehicle named stays
the model's, since it may be a phone or a smoke alarm. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_cold_morning_reaches_its_rows():
    for said, start in (("the truck battery is dead", "A dead battery"),
                        ("my tire pressure light came on", "Tire pressure"),
                        ("the gas line froze", "A frozen gas line"),
                        ("do I need a block heater", "A block heater")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_a_dead_battery_with_no_vehicle_stays_the_models():
    assert "truck_rule" not in _routes("the battery is dead")
