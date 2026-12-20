"""Mixed day sweep two hundred and fifty-two (2026-12-20), customers and the shop's money: "add Sarah as a customer",
"who are my customers", "Sarah ordered 2 cutting boards for $90", "what did Sarah order", "Sarah paid me $90", "mark
Sarah's order shipped", "what's my revenue this month" and "how much profit did I make this month" went to the
model. A customer is added (never twice), his customers are listed, a customer's order is read back, paid and marked
shipped (taking one and marking it ready stay sweep 145's routes), and the shop's revenue and profit over a span
come from the ledger. A payment from someone who isn't a
customer stays the model's. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_two.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_customer_is_added_once_and_listed():
    context = live_model_check._build_context()
    said = assistant_turn._customers_said(context, "add Quillmarta as a customer")
    assert said.startswith("Added the customer Quillmarta.")
    assert assistant_turn._customers_said(context, "add quillmarta as a customer") == \
        "Quillmarta is already one of your customers."
    assert "Quillmarta" in assistant_turn._customers_said(context, "who are my customers?")


def test_a_customers_order_is_read_back_paid_and_marked_shipped():
    context = live_model_check._build_context()
    customer = context.business.add_customer("Quillnoor")
    context.business.add_order("2 quill trays", customer_id=customer.customer_id, quantity=2, price=90.0)
    assert "2 quill trays for Quillnoor" in assistant_turn._customers_said(context, "what did Quillnoor order")
    assert assistant_turn._customers_said(context, "Quillnoor paid me $90").startswith("Payment recorded: $90.00.")
    assert assistant_turn._customers_said(context, "I shipped Quillnoor's order").startswith(
        "2 quill trays: shipped (marked delivered).")
    assert assistant_turn._customers_said(context, "mark Quillnoor's order ready") is None  # sweep 145's route


def test_a_payment_from_someone_not_a_customer_is_left_to_the_model():
    context = live_model_check._build_context()
    assert assistant_turn._customers_said(context, "Quillzed paid me $90") is None
    assert assistant_turn._customers_said(context, "I shipped Quillzed's order") is None


def test_the_shops_revenue_and_profit_over_a_span_come_from_the_ledger():
    assert assistant_turn._SHOP_MONEY.match("what's my revenue this month").group("span") == " this month"
    assert assistant_turn._SHOP_MONEY.match("how much profit did I make")
    context = live_model_check._build_context()
    said = assistant_turn._customers_said(context, "how much profit did I make this month")
    assert said.startswith("The shop's profit this month: ")
    assert assistant_turn._customers_said(context, "what's my revenue this month").startswith("The shop took in ")
