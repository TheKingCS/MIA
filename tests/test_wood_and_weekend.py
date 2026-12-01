"""
tests.test_wood_and_weekend
=============================

"What can I make and sell from wood?" in code (core/wood_sell.py; a stubbed sweep, 2026-12-01: it went to the model),
the weekend kept the question plan's (its forecast, wet days and garden; the review), and the typical prices that had
made a firewood rack $766 (concrete blocks as a yard of concrete) and a cold frame's screws a box each
(core/build_cost); and what one product keeps (core/product_pricing.margin), what to make next and the filament
left. Placeholder figures only.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, build_cost, wood_sell


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


def test_wood_to_sell_reaches_its_answer_and_using_wood_or_the_weekend_does_not():
    for words in ("what can I make and sell from wood?", "what woodworking projects sell?",
                  "what can I make from wood to sell?"):
        assert _route(words) == "wood_to_sell", words
    for words in ("what can I make with wood?", "what could I build with scrap wood",
                  "what should I do this weekend?", "what's on this weekend?"):
        assert _route(words) is None, words


def test_each_thing_is_priced_as_it_s_counted():
    assert build_cost.typical_price("concrete blocks") == 2.5
    assert build_cost.typical_price("concrete") == 185.0
    assert build_cost.typical_price("polycarbonate screws with washers") == 0.3
    assert build_cost.typical_price("hardware cloth staples or screws with washers", "boxes") == 8.0
    assert build_cost.typical_price("exterior screws or ring-shank nails (1 1/2 to 2 in)", "boxes of 350") is None
    assert build_cost.typical_price("2x2 x 12 ft") > build_cost.typical_price("2x2 x 8 ft")
    assert build_cost.typical_price("1/2 x 8 in carriage bolts") > build_cost.typical_price("3/8 x 4 in carriage bolts")


def test_the_wood_answer_is_his_wood_goods_and_the_builds_priced(monkeypatch):
    monkeypatch.setattr("core.make_next.ranked", lambda context, today=None: [
        {"name": "Farm-fresh eggs", "sold": 70, "low": True}, {"name": "Cedar cutting board", "sold": 3, "low": False}])
    said = wood_sell.say(E(materials=None, prices=None))
    assert said.startswith("Your wood goods already selling: Cedar cutting board, 3 sold in the last 90 days.")
    assert "eggs" not in said
    assert "Builds I can work out for you, with their materials' cost: a 4 by 8 raised bed about $" in said
    assert "picnic table" in said and "your hours at your rate" in said


def test_what_one_product_keeps_a_piece_and_an_hour_against_his_rate(monkeypatch):
    """A sweep (2026-12-01): "am I making money on cutting boards?" had reached the rentals plan; now the product's
    price, materials and minutes a piece, what it keeps a piece and an hour, and against his rate."""
    from core import product_pricing

    board = E(product_id="b", name="Cutting Board", base_price=40.0)
    context = E(products=E(all_products=lambda: [board]),
                config=E(get=lambda key, default=None: 30 if key == "workshop.labor_rate_per_hour" else default))
    monkeypatch.setattr(product_pricing, "per_piece", lambda c: {"b": {"materials": 8.0, "hours": 1.5, "timed": True}})
    said = product_pricing.margin(context, "am I making money on cutting boards?")
    assert said.startswith("Cutting Board: sells at $40.00, takes about $8.00 in materials and 90 minutes a piece, so "
                           "it keeps about $32.00 a piece, about $21.33 an hour. That's under your $30.00 an hour.")
    assert "it would sell for about $53.00" in said
    assert product_pricing.margin(context, "am I making money on rentals?") is None
    for words, name in (("am I making money on cutting boards?", "product_margin"),
                        ("what should I make next?", "what_to_make_next"),
                        ("how much filament do I have left?", "filament")):
        assert _route(words) == name, words
