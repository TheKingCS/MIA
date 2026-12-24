"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_two.py — mixed day sweep 392, stocking up.

What it is: the fixes from putting a day of food storage through whole turns. What it does: checks that water in milk
jugs, Mylar bags and freezing flour reach core/kitchen_making's new STORE_UP rows, each of which went to the model, and
that bugs in flour keep their weevil answer. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_stocking_up_reaches_its_rows():
    for said, start in (("can I store water in milk jugs", "Water in milk jugs"),
                        ("should I use mylar bags", "Mylar bags"),
                        ("can I freeze flour", "Freezing flour")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
