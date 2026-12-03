"""
tests.test_hundred_fifty_second_sweep
=======================================

The workshop's making, through a whole turn (a sweep, 2026-12-03): "I made 2 birdhouses today" and "I finished a
cutting board" were only noted as done, and "do I have any birdhouses?" went to the model. Now a product of his made
is added to its stock (adjust_product_stock, its name said whole, never "made dinner"), and "do I have a table saw?"
is what his stores hold of it (core/stock_lookup.on_hand), only when one does.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


def _context(ran):
    """A Birdhouse and a Cutting board, the stock tool recording what it's asked."""
    products = [E(name="Birdhouse", base_price=25.0), E(name="Cutting board", base_price=40.0)]
    return E(products=E(all_products=lambda: products),
             assistant_actions=E(_actions={"adjust_product_stock": 1},
                                 execute=lambda c, n, a: ran.append((n, a)) or "Added."))


def test_a_product_made_is_in_stock():
    """How many of his product, by its whole name; dinner, a mess or another word never."""
    ran = []
    for said, args in (("I made 2 birdhouses today", {"name": "Birdhouse", "delta": 2}),
                       ("I finished a cutting board", {"name": "Cutting board", "delta": 1}),
                       ("we just built three more birdhouses", {"name": "Birdhouse", "delta": 3})):
        ran.clear()
        assert assistant_turn._told_reply(_context(ran), said) == "Added.", said
        assert ran == [("adjust_product_stock", args)], said
    for said in ("I made dinner", "I made a mess", "I finished a board game"):
        ran.clear()
        assistant_turn._told_reply(_context(ran), said)
        assert ran == [], said


def test_do_i_have_it():
    """A thing his stores might hold; time, appointments and anything never."""
    for said, what in (("do I have a table saw?", "table saw"), ("do we have any wood glue?", "wood glue")):
        found = assistant_turn._DO_I_HAVE.match(said)
        assert found and found.group("what") == what, said
    for said in ("do I have time to plant today?", "do I have any appointments tomorrow?", "do I have anything due?"):
        assert not assistant_turn._DO_I_HAVE.match(said), said
