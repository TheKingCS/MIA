"""One inventory across his selling channels (core/listing_sync.py, core/listing_actions.py, the listing half of
core/etsy_api.py): a sale brings every other listing in line (Etsy's quantity set or the listing made inactive through
its API, a reminder for Marketplace and his Instagram shop), a one-of-a-kind is gone once sold, a reminder is said
again after a day and closed by "done", a hold reserves a piece everywhere until it's released, and nothing reaches
the network: a stand-in answers for Etsy."""

from __future__ import annotations

import json
import time
from datetime import datetime, timedelta

import pytest

import core.listing_actions  # noqa: F401  (the action kinds)
from core import etsy_api, listing_sync
from tests.test_crafting import do, shop  # noqa: F401  (the fixture)


class _Etsy:
    """A stand-in for Etsy's listing API: one listing's inventory, what was written, and a refusal when asked."""

    def __init__(self) -> None:
        """One offering of three, nothing written yet."""
        self.calls, self.refuse = [], ""
        self.inventory = {"products": [{"sku": "W1", "property_values": [],
                                        "offerings": [{"price": {"amount": 4000, "divisor": 100}, "quantity": 3,
                                                       "is_enabled": True, "readiness_state_id": 5}]}],
                          "price_on_property": [], "quantity_on_property": [], "sku_on_property": []}

    def __call__(self, method, url, headers, body):
        """One request: its answer, or Etsy's refusal."""
        self.calls.append((method, url, body))
        if self.refuse:
            raise ValueError(f"Etsy said no ({self.refuse}).")
        if method == "GET" and url.endswith("/listings/111/inventory"):
            return self.inventory
        if method in ("PUT", "PATCH"):
            return {"ok": True}
        raise AssertionError(url)


def _connect(world) -> _Etsy:
    """His Etsy shop connected (tokens kept as a sign-in leaves them) with the stand-in answering."""
    etsy_api._keep(world, {"keystring": "abcdefghij12345", "shared_secret": "secret9", "refresh_token": "r1",
                           "access_token": "777.a", "expires_at": time.time() + 3600, "shop_id": "42"})
    world.etsy_fetch = _Etsy()
    return world.etsy_fetch


@pytest.fixture
def wand(shop):  # noqa: F811
    """A product, three in stock, listed on Etsy (with its link), Marketplace, his Instagram shop and a market table."""
    p = shop.products.add_product("Wand", quantity_in_stock=3, base_price=40)
    shop.products.add_listing(p.product_id, "Etsy", 40, url="https://www.etsy.com/listing/111/wand")
    shop.products.add_listing(p.product_id, "Facebook Marketplace", 40)
    shop.products.add_listing(p.product_id, "Instagram Shop", 40)
    shop.products.add_listing(p.product_id, "Market table", 40)
    return shop.products.get_product(p.product_id)


def _listing(shop, product_id, platform):  # noqa: F811
    """A product's listing on a platform."""
    return next(lst for lst in shop.products.get_product(product_id).listings if lst.platform == platform)


def test_a_listings_channel_and_its_etsy_number_come_from_its_record():
    assert listing_sync.channel_of("Facebook Marketplace") == listing_sync.MARKETPLACE
    assert listing_sync.channel_of("Etsy") == listing_sync.ETSY
    assert listing_sync.channel_of("Instagram Shop") == listing_sync.SOCIAL
    assert listing_sync.channel_of("FB shop") == listing_sync.SOCIAL
    assert listing_sync.channel_of("Market table") == listing_sync.OTHER
    assert listing_sync.remote_from_url("https://www.etsy.com/listing/1234567890/oak-spoon") == "1234567890"
    assert listing_sync.remote_from_url("") == ""


def test_etsys_inventory_is_rewritten_with_only_the_quantity_changed():
    inventory = _Etsy().inventory
    body = etsy_api.inventory_for_quantity(inventory, 2)
    offering = body["products"][0]["offerings"][0]
    assert offering == {"price": 40.0, "quantity": 2, "is_enabled": True, "readiness_state_id": 5}
    assert body["products"][0]["sku"] == "W1"
    two = {"products": [{"offerings": [{"price": 1, "quantity": 1, "is_enabled": True}]},
                        {"offerings": [{"price": 1, "quantity": 1, "is_enabled": True}]}]}
    with pytest.raises(ValueError, match="variations"):
        etsy_api.inventory_for_quantity(two, 1)


def test_a_sale_sets_etsys_quantity_and_selling_out_takes_every_listing_down(shop, wand):  # noqa: F811
    """A sale sets Etsy's quantity, and selling out takes every listing down, each line saying "sold" once."""
    etsy = _connect(shop)
    shop.ledger.record_sale(wand.product_id, 1, 40, description="Sold Wand")
    lines = listing_sync.sync(shop, wand.product_id, sold=True)
    assert lines == ["Etsy: Wand set to 2 for sale."]
    method, url, body = etsy.calls[-1]
    assert (method, url.endswith("/listings/111/inventory")) == ("PUT", True)
    assert json.loads(body)["products"][0]["offerings"][0]["quantity"] == 2
    assert listing_sync.plan(shop, wand.product_id) == []  # Etsy already shows 2: nothing more to do

    shop.ledger.record_sale(wand.product_id, 2, 80, description="Sold Wand")
    lines = listing_sync.sync(shop, wand.product_id, sold=True)
    assert lines[0] == "Etsy: Wand's listing is inactive now."
    assert etsy.calls[-1][0] == "PATCH" and etsy.calls[-1][1].endswith("/shops/42/listings/111")
    assert "state=inactive" in etsy.calls[-1][2].decode()
    assert "Marketplace: remove Wand or mark it sold. Tell me when it's done." in lines
    assert "Instagram Shop: mark Wand sold out. Tell me when it's done." in lines
    assert len(lines) == 3  # the market table has nothing to do
    assert _listing(shop, wand.product_id, "Etsy").status == "Inactive"
    assert len(listing_sync.book(shop).open_reminders()) == 2
    assert listing_sync.sync(shop, wand.product_id) == []  # never reminded twice


def test_without_a_connection_or_when_etsy_says_no_the_change_is_his_to_make(shop, wand):  # noqa: F811
    shop.ledger.record_sale(wand.product_id, 1, 40)
    lines = listing_sync.sync(shop, wand.product_id, sold=True)
    assert lines == ["Etsy isn't connected, so: set Wand's Etsy listing to 2 in Shop Manager."]
    etsy = _connect(shop)
    etsy.refuse = "listing is locked"
    shop.ledger.record_sale(wand.product_id, 2, 80)
    lines = listing_sync.sync(shop, wand.product_id, sold=True)
    assert lines[0] == ("Etsy didn't take Wand's change (Etsy said no (listing is locked)), so: make Wand's Etsy "
                        "listing inactive in Shop Manager.")
    reminder = next(r for r in listing_sync.book(shop).open_reminders() if r["channel"] == "etsy")
    assert reminder["target"] == 0 and _listing(shop, wand.product_id, "Etsy").status == "Active"


def test_a_one_of_a_kind_is_gone_once_sold_whatever_the_stock_says(shop, wand):  # noqa: F811
    _connect(shop)
    etsy = _listing(shop, wand.product_id, "Etsy")
    do(shop, "listing.link", product_id=wand.product_id, listing_id=etsy.listing_id, one_of_a_kind="yes")
    steps = listing_sync.plan(shop, wand.product_id, sold=True)
    assert [s["do"] for s in steps] == ["etsy_deactivate", "remind_remove", "mark_sold_out"]
    assert [s["do"] for s in listing_sync.plan(shop, wand.product_id)] == ["etsy_quantity"]  # unsold: one for sale
    assert listing_sync.plan(shop, wand.product_id)[0]["target"] == 1


def test_the_listing_the_sale_came_through_is_left_alone(shop, wand):  # noqa: F811
    shop.ledger.record_sale(wand.product_id, 3, 120)
    steps = listing_sync.plan(shop, wand.product_id, sold=True, sold_via="etsy")
    assert [s["channel"] for s in steps] == ["marketplace", "social"]


def test_a_reminder_is_said_again_after_a_day_and_done_closes_it(shop, wand):  # noqa: F811
    """A reminder is said again after a day and "done" closes it; "sold" isn't said twice in it."""
    from core.communication_gate import TIMELY

    shop.ledger.record_sale(wand.product_id, 3, 120)
    listing_sync.sync(shop, wand.product_id, sold=True, sold_via="etsy")
    now = datetime.now()
    first = listing_sync.offer(shop, now)
    assert len(first) == 2 and all(c.urgency == TIMELY and c.fingerprint.endswith("-1") for c in first)
    assert first[0].message.startswith("Marketplace: remove Wand or mark it sold.")
    later = listing_sync.offer(shop, now + timedelta(hours=listing_sync.REMIND_AGAIN_HOURS + 1))
    assert all(c.fingerprint.endswith("-2") and c.message.startswith("Still to do:") for c in later)
    assert "Waiting on you: Marketplace: remove Wand" in listing_sync.say(shop)

    marketplace = _listing(shop, wand.product_id, "Facebook Marketplace")
    p = do(shop, "listing.removed", listing_id=marketplace.listing_id)
    assert p.summary.startswith("Done: Wand on Facebook Marketplace")
    assert _listing(shop, wand.product_id, "Facebook Marketplace").status == "Sold Out"
    assert len(listing_sync.offer(shop, now)) == 1
    shop.actions.undo(shop, p.proposal_id)
    listing_sync.book(shop).reload()
    assert len(listing_sync.book(shop).open_reminders()) == 2  # undone: still waiting on him


def test_done_without_saying_which_asks_when_several_are_open(shop, wand):  # noqa: F811
    from core.actions import ActionError

    shop.ledger.record_sale(wand.product_id, 3, 120)
    listing_sync.sync(shop, wand.product_id, sold=True, sold_via="etsy")
    with pytest.raises(ActionError, match="Which one"):
        shop.actions.propose(shop, "listing.removed", {})
    do(shop, "listing.removed", all="yes")
    assert listing_sync.book(shop).open_reminders() == []


def test_a_hold_reserves_the_piece_everywhere_until_its_released(shop, wand):  # noqa: F811
    from core.actions import ActionError

    etsy = _connect(shop)
    with pytest.raises(ActionError, match="only 3 available"):
        shop.actions.propose(shop, "listing.hold", {"product_id": wand.product_id, "quantity": 4,
                                                    "buyer": "A buyer", "until": "2099-01-01"})
    p = do(shop, "listing.hold", product_id=wand.product_id, quantity=3, buyer="Pat", until="2099-01-01")
    assert p.summary == "Hold 3 Wand for Pat until 2099-01-01, reserved on every listing (not sold)"
    assert "Marketplace: remove Wand or mark it sold (on hold for Pat)." in p.result
    assert etsy.calls[-1][0] == "PATCH" and listing_sync.available(shop, wand) == 0
    assert shop.products.get_product(wand.product_id).quantity_in_stock == 3  # held, not sold
    assert "On hold: 3 Wand for Pat until 2099-01-01." in listing_sync.say(shop)

    do(shop, "listing.removed", all="yes")
    p = do(shop, "listing.release", product_id=wand.product_id)
    assert p.result.startswith("Released the hold on Wand.")
    assert "Etsy: Wand is available again (3): reactivate its listing in Shop Manager" in p.result
    assert "Facebook Marketplace: Wand is available again (3)" in p.result
    assert listing_sync.book(shop).open_holds() == []


def test_a_hold_past_its_day_is_offered_once_and_never_let_go_on_its_own(shop, wand):  # noqa: F811
    from core.communication_gate import AMBIENT

    listing_sync.book(shop).hold(wand.product_id, 1, "Pat", "2026-01-01")
    found = listing_sync.offer(shop, datetime(2026, 1, 3, 9))
    assert [(c.urgency, c.fingerprint) for c in found] == [(AMBIENT, f"hold-{listing_sync.book(shop).holds[0]['hold_id']}-expired")]
    assert "ran out 2026-01-01: release it, or sell it?" in found[0].message
    assert listing_sync.available(shop, wand) == 2


def test_linking_an_etsy_listing_lets_its_quantity_follow_the_stock(shop):  # noqa: F811
    p = shop.products.add_product("Spoon", quantity_in_stock=5)
    shop.products.add_listing(p.product_id, "Etsy", 25)
    lid = shop.products.get_product(p.product_id).listings[0].listing_id
    assert [s["do"] for s in listing_sync.plan(shop, p.product_id)] == ["link_needed"]
    from core.actions import ActionError

    with pytest.raises(ActionError, match="digits"):
        shop.actions.propose(shop, "listing.link", {"product_id": p.product_id, "listing_id": lid, "remote_id": "abc"})
    do(shop, "listing.link", product_id=p.product_id, listing_id=lid, remote_id="222")
    steps = listing_sync.plan(shop, p.product_id)
    assert [(s["do"], s["remote_id"], s["target"]) for s in steps] == [("etsy_quantity", "222", 5)]


def test_with_every_listing_matching_there_is_nothing_to_say_or_do(shop):  # noqa: F811
    from core.actions import ActionError

    assert listing_sync.say(shop) == "Every listing matches your stock: nothing to update."
    assert listing_sync.offer(shop, datetime.now()) == []
    with pytest.raises(ActionError, match="nothing to update"):
        shop.actions.propose(shop, "listing.sync", {})
