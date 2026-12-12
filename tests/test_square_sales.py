"""A selling day's sales from Square with no connection (core/square_sales.py, the action `square.import_day` in
core/listing_actions.py): Square's Item Sales and Transactions exports read by their headers in any order, money as
Square writes it, refunds and split payments said and skipped, typed cash sales in the plain EOD format, items matched
to products and recipes by name, each sale in the ledger once and tagged to that day's market day (none made), the
listings synced, and the day's summary short enough for a phone."""

from __future__ import annotations

import os
import time

import pytest

import core.listing_actions  # noqa: F401  (the action kinds)
from core import listing_sync, square_sales as sq
from tests.test_crafting import do, shop  # noqa: F401  (the fixture)

ITEMS = (
    "Time,Date,Time Zone,Category,Item,Qty,Price Point Name,SKU,Modifiers Applied,Gross Sales,Discounts,Net Sales,"
    "Tax,Transaction ID,Payment ID,Device Name,Notes,Event Type,Location,Sparkle Column\n"
    "10:02:11,2026-12-06,Eastern Time,Woodwork,Wand,1,Regular,,,$40.00,$0.00,$40.00,$0.00,T1,P1,iPad,,Payment,Fair,\n"
    "10:15:40,2026-12-06,Eastern Time,Woodwork,Spoon,2,Walnut,,,$50.00,-$5.00,$45.00,$0.00,T2,P2,iPad,,Payment,Fair,\n"
    "11:00:00,2026-12-06,Eastern Time,Woodwork,Spoon,2,Walnut,,,$50.00,$0.00,$50.00,$0.00,T2,P2,iPad,,Payment,Fair,\n"
    "12:30:00,2026-12-06,Eastern Time,,Mystery box,1,Regular,,,$10.00,$0.00,$10.00,$0.00,T3,P3,iPad,,Payment,Fair,\n"
    "13:00:00,2026-12-06,Eastern Time,Woodwork,Wand,-1,Regular,,,-$40.00,$0.00,-$40.00,$0.00,T4,P4,iPad,,Refund,Fair,\n"
)
TRANSACTIONS = (
    "Date,Time,Time Zone,Gross Sales,Discounts,Net Sales,Tax,Tip,Total Collected,Source,Card,Cash,Transaction ID,"
    "Description\n"
    "12/06/2026,09:00:00,ET,$80.00,$0.00,$80.00,$0.00,$0.00,$80.00,Point of Sale,$0.00,$80.00,X1,2 x Wand\n"
    "12/06/2026,09:30:00,ET,$65.00,$0.00,$65.00,$0.00,$0.00,$65.00,Point of Sale,$65.00,$0.00,X2,\"Wand, Spoon\"\n"
)


@pytest.fixture
def stall(shop):  # noqa: F811
    """His shop with the business book, a Wand product (5 in stock, on Etsy and Marketplace) and a Spoon recipe whose
    product has 6 in stock."""
    from core.business_book import BusinessBook

    shop.business = BusinessBook(shop, data_dir=shop.home_dir)
    wand = shop.products.add_product("Wand", quantity_in_stock=5, base_price=40)
    shop.products.add_listing(wand.product_id, "Etsy", 40, url="https://www.etsy.com/listing/111")
    shop.products.add_listing(wand.product_id, "Facebook Marketplace", 40)
    spoon = shop.products.add_product("Spoon", quantity_in_stock=6, base_price=25)
    shop.craft_recipes.add_recipe("Spoon", price=25)
    recipe = shop.craft_recipes.all_recipes()[0]
    shop.craft_recipes.update_recipe(recipe.recipe_id, product_id=spoon.product_id)
    shop.wand, shop.spoon = wand, spoon
    return shop


def test_money_and_dates_read_as_square_writes_them():
    assert sq.money_of("$12.00") == 12.0 and sq.money_of("-$1.00") == -1.0 and sq.money_of("($3.50)") == -3.5
    assert sq.money_of("1,234.50") == 1234.5 and sq.money_of("") is None and sq.money_of("n/a") is None
    assert sq.day_of("2026-12-06") == sq.day_of("12/06/2026") == sq.day_of("12/6/26") == "2026-12-06"
    assert sq.day_of("someday") is None


def test_item_sales_are_read_by_header_with_refunds_skipped_and_strange_columns_said():
    got = sq.read_csv(ITEMS)
    assert got["kind"] == "items" and got["unknown_columns"] == ["sparkle column"]
    assert [(r["item"], r["price_point"], r["qty"], r["amount"]) for r in got["rows"]] == [
        ("Wand", "", 1, 40.0), ("Spoon", "Walnut", 2, 45.0), ("Spoon", "Walnut", 2, 50.0), ("Mystery box", "", 1, 10.0)]
    assert got["rows"][1]["key"] != got["rows"][2]["key"]  # two lines of one payment are two sales
    assert len(got["skipped"]) == 1 and "a refund (Wand)" in got["skipped"][0]
    with pytest.raises(ValueError, match="isn't a Square sales export"):
        sq.read_csv("Name,Email\nA,b@c\n")


def test_transactions_say_how_each_was_paid_and_never_split_a_mixed_payment():
    got = sq.read_csv(TRANSACTIONS)
    assert got["kind"] == "transactions"
    assert [(r["item"], r["qty"], r["amount"], r["payment"]) for r in got["rows"]] == [("Wand", 2, 80.0, "cash")]
    assert "one payment for several items (Wand, Spoon)" in got["skipped"][0]


def test_typed_cash_sales_follow_the_plain_eod_format():
    got = sq.read_text("2 spoon 50 cash\nwalnut wand 40\n3 x mug @ 15 card\n# a note\n2x bowl $30 each venmo\n"
                       "just words\n", "2026-12-06")
    assert [(r["item"], r["qty"], r["amount"], r["payment"]) for r in got["rows"]] == [
        ("spoon", 2, 50.0, "cash"), ("walnut wand", 1, 40.0, ""), ("mug", 3, 45.0, "card"), ("bowl", 2, 60.0, "venmo")]
    assert got["skipped"] == ['"just words": not understood (it needs an item and an amount, like "2 spoon 50 cash")']
    assert sq.looks_like_csv(ITEMS) and not sq.looks_like_csv("2 spoon 50 cash")


def test_items_match_by_exact_or_prefix_name_never_a_longer_one(stall):
    assert sq.match(stall, "Wand")["product_id"] == stall.wand.product_id
    assert sq.match(stall, "spoons")["recipe_id"]  # the recipe before the product of the same name
    assert sq.match(stall, "Wand | oak, hand carved")["name"] == "Wand"
    assert sq.match(stall, "Wand (small)")["name"] == "Wand"
    assert sq.match(stall, "Wandering spirit") is None and sq.match(stall, "Spoon rest") is None
    stall.products.add_product("Spoon Walnut")
    assert sq.match(stall, "Spoon", "Walnut")["name"] == "Spoon Walnut"


def test_a_day_comes_in_once_on_its_market_day_and_the_listings_follow(stall):
    fair = stall.business.start_market("Holiday fair", "2026-12-06", {})
    p = do(stall, "square.import_day", text=ITEMS)
    assert p.summary.startswith("Bring in 4 sales, 6 pieces, $145.00, for 2026-12-06 at Holiday fair")
    assert "not one of your products (money only, no stock): Mystery box" in p.summary
    assert "columns I don't know, not read: sparkle column" in p.summary
    assert p.result.startswith("Brought in 4 sales: 6 pieces, $145.00.")
    assert "Etsy isn't connected, so: set Wand's Etsy listing to 4 in Shop Manager." in p.result
    sales = stall.ledger.all_revenue()
    assert len(sales) == 4 and {e.notes for e in sales} == {f"market:{fair.market_id}"}
    assert {e.date for e in sales} == {"2026-12-06"}
    assert stall.products.get_product(stall.wand.product_id).quantity_in_stock == 4
    assert stall.products.get_product(stall.spoon.product_id).quantity_in_stock == 2
    from core.actions import ActionError

    with pytest.raises(ActionError, match="Nothing new to bring in: 4 already in"):
        stall.actions.propose(stall, "square.import_day", {"text": ITEMS})
    stall.actions.undo(stall, p.proposal_id)
    sq.square_book(stall).reload()
    assert stall.ledger.all_revenue() == []
    assert stall.actions.propose(stall, "square.import_day", {"text": ITEMS}).summary.startswith("Bring in 4 sales")


def test_with_no_market_day_that_date_none_is_made_and_its_said(stall):
    p = do(stall, "square.import_day", text="2 wand 80 cash\n1 spoon 25", day="2026-12-07")
    assert "(no market day that date: direct sales)" in p.summary
    assert "No market day on 2026-12-07, so those went in as direct sales." in p.result
    assert stall.business.markets == [] and {e.notes for e in stall.ledger.all_revenue()} == {""}


def test_a_recipes_goods_sell_from_their_oldest_batch_first(stall):
    from core.goods_actions import _lots, add_to_stock

    recipe = stall.craft_recipes.all_recipes()[0]
    add_to_stock(stall, recipe, 2, cost_each=3, made="2026-11-01")
    add_to_stock(stall, recipe, 3, cost_each=3, made="2026-11-20")
    do(stall, "square.import_day", text="3 spoon 75 cash", day="2026-12-06")
    left = _lots(stall, recipe.recipe_id)
    assert [(lot.made, lot.left) for lot in left] == [("2026-11-20", 2)]
    assert sorted(e.amount for e in stall.ledger.all_revenue()) == [25.0, 50.0]


def test_the_days_summary_is_short_and_says_cash_card_best_seller_stock_and_marketplace(stall):
    stall.business.start_market("Holiday fair", "2026-12-06", {})
    do(stall, "square.import_day", text="4 wand 160 card\n1 spoon 25 cash", day="2026-12-06")
    do(stall, "square.import_day", text="1 wand 40 cash", day="2026-12-06")
    said = sq.day_report(stall, "2026-12-06")
    lines = said.split("\n")
    assert lines[0] == "2026-12-06 at Holiday fair: $225.00 from 6 pieces."
    assert lines[1] == "By item: Wand 5, $200.00; Spoon 1, $25.00."
    assert lines[2] == "Paid: card $160.00, cash $65.00."
    assert lines[3] == "Best seller: Wand (5)."
    assert lines[4] == "Left: Wand 0 (sold out), Spoon 5."
    assert lines[5] == "Still to take down or mark sold: Wand on Etsy; Wand on Facebook Marketplace."
    assert all(len(line) < 120 for line in lines)
    assert sq.day_report(stall, "2026-12-01") == "No sales recorded for 2026-12-01."


def test_the_newest_square_export_is_found_in_downloads_by_its_header(stall, tmp_path):
    downloads = tmp_path / "Downloads"
    downloads.mkdir()
    assert sq.latest_download(downloads) is None
    (downloads / "items-2026-12-06-2026-12-07.csv").write_text(ITEMS, encoding="utf-8")
    other = downloads / "contacts.csv"
    other.write_text("Name,Email\n", encoding="utf-8")
    later = time.time() + 5
    os.utime(other, (later, later))
    assert sq.latest_download(downloads).name == "items-2026-12-06-2026-12-07.csv"
    stall.downloads = downloads
    p = stall.actions.propose(stall, "square.import_day", {})
    assert p.summary.startswith("Bring in 4 sales")


def test_asking_how_the_day_went_reads_the_latest_day(stall):
    from datetime import date

    assert sq.say(stall, today=date(2026, 12, 9)).startswith("No sales in the ledger yet.")
    do(stall, "square.import_day", text="1 wand 40 cash", day="2026-12-06")
    assert sq.say(stall, today=date(2026, 12, 9)).startswith("2026-12-06: $40.00 from 1 piece.")
