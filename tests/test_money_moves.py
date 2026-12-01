"""
tests.test_money_moves
========================

The homestead's money in his words (core/money_moves.py, core/production.paying): "how do I make more money?" is the
levers his records show, most money first (owed, quotes waiting, customers due, prices too low, his best work an
hour), and what to log when there are none; "is the homestead paying for itself?" is twelve months of food at his
store prices and sales against feed and the workshop, with what isn't counted said; what he can sell at a market,
from his records; the garden's month, the market and his best money maker routed in code.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

from core import money_moves, production

TODAY = date(2026, 12, 20)


def test_the_levers_his_records_show_come_most_money_first(monkeypatch):
    order = E(order_id="o1", status="Delivered", price=300.0, payment_ids=[], job_ids=[], title="Bench")
    monkeypatch.setattr("core.quote_followups.due", lambda c, t: [
        {"quote": E(price=1200.0, title="Deck"), "step": "first", "days": 8}])
    monkeypatch.setattr("core.ready_to_buy.ranked", lambda c, t: [{"name": "Tom", "offer": "Egg rack"}])
    monkeypatch.setattr("core.product_pricing.checked", lambda c: [
        {"name": "Birdhouse", "price": 20.0, "floor": 32.0, "gap": 12.0, "known": True}])
    monkeypatch.setattr("core.hourly_earnings.per_job", lambda c: ([{"name": "Cutting boards", "per_hour": 41.0}], []))
    monkeypatch.setattr("core.shelf_plan.for_shop", lambda c, t: [])
    context = E(business=E(orders=[order]), ledger=E(all_revenue=lambda: []))
    said = money_moves.say(context, TODAY)
    assert said.startswith("From your records, most money first: 1. Follow up 1 quote worth $1,200.00")
    assert "2. Collect what's owed: $300.00 on 1 delivered order" in said
    assert "Birdhouse sells at $20.00, under the $32.00" in said and "Cutting boards made $41.00 an hour" in said
    assert "Tom (usually Egg rack)" in said


def test_with_no_levers_in_his_records_it_says_what_to_log():
    assert money_moves.say(E(), TODAY).startswith("Your records don't show a lever yet")


def test_paying_for_itself_weighs_a_years_food_and_sales_against_its_costs(monkeypatch):
    monkeypatch.setattr(production, "made", lambda c, t, back=0, to_day=0: {
        "eggs": 120.0, "harvest_lb": 0.0, "jars": 0.0, "prints": 0, "builds": 0, "fish": 0})
    monkeypatch.setattr(production, "money", lambda c, t, back=0: {"sold": 10.0, "feed": 30.0, "workshop_spent": 0.0})
    monkeypatch.setattr(production, "prices", lambda c: {"eggs": 5.0, "harvest": None, "jars": None})
    said = production.paying(E(), TODAY)
    # 12 months x 10 dozen at $5 = $600 of food, $120 sold, $360 of feed
    assert said.startswith("Over the last twelve full months, it's ahead by $360.00: $600.00 of food you kept, at your "
                           "store prices, and $120.00 in sales, against $360.00 of feed")
    assert said.endswith("Not counted: your time, and any cost you haven't logged (seed, fencing, fuel).")


def test_both_are_answered_in_code_in_his_words():
    from core import assistant_turn
    from core.parity import desktop_registry

    context = E(assistant_actions=desktop_registry())
    assert assistant_turn._own_tool_reply(context, "is the homestead paying for itself?").startswith("Nothing to weigh")
    assert assistant_turn._own_tool_reply(context, "how do I make more money from the homestead?").startswith(
        "Your records don't show a lever yet")


def test_what_he_can_sell_at_the_market_is_what_his_records_hold(monkeypatch):
    from core import market_offer

    monkeypatch.setattr("core.web_craft.goods_section", lambda c: {"goods": [
        {"on_hand": 6, "on_hand_text": "6 jars", "name": "Strawberry jam"}]})
    monkeypatch.setattr(production, "made", lambda c, t, back=0, to_day=0: {"eggs": 60.0})
    products = E(all_products=lambda: [E(name="Birdhouse", quantity_in_stock=2, base_price=25.0),
                                       E(name="Shelf", quantity_in_stock=0, base_price=60.0)])
    said = market_offer.say(E(products=products), TODAY)
    assert said.startswith("What you have to sell, from your records: Homestead goods: 6 jars of Strawberry jam; "
                           "From the workshop: 2 Birdhouse at $25.00; Eggs: 5 dozen collected this month")
    assert "Shelf" not in said


def test_the_garden_month_the_market_and_the_best_money_maker_are_routed_in_code():
    from core import assistant_turn

    assert assistant_turn._HOMESTEAD_MONTH.match("what should I do in the garden this month?")
    assert not assistant_turn._HOMESTEAD_MONTH.match("what should I do in the garden this week?")
    routes = {name: pattern for name, pattern, _words in assistant_turn._OWN_TOOLS}
    assert routes["market_offer"].search("what can I sell at the farmers market?")
    assert routes["earnings_per_hour"].search("what's the most profitable thing I make?")
