"""
tests.test_hundred_fortieth_sweep
===================================

His business asked plainly, through a whole turn (a sweep, 2026-12-03): "who hasn't paid me?", "what do I need to make
this week?", "send an invoice to Sarah", "how much did I sell this month?", "what should I charge for a birdhouse?",
"what's my profit margin on cutting boards?", "how much tax should I set aside?", "what should I make for the
market?" and "what's my income this year?" went to the model. Each now reaches the tool that answers it: who_owes_me,
list_orders, draft_invoice (her order found by its customer's name, only drafted), the shop's sales for the period,
product_margin (only for a product of his), tax_set_aside, what_to_make_next and money_made.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, money_periods
from core.assistant_domain_actions import _action_draft_invoice


def _tool(said):
    """The route his words take with no product book (product_margin's gate sends it on)."""
    return (assistant_turn._own_tool_for(E(assistant_actions=None), said) or (None,))[0]


def test_each_business_question_reaches_its_tool():
    """Who owes him, the orders, the tax, the market and his income, each to its own tool."""
    for said, name in (("who hasn't paid me?", "who_owes_me"), ("who still owes me money?", "who_owes_me"),
                       ("what do I need to make this week?", "list_orders"), ("what orders are due this week?", "list_orders"),
                       ("how much tax should I set aside?", "tax_set_aside"),
                       ("how much should I put away for taxes?", "tax_set_aside"),
                       ("what should I make for the market?", "what_to_make_next"),
                       ("what's my income this year?", "money_made"), ("what was our income last month?", "money_made")):
        assert _tool(said) == name, said
    for said in ("what's my income tax rate?", "who owes me a favor?", "what should I make for dinner?"):
        assert _tool(said) not in ("money_made", "who_owes_me", "what_to_make_next"), said


def test_a_products_charge_cost_and_margin(monkeypatch):
    """Only a product of his: its charge, cost, margin and hour go to product_margin; his time never does."""
    from core import product_pricing

    monkeypatch.setattr(product_pricing, "product_named",
                        lambda context, words: E(name="Birdhouse") if "birdhouse" in words or "cutting" in words else None)
    for said in ("what should I charge for a birdhouse?", "how much did that cutting board cost me to make?",
                 "what's my profit margin on cutting boards?", "how much do I make an hour on cutting boards?"):
        assert _tool(said) == "product_margin", said
    assert _tool("what should I charge for my time?") != "product_margin"
    assert _tool("how much did the roof cost me to make?") != "product_margin"


def test_his_sales_for_a_period():
    """His sales and what the business is doing for a period are the shop's; "how is my business doing?" stays the
    morning page."""
    for said in ("how much did I sell this month?", "what did I sell last week?", "what's my business doing this month?",
                 "how's my business doing this month?"):
        found = assistant_turn._SHOP_MADE.match(said)
        assert found and money_periods.only_period(found.group("rest")), said
    assert not assistant_turn._SHOP_MADE.match("how is my business doing?")
    assert _tool("how is my business doing?") == "business_morning"


def test_an_invoice_to_a_customer_is_only_drafted():
    """"Send an invoice to Sarah": her open order's invoice card, for his press; "bill me later" and "invoice due
    tomorrow" are never one."""
    found = assistant_turn._INVOICE_TO.match("send an invoice to Sarah")
    assert found and found.group("who") == "Sarah"
    assert assistant_turn._INVOICE_TO.match("invoice Mike for the table").group("who") == "Mike"
    for said in ("invoice due tomorrow", "bill me later", "send an invoice to the customer"):
        assert not assistant_turn._INVOICE_TO.match(said), said
    proposed = []
    orders = [E(order_id="o1", title="Dining table", customer_id="c1", status="Delivered", created_at="2026-10-01"),
              E(order_id="o2", title="Bench", customer_id="c1", status="In progress", created_at="2026-11-01"),
              E(order_id="o3", title="Shelf", customer_id="c2", status="In progress", created_at="2026-11-20")]
    book = E(orders=orders, customers=[E(customer_id="c1", name="Sarah Jones"), E(customer_id="c2", name="Mike")])
    actions = E(propose=lambda c, kind, p: proposed.append((kind, p)) or E(summary="Invoice for Bench"))
    said = _action_draft_invoice(E(actions=actions, business=book), {"order": "Sarah"})
    assert proposed == [("order.invoice", {"order_id": "o2"})]
    assert said.startswith("Invoice for Bench. It's waiting for your yes")
