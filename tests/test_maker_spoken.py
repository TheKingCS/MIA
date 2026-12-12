"""The maker's records kept by saying them, read in code (core/maker_spoken.py; a day test, docs/HANDOFFS/H-0105).

What it does: checks each sentence her answers suggest ("the walnut bowl cures for 30 days" and seven more) is read
into its action's params, that questions and look-alikes are not, that each reaches its tool through core/maker_said,
and that a consignment or a brand kit is a card for his yes while a cure is kept at once, undoable.
How: the readers directly, `route_for`, and the tools on a small real world (tests/engine_world) with his products.
"""
from datetime import date

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import maker_spoken as spoken  # noqa: E402
from core.maker_said import route_for  # noqa: E402

TODAY = date(2026, 12, 12)


@pytest.mark.parametrize("reader, words, params", [
    (spoken.cure_params, "the walnut bowl cures for 30 days", {"name": "walnut bowl", "days": "30"}),
    (spoken.cure_params, "start curing the cherry spoon", {"name": "cherry spoon"}),
    (spoken.dry_params, "start drying an osage stave, 2400 grams", {"name": "osage stave", "weight": "2400"}),
    (spoken.dry_params, "start drying a hickory bow blank, 5 lbs", {"name": "hickory bow blank", "weight": "2268"}),
    (spoken.consign_params, "I left 4 walnut spoons at the gallery, they take 30%",
     {"product": "walnut spoons", "quantity": "4", "shop": "gallery", "cut_pct": "30"}),
    (spoken.debrief_params, "the market went well, sold out of spoons by noon",
     {"words": "the market went well, sold out of spoons by noon"}),
    (spoken.experiment_params, "start an experiment: 5 mushroom stakes for 30 days",
     {"product": "mushroom stakes", "pieces": "5", "days": "30"}),
    (spoken.brand_params, "my business name is Walnut Hollow, our colours are green and cream, never say cheap",
     {"name": "Walnut Hollow", "colours": "green and cream", "banned": "cheap"}),
])
def test_each_suggested_sentence_is_read_into_its_params(reader, words, params):
    """The sentence her answers suggest, read into the screen's action params in code."""
    assert reader(words) == params


def test_a_class_and_a_tree_read_their_days():
    """A class's day as ISO or in words, its seats, price, time and place; a tree's month as its latest first day."""
    assert spoken.class_params("add a spoon carving class on 2027-01-16, 6 seats, $65", TODAY) == {
        "title": "spoon carving class", "date": "2027-01-16", "seats": "6", "price": "65"}
    found = spoken.class_params("add a bowl turning class on January 9 at 10am, 4 seats, $120, at the shop", TODAY)
    assert (found["date"], found["time"], found["place"]) == ("2027-01-09", "10:00", "shop")
    assert spoken.wood_params("log a walnut from the creek bank, cut in March", TODAY) == {
        "species": "walnut", "where": "the creek bank", "cut_on": "2026-03-01"}


@pytest.mark.parametrize("reader, words", [
    (spoken.debrief_params, "how did the market go?"), (spoken.wood_params, "log a walnut"),
    (spoken.class_params, "add a class"), (spoken.cure_params, "how long does oil take to cure?"),
    (spoken.brand_params, "what's my brand?"), (spoken.consign_params, "I left my keys at the gallery"),
])
def test_questions_and_look_alikes_are_not_read_as_records(reader, words):
    """A question, a bare "log a walnut" or keys left somewhere keep nothing."""
    assert not reader(words)


@pytest.mark.parametrize("words, tool", [
    ("the walnut bowl cures for 30 days", "start_curing"), ("start drying an osage stave, 2400 grams", "start_drying"),
    ("I left 4 walnut spoons at the gallery, they take 30%", "leave_on_consignment"),
    ("add a spoon carving class on 2027-01-16, 6 seats, $65", "add_class"),
    ("the market went well, sold out of spoons by noon", "keep_debrief"),
    ("log a walnut from the creek bank, cut in March", "log_wood"),
    ("start an experiment: 5 mushroom stakes for 30 days", "start_experiment"),
    ("my business name is Walnut Hollow, our colours are green and cream", "set_brand"),
])
def test_each_record_reaches_its_tool(words, tool):
    """Through core/maker_said, with his words."""
    assert route_for(words) == (tool, {"words": words})


def test_a_consignment_waits_for_his_yes_and_a_cure_is_kept_at_once(tmp_path, monkeypatch):
    """Pieces leaving for a shop are a card (act with approval); a cure timer is records only, kept and undoable.
    A plural ("2 birdhouses") finds the product in the singular."""
    import core.maker_extras_actions  # noqa: F401 - the kinds
    from core.actions import ActionCenter
    from core.assistant_actions import AssistantActionRegistry
    from core.assistant_maker_extras import register_maker_extras_tools
    from core.product_manager import ProductManager
    from tests.engine_world import build_world

    world = build_world(tmp_path, monkeypatch)
    world.actions = ActionCenter()
    world.products = ProductManager(world, data_dir=world.home_dir)
    world.products.add_product("Birdhouse", "cedar", quantity_in_stock=3, base_price=30)
    registry = AssistantActionRegistry()
    register_maker_extras_tools(registry)
    left = registry._actions["leave_on_consignment"].handler(
        world, {"words": "I left 2 birdhouses at the gallery, they take 30%"})
    assert "waiting for your yes" in left and "Birdhouse" in left
    cured = registry._actions["start_curing"].handler(world, {"words": "the walnut bowl cures for 30 days"})
    assert "curing" in cured and "undo" in cured.lower()
