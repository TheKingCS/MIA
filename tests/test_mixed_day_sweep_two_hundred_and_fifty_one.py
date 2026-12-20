"""Mixed day sweep two hundred and fifty-one (2026-12-20), more of the shop: "mark the cutting board sold out", "I sold
2 cutting boards at the craft fair for $160", "how much did I make at the craft fair", "how much have cutting boards
made me this year", "set the cutting board price to $45" and "what's my etsy revenue this month" went to the model,
and sweep 250's "say 'the X sells for $40'" offered a price change she had no tool for. A product sold out goes to 0
in stock, a sale keeps where it sold, the takings at a place or from one product are added up from the ledger, and a
product's own price is set (the new set_product_price tool). Run with:
pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_one.py
"""
from tests import live_model_check
from core import assistant_turn


def test_a_product_marked_sold_out_goes_to_zero_in_stock():
    context = live_model_check._build_context()
    context.products.add_product(name="Quillstool", quantity_in_stock=4, base_price=60.0)
    assert assistant_turn._shop_said(context, "mark the quillstool sold out") == \
        "Quillstool is marked sold out: 0 in stock (there were 4)."
    assert assistant_turn._shop_said(context, "we're out of quillstools") == "Quillstool is already at 0 in stock."
    assert assistant_turn._shop_said(context, "we're out of quillnothing") is None


def test_a_sale_keeps_its_place_and_the_takings_there_add_up():
    assert assistant_turn._SOLD_ONE.match("I sold 2 cutting boards at the craft fair for $160").group("w") == \
        "the craft fair"
    assert assistant_turn._SOLD_ONE.match("I sold a cutting board for $40 at the market").group("w2") == "the market"
    assert not assistant_turn._SOLD_ONE.match("sold a shelf for $50 on monday")
    context = live_model_check._build_context()
    context.products.add_product(name="Quilltray", quantity_in_stock=5, base_price=30.0)
    said = context.assistant_actions.execute(context, "record_sale", {"product_name": "Quilltray", "quantity": 2,
                                                                      "amount": 60, "where": "the quill fair"})
    assert said == "Recorded a sale of 2 'Quilltray' for $60.00 at the quill fair."
    assert assistant_turn._shop_said(context, "how much did I make at the quill fair") == \
        "You took in $60.00 at the quill fair, over 1 sale."
    assert assistant_turn._shop_said(context, "how much have quilltrays made me this year") == \
        "Quilltray brought in $60.00 this year: 2 sold over 1 sale."
    assert assistant_turn._shop_said(context, "how much did I make at work") is None


def test_a_products_own_price_is_set_by_voice():
    context = live_model_check._build_context()
    context.products.add_product(name="Quillcrate", quantity_in_stock=1, base_price=40.0)
    assert assistant_turn._shop_said(context, "set the quillcrate price to $45") == \
        "Quillcrate now sells for $45.00 (was $40.00)."
    assert assistant_turn._shop_said(context, "the quillcrate sells for $45 now") == "Quillcrate already sells for $45.00."
    assert assistant_turn._SET_PRICE.match("raise the price of the walnut board to $90")
