"""Mixed day sweep two hundred and fifty-three (2026-12-20), the shop's costs: "add $45 for sandpaper to the shop
expenses" went in the household budget, and "I bought $120 of walnut", "how much have I spent on materials this
month" and "what are my shop expenses this month" went to the model. Money said to be the shop's goes in its ledger
through the new add_shop_expense tool (its kind read from what it was for), "bought $N of X" is spending on X, and the
shop's costs over a span are added up (all, or only Materials). Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_three.py
"""
from tests import live_model_check
from core import assistant_turn


def test_money_said_to_be_the_shops_goes_in_its_ledger_with_its_kind():
    context = live_model_check._build_context()
    assert assistant_turn._spent_reply(context, "add $45 for quillgrit sandpaper to the shop expenses") == \
        "Added $45.00 to the shop's costs (Materials) for quillgrit sandpaper."
    assert assistant_turn._spent_reply(context, "log a shop expense of $18 for quill shipping labels") == \
        "Added $18.00 to the shop's costs (Shipping) for quill shipping labels."
    assert assistant_turn._spent_reply(context, "I spent $20 on the quill booth fee for the business") == \
        "Added $20.00 to the shop's costs (Fees) for the quill booth fee."
    kept = [e.description for e in context.ledger.all_expenses()]
    assert "quillgrit sandpaper" in kept and "quill shipping labels" in kept


def test_bought_an_amount_of_something_is_spending_on_it():
    assert assistant_turn._SHOP_COST.match("I spent $120 on walnut for the shop").group("w3") == "walnut"
    assert not assistant_turn._SHOP_COST.match("I spent $30 on groceries")
    context = live_model_check._build_context()
    said = assistant_turn._spent_reply(context, "I bought $12 of quillwire")
    assert said and said.startswith("Recorded $12.00 expense")


def test_the_shops_costs_over_a_span_are_added_up():
    context = live_model_check._build_context()
    assistant_turn._spent_reply(context, "add $7 for quilloak blanks to the shop expenses")
    said = assistant_turn._customers_said(context, "what are my shop expenses this month")
    assert said.startswith("You spent ") and said.find(" for the shop this month") > 0
    assert assistant_turn._customers_said(context, "how much have I spent on materials this month").startswith(
        "You spent ")
    assert assistant_turn._SHOP_MONEY.match("what did I spend on the shop last month").group("span") == " last month"
