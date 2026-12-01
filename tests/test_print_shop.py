"""
tests.test_print_shop
=======================

The store for printed products (core/print_shop.py; docs/future/PRINT_BUSINESS_PLAN.md step 4): what a piece costs
from his own figures (each part named, a missing figure said as not counted), the price that covers it after a shop's
fees at his margin, the listing from his records within Etsy's limits, Shopify's import file, and the settings and
product actions.
"""

from __future__ import annotations

import csv
import io

import pytest

from core import print_queue, print_shop, printer
from tests.engine_world import build_world
from tests.test_printer import _links_closed, _sliced  # noqa: F401  (_links_closed: autouse)


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the workshop's stores, a PLA spool at 2 cents a gram, and a printed recipe: two mini
    planters a print, 34.6 g each print, sliced at 2 h 5 min."""
    from core.craft_recipes import CraftRecipeBook
    from core.material_manager import MaterialManager
    from core.product_manager import ProductManager

    world = build_world(tmp_path, monkeypatch)
    home = world.home_dir
    world.materials, world.products = MaterialManager(world, data_dir=home), ProductManager(world, data_dir=home)
    world.craft_recipes = CraftRecipeBook(world, data_dir=home)
    world.materials.add_material("PLA filament", unit="g", quantity_on_hand=1000, unit_cost=0.02)
    _sliced(printer.prints_folder(world) / "planter.3mf")
    world.recipe = world.craft_recipes.add_recipe("Mini planter", category="planters", makes=2,
                                                  materials="34.6 g PLA filament", dimensions="3 x 3 x 3 in",
                                                  description="A small planter for succulents.")
    print_queue.link_file(world, world.recipe.recipe_id, "planter.3mf")
    return world


def test_a_piece_costs_its_material_and_says_what_isnt_counted(shop):
    cost = print_shop.costing(shop, shop.craft_recipes.get_recipe(shop.recipe.recipe_id))
    assert cost["parts"] == [{"what": "material", "amount": 0.34, "from": "the recipe's lines at what you paid for them"}]
    assert [n.split(" (")[0] for n in cost["not_counted"]] == ["printer time", "packaging"]
    from core.actions import ACTION_TYPES

    ACTION_TYPES["printshop.settings"].execute(shop, {"machine_rate": 0.4, "packaging": 1.25, "platform": "etsy"})
    cost = print_shop.costing(shop, shop.craft_recipes.get_recipe(shop.recipe.recipe_id))
    assert {p["what"]: p["amount"] for p in cost["parts"]} == {"material": 0.34, "printer time": 0.42,
                                                               "packaging": 1.25}
    assert cost["total"] == 2.01 and cost["not_counted"] == []


def test_the_price_covers_the_cost_and_fees_at_his_margin():
    price = print_shop.price_for(2.02, "etsy", 30)
    assert price == 4.99  # (2.02 + 0.45) / (1 - 0.095 - 0.30) = 4.08, up to 4.99
    assert print_shop.margin_at(2.02, price, "etsy") >= 30
    assert print_shop.price_for(2.02, "local", 30) == 2.99
    with pytest.raises(ValueError):
        print_shop.price_for(2.02, "etsy", 95)


def test_the_listing_is_from_his_records_within_etsys_limits(shop):
    got = print_shop.listing(shop, shop.craft_recipes.get_recipe(shop.recipe.recipe_id))
    assert got["title"] == "Mini planter | PLA 3D printed | 3 x 3 x 3 in"
    assert got["description"].startswith("A small planter for succulents.")
    assert "Printed in PLA." in got["description"] and "Made 2 at a time" in got["description"]
    assert got["tags"][:3] == ["mini planter", "planters", "3d printed"]
    assert len(got["tags"]) <= 13 and all(len(t) <= 20 for t in got["tags"])
    assert got["shop"] == "Etsy"  # until he picks, Etsy's fees


def test_shopify_gets_its_import_file_and_etsy_a_sheet_to_copy(shop):
    from core.actions import ACTION_TYPES

    ACTION_TYPES["printshop.product"].execute(shop, {"recipe_id": shop.recipe.recipe_id})
    rows = list(csv.DictReader(io.StringIO(print_shop.shopify_csv(shop))))
    assert len(rows) == 1 and rows[0]["Handle"] == "mini-planter" and rows[0]["Status"] == "draft"
    assert rows[0]["Variant Grams"] == "17" and rows[0]["Published"] == "FALSE"
    sheet = print_shop.etsy_sheet(shop, shop.recipe.recipe_id)
    assert sheet.startswith("Title: Mini planter | PLA 3D printed") and "Tags: mini planter" in sheet
    from core.actions import ActionError

    with pytest.raises(ActionError, match="a product already"):
        ACTION_TYPES["printshop.product"].describe(shop, {"recipe_id": shop.recipe.recipe_id})


def test_bad_settings_are_refused_and_by_voice_the_prices_are_said(shop):
    from core.actions import ACTION_TYPES, ActionError
    from core.assistant_printer_actions import _print_shop

    with pytest.raises(ActionError, match="Etsy, Shopify or local"):
        ACTION_TYPES["printshop.settings"].describe(shop, {"platform": "ebay"})
    with pytest.raises(ActionError, match="margin is a number from 1 to 80"):
        ACTION_TYPES["printshop.settings"].describe(shop, {"margin": 120})
    said = _print_shop(shop, {})
    assert said.startswith("You haven't picked a shop yet, so these use Etsy's fees. Mini planter: costs $0.34 a piece")
    assert "not counted yet: printer time, packaging" in said
    assert _print_shop(shop, {"platform": "shopify", "margin": 40}).startswith("Done. Mini planter: costs")


def test_a_post_is_drafted_from_his_records_and_the_morning_says_whats_ready(shop):
    from core import morning_briefing
    from core.business_book import BusinessBook
    from datetime import datetime

    text = print_shop.post(shop, shop.recipe.recipe_id)
    assert text.startswith("New in the shop: Mini planter. A small planter for succulents.")
    assert text.endswith("#MiniPlanter #Planters #3dPrinted #PlaPrint #Mini")
    shop.business = BusinessBook(shop, data_dir=shop.home_dir)
    shop.business.add_order("Sarah's planters", recipe_id=shop.recipe.recipe_id, quantity=1, status="Ready")
    assert print_shop.morning_line(shop) == "The print shop: Sarah's planters is printed and ready to pack."
    assert "The print shop: Sarah's planters is printed" in morning_briefing.briefing(shop, datetime(2026, 11, 30, 7))
