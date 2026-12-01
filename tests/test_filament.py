"""
tests.test_filament
=====================

Filament (core/filament.py; docs/future/PRINT_BUSINESS_PLAN.md step 3): spools are workshop materials in grams, used by
prints, with days left at his pace, low ones reordered to cover a month and a half, and prices read only from a
product page's own structured data in her price check window (a stand-in Edge here), kept in his price book.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from core import filament
from core.browser import Page
from tests.engine_world import build_world

BAMBU_PAGE = ('<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Product", "name": '
              '"PLA Basic", "offers": {"@type": "Offer", "price": "19.99", "priceCurrency": "USD"}}</script>')
META_PAGE = '<meta property="product:price:amount" content="24.50">'


class _Driver:
    """A stand-in Edge: pages by part of their address, each with its structured data."""

    def __init__(self, pages: dict) -> None:
        """The pages (text, structured) by part of their address."""
        self.pages, self.url = pages, ""

    def open(self, url):
        """Goes to an address."""
        self.url = url

    def snapshot(self):
        """The page's words."""
        text, _ = next((v for k, v in self.pages.items() if k in self.url), ("nothing", ""))
        return Page(self.url, text.splitlines()[0], text, [])

    def structured(self):
        """The page's structured data."""
        return next((v for k, v in self.pages.items() if k in self.url), ("", ""))[1]

    def close(self):
        """Closes it."""


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with materials, a price book and a stand-in Edge with three spool pages."""
    from core.material_manager import MaterialManager
    from core.price_book import PriceBook

    world = build_world(tmp_path, monkeypatch)
    world.materials = MaterialManager(world, data_dir=world.home_dir)
    world.prices = PriceBook(world, data_dir=world.home_dir)
    world.driver = _Driver({"bambulab.com": ("Bambu PLA Basic", BAMBU_PAGE),
                            "example-filament.com": ("PETG black", META_PAGE),
                            "blocked.com": ("Access Denied", "")})
    world.store_window_factory = lambda folder: world.driver
    return world


def _spool(world, name, grams, threshold=250, supplier=""):
    """A spool as the Printer page's Add A Spool makes one (material.add, in grams)."""
    return world.materials.add_material(name, unit="g", quantity_on_hand=grams, reorder_threshold=threshold,
                                        supplier=supplier)


def test_a_spool_is_a_material_in_grams_that_names_a_filament():
    one = SimpleNamespace(name="Bambu PLA Basic white", unit="g")
    assert filament.is_spool(one) and filament.kind_of(one.name) == "PLA"
    assert filament.kind_of("PLA+ grey") == "PLA+" and filament.kind_of("eSun PETG") == "PETG"
    assert not filament.is_spool(SimpleNamespace(name="2x4 stud", unit="g"))
    assert not filament.is_spool(SimpleNamespace(name="PLA white", unit="sheet"))


def test_days_left_come_from_his_pace_and_a_low_spool_is_reordered_to_cover_it(shop):
    white = _spool(shop, "PLA white", 900, threshold=100)
    black = _spool(shop, "PETG black", 200)  # under its reorder point
    for _ in range(10):  # 600 g of white in the last month: 20 g a day
        shop.materials.adjust_quantity(white.material_id, -60)
    rows = {r["name"]: r for r in filament.stock(shop)}
    assert rows["PLA white"]["grams"] == 300 and rows["PLA white"]["per_day"] == 20.0
    assert rows["PLA white"]["days_left"] == 15 and not rows["PLA white"]["low"]
    shop.materials.adjust_quantity(white.material_id, -60)
    rows = {r["name"]: r for r in filament.stock(shop)}
    assert rows["PLA white"]["low"] and "days left at your pace" in rows["PLA white"]["why"]
    assert rows["PETG black"]["low"] and "reorder point" in rows["PETG black"]["why"]
    order = filament.reorder(shop)
    counts = {o["name"]: o["spools"] for o in order["rows"]}
    assert counts == {"PLA white": 1, "PETG black": 1}  # 45 days at 22 g a day is 990 g: one spool
    assert order["total"] is None and set(order["unknown"]) == {"PLA white", "PETG black"}


def test_prices_are_read_only_from_the_pages_own_data_and_kept(shop):
    _spool(shop, "PLA white", 100, supplier="https://us.store.bambulab.com/products/pla-basic")
    _spool(shop, "PETG black", 100, supplier="https://example-filament.com/petg-black")
    _spool(shop, "ABS grey", 100, supplier="https://blocked.com/abs")
    _spool(shop, "TPU red", 100)  # no page to read
    said = filament.check_prices(shop)
    assert "PLA white: $19.99 at bambulab.com" in said and "PETG black: $24.50 at example-filament.com" in said
    assert "Turned me away: ABS grey." in said and "No price I can trust for: TPU red" in said
    order = filament.reorder(shop)
    prices = {o["name"]: o["price"] for o in order["rows"]}
    assert prices["PLA white"] == 19.99 and prices["PETG black"] == 24.5
    assert filament.page_price("<p>Only $5.00 today!</p>") is None  # never a price read from the page's words


def test_a_print_no_recipe_booked_takes_its_grams_from_the_loaded_kinds_fullest_used_first(shop):
    near_empty = _spool(shop, "PLA white (open)", 120)
    _spool(shop, "PLA white (new)", 1000)
    assert filament.use(shop, 34.6, "PLA, #FFFFFF") == "34.6 g from PLA white (open)"
    assert shop.materials.get_material(near_empty.material_id).quantity_on_hand == pytest.approx(85.4)
    assert filament.use(shop, 20, "PETG, #000000") == ""  # no PETG spool: nothing taken
    assert filament.use(shop, None, "PLA") == ""


def test_by_voice_his_filament_and_a_price_check(shop):
    from core.assistant_printer_actions import _filament, _filament_prices

    assert "No filament spools" in _filament(shop, {})
    _spool(shop, "PLA white", 100, supplier="https://us.store.bambulab.com/products/pla-basic")
    said = _filament_prices(shop, {})
    assert said.startswith("Prices now: PLA white: $19.99 at bambulab.com.")
    assert "To reorder: 1 × PLA white at $19.99. About $19.99 in all." in said


def test_a_price_is_read_only_when_the_page_states_one_in_his_currency():
    assert [filament.amount(t) for t in ("19,99", "1.299,00", "1,299.00", "$19.99")] == [19.99, 1299.0, 1299.0, 19.99]
    group = ('<script type="application/ld+json">{"@type": "ProductGroup", "hasVariant": ['
             '{"@type": "Product", "offers": {"@type": "Offer", "price": "24.99"}},'
             '{"@type": "Product", "offers": {"@type": "Offer", "price": "3.99"}}]}</script>')
    assert filament.page_price(group) is None  # a spool and a sample: never the cheaper one
    euro = ('<script type="application/ld+json">{"@type": ["Product"], "offers": [{"@type": ["Offer"], '
            '"price": "21.50", "priceCurrency": "EUR"}]}</script>')
    assert filament.page_price(euro, "USD") is None and filament.page_price(euro, "EUR") == 21.5
    graph = ('<script type="application/ld+json">{"@graph": [{"@type": "WebPage"}, {"@type": "Product", '
             '"offers": {"@type": "AggregateOffer", "lowPrice": "19.99", "highPrice": "19.99"}}]}</script>')
    assert filament.page_price(graph) == 19.99


def test_a_print_takes_from_the_loaded_family_and_spills_to_the_next_spool(shop):
    _spool(shop, "PLA+ white (open)", 20)
    full = _spool(shop, "PLA white (new)", 1000)
    assert filament.use(shop, 50, "PLA, #FFFFFF") == "20 g from PLA+ white (open) and 30 g from PLA white (new)"
    assert shop.materials.get_material(full.material_id).quantity_on_hand == pytest.approx(970)
    assert not filament.is_spool(SimpleNamespace(name="Nylon rope", unit="kg"))
    assert not filament.is_spool(SimpleNamespace(name="ABS cement", unit="g"))
