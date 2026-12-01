"""
tests.test_etsy_api
=====================

His Etsy shop connected (core/etsy_api.py; DEC-0297): his app's keys kept sealed, Etsy's sign-in asked with PKCE and a
state only MIA's Connect made, the code exchanged for tokens and his shop found, paid receipts brought in as orders by
the sync (each item matched to its printed product, never twice), a token refreshed when it runs out, and Etsy's
refusal said once. A stand-in answers for Etsy: nothing reaches the network.
"""

from __future__ import annotations

import time
import urllib.parse

import pytest

from core import etsy_api, print_queue, printer
from tests.engine_world import build_world
from tests.test_printer import _links_closed, _sliced  # noqa: F401  (_links_closed: autouse)


class _Etsy:
    """A stand-in for Etsy's API: tokens, his shop, and his paid receipts."""

    def __init__(self) -> None:
        """One shop with two paid receipts; a refusal when `refuse` is set."""
        self.calls, self.refuse = [], ""
        self.receipts = [{"receipt_id": 5501, "name": "Sarah Jones", "create_timestamp": 1764460800,
                          "transactions": [{"title": "Mini planter | PLA 3D printed", "quantity": 3,
                                            "price": {"amount": 1200, "divisor": 100}}]},
                         {"receipt_id": 5502, "name": "Tom Baker", "create_timestamp": 1764464400,
                          "transactions": [{"title": "Knitted scarf", "quantity": 1,
                                            "price": {"amount": 3000, "divisor": 100}}]}]

    def __call__(self, method, url, headers, body):
        """One request: its answer, or Etsy's refusal."""
        self.calls.append((method, url, headers, body))
        if self.refuse:
            raise ValueError(f"Etsy said no ({self.refuse}).")
        if url.endswith("/public/oauth/token"):
            form = dict(urllib.parse.parse_qsl(body.decode()))
            assert form["client_id"] == "abcdefghij12345"
            return {"access_token": "777.tokenA", "refresh_token": "refresh1", "expires_in": 3600}
        if "/users/777/shops" in url:
            assert headers["x-api-key"] == "abcdefghij12345:secret9"
            return {"shop_id": 42, "shop_name": "PrintedByHand"}
        if "/shops/42/receipts" in url:
            return {"count": len(self.receipts), "results": self.receipts}
        if url.endswith("/seller-taxonomy/nodes"):
            return {"results": [{"id": 1, "name": "Home & Living", "children": [
                {"id": 12, "name": "Outdoor & Gardening", "children": [{"id": 1204, "name": "Planters & Pots"}]},
                {"id": 13, "name": "Kitchen & Dining"}]}]}
        if url.endswith("/shops/42/readiness-state-definitions"):
            return {"results": [{"readiness_state_id": 5, "readiness_state": "made_to_order"}]}
        if url.endswith("/shops/42/shipping-profiles"):
            return {"results": [{"shipping_profile_id": 77, "title": "Standard"}]}
        if method == "POST" and url.endswith("/shops/42/listings"):
            self.drafted = dict(urllib.parse.parse_qsl(body.decode()))
            return {"listing_id": 9001, "state": "draft"}
        raise AssertionError(url)


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the business book, a printed recipe making two a print, and the stand-in Etsy."""
    from core.business_book import BusinessBook
    from core.craft_recipes import CraftRecipeBook

    world = build_world(tmp_path, monkeypatch)
    world.craft_recipes = CraftRecipeBook(world, data_dir=world.home_dir)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    _sliced(printer.prints_folder(world) / "planter.3mf")
    world.recipe = world.craft_recipes.add_recipe("Mini planter", makes=2)
    print_queue.link_file(world, world.recipe.recipe_id, "planter.3mf")
    world.etsy = world.etsy_fetch = _Etsy()
    return world


def _connect(shop) -> str:
    """His keys entered, Etsy's sign-in opened, and Etsy's redirect handled."""
    etsy_api.set_keys(shop, "abcdefghij12345", "secret9")
    url = etsy_api.authorize_url(shop)
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
    assert query["code_challenge_method"] == "S256" and query["scope"] == "transactions_r shops_r listings_r listings_w"
    return etsy_api.finish(shop, "code123", query["state"])


def test_connecting_finds_his_shop_and_keeps_no_key_on_the_page(shop):
    assert _connect(shop) == "Connected to your Etsy shop PrintedByHand. New paid orders come in by themselves."
    got = etsy_api.state(shop)
    assert got["connected"] and got["shop"] == "PrintedByHand" and "keystring" not in got
    from core import at_rest

    assert "etsy_key.json" in at_rest.SEALED


def test_a_sign_in_not_started_by_mia_is_refused(shop):
    etsy_api.set_keys(shop, "abcdefghij12345", "secret9")
    etsy_api.authorize_url(shop)
    with pytest.raises(ValueError, match="didn't come from MIA's Connect"):
        etsy_api.finish(shop, "code123", "someone-elses-state")


def test_the_sync_brings_paid_orders_in_once_and_says_what_isnt_his(shop):
    _connect(shop)
    said = etsy_api.sync(shop)
    assert said.startswith("Brought in 1 Etsy order: Etsy #5501: 3 Mini planter.")
    assert "Knitted scarf" in said
    order = next(o for o in shop.business.orders if o.title.startswith("Etsy #5501"))
    assert order.quantity == 2 and order.price == 36.0
    assert etsy_api.sync(shop) == ""  # nothing new: nothing said, nothing twice


def test_a_token_past_its_time_is_refreshed_and_a_refusal_is_said_once(shop):
    _connect(shop)
    kept = etsy_api.load(etsy_api._path(shop))
    kept["expires_at"] = time.time() - 10
    etsy_api._keep(shop, kept)
    etsy_api.sync(shop)
    assert any(dict(urllib.parse.parse_qsl((c[3] or b"").decode())).get("grant_type") == "refresh_token"
               for c in shop.etsy.calls)
    shop.etsy.refuse = "invalid_token"
    assert etsy_api.sync(shop) == "Etsy: Etsy said no (invalid_token)."
    assert etsy_api.sync(shop) == ""  # said once


def test_nothing_happens_until_he_connects_and_bad_keys_are_refused(shop):
    assert etsy_api.sync(shop) == ""
    with pytest.raises(ValueError, match="keystring"):
        etsy_api.set_keys(shop, "no!")
    with pytest.raises(ValueError, match="keystring first"):
        etsy_api.authorize_url(shop)


def test_a_product_is_drafted_on_etsy_in_its_category_with_his_shipping_profile_on_his_yes(shop):
    from core.actions import ACTION_TYPES
    from core.product_manager import ProductManager

    shop.products = ProductManager(shop, data_dir=shop.home_dir)
    shop.craft_recipes.update_recipe(shop.recipe.recipe_id, price=12, category="planters")
    ACTION_TYPES["printshop.product"].execute(shop, {"recipe_id": shop.recipe.recipe_id})
    with pytest.raises(Exception, match="Connect your Etsy shop first"):
        ACTION_TYPES["printshop.etsy_draft"].describe(shop, {"recipe_id": shop.recipe.recipe_id})
    _connect(shop)
    sentence = ACTION_TYPES["printshop.etsy_draft"].describe(shop, {"recipe_id": shop.recipe.recipe_id})
    assert sentence.startswith('Draft "Mini planter') and "in Home & Living > Outdoor & Gardening > Planters & Pots"         in sentence and sentence.endswith("as a draft you publish yourself")
    said = ACTION_TYPES["printshop.etsy_draft"].execute(shop, {"recipe_id": shop.recipe.recipe_id})
    assert said.startswith("Drafted Mini planter on Etsy at $12.00") and "publish it" in said
    sent = shop.etsy.drafted
    assert (sent["taxonomy_id"], sent["shipping_profile_id"], sent["who_made"], sent["when_made"],
            sent["readiness_state_id"]) == ("1204", "77", "i_did", "made_to_order", "5")
    product = shop.products.get_product(shop.craft_recipes.get_recipe(shop.recipe.recipe_id).product_id)
    assert product.listings[0].url == "https://www.etsy.com/listing/9001" and product.listings[0].status == "Inactive"
    from core.action_effects import effect_of

    assert effect_of("printshop.etsy_draft")[0] == "outside"

    with pytest.raises(Exception, match="has an Etsy listing already"):  # never drafted twice
        ACTION_TYPES["printshop.etsy_draft"].describe(shop, {"recipe_id": shop.recipe.recipe_id})


def test_a_sale_matching_nothing_is_kept_and_said_once_and_variations_add_up(shop):
    _connect(shop)
    shop.etsy.receipts = [{"receipt_id": 6601, "name": "Ann Lee", "create_timestamp": 1764460800, "transactions": [
        {"title": "Hand-made oak stand", "quantity": 1, "price": {"amount": 4000, "divisor": 100}}]}]
    said = etsy_api.sync(shop)
    assert said.startswith("New Etsy sales I couldn't match to a printed product, so not brought in: Hand-made oak "
                           "stand.")
    assert etsy_api.sync(shop) == ""  # said once
    assert "Hand-made oak stand" in etsy_api.load(etsy_api._path(shop))["unplaced"]
    shop.etsy.receipts = [{"receipt_id": 6602, "name": "Bo Diaz", "create_timestamp": 1764460800, "transactions": [
        {"title": "Mini planter | PLA 3D printed", "quantity": 2, "price": {"amount": 1200, "divisor": 100}},
        {"title": "Mini planter | PLA 3D printed", "quantity": 1, "price": {"amount": 1200, "divisor": 100}},
        {"title": "Mini planter stand | oak", "quantity": 1, "price": {"amount": 900, "divisor": 100}}]}]
    assert etsy_api.sync(shop).startswith("Brought in 1 Etsy order: Etsy #6602: 3 Mini planter.")  # red and blue
    order = next(o for o in shop.business.orders if o.title.startswith("Etsy #6602"))
    assert order.quantity == 2 and order.price == 36.0  # 3 pieces at 2 a print; "Mini planter stand" is never it


def test_a_sign_in_older_than_ten_minutes_is_refused_and_a_state_is_used_once(shop):
    etsy_api.set_keys(shop, "abcdefghij12345", "secret9")
    url = etsy_api.authorize_url(shop)
    state = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))["state"]
    kept = etsy_api.load(etsy_api._path(shop))
    kept["state_at"] = time.time() - 700
    etsy_api._keep(shop, kept)
    with pytest.raises(ValueError, match="more than ten minutes"):
        etsy_api.finish(shop, "code123", state)
    with pytest.raises(ValueError, match="didn't come from MIA's Connect"):
        etsy_api.finish(shop, "code123", state)


def test_the_background_sync_asks_etsy_off_the_store_lock_and_says_through_the_gate(shop):
    import threading

    _connect(shop)
    said, done = [], threading.Event()
    shop.communication = type("Gate", (), {"offer": lambda self, c: (said.append(c), done.set())})()
    shop.store_lock = threading.RLock()
    etsy_api.sync_in_background(shop)
    assert done.wait(5) and said[0].topic == "etsy_orders" and said[0].message.startswith("Brought in 1 Etsy order")
