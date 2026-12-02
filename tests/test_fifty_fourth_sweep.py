"""
tests.test_fifty_fourth_sweep
===============================

A selling sweep (2026-12-02): firewood delivered priced as firewood (never a firewood rack's size asked), duck eggs,
honey by the pound and raw milk at the market's usual prices (core/farm_prices, raw milk with its legal note), his
own eggs still priced from his costs, and how many of a thing to sell to make a sum (core/money_math.sales_needed):
by the price and cost said, his own product's price, or a good's usual price as a range.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_plan_actions, assistant_turn, farm_prices, money_math


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_market_prices_for_duck_eggs_honey_raw_milk_and_firewood_delivered():
    """Each to its price; his own eggs stay the cost-floor answer; a firewood rack still a build."""
    for words, name in (("how much to charge for a dozen duck eggs?", "farm_price"),
                        ("how much is honey per pound?", "farm_price"),
                        ("how much is a gallon of raw milk worth?", "farm_price"),
                        ("how much should I charge for firewood delivery?", "firewood_price"),
                        ("how much should I charge for a cord of wood split and delivered?", "firewood_price")):
        assert _route(words) == (name, True), words
    assert farm_prices.named("a gallon of raw milk") == "raw milk"
    assert "legal only in some states" in farm_prices.GOODS["raw milk"][2]
    assert (_route("how much should I charge for eggs?") or ("",))[0] != "farm_price"
    assert assistant_plan_actions.cost_reply(None, "how much should I charge for firewood delivery?") is None
    assert "a 10 by 12 firewood rack" in assistant_plan_actions.cost_reply(None, "how much would a firewood rack cost to "
                                                                                 "build?")


def test_how_many_to_sell_to_make_a_sum():
    """The price and cost said, a period carried through, a farm good's usual range said with its own unit ("13 to
    20 dozen"), none without a target."""
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 500 at 40 each costing "
                                         "12").startswith("18 cutting boards at $40 each ($28 kept a piece")
    assert money_math.sales_needed(None, "how many birdhouses would I have to sell to make 300 a month at 25 "
                                         "each") == "12 birdhouses a month at $25 each to make $300 a month."
    assert money_math.sales_needed(None, "how many dozen eggs do I need to sell to make 100 a week").startswith(
        "Eggs at the usual $5 to $8 a dozen: about 13 to 20 dozen a week")
    assert money_math.sales_needed(None, "how many dozen eggs do I need to sell to pay for feed?") is None
    assert _route("how many cutting boards do I need to sell to make 500?") == ("sales_needed", True)
