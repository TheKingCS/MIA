"""
tests.test_etsy_orders
========================

His Etsy sales brought in as orders (core/etsy_orders.py; DEC-0297): Etsy's own order items file read by its column
names, each item matched to the printed product whose listing title it begins with, a new sale becoming an order of
enough prints for the pieces sold for its buyer, a sale brought in before never twice, an item that isn't his said,
and by voice from his newest download.
"""

from __future__ import annotations

import pytest

from core import etsy_orders, print_queue, printer
from tests.engine_world import build_world
from tests.test_printer import _links_closed, _sliced  # noqa: F401  (_links_closed: autouse)

ITEMS = ('﻿Sale Date,Item Name,Buyer,Quantity,Price,Item Total,Currency,Order ID,Ship Name\n'
         '11/28/2026,Mini planter | PLA 3D printed | 3 x 3 x 3 in,sarahj,3,12.00,36.00,USD,3301,Sarah Jones\n'
         '11/29/2026,Mini planter | PLA 3D printed | 3 x 3 x 3 in,tomb,1,12.00,12.00,USD,3302,Tom Baker\n'
         '11/29/2026,Knitted scarf,tomb,1,30.00,30.00,USD,3302,Tom Baker\n')


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the business book and a printed recipe, "Mini planter", making two a print."""
    from core.business_book import BusinessBook
    from core.craft_recipes import CraftRecipeBook

    world = build_world(tmp_path, monkeypatch)
    world.craft_recipes = CraftRecipeBook(world, data_dir=world.home_dir)
    world.business = BusinessBook(world, data_dir=world.home_dir)
    _sliced(printer.prints_folder(world) / "planter.3mf")
    world.recipe = world.craft_recipes.add_recipe("Mini planter", makes=2)
    print_queue.link_file(world, world.recipe.recipe_id, "planter.3mf")
    return world


def test_etsys_file_is_read_by_its_column_names_and_anything_else_is_refused():
    sales = etsy_orders.read(ITEMS)
    assert [(s["order"], s["buyer"], s["quantity"], s["price"]) for s in sales] == [
        ("3301", "Sarah Jones", 3, 36.0), ("3302", "Tom Baker", 1, 12.0), ("3302", "Tom Baker", 1, 30.0)]
    with pytest.raises(ValueError, match="isn't an Etsy orders file"):
        etsy_orders.read("name,amount\nmilk,3\n")


def test_each_new_sale_becomes_an_order_of_enough_prints_and_never_twice(shop):
    said = etsy_orders.import_orders(shop, ITEMS)
    assert said.startswith("Brought in 2 Etsy orders: Etsy #3301: 3 Mini planter; Etsy #3302: 1 Mini planter.")
    assert "Not one of your printed products, so not brought in: Knitted scarf." in said
    order = next(o for o in shop.business.orders if o.title.startswith("Etsy #3301"))
    assert order.quantity == 2 and order.price == 36.0 and order.notes.startswith("Etsy order 3301")
    assert shop.business.get_customer(order.customer_id).name == "Sarah Jones"
    assert {o["title"] for o in print_queue.orders_to_print(shop)} == {"Etsy #3301: 3 Mini planter",
                                                                     "Etsy #3302: 1 Mini planter"}
    with pytest.raises(ValueError, match="everything in it is in already"):
        etsy_orders.import_orders(shop, ITEMS)


def test_by_voice_his_newest_download_is_brought_in(shop, tmp_path, monkeypatch):
    from core.assistant_printer_actions import _print_shop

    downloads = tmp_path / "Downloads"
    downloads.mkdir()
    monkeypatch.setattr(etsy_orders._context_hint, "downloads", downloads)
    assert "don't see an Etsy orders file in your Downloads" in _print_shop(shop, {"import_orders": True})
    (downloads / "EtsySoldOrderItems2026-11.csv").write_text(ITEMS, encoding="utf-8")
    assert _print_shop(shop, {"import_orders": True}).startswith("Brought in 2 Etsy orders")
