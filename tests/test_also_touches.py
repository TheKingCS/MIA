"""
tests.test_also_touches
=========================

Every sheet has "also touches" (core/also_touches.py; UNIFIED_INTELLIGENCE step 4): a money answer gets what the
business is still owed and the quotes out, a repair gets the orders due this week, the business gets filament running
low, the homestead gets an invention that needs him; each from the records' own fields, each once, and a rule that
can't read its records never stops the sheet.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import also_touches
from core.question_plans import Sheet

TODAY = date(2026, 12, 1)


def _shop():
    """A business book with a delivered order part paid, a sent quote and an order due this week."""
    orders = [E(order_id="o1", title="Egg rack", status="Delivered", price=60.0, payment_ids=["r1"], job_ids=[],
                due_date=""),
              E(order_id="o2", title="Coop door kit", status="Open", price=120.0, payment_ids=[], job_ids=[],
                due_date="2026-12-04")]
    quotes = [E(status="Sent", price=450.0), E(status="Draft", price=99.0)]
    ledger = E(all_revenue=lambda: [E(entry_id="r1", amount=20.0, job_id="")])
    return E(business=E(orders=orders, quotes=quotes), ledger=ledger)


def test_a_money_answer_knows_what_the_business_is_owed_and_the_quotes_out():
    lines = also_touches.lines_for(_shop(), ["money month"], TODAY)
    assert lines == [("calculation", "The business is still owed $40.00 on 1 delivered order."),
                     ("fact", "1 quote is out waiting on an answer, worth $450.00.")]


def test_a_repair_knows_the_deliveries_waiting_and_other_answers_get_nothing_extra():
    assert also_touches.lines_for(_shop(), ["the job"], TODAY) == [
        ("fact", "1 order is due in the next week: Coop door kit (2026-12-04).")]
    assert also_touches.lines_for(_shop(), ["habits"], TODAY) == []


def test_lines_go_on_the_sheet_once_and_a_rule_that_cant_read_never_stops_it():
    sheet = Sheet("afford", "Whether you can afford it", composed=["money month"])
    also_touches.add_to(_shop(), sheet, TODAY)
    also_touches.add_to(_shop(), sheet, TODAY)
    assert [f.source for f in sheet.facts] == ["also touches", "also touches"]
    broken = E(business=E(orders=None, quotes=[]))  # a book that can't be read
    assert also_touches.lines_for(broken, ["money month"], TODAY) == []


def test_the_homestead_hears_about_an_invention_that_needs_him(monkeypatch):
    from core import inventions

    inv = E(name="Bed waterer")
    monkeypatch.setattr(inventions, "panel", lambda context, i: {"needs": ["Tank is low: refill it."]})
    context = E(inventions=E(inventions=[inv]))
    assert also_touches.lines_for(context, ["homestead"], TODAY) == [("fact", "Bed waterer: Tank is low: refill it.")]
