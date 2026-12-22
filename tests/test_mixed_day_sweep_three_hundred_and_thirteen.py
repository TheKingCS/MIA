"""
tests/test_mixed_day_sweep_three_hundred_and_thirteen.py — mixed day sweep 313, people and money between them.

What it is: the fix from putting everyday people sentences through whole turns. What it does: checks that "who owes me
money" with no open orders and no IOUs says both are clear (it had named orders alone, as if IOUs weren't kept), and
still says orders alone where IOUs aren't kept. How: receivables.say with stand-in books.
"""

from types import SimpleNamespace

from core import receivables


def _context(ious):
    """A stand-in context: a business book with no orders, and the IOU book given (or None)."""
    return SimpleNamespace(business=SimpleNamespace(orders=[], customers=[]), ious=ious, rentals=None)


def test_nobody_owing_says_orders_and_ious_are_both_clear():
    empty = SimpleNamespace(open_ious=lambda: [])
    assert receivables.say(_context(empty)).startswith("Nobody owes you anything right now: no open orders or IOUs.")
    assert receivables.say(_context(None)).startswith("Nobody owes you anything on your orders right now.")
