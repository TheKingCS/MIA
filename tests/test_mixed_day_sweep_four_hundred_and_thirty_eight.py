"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_eight.py — mixed day sweep 438, a vehicle in winter.

What it is: the fixes from putting a winter morning with the truck through whole turns. What it does: checks that a
car battery dying in the cold reaches core/truck_facts (it got the phone's battery answer), that frozen locks,
getting unstuck and de-icing reach its answers no route reached, and that warming it up, frozen washer fluid (it got
the iced windshield's) and a full tank reach new CAR_CARE rows. How: the route list and truck_facts.truck_rule.
"""

from core import assistant_turn, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words, in the order they're tried."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_vehicle_in_winter_reaches_the_truck_answers():
    for said, start in (("my battery keeps dying in the cold", "A battery that keeps dying"),
                        ("should I let my truck warm up", "Warming up a car or truck"),
                        ("my door locks are frozen", "A frozen car lock"),
                        ("my wiper fluid is frozen", "Frozen washer fluid"),
                        ("how do I get my truck unstuck from ice", "Getting unstuck"),
                        ("should I keep the gas tank full in winter", "A full tank in winter"),
                        ("how do I de-ice the windshield fast", "Ice off a windshield")):
        assert _routes(said)[0] == "truck_rule", said
        assert truck_facts.truck_rule(said).startswith(start), said


def test_frozen_wipers_keep_the_iced_windshield_answer():
    assert truck_facts.truck_rule("my windshield wipers are frozen to the glass").startswith("An iced windshield")
