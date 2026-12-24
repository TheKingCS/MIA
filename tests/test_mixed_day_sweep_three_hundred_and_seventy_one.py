"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_one.py — mixed day sweep 371, money in the new year.

What it is: the fix from putting the year's money through whole turns. What it does: checks that "what bills are due
next week" lists only next week's bills (Monday to Sunday), with any overdue said after, instead of every bill, and
that a plain "list my bills" still lists them all. How: list_bills with a fake budget and today pinned.
"""

import datetime
from types import SimpleNamespace

from core import assistant_tools
from core.budget_manager import Bill


class _Day(datetime.date):
    """A date pinned to Thursday, December 24, 2026."""

    @classmethod
    def today(cls):
        """The pinned day."""
        return cls(2026, 12, 24)


def _context(*bills):
    """A context whose budget holds these bills."""
    return SimpleNamespace(budget=SimpleNamespace(all_bills=lambda: list(bills)))


def _list(context, question=""):
    """list_bills's reply for these words."""
    return assistant_tools.AssistantTools._action_list_bills(context, {"question": question})


def test_next_week_lists_only_next_weeks_bills(monkeypatch):
    monkeypatch.setattr(assistant_tools, "date", _Day)
    rent = Bill(bill_id="r", name="Rent", amount=800.0, due_date="2026-12-30")
    phone = Bill(bill_id="p", name="Phone", amount=60.0, due_date="2027-01-12")
    power = Bill(bill_id="e", name="Electric", amount=120.0, due_date="2026-12-01")
    reply = _list(_context(rent, phone, power), "what bills are due next week")
    assert reply.startswith("Due next week (Monday, Dec 28 to Sunday, Jan 3): Rent")
    assert "Wednesday" in reply and "Phone" not in reply
    assert reply.endswith("Overdue: Electric ($120.00).")


def test_no_bills_next_week_says_so(monkeypatch):
    monkeypatch.setattr(assistant_tools, "date", _Day)
    phone = Bill(bill_id="p", name="Phone", amount=60.0, due_date="2027-01-12")
    assert _list(_context(phone), "what bills are due next week") == \
        "No bills due next week (Monday, Dec 28 to Sunday, Jan 3)."
    assert _list(_context(phone), "list my bills").startswith("Your bills:")
