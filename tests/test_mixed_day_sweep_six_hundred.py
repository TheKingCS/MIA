"""
tests/test_mixed_day_sweep_six_hundred.py — mixed day sweep 600, canning.

What it is: the fix from putting a day of canning questions through whole turns. What it does: checks that "can I can
without a canner?" and a stockpot for canning get core/kitchen_making's new row through the new route, that the row
keeps low-acid food to a pressure canner and never names the oven or the dishwasher as a way, and that reusing lids
keeps its older row. How: the route list and kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_canning_without_a_canner_gets_its_row():
    for said in ("can I can without a canner", "can I use a stock pot for canning"):
        assert "making_food" in _routes(said), said
        answer = kitchen_making.making_food(None, said)
        assert answer.startswith("Canning without a canner"), said
        assert "needs a pressure canner, always" in answer and "Never oven canning" in answer
    assert kitchen_making.making_food(None, "can I reuse canning lids").startswith("Canning lids")
