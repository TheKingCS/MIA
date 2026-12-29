"""
tests/test_mixed_day_sweep_five_hundred_and_four.py — mixed day sweep 504, soups and stews.

What it is: the fixes from putting a day of soup and stew questions through whole turns. What it does: checks that
how long chicken stock keeps reaches core/kitchen_making's bone broth row (widened) and skimming the fat a new row,
while plain recipes (chili, beef stew, potato or split pea soup) stay the model's, as kitchen sweep three decided.
How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_stock_and_skimming_reach_their_rows():
    for said, start in (("how long does chicken stock last", "Bone broth"),
                        ("how do I skim fat off soup", "Skimming fat off soup")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_plain_soup_recipes_stay_the_models():
    for said in ("how do I make chili", "how do I make potato soup", "how do I make split pea soup"):
        assert assistant_turn._own_tool_for(None, said) is None, said
