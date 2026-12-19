"""A two-hundred-and-tenth mixed day (2026-12-19): the pantry and food storage.

What it is: sweep 210 found "I put 2 chickens in the freezer" answered "I don't see a product called chickens" (the
maker's consignment reader took the freezer for a shop), and "add 6 jars of tomatoes to the pantry", the sentence her
own "nothing in your pantry records" reply suggests, going to the model.
What it does: checks a place at home is never a consignment shop while a real shop still is, and that an amount put
in the pantry is kept like one put in the freezer. How: core/maker_spoken.consign_params, and `_FREEZER_ADD`.
"""

from core import assistant_turn as turn
from core import maker_spoken


def test_a_place_at_home_is_never_a_shop():
    for words in ("I put 2 chickens in the freezer", "we put 3 jars in the pantry", "I left 2 bags in the truck"):
        assert maker_spoken.consign_params(words) is None, words
    assert maker_spoken.consign_params("I dropped off 6 mugs at the coffee shop")["shop"] == "coffee shop"
    assert maker_spoken.consign_params("I left 4 walnut spoons at the gallery, they take 30%")["cut_pct"] == "30"


def test_an_amount_put_in_the_pantry_is_kept():
    found = turn._FREEZER_ADD.match("add 6 jars of tomatoes to the pantry")
    assert found and found.group("n") == "tomatoes" and found.group("place") == "pantry"
    assert turn._FREEZER_ADD.match("I put 2 chickens in the freezer").group("place") == "freezer"
    assert not turn._FREEZER_ADD.match("add sugar to the pantry")
