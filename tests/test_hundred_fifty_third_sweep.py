"""
tests.test_hundred_fifty_third_sweep
======================================

The workshop's selling and hours, through a whole turn (a sweep, 2026-12-03): "what's selling best?", "how many hours
did I work in the shop this week?" and "how many birdhouses have I sold?" went to the model. Now the first is his best
seller (money_periods.best_sellers), the second his project hours for the period (project_hours), and the third that
product's own sales (money_periods.sold_of: this year unless said, "so far" all of them), only for a product of his.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import assistant_turn, money_periods


def _context():
    """Two Birdhouse sales this year, one last year, and a Cutting board sale."""
    rows = [E(product_id="b", quantity_sold=2, amount=50.0, date="2026-11-02"),
            E(product_id="b", quantity_sold=1, amount=25.0, date="2025-06-01"),
            E(product_id="c", quantity_sold=1, amount=40.0, date="2026-10-01")]
    return E(ledger=E(all_revenue=lambda: rows))


def test_one_products_sales():
    """This year by default, so far all of them, none said with how to log one."""
    bird = E(product_id="b", name="Birdhouse")
    assert money_periods.sold_of(_context(), bird, "", date(2026, 12, 3)) == "2 Birdhouse sold this year, $50.00 in all."
    assert money_periods.sold_of(_context(), bird, " so far", date(2026, 12, 3)) == "3 Birdhouse sold so far, $75.00 in all."
    assert money_periods.sold_of(_context(), E(product_id="x", name="Bench"), "", date(2026, 12, 3)).startswith(
        "No Bench sales logged this year.")


def test_the_words():
    """Each phrasing to its answer; another's never."""
    found = assistant_turn._SOLD_HOW_MANY.match("how many birdhouses have I sold this month?")
    assert found and found.group("what") == "birdhouses" and found.group("when") == " this month"
    assert assistant_turn._BEST_SELLER.match("what's selling best?")
    assert assistant_turn._WORKED_ASK.match("how many hours did I work in the shop this week?").group("when") == "this week"
    assert not assistant_turn._SOLD_HOW_MANY.match("how many birdhouses do I have?")
