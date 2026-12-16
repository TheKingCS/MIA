"""
The Homestead and maker business dashboards (DEC-0313, core/homestead_boards.py): today's ring counts the daily goals
done and every goal due today; each dashboard has its panels in order, each says something when its store is empty or
missing, and the shop's stock, orders and resources read from their stores. The pages, the demo's examples and the
areas that open them agree with core.
"""

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

from core import homestead_boards as hb

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 7, 14)


def _mission(title, status="active", kind="daily", key=TODAY.isoformat()):
    """A mission as the ring reads it."""
    return SimpleNamespace(title=title, status=status, recurring_kind=kind, occurrence_key=key)


def _task(title, due=TODAY.isoformat(), done=False):
    """A task as the ring reads it."""
    return SimpleNamespace(title=title, due_date=due, done=done)


def _context(**stores):
    """A context with only the stores given."""
    return SimpleNamespace(**stores)


def test_the_ring_counts_todays_daily_goals_and_what_is_due_today():
    missions = SimpleNamespace(all_missions=lambda: [
        _mission("Collect eggs", "completed"), _mission("Water the garden"),
        _mission("Yesterday's watering", key="2026-07-13"), _mission("Weekly coop clean", kind="weekly"),
        _mission("Given up", "abandoned")])
    tasks = SimpleNamespace(all_tasks=lambda: [_task("Prune the apple trees"), _task("Fix the gate", done=True),
                                               _task("Next week's job", due="2026-07-21"), _task("No date", due="")])
    ring = hb.today_ring(_context(missions=missions, tasks=tasks), TODAY)
    assert (ring["done"], ring["total"], ring["pct"]) == (2, 4, 50)
    assert [i["title"] for i in ring["items"]][:2] == ["Water the garden", "Prune the apple trees"]  # what's left first
    assert {i["kind"] for i in ring["items"]} == {"daily", "due"}


def test_nothing_due_today_is_an_empty_ring_not_an_error():
    assert hb.today_ring(_context(), TODAY) == {"done": 0, "total": 0, "pct": 0, "items": []}


def test_each_dashboard_has_its_panels_and_says_so_when_a_store_is_missing():
    home = hb.homestead_board(_context(), TODAY)
    assert [p["id"] for p in home["panels"]] == ["yield", "animals", "upcoming", "harvests", "resources", "finances",
                                                "projects"]
    maker = hb.maker_board(_context(), TODAY)
    assert maker["title"] == "Your Business"
    assert [p["id"] for p in maker["panels"]] == ["sales", "orders", "stock", "content", "feedback", "events"]
    for p in home["panels"] + maker["panels"]:
        assert p["rows"] or p["empty"], p["id"]


def test_the_shops_stock_is_fewest_first_with_low_and_out_flagged():
    products = SimpleNamespace(all_products=lambda: [
        SimpleNamespace(name="Cherry spoon", quantity_in_stock=10), SimpleNamespace(name="Maple bowl", quantity_in_stock=0),
        SimpleNamespace(name="Walnut board", quantity_in_stock=2)])
    rows = hb._stock(_context(products=products))["rows"]
    assert [(r["title"], r["tone"]) for r in rows] == [("Maple bowl", "bad"), ("Walnut board", "soon"),
                                                        ("Cherry spoon", "ok")]


def test_recent_orders_leave_out_cancelled_ones_and_the_business_names_the_board():
    order = lambda title, status, created: SimpleNamespace(title=title, status=status, created_at=created, price=85.0,  # noqa: E731
                                                          due_date="")
    business = SimpleNamespace(orders=[order("Board", "Building", "2026-07-12T10:00"), order("Bowl", "Cancelled", "2026-07-13"),
                                       order("Spoons", "Delivered", "2026-07-06")])
    rows = hb._orders(_context(business=business))["rows"]
    assert [r["title"] for r in rows] == ["Board", "Spoons"] and "Building" in rows[0]["right"]
    budget = SimpleNamespace(all_business_entities=lambda: [SimpleNamespace(name="Maple Hollow Goods")])
    assert hb.maker_board(_context(budget=budget), TODAY)["title"] == "Maple Hollow Goods"


def test_resources_are_the_homestead_supplies_in_the_inventory():
    item = lambda name, qty, category="": SimpleNamespace(name=name, quantity=qty, category=category, location="")  # noqa: E731
    inventory = SimpleNamespace(all_items=lambda: [item("Hay bales", 14), item("Layer feed", 1, "Feed"),
                                                   item("Screwdriver", 3, "Tools")])
    rows = hb._resources(_context(inventory=inventory))["rows"]
    assert [(r["title"], r["tone"]) for r in rows] == [("Layer feed", "soon"), ("Hay bales", "")]


def test_the_demo_examples_have_the_same_shape_as_core():
    for name, build in (("homestead_board", hb.homestead_board), ("maker_board", hb.maker_board)):
        example = json.loads((ROOT / "docs" / "schema" / f"{name}.example.json").read_text(encoding="utf-8"))
        real = build(_context(), TODAY)
        assert set(example) == set(real), name
        assert [p["id"] for p in example["panels"]] == [p["id"] for p in real["panels"]], name
        assert set(example["ring"]) == set(real["ring"]), name


def test_the_homestead_area_opens_its_dashboard_and_businesses_lists_theirs():
    from core.web_areas import AREAS_BY_ID

    assert AREAS_BY_ID["homestead"].page == "homestead-board.html"
    assert any(getattr(m, "page", "") == "maker-board.html" for m in AREAS_BY_ID["businesses"].members)
    for page in ("homestead-board.html", "maker-board.html"):
        html = (ROOT / "web" / page).read_text(encoding="utf-8")
        assert 'src="boards.js"' in html and "data-board=" in html
    app = (ROOT / "server" / "app.py").read_text(encoding="utf-8")
    assert '"/api/boards/homestead"' in app and '"/api/boards/maker"' in app
