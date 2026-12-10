"""Consignment (core/consignment.py): pieces left at a shop come out of stock on hand, a sale there goes in the
ledger at the full price, and at month end the shop owes the sales less its cut, which goes in as a fee when
settled."""

from datetime import datetime

import pytest

from core import consignment as cs
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_what_a_shop_owes_is_plain_arithmetic():
    placements = [{"quantity": 4, "sold": [{"date": "2026-11-03", "quantity": 1, "amount": 40, "settled": False},
                                           {"date": "2026-11-20", "quantity": 1, "amount": 40, "settled": True},
                                           {"date": "2026-12-01", "quantity": 1, "amount": 40, "settled": False}]}]
    assert cs.owed_from(placements, 30, "2026-11") == {"sales": 1, "gross": 40.0, "cut": 12.0, "owed": 28.0}
    assert cs.on_shelf(placements[0]) == 1


def test_placing_selling_and_settling(maker):  # noqa: F811
    w = maker
    spoon = w.products.add_product("Walnut spoon", quantity_in_stock=5, base_price=40)
    with pytest.raises(ActionError, match="cut"):
        do(w, "consign.place", product_id=spoon.product_id, quantity=4, shop="Gallery 5")
    with pytest.raises(ActionError, match="Only 5"):
        do(w, "consign.place", product_id=spoon.product_id, quantity=6, shop="Gallery 5", cut_pct=30)
    do(w, "consign.place", product_id=spoon.product_id, quantity=4, shop="Gallery 5", cut_pct=30)
    assert w.products.get_product(spoon.product_id).quantity_in_stock == 1
    placement = cs.book(w).items("placements")[0]
    do(w, "consign.sold", placement_id=placement["id"], quantity=2, date="2026-11-10")
    [sale] = w.ledger.all_revenue()
    assert (sale.amount, sale.quantity_sold, sale.notes) == (80.0, 2.0, "consignment:Gallery 5")
    assert w.products.get_product(spoon.product_id).quantity_in_stock == 1  # it left at placing
    assert "2 Walnut spoon" in cs.say(w, "what's at gallery 5?", datetime(2026, 11, 15).date())
    [c] = cs.offer(w, datetime(2026, 11, 29, 9))
    assert c.topic == "consignment_settle" and "$56.00 to you" in c.message
    p = do(w, "consign.settle", shop="gallery 5", month="2026-11")
    assert p.status == "executed" and "$56.00" in p.result
    [fee] = w.ledger.all_expenses()
    assert (fee.amount, fee.category) == (24.0, "Fees")
    assert cs.offer(w, datetime(2026, 11, 30, 9)) == []
