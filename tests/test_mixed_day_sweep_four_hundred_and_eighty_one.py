"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_one.py — mixed day sweep 481, keeping food.

What it is: the fixes from putting a day of "how long does it keep" through whole turns. What it does: checks that
mold on cheese, moldy bread and the fridge's temperature reach core/kitchen_making's older rows (no route reached
them) and that an opened ham reaches the deli meat row, widened, while cooking a ham doesn't. How: the route list and
kitchen_making.making_food.
"""

from core import assistant_turn, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_keeping_food_reaches_its_rows():
    for said, start in (("can I eat moldy cheese if I cut it off", "Mold on cheese"),
                        ("is it ok to eat bread with a little mold", "Moldy bread"),
                        ("what temperature should my fridge be", "The fridge"),
                        ("how long is ham good after opening", "Deli meat")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said
    assert "ham" in kitchen_making.making_food(None, "how long is ham good after opening")


def test_cooking_a_ham_is_not_deli_meat():
    assert not (kitchen_making.making_food(None, "how do I cook a ham") or "").startswith("Deli meat")
