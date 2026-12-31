"""
tests/test_mixed_day_sweep_five_hundred_and_fifty.py — mixed day sweep 550, canning.

What it is: the fixes from putting a day of canning questions through whole turns. What it does: checks that canning
without salt reaches core/kitchen_making's new row (salt only for flavor in vegetables and meat, never left out of a
ferment), canning milk its new row (no tested process), and that reusing a lid keeps its older row. How: the route
list and making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_canning_questions_reach_their_rows():
    for said, start in (("is it safe to can without salt", "Canning without salt"),
                        ("can I can milk", "Canning milk, butter, cream or cheese at home: no")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
    assert "sauerkraut" in kitchen_making.making_food(None, "is it safe to can without salt")


def test_reusing_a_lid_keeps_its_row():
    assert kitchen_making.making_food(None, "can I reuse canning lids").startswith("Canning lids")
