"""
tests.test_quote_followups
============================

Follow-up until they decide (core/quote_followups.py; BUSINESS_DESK plan step 3): a sent quote with no answer gets a
follow-up drafted at a week and a last one at two, and at three weeks it's let go and said; each is a draft he sends;
the daily check proposes them as MIA's cards, each once, never drafting on her own; by voice and on the page too.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

import pytest

from core import quote_followups
from tests.engine_world import build_world

SENT = date(2026, 11, 2)


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the business book, email drafts and a quote to Sarah marked sent on SENT."""
    from core.actions import ActionCenter
    from core.business_book import BusinessBook
    from core.email_drafts import EmailDrafts

    world = build_world(tmp_path, monkeypatch)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    world.email_drafts = EmailDrafts(world, data_dir=world.my_dir)
    world.actions = ActionCenter()
    sarah = world.business.add_customer("Sarah Jones", email="sarah@example.com")
    quote = world.business.add_quote("12 by 16 deck", customer_id=sarah.customer_id, price=4200,
                                     valid_until="2026-12-31")
    world.business.update_quote(quote.quote_id, status="Sent")
    world.business.get_quote(quote.quote_id).sent_at = datetime.combine(SENT, datetime.min.time()).isoformat()
    world.quote = world.business.get_quote(quote.quote_id)
    return world


def test_a_week_then_two_then_three_weeks_with_no_answer(shop):
    assert quote_followups.due(shop, SENT + timedelta(days=6)) == []
    assert quote_followups.due(shop, SENT + timedelta(days=7))[0]["step"] == "first"
    said = quote_followups.draft(shop, shop.quote.quote_id, SENT + timedelta(days=7))
    assert said == "Drafted a follow-up for 12 by 16 deck. Check it, then press Send."
    draft = shop.email_drafts.latest()
    assert draft.to == ["sarah@example.com"] and draft.subject == "Following up: your quote for 12 by 16 deck"
    assert draft.body.startswith("Hi Sarah,\n\nJust following up on the quote I sent on November 2 for 12 by 16 deck "
                                 "($4,200.00).") and "It's good until December 31." in draft.body
    assert quote_followups.due(shop, SENT + timedelta(days=10)) == []  # the first is drafted
    assert quote_followups.due(shop, SENT + timedelta(days=14))[0]["step"] == "second"
    quote_followups.draft(shop, shop.quote.quote_id, SENT + timedelta(days=14))
    assert shop.email_drafts.latest().body.split("\n")[2].startswith("One last check-in")
    assert quote_followups.due(shop, SENT + timedelta(days=21))[0]["step"] == "let_go"


def test_the_daily_check_proposes_cards_and_never_drafts_on_her_own(shop):
    [offer] = quote_followups.offer(shop, datetime.combine(SENT + timedelta(days=8), datetime.min.time()))
    assert offer.message == "Follow-ups ready for your yes: 12 by 16 deck (no answer yet)."
    assert shop.email_drafts.count() == 0  # a card, not a draft
    [offer] = quote_followups.offer(shop, datetime.combine(SENT + timedelta(days=22), datetime.min.time()))
    assert "letting these go: 12 by 16 deck (22 days). Mark them declined" in offer.message


def test_a_quote_not_sent_has_no_follow_up_and_by_voice_one_is_drafted(shop):
    from core.actions import ACTION_TYPES, ActionError
    from core.assistant_business_voice_actions import _action_follow_up_quote

    shop.business.update_quote(shop.quote.quote_id, status="Declined")
    with pytest.raises(ActionError, match="Declined"):
        ACTION_TYPES["quote.followup"].describe(shop, {"quote_id": shop.quote.quote_id})
    shop.business.update_quote(shop.quote.quote_id, status="Sent")
    assert _action_follow_up_quote(shop, {"quote": "sarah"}).startswith("Drafted a follow-up for 12 by 16 deck")


def test_each_follow_up_is_offered_once_and_letting_go_said_once(shop):
    day = lambda n: datetime.combine(SENT + timedelta(days=n), datetime.min.time())  # noqa: E731
    assert quote_followups.offer(shop, day(8))
    assert quote_followups.offer(shop, day(9)) == []  # turned down or let expire: not every day
    assert quote_followups.offer(shop, day(22))[0].message.startswith("No answer in three weeks")
    assert quote_followups.offer(shop, day(23)) == []
