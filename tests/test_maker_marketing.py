"""Marketing from his records (core/maker_marketing.py): the "where we'll be" post from market days and accepted
festivals, restock notes drafted to past buyers (never sent), the booth sign-up list, and the newsletter draft."""

from datetime import date, datetime
from types import SimpleNamespace

import pytest

from core import maker_marketing as mm
from core.actions import ActionError
from tests.maker_world import do, maker  # noqa: F401  (the fixture)


def test_where_we_will_be_lists_market_days_and_accepted_festivals_once(maker):  # noqa: F811
    w = maker
    m = w.business.start_market("Riverside Market", "2026-12-12", {})
    w.business.update_market(m.market_id, status="closed")
    w.business.start_market("Old Market", "2026-11-01", {})  # past: not said
    w.festivals = SimpleNamespace(festivals=[
        SimpleNamespace(name="Winter Faire", town="Hillsdale", start="2026-12-19", status="accepted", market_id=""),
        SimpleNamespace(name="Riverside", town="", start="2026-12-12", status="accepted", market_id=m.market_id),
        SimpleNamespace(name="Maybe Fest", town="", start="2026-12-20", status="interested", market_id="")])
    do(w, "brand.set", name="Hollow Oak Works")
    text = mm.where_we_will_be(w, date(2026, 12, 9))
    assert text.splitlines() == ["Where we'll be this month:", "Sat Dec 12: Riverside Market",
                                 "Sat Dec 19: Winter Faire, Hillsdale", "Come say hi! - Hollow Oak Works"]


def test_restock_notes_are_drafts_to_past_buyers(maker):  # noqa: F811
    w = maker
    wand = w.products.add_product("Dragon wand", quantity_in_stock=0, base_price=40)
    pat = w.business.add_customer("Pat Lee", email="pat@example.com")
    sam = w.business.add_customer("Sam", phone="555-0100")  # no email: no note
    w.business.add_order("Dragon wand for Pat", customer_id=pat.customer_id)
    w.business.add_order("Dragon wand", customer_id=sam.customer_id)
    assert mm.offer(w, datetime(2026, 12, 8)) == []  # first look: remembers it's out
    w.products.adjust_stock(wand.product_id, 3)
    [c] = mm.offer(w, datetime(2026, 12, 9))
    assert c.topic == "restock_regulars" and "1 past buyer" in c.message
    p = do(w, "restock.draft", product_id=wand.product_id)
    assert p.status == "executed" and "1 restock note" in p.result
    [d] = w.email_drafts.drafts()
    assert d.to == ["pat@example.com"] and d.subject == "The Dragon wand is back" and d.status == "draft"


def test_the_sign_up_list_and_the_newsletter(maker):  # noqa: F811
    w = maker
    with pytest.raises(ActionError, match="email or a phone"):
        do(w, "signup.add", name="Nobody")
    do(w, "signup.add", name="Jo", email="Jo@Example.com", where="Riverside Market")
    do(w, "signup.add", name="Jo R", email="jo@example.com")  # the same person: updated
    do(w, "signup.add", name="Kim", phone="(555) 010-2030", consent_date="2026-11-30")
    assert len(mm.book(w).items("signups")) == 2 and mm.emails(w) == ["jo@example.com"]
    assert "2 on your sign-up list" in mm.say(w, "how many are on my list?")
    with pytest.raises(ActionError):
        do(w, "newsletter.draft")  # nothing to say yet
    w.products.add_product("Walnut spoon")
    p = do(w, "newsletter.draft")
    assert p.status == "executed" and "1 address" in p.result
    d = w.email_drafts.drafts()[-1]
    assert d.to == [] and "Walnut spoon" in d.body and "signed up at my booth" in d.body
    do(w, "signup.remove", who="kim")
    assert [s["name"] for s in mm.book(w).items("signups")] == ["Jo R"]
