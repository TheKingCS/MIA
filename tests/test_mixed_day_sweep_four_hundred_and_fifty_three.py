"""
tests/test_mixed_day_sweep_four_hundred_and_fifty_three.py — mixed day sweep 453, the root cellar.

What it is: the fixes from putting a winter of keeping the harvest through whole turns. What it does: checks that
cabbage, a cellar too damp and potatoes that froze reach new core/land_rules rows; curing sweet potatoes, washing
potatoes before storing and rotting squash the older keeping rows (widened); garlic in the cellar core/kitchen_making's
answer (no route reached it); and that a rotting squash vine and bagged frozen potatoes stay off them. How: the route
list, land_rules.land_rule and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making, land_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_root_cellar_reaches_its_rows():
    for said, start in (("how do I store cabbage", "Cabbage: late, firm heads"),
                        ("my root cellar is too humid", "A root cellar too damp"),
                        ("my potatoes froze", "Potatoes that froze in storage"),
                        ("how do I cure sweet potatoes", "Sweet potatoes: cure them first"),
                        ("should I wash potatoes before storing", "Potatoes: cure them"),
                        ("my squash is rotting", "Winter squash and pumpkins")):
        assert "land_rule" in _routes(said), said
        assert land_rules.land_rule(None, said).startswith(start), said
    said = "can I store garlic in the cellar"
    assert "making_food" in _routes(said)
    assert kitchen_making.making_food(None, said).startswith("Storing garlic")


def test_a_rotting_vine_and_bagged_frozen_potatoes_stay_off_the_cellar_rows():
    assert not land_rules.land_rule(None, "my squash vine is rotting")
    assert not land_rules.land_rule(None, "how long do frozen potatoes last")
