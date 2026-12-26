"""
tests/test_mixed_day_sweep_four_hundred_and_forty_three.py — mixed day sweep 443, bread in a cold kitchen.

What it is: the fixes from putting a baking day in a cold kitchen through whole turns. What it does: checks that "can I
proof bread in the oven" no longer gets canning's never (the verb "can" isn't canning) while oven canning still does,
and that a cold rise, where to rise dough in winter, proofing in the oven, and a starter in winter reach new BAKING_DAY
rows, each of which went to the model (or dense bread's answer), and storing homemade bread an older row (widened). How: the route list,
canning_times.method_no and kitchen_making.making_food.
"""

from core import assistant_turn, canning_times, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_verb_can_is_not_canning():
    assert canning_times.method_no("can I proof bread in the oven") is None
    for said in ("can I can tomatoes in the oven", "oven canning", "can you can in the microwave"):
        assert canning_times.method_no(said).startswith("Never"), said


def test_bread_in_a_cold_kitchen_reaches_its_rows():
    for said, start in (("my bread won't rise in the cold kitchen", "A warm place to rise dough"),
                        ("where can I let dough rise in winter", "A warm place to rise dough"),
                        ("can I proof bread in the oven", "A warm place to rise dough"),
                        ("how do I keep my sourdough starter alive in winter", "A sourdough starter in winter"),
                        ("how do I store homemade bread", "Storing bread: at")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
