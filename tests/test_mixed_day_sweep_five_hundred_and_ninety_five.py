"""
tests/test_mixed_day_sweep_five_hundred_and_ninety_five.py — mixed day sweep 595, seed starting.

What it is: the fix from putting a day of seed-starting questions through whole turns. What it does: checks that
"can I save seeds from store bought tomatoes?" gets core/crop_growing's new store-bought row (most are hybrids) and
"what temperature do peppers need to germinate?" its heat mat row, both through the new route, that buying seed at a
grocery store stays off the new row, and that saving your own tomato seed keeps the older row. How: the route list and
crop_growing.grow_rule.
"""

from core import assistant_turn, crop_growing


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_store_bought_seed_and_germinating_warmth_get_their_rows():
    for said, start in (("can I save seeds from store bought tomatoes", "Seed from store-bought produce"),
                        ("what temperature do peppers need to germinate", "A heat mat")):
        assert "grow_rule" in _routes(said), said
        assert crop_growing.grow_rule(None, said).startswith(start), said
    assert crop_growing.grow_rule(None, "how do I save tomato seeds").startswith("Saving seed")


def test_buying_seed_at_a_grocery_store_is_not_the_store_bought_row():
    assert crop_growing.grow_rule(None, "can I buy seeds at the grocery store") is None
