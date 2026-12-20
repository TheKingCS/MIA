"""Mixed day sweep two hundred and fifty (2026-12-20), the shop's products: "what's the price of the cutting board",
"what products do I have" and "add a new product: cherry spoon, $25" went to the model. A product of his asked by
price says its price and stock (a plural either way), what he has for sale is listed, and a product is added with
its price. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_fifty.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_product_asked_by_price_says_its_price_and_stock():
    context = live_model_check._build_context()
    context.products.add_product(name="Quillspoon", quantity_in_stock=3, base_price=25.0)
    assert assistant_turn._product_price(context, "what's the price of the quillspoon?") == \
        "Quillspoon: $25.00 each. 3 in stock."
    assert assistant_turn._product_price(context, "how much do I sell quillspoons for") == \
        "Quillspoon: $25.00 each. 3 in stock."
    assert assistant_turn._product_price(context, "what's the price of the quillnothing") is None


def test_a_product_with_no_price_says_so():
    context = live_model_check._build_context()
    context.products.add_product(name="Quillbowl")
    said = assistant_turn._product_price(context, "what do I charge for a quillbowl")
    assert said.startswith("Quillbowl has no price saved yet.") and said.endswith("None in stock right now.")


def test_his_products_listed_and_one_added_with_its_price():
    assert assistant_turn._PRODUCTS_ASK.match("what products do I have?")
    assert assistant_turn._PRODUCTS_ASK.match("how much inventory do I have for sale")
    found = assistant_turn._ADD_PRODUCT.match("add a new product: cherry spoon, $25")
    assert found.group("name") == "cherry spoon" and found.group("price") == "25"
    assert assistant_turn._ADD_PRODUCT.match("add a product called walnut board for $85.50").group("price") == "85.50"
