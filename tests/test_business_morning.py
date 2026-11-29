"""
tests.test_business_morning
=============================

The business part of his morning (core/business_morning, the business desk's step 1): yesterday's payments, new
orders and customers; quotes sent with no answer five days on, orders due today or late and not delivered, money owed
on delivered orders; nothing said for a business with nothing in it, the morning briefing carrying it after the day,
and his words reaching it (never "my business plan").
"""

from datetime import date, datetime
from types import SimpleNamespace

from core import business_morning as bm, morning_briefing
from tests.test_crafting import shop  # noqa: F401  (the fixture)

TODAY = date(2026, 12, 2)


def _book(shop):  # noqa: F811
    """His business book, in the shop's folder."""
    from core.business_book import BusinessBook

    shop.business = BusinessBook(shop, data_dir=shop.home_dir)
    return shop.business


def test_what_came_in_yesterday_and_what_waits_on_him(shop):  # noqa: F811
    book = _book(shop)
    ann = book.add_customer("Ann")
    ann.created_at = "2026-12-01T09:00:00"
    old = book.add_customer("Bob")
    old.created_at = "2026-06-01T09:00:00"
    shop.ledger.add_revenue(120, "deposit", date="2026-12-01")
    shop.ledger.add_revenue(30, "market", date="2026-12-01")
    shop.ledger.add_revenue(500, "last week", date="2026-11-24")
    new = book.add_order("Walnut table", customer_id=ann.customer_id, status="Open", due_date="2026-12-20")
    new.created_at = "2026-12-01T10:00:00"
    quote = book.add_quote("Cedar sign", customer_id=old.customer_id)
    quote.status, quote.created_at = "Sent", "2026-11-23T10:00:00"
    fresh = book.add_quote("Shelf")
    fresh.status, fresh.created_at = "Sent", "2026-11-30T10:00:00"  # two days: not yet
    book.add_quote("Draft only").created_at = "2026-11-01T10:00:00"  # never sent: not waiting
    for title, due, status in (("Bench", "2026-12-02", "Building"), ("Chairs", "2026-11-28", "Ready"),
                               ("Old shelf", "2026-11-01", "Delivered"), ("Gone", "2026-11-01", "Cancelled")):
        order = book.add_order(title, customer_id=old.customer_id, status=status, due_date=due, price=200)
        order.created_at = "2026-11-01T10:00:00"
    got = bm.page(shop, TODAY)
    assert got["paid"] == [120, 30] and got["paid_total"] == 150
    assert got["customers"] == ["Ann"] and got["orders"] == ["Walnut table"]
    assert got["quotes"] == [("Cedar sign", 9)] and got["due_today"] == ["Bench"]
    assert got["late"] == [("Chairs", "2026-11-28")]
    assert [l["title"] for l in got["owed"]] == ["Old shelf"] and got["owed_total"] == 200
    said = bm.line(shop, TODAY)
    assert said.startswith("The business: yesterday $150.00 came in from 2 payments; 1 new order (Walnut table); "
                           "1 new customer (Ann). Waiting on you: 1 quote sent with no answer (the oldest, Cedar sign, "
                           "made 9 days ago); Bench due today; Chairs (due 2026-11-28) past due and not delivered; "
                           "$200.00 owed on 1 delivered order (chase Bob's Old shelf first).")


def test_a_business_with_nothing_in_it_says_nothing_in_the_morning(shop):  # noqa: F811
    _book(shop)
    assert bm.line(shop, TODAY) == ""
    assert bm.say(shop, TODAY).startswith("The business: nothing came in yesterday")
    assert bm.page(SimpleNamespace(), TODAY) is None and bm.line(SimpleNamespace(), TODAY) == ""
    assert bm.say(SimpleNamespace(), TODAY).startswith("The business book isn't on this MIA")


def test_the_morning_briefing_carries_the_business_after_the_day(shop, monkeypatch):  # noqa: F811
    from core import weather

    monkeypatch.setattr(weather, "card", lambda context: {})
    monkeypatch.setattr(morning_briefing, "day_today", lambda context, today: "")
    _book(shop)
    now = datetime(2026, 12, 2, 7, 0)
    assert morning_briefing.briefing(shop, now) == ""  # nothing at all: no briefing
    shop.ledger.add_revenue(80, "sign", date="2026-12-01")
    assert morning_briefing.briefing(shop, now).startswith(
        "Good morning. Nothing on today's list. The business: yesterday $80.00 came in from 1 payment.")


def test_his_words_reach_it_and_his_business_plan_does_not(shop):  # noqa: F811
    from core import assistant_turn

    pattern = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "business_morning")
    for words in ("how's the business this morning?", "how is my business doing", "business update",
                  "what came in yesterday?", "give me the business rundown", "how are my businesses doing today"):
        assert pattern.search(words), words
    for words in ("how's the business plan coming", "what's my business plan", "how is my neighbor's business doing",
                  "what came in the mail yesterday"):
        assert not pattern.search(words), words
