"""
tests/test_mixed_day_sweep_three_hundred_and_fifty.py — mixed day sweep 350, the truck in winter.

What it is: the fixes from putting winter driving through whole turns. What it does: checks that a truck stuck in the
snow at home ("in the driveway") gets the calm way out, the tailpipe first, not the stranded-in-a-storm emergency
reply, while one stuck on the highway or with someone hurt keeps it; and that an iced windshield, frozen wipers,
chains, a dead battery, warming up, a cold heater and a frozen lock reach core/truck_facts (each went to the model).
How: core/calm_checks.answer, truck_rule and the route list.
"""

from core import assistant_turn, calm_checks, truck_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_stuck_in_the_snow_at_home_is_calm():
    said = calm_checks.answer("the truck is stuck in the snow in the driveway")
    assert said and said.startswith("Clear the snow from the tailpipe")
    assert calm_checks.answer("the car got stuck in the snow in the yard")
    assert calm_checks.answer("my car is stuck in the snow on the highway") is None
    assert calm_checks.answer("the truck is stuck in the snow in the driveway and I am hurt") is None


def test_winter_truck_trouble_reaches_its_rows():
    for said, start in (("the windshield is iced over", "An iced windshield"),
                        ("my wipers are frozen to the windshield", "An iced windshield"),
                        ("how long should I warm up the truck", "Modern engines"),
                        ("the door lock is frozen", "A frozen car lock")):
        assert "truck_rule" in _routes(said), said
        assert truck_facts.truck_rule(said).startswith(start), said
    for said in ("should I put chains on the truck", "the truck battery is dead", "the heater in the truck blows cold"):
        assert "truck_rule" in _routes(said), said
