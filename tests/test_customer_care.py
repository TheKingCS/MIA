"""
tests.test_customer_care
==========================

Reviews and win-backs (core/customer_care.py; BUSINESS_DESK plan step 4): a delivered order gets a review request
drafted three days after its delivery was noticed, once, never for Etsy's own orders nor for one already delivered
when she first looked; a regular gone quiet (found by id, never by a shared name) gets a short note, once in half a
year; the daily check proposes each as MIA's card once and never drafts on her own; on the page and by voice too.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

import pytest

from core import customer_care
from tests.engine_world import build_world

TODAY = date(2026, 11, 30)


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the business book, email drafts, Sarah's delivered planter and Tom, a regular with two
    old delivered orders, and the record watching since before they were delivered."""
    from core.actions import ActionCenter
    from core.business_book import BusinessBook
    from core.email_drafts import EmailDrafts

    world = build_world(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    world.email_drafts = EmailDrafts(world, data_dir=world.my_dir)
    world.actions = ActionCenter()
    sarah = world.business.add_customer("Sarah Jones", email="sarah@example.com")
    world.order = world.business.add_order("Mini planter", customer_id=sarah.customer_id)
    world.business.update_order(world.order.order_id, status="Delivered")
    tom = world.business.add_customer("Tom Reed", email="tom@example.com")
    for title in ("Egg rack", "Seed pots"):
        order = world.business.add_order(title, customer_id=tom.customer_id)
        world.business.update_order(order.order_id, status="Delivered")
        world.business.get_order(order.order_id).created_at = "2026-01-10T09:00:00"
    world.tom = tom
    customer_care._keep(world, {"started": "2026-01-01"})  # watching since before these were delivered
    return world


def test_a_review_request_waits_three_days_after_delivery_and_comes_once(shop):
    customer_care.notice_deliveries(shop, TODAY)
    assert customer_care.review_due(shop, TODAY + timedelta(days=2)) == []
    due = customer_care.review_due(shop, TODAY + timedelta(days=3))
    assert "Mini planter" in [o.title for o in due]
    said = customer_care.draft_review(shop, shop.order.order_id, TODAY + timedelta(days=3))
    assert said == "Drafted a review request for Mini planter. Check it, then press Send."
    draft = shop.email_drafts.latest()
    assert draft.to == ["sarah@example.com"] and draft.subject == "How is your Mini planter?"
    assert draft.body.startswith("Hi Sarah,\n\nThanks again for ordering Mini planter.")
    assert "Mini planter" not in [o.title for o in customer_care.review_due(shop, TODAY + timedelta(days=9))]


def test_etsy_orders_and_customers_with_no_email_get_no_review_request(shop):
    etsy = shop.business.add_order("Etsy #123 mini planter", customer_id=shop.order.customer_id)
    shop.business.update_order(etsy.order_id, status="Delivered")
    shop.business.update_customer(shop.order.customer_id, email="")
    customer_care.notice_deliveries(shop, TODAY)
    assert [o for o in customer_care.review_due(shop, TODAY + timedelta(days=5)) if o.customer_id ==
            shop.order.customer_id] == []


def test_a_regular_gone_quiet_gets_one_note_in_half_a_year(shop):
    assert [c.name for c in customer_care.quiet(shop, TODAY)] == ["Tom Reed"]
    said = customer_care.draft_winback(shop, shop.tom.customer_id, TODAY)
    assert said == "Drafted a note to Tom Reed. Check it, then press Send."
    draft = shop.email_drafts.latest()
    assert draft.to == ["tom@example.com"] and draft.body.startswith("Hi Tom,\n\nIt's been a while")
    assert customer_care.quiet(shop, TODAY + timedelta(days=30)) == []


def test_the_daily_check_proposes_cards_and_never_drafts_on_her_own(shop):
    customer_care.notice_deliveries(shop, TODAY - timedelta(days=4))
    [offer] = customer_care.offer(shop, datetime.combine(TODAY, datetime.min.time()))
    assert offer.topic == "customer_care"
    assert "a review request for Mini planter" in offer.message and "a note to Tom Reed" in offer.message
    assert shop.email_drafts.count() == 0  # cards, not drafts
    kinds = sorted(p.kind for p in [p for pid in {getattr(q, "profile_id", None) for q in shop.actions._proposals.values()} for p in shop.actions.pending(pid)])
    assert "customer.winback" in kinds and "order.review_request" in kinds


def test_the_first_look_leaves_out_orders_already_delivered(shop):
    customer_care._keep(shop, {})  # never looked before
    customer_care.notice_deliveries(shop, TODAY)
    assert customer_care.review_due(shop, TODAY + timedelta(days=30)) == []
    late = shop.business.add_order("Egg rack", customer_id=shop.order.customer_id)
    shop.business.update_order(late.order_id, status="Delivered")
    customer_care.notice_deliveries(shop, TODAY + timedelta(days=1))  # delivered after the first look: known
    assert [o.title for o in customer_care.review_due(shop, TODAY + timedelta(days=4))] == ["Egg rack"]


def test_a_card_is_offered_once_and_never_again_after_he_lets_it_go(shop):
    customer_care.notice_deliveries(shop, TODAY - timedelta(days=4))
    assert customer_care.offer(shop, datetime.combine(TODAY, datetime.min.time()))
    assert customer_care.offer(shop, datetime.combine(TODAY + timedelta(days=1), datetime.min.time())) == []


def test_a_quiet_regular_is_found_by_id_never_by_a_shared_name(shop):
    other = shop.business.add_customer("Tom Reed", email="other.tom@example.com")
    shop.business.add_order("Seed pots", customer_id=other.customer_id)  # an open order: not quiet
    assert [c.customer_id for c in customer_care.quiet(shop, TODAY)] == [shop.tom.customer_id]


def test_the_actions_refuse_what_isnt_ready_and_voice_drafts_them(shop):
    from core.actions import ACTION_TYPES, ActionError
    from core.assistant_business_voice_actions import _action_ask_for_review, _action_write_to_quiet

    shop.business.update_order(shop.order.order_id, status="Ready")
    with pytest.raises(ActionError, match="delivered"):
        ACTION_TYPES["order.review_request"].describe(shop, {"order_id": shop.order.order_id})
    shop.business.update_order(shop.order.order_id, status="Delivered")
    assert ACTION_TYPES["order.review_request"].describe(shop, {"order_id": shop.order.order_id}) == \
        "Draft a review request for Mini planter. You press Send"
    assert _action_ask_for_review(shop, {"order": "sarah"}).startswith("Drafted a review request for Mini planter")
    assert "Drafted a note to Tom Reed" in _action_write_to_quiet(shop, {})


def test_the_business_page_marks_a_quiet_customer_for_write_a_note(shop):
    from core.web_business import business_page

    rows = {c["name"]: c for c in business_page(shop, TODAY)["customers"]}
    assert rows["Tom Reed"]["quiet"] is True and rows["Sarah Jones"]["quiet"] is False
