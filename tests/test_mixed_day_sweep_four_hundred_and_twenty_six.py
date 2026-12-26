"""
tests/test_mixed_day_sweep_four_hundred_and_twenty_six.py — mixed day sweep 426, the pantry in winter.

What it is: the fixes from putting a winter pantry through whole turns. What it does: checks that green potatoes reach
core/kitchen_making's green-potato row, squash getting soft spots its stored-squash row (widened), and bugs in flour
its weevils row, answers no route reached, so each went to the model; green peels for chickens stay out of the
kitchen's green-potato answer. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_winter_pantry_reaches_its_rows():
    for said, start in (("can I eat green potatoes", "Green potatoes: the green comes"),
                        ("my squash is getting soft spots", "Winter squash going soft in st"),
                        ("how do I keep bugs out of my flour", "Weevils in flour")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_green_peels_for_chickens_are_not_the_kitchens():
    assert not (kitchen_making.making_food(None, "can chickens eat green potato peels") or "").startswith("Green potatoes: the green comes")
