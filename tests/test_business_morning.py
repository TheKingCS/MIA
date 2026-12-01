"""
tests.test_business_morning
=============================

The business part of his morning (core/business_morning, the business desk's step 1): yesterday's sales and payments,
new orders and customers; quotes a week past when they were sent with no answer (an expired one said as expired),
orders due today or late and not delivered, money owed on delivered orders; nothing said for a business with nothing
in it, the morning briefing carrying it after the day with what waits said Mondays or when it's new, and his words
reaching it (never "my business plan" or a bare "what came in yesterday").
"""

from datetime import date, datetime
from types import SimpleNamespace

from core import business_morning as bm, morning_briefing
from tests.test_crafting import shop  # noqa: F401  (the fixture)

TODAY = date(2026, 12, 2)  # a Wednesday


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
    quote.status, quote.sent_at = "Sent", "2026-11-23T10:00:00"
    fresh = book.add_quote("Shelf")
    fresh.status, fresh.sent_at = "Sent", "2026-11-30T10:00:00"  # two days: not yet
    gone = book.add_quote("Old mantel", valid_until="2026-11-15")
    gone.status, gone.sent_at = "Sent", "2026-10-01T10:00:00"  # expired: said as expired, not waiting
    book.add_quote("Draft only").created_at = "2026-11-01T10:00:00"  # never sent: not waiting
    for title, due, status in (("Bench", "2026-12-02", "Building"), ("Chairs", "2026-11-28", "Ready"),
                               ("Old shelf", "2026-11-01", "Delivered"), ("Gone", "2026-11-01", "Cancelled"),
                               ("Someday", "", "Open")):
        order = book.add_order(title, customer_id=old.customer_id, status=status, due_date=due, price=200)
        order.created_at = "2026-11-01T10:00:00"
    got = bm.page(shop, TODAY)
    assert got["paid"] == [120, 30] and got["paid_total"] == 150
    assert got["customers"] == ["Ann"] and got["orders"] == ["Walnut table"]
    assert got["quotes"] == [("Cedar sign", 9)] and got["expired"] == ["Old mantel"] and got["due_today"] == ["Bench"]
    assert got["late"] == [("Chairs", "2026-11-28")]
    assert [l["title"] for l in got["owed"]] == ["Old shelf"] and got["owed_total"] == 200
    assert bm.line(shop, TODAY) == (
        "The business: yesterday $150.00 came into the workshop's books from 2 sales and payments; 1 new order "
        "(Walnut table); 1 new customer (Ann). Waiting on you: 1 quote sent with no answer (the oldest, Cedar sign, "
        "sent 9 days ago); Bench due today; Chairs (due Nov 28) past due and not delivered; $200.00 owed on 1 "
        "delivered order (chase Bob's Old shelf first); 1 sent quote past its good-until date (Old mantel): renew or "
        "mark declined.")


def test_a_quote_counts_from_when_it_was_sent_not_when_it_was_made(shop):  # noqa: F811
    book = _book(shop)
    quote = book.add_quote("Gate")
    quote.created_at = "2026-09-01T10:00:00"
    book.update_quote(quote.quote_id, status="Sent")
    assert quote.sent_at[:10] == date.today().isoformat()
    assert bm.page(shop, date.today())["quotes"] == []  # sent today: not waiting, however old the draft
    book.update_quote(quote.quote_id, sent_at="2020-01-01", notes="a note")  # never set from a form
    assert quote.sent_at[:10] == date.today().isoformat()


def test_a_business_with_nothing_in_it_says_nothing_in_the_morning(shop):  # noqa: F811
    _book(shop)
    assert bm.line(shop, TODAY) == ""
    assert bm.say(shop, TODAY).startswith("The business: nothing came in yesterday")
    assert bm.page(SimpleNamespace(), TODAY) is None and bm.line(SimpleNamespace(), TODAY) == ""
    assert bm.say(SimpleNamespace(), TODAY).startswith("The business book isn't on this MIA")


def test_in_the_briefing_what_waits_is_said_mondays_or_when_its_new(shop):  # noqa: F811
    book = _book(shop)
    order = book.add_order("Chairs", status="Ready", due_date="2026-11-28", price=0)
    order.created_at = "2026-11-20T09:00:00"  # made well before, whatever the real day is: never "new yesterday"
    assert bm.line(shop, TODAY, weekly=True) == ""  # late since last week, nothing new: not today
    assert "Chairs (due Nov 28) past due" in bm.line(shop, date(2026, 11, 30), weekly=True)  # a Monday
    assert "past due" in bm.line(shop, date(2026, 11, 29), weekly=True)  # late since yesterday: new
    assert "past due" in bm.line(shop, TODAY)  # asked: always all of it
    order.due_date = "2026-12-02"
    assert "Chairs due today" in bm.line(shop, TODAY, weekly=True)


def test_the_morning_briefing_carries_the_business_after_the_day(shop, monkeypatch):  # noqa: F811
    from core import weather

    monkeypatch.setattr(weather, "card", lambda context: {})
    monkeypatch.setattr(morning_briefing, "day_today", lambda context, today: "")
    _book(shop)
    now = datetime(2026, 12, 2, 7, 0)
    assert morning_briefing.briefing(shop, now) == ""  # nothing at all: no briefing
    shop.ledger.add_revenue(80, "sign", date="2026-12-01")
    assert morning_briefing.briefing(shop, now).startswith(
        "Good morning. Nothing on today's list. The business: yesterday $80.00 came into the workshop's books from 1 "
        "sale or payment.")


def test_his_words_reach_it_and_his_business_plan_or_the_mail_do_not(shop):  # noqa: F811
    from core import assistant_turn

    pattern = next(p for name, p, _ in assistant_turn._OWN_TOOLS if name == "business_morning")
    for words in ("how's the business this morning?", "how is my business doing", "business update",
                  "give me a business update", "any business updates?", "how did the business do yesterday",
                  "what came into the business yesterday?", "give me the business rundown",
                  "how are my businesses doing today"):
        assert pattern.search(words), words
    for words in ("how's the business plan coming", "what's my business plan", "how is my neighbor's business doing",
                  "what came in the mail yesterday", "what came in yesterday?", "what is my business today",
                  "how's my business partner", "remind me to give a business update"):
        assert not pattern.search(words), words
