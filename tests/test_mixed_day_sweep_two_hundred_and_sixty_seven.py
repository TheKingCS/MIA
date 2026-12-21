"""Mixed day sweep two hundred and sixty-seven (2026-12-21), the shop: "add a product: walnut spoon 18 dollars", "how
much did I make this week from the shop", "raise the price of cutting boards to 45" (no "$") and "Sarah ordered a
cutting board" (Sarah not a customer yet) went to the model or were refused, and "I spent 30 dollars on wood for the
shop" went in the household budget. Now each is kept or answered in code.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_seven.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_product_is_added_with_its_price_said_any_way():
    context = live_model_check._build_context()
    said = assistant_turn._shop_said(context, "add a product: quillspindle 18 dollars")
    assert said.startswith("Added Quillspindle to your products at $18.00")
    assert assistant_turn._shop_said(context, "add a new product called quillspindle for $20") == \
        "Quillspindle is already one of your products."
    for said in ("add quillchair to my products", "I'm selling quillchairs for $60"):
        assert assistant_turn._ADD_PRODUCT_SAID.match(said), said
    found = assistant_turn._ADD_PRODUCT_SAID.match("I'm making dinner")
    assert found is None or not found.group("p")


def test_a_price_raised_with_no_dollar_sign_is_kept():
    context = live_model_check._build_context()
    assistant_turn._shop_said(context, "add a product: quillladle for $12")
    assert assistant_turn._shop_said(context, "raise the price of quillladle to 15") == \
        "Quillladle now sells for $15.00 (was $12.00)."


def test_the_shop_s_takings_with_the_span_before_the_place_are_every_sale():
    context = live_model_check._build_context()
    said = assistant_turn._shop_said(context, "how much did I make this week from the shop")
    assert said.startswith("The shop took in ") or said == "No sales recorded this week."


def test_an_order_from_someone_not_yet_a_customer_keeps_them_first():
    context = live_model_check._build_context()
    assistant_turn._shop_said(context, "add a product: quillcoaster for $8")
    said = assistant_turn._own_tool_reply(context, "Quillwen ordered a quillcoaster")
    assert said is not None and said.startswith("Added the customer Quillwen. Added the order")
    assert said.count("undo that") == 1
    assert assistant_turn._own_tool_reply(context, "Quillwen ordered pizza") is None


def test_wood_for_the_shop_said_in_dollars_is_a_shop_cost():
    context = live_model_check._build_context()
    said = assistant_turn._spent_reply(context, "I spent 30 dollars on quillwood for the shop")
    assert said is not None and said.startswith("Added $30.00 to the shop's costs")
