"""
tests/test_mixed_day_sweep_five_hundred_and_eighty_five.py — mixed day sweep 585, the freezer.

What it is: the fix from putting a day of freezer questions through whole turns. What it does: checks that "how long is
hamburger good in the freezer" and "can I freeze cheese" reach core/kitchen_sums.freezer_life (its route widened), and
that ice cream and cream cheese stay off it (ice cream is kept out by the route, cream cheese freezes poorly and is the
model's to say), and freezing bread core/kitchen_making's older row. How: the route list, freezer_life and
making_food.
"""

from core import assistant_turn, kitchen_sums


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_good_in_the_freezer_and_freezing_cheese_get_the_freezer_times():
    for said, food in (("how long is hamburger good in the freezer", "ground meat"),
                       ("how long are steaks good in the freezer", "raw steaks"),
                       ("can I freeze cheese", "hard cheese"),
                       ("can you freeze shredded cheese", "hard cheese")):
        assert "freezer_life" in _routes(said), said
        assert food in kitchen_sums.freezer_life(None, said), said


def test_freezing_bread_gets_the_older_bread_row():
    from core import kitchen_making

    for said in ("how do I freeze bread", "can I freeze homemade bread"):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith("Freezing bread"), said


def test_ice_cream_and_cream_cheese_stay_off_the_freezer_route():
    for said in ("how long is ice cream good in the freezer", "can I freeze cream cheese"):
        assert "freezer_life" not in _routes(said), said
