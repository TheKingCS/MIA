"""
tests.test_hundred_sixty_fourth_sweep
=======================================

His shop asked plainly (a whole-turn sweep of making money and producing things, 2026-12-04): "what's my cost to make
a birdhouse?", "what's my hourly rate on birdhouses?" and "how long does a cutting board take me?" are the product's
own figures from his finished jobs (product_margin, gated on a product of his being named); "what orders are open?"
and "what's due to ship this week?" his orders (list_orders); "what should I make more of?" what sells and is running
low (what_to_make_next); "which product has the best margin?" every product ranked by what it keeps an hour
(core/product_pricing.ranked). A turkey's cooking time or a website's cost never.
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


def test_his_products_ranked_by_what_they_keep_an_hour(monkeypatch):
    """"Which product has the best margin?" ranks every product he's timed by what it keeps an hour (price less
    materials, over its hours), the best named and the worst, one under its materials said so; untimed ones listed
    as not worked out; with none timed, how to start. One product named still gets its own figures."""
    from types import SimpleNamespace as E

    from core import product_pricing

    rows = [{"name": "Cutting Board", "price": 40.0, "known": True, "materials": 10.0, "hours": 1.0},
            {"name": "Birdhouse", "price": 25.0, "known": True, "materials": 5.0, "hours": 2.0},
            {"name": "Coaster", "price": 3.0, "known": True, "materials": 4.0, "hours": 0.25},
            {"name": "Bench", "price": 200.0, "known": False, "materials": None, "hours": None}]
    monkeypatch.setattr(product_pricing, "checked", lambda c: [dict(r) for r in rows])
    said = product_pricing.ranked(E(products=object()))
    assert said.startswith("By what each keeps an hour of your time: Cutting Board about $30.00 an hour ($30.00 a "
                           "piece); Birdhouse about $10.00 an hour")
    assert "Cutting Board pays best for your time; Coaster the least, under its materials." in said
    assert said.endswith("Not worked out (no timed build): Bench.")
    assert product_pricing._margin_tool(E(products=object()), {"question": "which product has the best margin?"}) == said
    monkeypatch.setattr(product_pricing, "checked", lambda c: [rows[3]])
    assert product_pricing.ranked(E(products=object())).startswith("No product has a finished build")
    for words in ("which product has the best margin?", "what pays best for my time?", "rank my products"):
        assert "product_margin" in _routes(words), words
    assert "product_margin" not in _routes("which product is the best for beginners?")
