"""
tests.test_hundred_sixty_fourth_sweep
=======================================

His shop asked plainly (a whole-turn sweep of making money and producing things, 2026-12-04): "what's my cost to make
a birdhouse?", "what's my hourly rate on birdhouses?" and "how long does a cutting board take me?" are the product's
own figures from his finished jobs (product_margin, gated on a product of his being named); "what orders are open?"
and "what's due to ship this week?" his orders (list_orders); "what should I make more of?" what sells and is running
low (what_to_make_next). A turkey's cooking time or a website's cost never.
"""

from __future__ import annotations

from core import assistant_turn


def _routes(said: str) -> list:
    """Every own-tool route whose words match, in order."""
    return [n for n, r, *_ in assistant_turn._OWN_TOOLS if r.search(said)]


def test_his_shop_s_questions_reach_their_tools():
    """Each sentence reaches its tool by its words."""
    for said, name in (("what's my cost to make a birdhouse?", "product_margin"),
                       ("what's my hourly rate on birdhouses?", "product_margin"),
                       ("how long does a cutting board take me?", "product_margin"),
                       ("what orders are open?", "list_orders"),
                       ("what's due to ship this week?", "list_orders"),
                       ("show me my open orders", "list_orders"),
                       ("what should I make more of?", "what_to_make_next")):
        assert name in _routes(said), said


def test_their_near_misses_never():
    """A turkey's cooking time isn't a product's hours (its own route answers first); "what's left to do today?"
    isn't an order."""
    assert "product_margin" not in _routes("how long does a turkey take to cook?")
    assert "list_orders" not in _routes("what's left to do today?")
    assert "what_to_make_next" not in _routes("what should I make for dinner?")
