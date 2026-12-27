"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_six.py — mixed day sweep 466, the vehicles.

What it is: the fixes from putting a day with the truck through whole turns. What it does: checks that tire pressure
in winter and a block heater reach core/truck_facts' answers (no route reached them) and dim headlights a new row
before the foggy headlights, which still answer foggy ones; dim headlights at the start (the battery) stay off the new
row. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_vehicles_reach_their_answers():
    for said, start in (("what pressure for my truck tires in winter", "Tire pressure"),
                        ("should I use block heater", "A block heater"),
                        ("my headlights are dim", "Dim headlights")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_foggy_headlights_and_dim_ones_at_the_start_stay_off_the_new_row():
    assert truck_facts.truck_rule("my foggy headlights").startswith("Foggy headlights")
    assert not (truck_facts.truck_rule("dim headlights when I start it") or "").startswith("Dim headlights")
