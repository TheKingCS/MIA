"""
tests.test_stock_lookup
=========================

"How much plywood do I have?" and "where's my drill?" across every store (core/stock_lookup, the workshop conversation
check 2026-11-26: the model had found nothing with 10 sheets in the Workshop's materials).
"""

from types import SimpleNamespace

from core import assistant_turn, stock_lookup


def _context():
    """Materials, inventory and products."""
    plywood = SimpleNamespace(name="Plywood", quantity_on_hand=10, unit="sheet", location="garage rack")
    drill = SimpleNamespace(name="DeWalt drill", quantity=1, location="shop shelf")
    house = SimpleNamespace(name="Birdhouse", quantity_in_stock=2)
    return SimpleNamespace(materials=SimpleNamespace(all_materials=lambda: [plywood]),
                           inventory=SimpleNamespace(all_items=lambda: [drill]),
                           products=SimpleNamespace(all_products=lambda: [house]))


def test_on_hand_and_where():
    context = _context()
    assert stock_lookup.on_hand(context, "plywood") == "Plywood: 10 sheets in Workshop materials."
    assert stock_lookup.on_hand(context, "birdhouses") == "Birdhouse: 2 on hand."
    assert stock_lookup.on_hand(context, "unicorns") is None
    assert stock_lookup.where_is(context, "drill") == "DeWalt drill: shop shelf (from your inventory)."
    assert assistant_turn._records_reply(context, "how much plywood do I have?") == "Plywood: 10 sheets in Workshop materials."
    assert assistant_turn._records_reply(context, "where's my drill?") == "DeWalt drill: shop shelf (from your inventory)."
    assert assistant_turn._records_reply(context, "where are my keys?").startswith("I don't have your keys")
    assert assistant_turn._records_reply(context, "where's my wife?") is None
