"""
tests/test_mixed_day_sweep_six_hundred_and_eleven.py — mixed day sweep 611, the car.

What it is: the fix from putting a day of car questions through whole turns (12 of 14 were code). What it does:
checks that squeaking brakes and "what does it mean when my car shakes" (the shaking row, widened) reach
core/truck_facts' rows through a new route, that shaking when braking keeps its own row, and that a dog shaking isn't
the car's answer. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_car_question_gets_its_row():
    for said, start in (("what should I do if my brakes squeak", "Squeaking brakes"),
                        ("what does it mean when my car shakes", "A shaking truck or car")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said
    assert truck_facts.truck_rule("my car shakes when I brake").startswith("Shaking when you brake")


def test_a_dog_shaking_is_not_the_car():
    said = "what does it mean when my dog shakes"
    assert "truck_rule" not in _routes(said)
    assert not (truck_facts.truck_rule(said) or "").startswith("A shaking truck or car")
