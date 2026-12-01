"""
tests.test_ready_to_buy
=========================

Ready to buy more (core/ready_to_buy.py; BUSINESS_DESK plan step 6): a repeat customer's score climbs through their
usual gap between orders, peaks as it passes and fades to nothing at twice it; an open order means they're buying
now; two orders are held below certainty; an Etsy order counts from the day it sold; said with why and what they
order most, on the page and by voice.
"""

from __future__ import annotations

from datetime import date

import pytest

from core import ready_to_buy
from tests.engine_world import build_world

TODAY = date(2026, 11, 30)


def test_the_score_climbs_through_the_usual_gap_and_fades_after_it():
    days = [date(2026, 5, 1), date(2026, 6, 30), date(2026, 8, 29)]  # every 60 days
    assert ready_to_buy.score(days, date(2026, 9, 28))["score"] == 50
    assert ready_to_buy.score(days, date(2026, 10, 28)) == {"score": 100, "gap": 60, "since": 60}
    assert ready_to_buy.score(days, date(2026, 11, 27))["score"] == 70
    assert ready_to_buy.score(days, date(2026, 12, 27))["score"] == 40
    assert ready_to_buy.score(days, date(2027, 1, 30))["score"] == 0  # past twice the gap: gone quiet
    assert ready_to_buy.score(days, date(2026, 10, 28), still_open=True)["score"] == 0


def test_two_orders_are_held_below_certainty_and_one_isnt_scored():
    assert ready_to_buy.score([date(2026, 9, 1), date(2026, 10, 1)], date(2026, 10, 31))["score"] == 80
    assert ready_to_buy.score([date(2026, 9, 1)], TODAY) is None


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with Tom, who's ordered an egg rack every 30 days, last on October 31."""
    from core.business_book import BusinessBook

    world = build_world(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    tom = world.business.add_customer("Tom Reed")
    for title, day in (("Egg rack", "2026-09-01"), ("Egg rack", "2026-10-01"), ("Seed pots", "2026-10-31")):
        order = world.business.add_order(title, customer_id=tom.customer_id)
        world.business.update_order(order.order_id, status="Delivered")
        world.business.get_order(order.order_id).created_at = day + "T09:00:00"
    return world


def test_an_etsy_order_counts_from_the_day_it_sold_not_the_day_it_came_in():
    from types import SimpleNamespace as E

    from core.etsy_orders import sold_on

    brought_in = "2026-11-30T09:00:00"
    assert sold_on(E(notes="Etsy order 9, sold 09/14/2026", created_at=brought_in)) == date(2026, 9, 14)
    assert sold_on(E(notes="", created_at=brought_in)) == date(2026, 11, 30)
    assert sold_on(E(notes="sold someday", created_at="")) is None


def test_a_due_customer_is_said_with_why_and_the_next_offer_on_the_page_and_by_voice(shop):
    from core.assistant_business_voice_actions import _ready_to_buy
    from core.web_business import business_page

    [tom] = ready_to_buy.ranked(shop, TODAY)
    assert tom["score"] == 100 and tom["offer"] == "Egg rack"
    assert "3 orders, usually about 30 days apart, and it's been 30 days since the last" == tom["why"]
    row = next(c for c in business_page(shop, TODAY)["customers"] if c["name"] == "Tom Reed")
    assert row["ready"]["score"] == 100
    assert ready_to_buy.say(shop, TODAY).startswith("Tom Reed, 100 out of 100")
    assert _ready_to_buy(shop, {})  # by voice, today's answer
