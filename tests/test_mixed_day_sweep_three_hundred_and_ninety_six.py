"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_six.py — mixed day sweep 396, Christmas Day in the kitchen.

What it is: the fixes from putting Christmas dinner through whole turns. What it does: checks that prime rib, au jus, a
frozen turkey (which got a thawed bird's time), keeping mashed potatoes warm (which got the recipe), eggnog made safe,
raw eggnog, gluing a gingerbread house, reheating prime rib and freezing cookie dough (which got the bread dough answer)
reach core/kitchen_making's new HOLIDAY_TABLE rows, that cookies' keeping reaches its answer, each of which went to the
model, and that freezing bread dough keeps its own answer. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_christmas_day_reaches_its_rows():
    for said, start in (("how long do I cook a prime rib", "Prime rib:"),
                        ("how do I make au jus", "Au jus:"),
                        ("can I cook a frozen turkey", "Cooking a frozen turkey"),
                        ("how do I keep mashed potatoes warm", "Keeping mashed potatoes warm"),
                        ("how do I make eggnog", "Eggnog, cooked so it's safe"),
                        ("is raw eggnog safe", "Raw eggnog carries"),
                        ("how long do Christmas cookies last", "How long cookies keep"),
                        ("how do I make a gingerbread house stick together", "Gluing a gingerbread house"),
                        ("how do I reheat prime rib", "Reheating prime rib"),
                        ("can I freeze cookie dough", "Freezing cookie dough")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_bread_dough_keeps_its_answer():
    assert kitchen_making.making_food(None, "can I freeze bread dough").startswith("Freezing bread dough")
