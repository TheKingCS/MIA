"""A two-hundred-and-eighty-eighth mixed day (2026-12-21): money coming in.

What it is: sweep 288 found "how much have I made from sales this month" saying nothing logged said sales though the
shop had a sale, "did I get paid this week" saying "the last on today", "how much did I spend vs make this month"
going to the model, and "I got a 40 dollar refund from Amazon" only noted.
What it does: checks "sales" alone is every sale (the shop's with them), "today" stands without "on", the in-vs-out
question reaches money_ahead_by, and a refund with its amount is income. How: core/money_periods.made on stand-in
records, core/did_it._on, the route's pattern and `_GOT_REFUND`.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, did_it, money_periods


def test_sales_alone_is_every_sale_the_shop_s_with_them():
    today = date.today()
    budget = SimpleNamespace(all_income=lambda: [SimpleNamespace(entity_id="", date=today.isoformat(), category="Salary",
                                                                 description="Paid", amount=1850.0)])
    ledger = SimpleNamespace(total_revenue=lambda s, e: 85.0, all_revenue=lambda: [])
    said = money_periods.made(SimpleNamespace(budget=budget, ledger=ledger), "how much have I made from sales this month",
                              today=today)
    assert said.startswith("From sales this month: $85.00."), said


def test_today_and_yesterday_stand_without_on():
    assert did_it._on("today") == "today" and did_it._on("yesterday") == "yesterday"
    assert did_it._on("Monday") == "on Monday"


def test_in_versus_out_reaches_money_ahead():
    route = dict((n, p) for n, p, *_ in assistant_turn._OWN_TOOLS)["money_ahead_by"]
    for said in ("how much did I spend vs make this month", "money in vs out last month",
                 "how much did we make and spend this year"):
        assert route.match(said), said


def test_a_refund_with_its_amount_is_income():
    found = assistant_turn._GOT_REFUND.match("I got a 40 dollar refund from Amazon")
    assert found and found.group("a") == "40" and found.group("f") == "Amazon"
    found = assistant_turn._GOT_REFUND.match("got a refund of $12.50 from Walmart yesterday")
    assert found and found.group("a2") == "12.50" and found.group("d2") == "yesterday"
    assert assistant_turn._GOT_REFUND.match("I got a refund") is None
