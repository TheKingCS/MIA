"""What sells, where and when (core/sales_insights.py): a sale's place from its ledger note (a market day's place,
Etsy, a custom order, else direct), goods ranked by money with their best place and month, places judged by what a
selling day brings, ideas only from enough sales and each naming its numbers, the business morning carrying one on
Mondays, and the question reaching the tool."""

from datetime import date

from core import sales_insights as si
from tests.test_crafting import shop  # noqa: F401  (the fixture)

TODAY = date(2026, 12, 9)  # a Wednesday


def test_a_sales_place_comes_from_its_ledger_note():
    markets = {"m1": "Downtown market", "m2": ""}
    assert si.place_of("market:m1", markets) == "Downtown market"
    assert si.place_of("market:m2", markets) == "a market day"
    assert si.place_of("Etsy order 123, sold 2026-11-01", markets) == si.ETSY
    assert si.place_of("order:abc", markets) == si.ORDERS
    assert si.place_of("", markets) == si.DIRECT


def _sale(day: str, item: str, place: str, amount: float, pieces: float = 1) -> dict:
    """One sale row as rows() makes it."""
    return {"date": date.fromisoformat(day), "item": item, "place": place, "amount": amount, "pieces": pieces}


SALES = [
    _sale("2026-05-02", "Spoon", "Market", 30, 1), _sale("2026-05-09", "Spoon", "Market", 60, 2),
    _sale("2026-05-09", "Board", "Market", 80, 1), _sale("2026-10-03", "Wand", "Ren faire", 40, 1),
    _sale("2026-10-03", "Wand", "Ren faire", 80, 2), _sale("2026-10-04", "Grimoire", "Ren faire", 150, 1),
    _sale("2026-01-20", "Spoon", "Etsy", 25, 1),
]


def test_goods_rank_by_money_with_their_best_place_and_month():
    items = si.by_item(SALES)
    assert [r["item"] for r in items] == ["Grimoire", "Wand", "Spoon", "Board"]
    spoon = next(r for r in items if r["item"] == "Spoon")
    assert (spoon["pieces"], spoon["best_place"], spoon["best_month"]) == (4, "Market", 5)


def test_places_are_judged_by_what_a_selling_day_brings():
    places = si.by_place(SALES)
    assert [(p["place"], p["days"], p["per_day"]) for p in places] == [
        ("Ren faire", 2, 135.0), ("Market", 2, 85.0), ("Etsy", 1, 25.0)]


def test_ideas_name_their_numbers_and_wait_for_enough_sales():
    assert si.ideas(SALES[:4], TODAY) == []
    found = si.ideas(SALES, date(2026, 8, 20))  # October's wands are within the next sixty days
    said = " ".join(found)
    assert "Ren faire brings in $135.00 a selling day against Market's $85.00" in said
    assert "Wand has only sold at Ren faire (3 so far): try some at" in said
    assert "Wand sells most in October (3 of 3)" in said
    assert "62% of your money comes on Saturdays" in said
    assert "Grimoire brings the most money ($150.00) though Spoon sells more pieces (4)" in said


def test_the_answer_reads_the_ledger_and_says_where_and_when(shop):  # noqa: F811
    from core.business_book import BusinessBook

    shop.business = book = BusinessBook(shop, data_dir=shop.home_dir)
    fair = book.start_market("Ren faire", "2026-10-03", {})
    for day, amount in (("2026-10-03", 120), ("2026-10-04", 150), ("2026-11-07", 60), ("2026-11-14", 45),
                        ("2026-11-21", 30)):
        shop.ledger.add_revenue(amount, "Sold Wand", date=day, notes=f"market:{fair.market_id}" if amount > 100 else "")
    said = si.say(shop, today=TODAY)
    assert said.startswith("Over the last year, 5 sales, $405.00.")
    assert "Wand $405.00 (5, most at direct sales)" in said and "Ren faire $270.00 over 2 days" in said
    assert "best day Saturday" in said and "Ideas:" in said


def test_with_no_sales_it_says_what_to_log(shop):  # noqa: F811
    said = si.say(shop, today=TODAY)
    assert "No sales in the last year yet" in said and "start a market day" in said
    assert si.line(shop, TODAY) == ""


def test_the_business_morning_carries_an_idea_on_mondays_only(shop, monkeypatch):  # noqa: F811
    from core import business_morning
    from core.business_book import BusinessBook

    shop.business = BusinessBook(shop, data_dir=shop.home_dir)
    monkeypatch.setattr(si, "line", lambda context, today=None: "An idea from your sales: bring wands.")
    assert business_morning.line(shop, date(2026, 12, 7), weekly=True).endswith("An idea from your sales: bring wands.")
    assert "bring wands" not in business_morning.line(shop, date(2026, 12, 8), weekly=True)


def test_asking_where_and_when_things_sell_reaches_the_tool(shop):  # noqa: F811
    from tests.assistant_registry import build_desktop_registry

    registry = build_desktop_registry()
    for said in ("where do my things sell best?", "when do my things sell?", "give me ideas to sell more",
                 "which festival sells best for me"):
        assert "sales_insights" in [a.name for a in registry.matching_actions(said, shop)], said
