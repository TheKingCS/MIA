"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_eight.py — mixed day sweep 598, the car.

What it is: the fix from putting a day of car questions through whole turns. What it does: checks that how often to
replace wiper blades, a squeal when the car starts and "why are my headlights dim?" reach core/truck_facts' rows (the
wiper and headlight rows widened) through the new route, and that dim headlights while cranking stay off the headlight
row. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_car_question_gets_its_row():
    for said, start in (("how often do I need new wiper blades", "Replacing wiper blades"),
                        ("what does a squealing noise when I start my car mean", "A squealing car"),
                        ("why are my headlights dim", "Dim headlights")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_dim_headlights_while_cranking_are_not_the_headlight_row():
    assert not (truck_facts.truck_rule("dim headlights when I crank it") or "").startswith("Dim headlights")
