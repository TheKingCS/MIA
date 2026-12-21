"""A two-hundred-and-ninety-fifth mixed day (2026-12-21): bills.

What it is: sweep 295 found "what bills have I paid this month", "how much do I spend on bills a month" and "what do I
owe on the chase card" going to the model, and "I paid 200 on the chase card" (no "$") only noted.
What it does: checks the month's paid bills and what's still due, the bills' month total (a yearly one a twelfth), a
bare amount paid on a debt, and a debt named in part found as a payment on it is. How: core/bills_said on stand-in
bills, the bills_said route, `_PAID_ON_DEBT` and `_DEBT_ASK`.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, bills_said
from core.budget_manager import Bill

TODAY = date(2026, 12, 21)


def _context():
    """A Quillgas bill paid this month, a water bill still due this month and a yearly one."""
    bills = [Bill(bill_id="g", name="Quillgas", amount=120.0, due_date="2026-12-05", recurrence="monthly",
                  last_paid_date="2026-12-04"),
             Bill(bill_id="w", name="Quillbrook water", amount=45.0, due_date="2026-12-28", recurrence="monthly"),
             Bill(bill_id="y", name="Quillnet", amount=120.0, due_date="2027-06-01", recurrence="yearly")]
    return SimpleNamespace(budget=SimpleNamespace(all_bills=lambda: bills))


def test_the_month_s_paid_bills_and_what_s_still_due():
    said = bills_said.paid_this_month(_context(), TODAY)
    assert said.startswith("Paid this month: Quillgas $120.00 (Dec 4).")
    assert "Still to pay this month: Quillbrook water $45.00." in said


def test_the_bills_come_to_a_month():
    said = bills_said.monthly_total(_context())
    assert said.startswith("Your 3 bills come to about $175.00 a month") and "the biggest is Quillgas" in said


def test_the_routes_and_a_bare_payment_on_a_debt():
    route = [p for n, p, *_ in assistant_turn._OWN_TOOLS if n == "bills_said"]
    for said in ("what bills have I paid this month", "how much do I spend on bills a month",
                 "what do my bills come to"):
        assert any(p.match(said) for p in route), said
    found = assistant_turn._PAID_ON_DEBT.match("I paid 200 on the chase card")
    assert found and found.group("b") == "200" and found.group("what") == "chase card"
    assert assistant_turn._DEBT_ASK.match("what do I owe on the chase card").group("debt") == "chase card"
