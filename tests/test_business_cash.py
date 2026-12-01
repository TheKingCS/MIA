"""
tests.test_business_cash
==========================

The business's money watched (core/business_cash.py; BUSINESS_DESK plan step 5): a charge far past its category's
usual, money owed two weeks after delivery (never on an Etsy order: Etsy took its payment), and a month heading well
short of usual, each judged against his own ledger; an expense with no category never stops it; offered through the
daily check `unusual`, on the Business page and by voice.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace as E

import pytest

from core import business_cash
from tests.engine_world import build_world

TODAY = date(2026, 11, 20)


def _charge(amount, day, category="Materials", entry_id=""):
    """An expense entry as the ledger keeps one."""
    return E(entry_id=entry_id or f"e{amount}{day}", amount=amount, category=category, description="", date=day)


def test_a_charge_three_times_its_usual_is_out_of_pattern_and_a_usual_one_isnt():
    history = [_charge(a, f"2026-{m:02d}-05") for a, m in ((40, 6), (45, 7), (50, 8), (42, 9))]
    big = _charge(300, "2026-11-18")
    found = business_cash.odd_charges(history + [big, _charge(55, "2026-11-19")], TODAY)
    assert [f["entry"] for f in found] == [big] and found[0]["usual"] == 43.5
    assert business_cash.odd_charges(history[:3] + [big], TODAY) == []  # too little history to know its usual
    assert business_cash.odd_charges(history + [_charge(300, "2026-11-01")], TODAY) == []  # older than a week


def test_a_month_heading_short_is_said_only_from_the_tenth_with_two_usual_months():
    revenue = [E(amount=1000, date="2026-08-15"), E(amount=1200, date="2026-09-15"), E(amount=800, date="2026-10-15"),
               E(amount=300, date="2026-11-04")]
    short = business_cash.month_short(revenue, TODAY)
    assert short == {"so_far": 300, "pace": 450.0, "usual": 1000.0}
    assert business_cash.month_short(revenue, date(2026, 11, 9)) is None  # too early in the month to say
    assert business_cash.month_short(revenue + [E(amount=500, date="2026-11-19")], TODAY) is None  # on pace
    assert business_cash.month_short(revenue[2:], TODAY) is None  # one usual month isn't a usual


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the business book and Sarah's delivered planter, $60, nothing paid, and the customer
    care record watching since before it was delivered (so its delivery day is known)."""
    from core.business_book import BusinessBook

    world = build_world(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    sarah = world.business.add_customer("Sarah Jones", email="sarah@example.com")
    world.order = world.business.add_order("Mini planter", customer_id=sarah.customer_id, price=60)
    world.business.update_order(world.order.order_id, status="Delivered")
    from core import customer_care
    customer_care._keep(world, {"started": "2026-01-01"})  # watching since before it was delivered
    return world


def test_money_owed_two_weeks_after_delivery_is_said_and_on_the_page(shop):
    from core import customer_care
    from core.web_business import business_page

    customer_care.notice_deliveries(shop, date(2026, 11, 10))
    assert business_cash.late_payments(shop, TODAY) == []  # ten days: not late yet
    late = business_cash.late_payments(shop, date(2026, 11, 24))
    assert late[0]["owed"] == 60 and late[0]["days"] == 14
    words = business_cash.say(shop, date(2026, 11, 24))
    assert "is still owed on Mini planter from Sarah Jones, delivered 14 days ago" in words
    page = business_page(shop, date(2026, 11, 24))
    assert page["cash_watch"][0]["title"] == "Mini planter: still owed"


def test_an_etsy_order_is_never_owed_since_etsy_took_its_payment(shop):
    from core import customer_care

    shop.business.update_order(shop.order.order_id, notes="Etsy order 123, sold 11/01/2026")
    customer_care.notice_deliveries(shop, date(2026, 11, 1))
    assert business_cash.late_payments(shop, date(2026, 11, 24)) == []


def test_an_expense_with_no_category_never_stops_the_check():
    history = [_charge(40, f"2026-{m:02d}-05", category="") for m in (6, 7, 8, 9)]
    assert len(business_cash.odd_charges(history + [_charge(300, "2026-11-18", category="")], TODAY)) == 1


def test_the_unusual_check_carries_the_business_findings_and_voice_says_all_is_well(shop):
    from core import customer_care, unusual
    from core.assistant_business_voice_actions import _business_cash

    customer_care.notice_deliveries(shop, date(2026, 11, 1))
    assert any(f["kind"] == "business_late" for f in unusual.findings(shop, TODAY))
    shop.business.update_order(shop.order.order_id, status="Cancelled")
    assert _business_cash(shop, {}).startswith("Nothing in the business's money looks off")
