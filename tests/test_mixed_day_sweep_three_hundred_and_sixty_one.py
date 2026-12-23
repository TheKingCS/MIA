"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_one.py — mixed day sweep 361, the business at the year's end.

What it is: the fixes from putting the woodworking business's last week of the year through whole turns. What it
does: checks that orders left to ship are read as his open orders, and "post the new spoons on Facebook" as a post
drafted about them (each went to the model). How: reshaped and the route list.
"""

from core import assistant_turn


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_orders_left_to_ship_are_his_open_orders():
    for said in ("how many orders do I have left to ship", "what orders still need to ship",
                 "how many open orders do I have?"):
        assert assistant_turn.reshaped(said) == "what orders are open", said
    assert "list_orders" in _routes("what orders are open")


def test_posting_on_facebook_is_a_post_drafted():
    assert assistant_turn.reshaped("post the new spoons on Facebook") == "draft a post about the new spoons"
    assert assistant_turn.reshaped("post my walnut bowls on Instagram") == "draft a post about the walnut bowls"
