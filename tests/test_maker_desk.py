"""The Maker Desk (core/maker_desk.py): every tab in the concept pictures' order and the same shape; Today's greeting,
the one Needs You list, Your Workshop and MIA's Suggestion; Make's build cards with their recipe's steps; Products'
filters; Business Analytics' numbers against the period before (a percent only when there was one, no visitors claim,
channels adding up to the total, net profit only with every cost known); the content library's folders and each
channel (TikTok and Reddit among them) on Marketing; his only business used when none is named (the phone's business
app), several offered to pick; a missing part of the business never breaks it."""

import json
from datetime import date, datetime

from tests.test_crafting import shop  # noqa: F401  (the fixture)

TODAY = date(2026, 12, 10)


def _tab(found: dict, tab_id: str) -> dict:
    """One tab of the desk, by its id."""
    return next(t for t in found["tabs"] if t["id"] == tab_id)


def test_every_tab_is_there_in_order_and_shaped_the_same(shop):  # noqa: F811
    from core import maker_desk

    found = maker_desk.desk(shop)
    assert [t["id"] for t in found["tabs"]] == [i for i, _ in maker_desk.TABS]
    assert [i for i, _ in maker_desk.TABS] == ["today", "make", "products", "sell", "marketing", "events", "business"]
    for t in found["tabs"]:
        assert len(t["numbers"]) == 3 and isinstance(t["attention"], list) and t["ask"], t["id"]
        assert t["lists"] or t.get("sub"), t["id"]
    assert [s["id"] for s in _tab(found, "make")["sub"]] == ["projects", "recipes", "materials"]
    business = _tab(found, "business")
    assert [s["id"] for s in business["sub"]] == ["analytics", "finances", "reports"]
    finances = next(s for s in business["sub"] if s["id"] == "finances")
    assert "Compliance Checklist" in [entry["title"] for entry in finances["lists"]]  # Zac uses it: still reachable


def test_a_listing_to_take_down_is_on_todays_needs_you_list(shop):  # noqa: F811
    from core import listing_sync, maker_desk

    book = listing_sync.book(shop)
    book.reminders.append({"reminder_id": "r1", "product_id": "p", "platform": "Marketplace",
                           "message": "Take the walnut wand off Marketplace", "status": "open"})
    today = maker_desk.desk(shop)["tabs"][0]
    assert today["needs"][0]["title"] == "Take the walnut wand off Marketplace" and today["needs"][0]["link"] == "#sell"
    assert today["numbers"][2] == {"n": "1", "t": "To Do", "tone": "bad"}


def test_today_greets_by_the_time_of_day_and_shows_the_build_touched_last(shop):  # noqa: F811
    from core import maker_desk

    recipe = shop.craft_recipes.add_recipe("Dragon carving", steps="Rough out\nCarve detail\nSand and finish")
    job = shop.jobs.add_job("Dragon carving", status="In Progress")
    shop.jobs.update_job(job.job_id, recipe_id=recipe.recipe_id, steps_done=[0])
    found = maker_desk.desk(shop, today=TODAY, now=datetime(2026, 12, 10, 8, 30))
    today = _tab(found, "today")
    assert today["greeting"]["hello"] == "Good morning!" and today["greeting"]["date"] == "Thursday, Dec 10, 2026"
    assert maker_desk._greeting(datetime(2026, 12, 10, 19))["hello"] == "Good evening!"
    w = today["workshop"]
    assert (w["name"], w["progress"], w["done"], w["total"], w["next"]) == ("Dragon carving", 33, 1, 3, "Carve detail")
    [card] = _tab(found, "make")["projects"]
    assert [s["done"] for s in card["steps"]] == [True, False, False]
    assert today["suggestion"]["text"] and today["suggestion"]["ask"]


def test_products_are_filtered_in_stock_low_and_out(shop):  # noqa: F811
    from core import maker_desk

    for name, stock in (("Carved bowl", 5), ("Wooden spoon", maker_desk.LOW_STOCK), ("Planter box", 0)):
        p = shop.products.add_product(name, quantity_in_stock=stock, base_price=20)
    shop.products.add_listing(p.product_id, "Etsy")
    tab = _tab(maker_desk.desk(shop, today=TODAY), "products")
    assert {f["id"]: f["count"] for f in tab["filters"]} == {"all": 3, "in": 1, "low": 1, "out": 1}
    states = {c["name"]: (c["state"], c["where"]) for c in tab["products"]}
    assert states == {"Carved bowl": ("in", "Not listed"), "Wooden spoon": ("low", "Not listed"),
                      "Planter box": ("out", "Etsy")}


def _sell(shop, amount, day, notes="", job_id=""):
    """A sale of `amount` on `day` (YYYY-MM-DD)."""
    shop.ledger.add_revenue(amount, "Sold spoon", date=day, quantity_sold=1, notes=notes, job_id=job_id)


def test_analytics_compares_with_the_period_before_and_the_channels_add_up(shop):  # noqa: F811
    from core import maker_desk
    from core.region import money

    job = shop.jobs.add_job("Spoon batch", status="Complete")
    shop.jobs.update_job(job.job_id, cost_each=5.0)
    for amount, day, notes in ((40, "2026-12-08", "Etsy order 7"), (30, "2026-12-01", ""), (20, "2026-11-20", "order:o1"),
                               (25, "2026-11-01", "")):  # three in the last 30 days, one in the 30 before
        _sell(shop, amount, day, notes, job.job_id)
    a = _tab(maker_desk.desk(shop, today=TODAY, days=30), "business")["analytics"]
    kpis = {k["id"]: k for k in a["kpis"]}
    assert kpis["sales"]["value"] == money(90) and kpis["sales"]["change"] == {"text": "↑ 260%", "dir": "up"}
    assert kpis["orders"]["value"] == "3" and kpis["orders"]["change"]["dir"] == "up"
    assert kpis["profit"]["value"] != "—"  # every sale's cost is known (the batch's cost each)
    assert kpis["reach"]["label"] == "People Reached" and kpis["reach"]["value"] == "—"
    assert "visitor" not in json.dumps(a).lower()  # MIA can't see visitors, so never says it
    assert round(sum(c["value"] for c in a["channels"]), 2) == a["total_value"] == 90
    assert {c["name"] for c in a["channels"]} == {"Etsy", "Direct", "Custom Orders"}
    assert len(a["overview"]["now"]) == 30 and sum(a["overview"]["now"]) == 90 and sum(a["overview"]["before"]) == 25
    assert a["top"][0]["item"] and a["activity"][0]["kind"] == "sale"


def test_analytics_gives_no_percent_without_a_period_before_and_no_profit_with_an_unknown_cost(shop):  # noqa: F811
    from core import maker_desk

    _sell(shop, 40, "2026-12-08")  # no build or product: its cost isn't known
    a = _tab(maker_desk.desk(shop, today=TODAY, days=7), "business")["analytics"]
    kpis = {k["id"]: k for k in a["kpis"]}
    assert all(k["change"] is None for k in a["kpis"])
    assert kpis["profit"]["value"] == "—" and "costs not known" in kpis["profit"]["note"]
    assert a["days"] == 7 and len(a["overview"]["now"]) == 7
    assert maker_desk.desk(shop, today=TODAY, days=12)["days"] == maker_desk.DEFAULT_DAYS  # only the picker's ranges
    assert len(_tab(maker_desk.desk(shop, today=TODAY, days=365), "business")["analytics"]["overview"]["now"]) == 53


def test_marketing_carries_the_craft_folders_the_crafts_to_tag_to_and_each_channel(shop):  # noqa: F811
    from core import content_library, maker_desk

    wand = shop.products.add_product("Walnut wand")
    content_library.library_for(shop).add_bytes("a.jpg", b"\xff\xd8 not decoded here", product_id=wand.product_id)
    marketing = next(t for t in maker_desk.desk(shop)["tabs"] if t["id"] == "marketing")
    assert marketing["content"]["crafts"] == [{"product_id": wand.product_id, "name": "Walnut wand"}]
    assert marketing["content"]["folders"][0]["photos"] == 1
    assert marketing["numbers"][0] == {"n": "1", "t": "Photos & Clips", "tone": ""}
    assert {c["name"] for c in marketing["connections"]} >= {"Etsy", "TikTok", "Reddit", "Marketplace", "Square"}


def test_with_no_business_named_his_only_one_is_used_and_several_are_offered(shop, monkeypatch):  # noqa: F811
    from types import SimpleNamespace

    from core import maker_desk

    one = [SimpleNamespace(entity_id="b1", name="The shop")]
    monkeypatch.setattr(shop, "budget", SimpleNamespace(all_business_entities=lambda: one), raising=False)
    asked = []
    monkeypatch.setattr("core.web_businesses.business_dashboard", lambda c, e, t=None: asked.append(e))
    got = maker_desk.desk(shop)
    assert got["id"] == "b1" and asked == ["b1"] and got["choose"] == []
    one.append(SimpleNamespace(entity_id="b2", name="Rentals"))
    got = maker_desk.desk(shop)
    assert got["id"] == "" and [c["id"] for c in got["choose"]] == ["b1", "b2"]
