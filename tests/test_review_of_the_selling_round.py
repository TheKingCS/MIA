"""
tests.test_review_of_the_selling_round
========================================

A fresh review of the selling round (2026-12-02) found the firewood-delivery fix refusing real builds ("a split rail
fence", "a woodshed for 4 cords", "a shed delivered"), "for 3 months" read as a price of $3, "10 grand" as $10,
eggs at 6 a dozen counted one by one, 50 cents as $50, a cost said "12 in materials" missed, a loss called "as much
as they bring", plain eggs and grocery staples taken by the market prices, and "how much to charge for firewood
delivery" still missed. Also older: a firewood shed priced as a rack, a $40 rack said as "$0". Each case is here.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_plan_actions, assistant_turn, build_cost, money_math


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_builds_with_split_cords_or_delivery_keep_their_quote():
    """Only firewood itself (no rack, shed or lean-to named) is refused; a firewood shed is a building."""
    for words in ("how much would it cost to build a split rail fence 100 feet?",
                  "how much would it cost to build a 12 by 16 woodshed for 4 cords?",
                  "how much would a 6 by 8 chicken coop with split doors cost?"):
        assert assistant_plan_actions.structure_for(words) and not assistant_plan_actions._NOT_BUILDING.search(words), \
            words
    assert assistant_plan_actions.structure_for("how much would a 10 by 12 firewood shed cost?") != "firewood_rack"
    assert assistant_plan_actions.structure_for("how much would a 10x12 firewood lean-to cost?") == "lean_to"
    assert assistant_plan_actions.cost_reply(None, "how much should I charge for firewood delivery?") is None
    assert build_cost._round(40) == 40 and build_cost._round(2340) == 2300


def test_sales_needed_reads_prices_targets_dozens_cents_and_costs():
    """Each misreading the review found, now read as meant."""
    for tail in ("for 3 months at 40 each?", "for 4 weeks at 40 each?", "at 2 markets at 40 each?"):
        said = money_math.sales_needed(None, f"how many cutting boards do I need to sell to make 500 {tail}")
        assert said.startswith("13 cutting boards at $40 each"), tail
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 10 grand at 40 "
                                         "each?").startswith("250 cutting boards")
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 20% profit?") is None
    assert money_math.sales_needed(None, "how many eggs do I need to sell to make 100 at 6 a dozen?").startswith(
        "17 dozen eggs at $6 a dozen")
    assert money_math.sales_needed(None, "how many eggs do I need to sell to make 100 at 50 cents each?").startswith(
        "200 eggs at $0.50 each")
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 500 at 40 each, 12 in "
                                         "materials?").startswith("18 cutting boards")
    assert "a loss of $2" in money_math.sales_needed(None, "how many cutting boards do I need to sell to make 500 at 10 "
                                                           "each costing 12?")
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 40 at 40 each").startswith(
        "1 cutting board at")
    assert money_math.sales_needed(None, "how many cutting boards do I need to sell to make 0 at 40 each?") is None


def test_the_routes_leave_his_eggs_and_the_store_alone():
    """Plain eggs in any words, beef and tomatoes a pound: not the farm table; firewood "to charge" and raw milk
    without "worth" reach theirs."""
    for words in ("how much can I charge for eggs?", "how much should I sell eggs for?", "how much should I ask for "
                  "eggs?", "how much is beef per pound?", "how much is pork a pound?", "how much are tomatoes a pound?"):
        assert (_route(words) or ("",))[0] != "farm_price", words
    assert _route("how much to charge for firewood delivery?") == ("firewood_price", True)
    assert _route("how much is a gallon of raw milk?") == ("farm_price", True)
    assert _route("how many cutting boards do I need to sell to pay for a 1500 table saw?") == ("sales_needed", True)
