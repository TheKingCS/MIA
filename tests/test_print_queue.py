"""
tests.test_print_queue
========================

The print queue (core/print_queue.py; docs/future/PRINT_BUSINESS_PLAN.md step 2): an order's prints queued as its
build, started on his press through the printer's own action, each finished print counted by the watcher, the build
finished into stock and the order marked Ready when the last plate is done; a failed print going back in the queue;
stock and plain prints; a recipe naming its file. With the Fable review's cases: a print the queue didn't start is
never counted as its plate, a lost entry is put back, a stop isn't a failure, taking one out undoes its build or keeps
what printed, a re-queue prints only the rest, Print Next starts only the entry he saw, and filament is taken even when
the recipe's line names no spool. Against the simulated P1P (core/bambu_sim.py).
"""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from core import bambu_sim, print_queue, printer
from tests.engine_world import build_world
from tests.test_printer import _links_closed, _sliced, _state, _until  # noqa: F401  (_links_closed: autouse)


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """The engine's world with the workshop's stores, his printer (simulated) set up, a PLA spool and one sliced file,
    "planter", that a recipe making two a print names."""
    from core.business_book import BusinessBook
    from core.craft_recipes import CraftRecipeBook
    from core.job_manager import JobManager
    from core.material_manager import MaterialManager
    from core.product_manager import ProductManager
    from core.undo_log import UndoLog

    world = build_world(tmp_path, monkeypatch)
    home = world.home_dir
    world.jobs, world.products = JobManager(world, data_dir=home), ProductManager(world, data_dir=home)
    world.materials = MaterialManager(world, data_dir=home)
    world.craft_recipes, world.business = CraftRecipeBook(world, data_dir=home), BusinessBook(world, data_dir=home)
    world.undo = UndoLog()
    sim = bambu_sim.SimulatedP1P()
    world.printer_opener, world.printer_uploader, world.sim = sim.opener, sim.receive, sim
    said = []
    world.notifications = type("N", (), {"notify": lambda self, **kw: said.append(kw)})()
    world.said = said
    printer.setup(world, "P1P", "192.168.1.50", sim.serial, sim.access_code)
    assert _until(lambda: printer.status(world).state == "idle")
    _sliced(printer.prints_folder(world) / "planter.3mf")
    world.material = world.materials.add_material("PLA filament", unit="g", quantity_on_hand=1000)
    world.recipe = world.craft_recipes.add_recipe("Mini planter", makes=2, materials="34.6 g PLA filament",
                                                  price=12)
    print_queue.link_file(world, world.recipe.recipe_id, "planter.3mf")
    return world


def _order(shop, quantity=2):
    """Sarah's order of so many prints of the mini planter."""
    return shop.business.add_order("Sarah's planters", recipe_id=shop.recipe.recipe_id, quantity=quantity, price=48)


def _print_one(world, ok: bool, at: datetime) -> list:
    """Starts the queue's next print, lets the simulated printer end it, has the watcher look, and clears the plate."""
    print_queue.start_next(world, now=at)
    printer.watch(world, at)
    (world.sim.finish if ok else world.sim.fail)()
    _state(world, "finished" if ok else "failed")
    said = printer.watch(world, at + timedelta(minutes=90))
    world.sim._change(gcode_state="IDLE", print_error=0, hms=[])
    _state(world, "idle")
    printer.watch(world, at + timedelta(minutes=96))
    return said


def test_a_recipe_names_its_file_and_an_order_queues_as_its_build(shop):
    order = _order(shop)
    row = print_queue.orders_to_print(shop)[0]
    assert (row["title"], row["plates"], row["pieces"]) == ("Sarah's planters", 2, 4)
    assert print_queue.queue_order(shop, order.order_id) == \
        "Queued 2 prints of Mini planter for Sarah's planters (4 pieces)."
    order = shop.business.get_order(order.order_id)
    assert order.status == "Building" and len(order.job_ids) == 1
    assert print_queue.orders_to_print(shop) == []  # queued: not offered again
    with pytest.raises(ValueError, match="in the print queue already"):
        print_queue.queue_order(shop, order.order_id)


def test_each_print_counts_and_the_last_finishes_the_build_and_makes_the_order_ready(shop):
    order = _order(shop)
    print_queue.queue_order(shop, order.order_id)
    t = datetime(2026, 11, 30, 8)
    said = _print_one(shop, True, t)
    assert "Sarah's planters: 1 of 2 printed. Next up: Sarah's planters (2 of 2)" in said[0]
    said = _print_one(shop, False, t + timedelta(hours=2))
    assert "That plate of Sarah's planters goes back in the queue." in said[0]
    said = _print_one(shop, True, t + timedelta(hours=4))
    assert "Sarah's planters is printed (2 of 2): ready to pack." in said[0]
    assert shop.business.get_order(order.order_id).status == "Ready"
    job = shop.jobs.get_job(shop.business.get_order(order.order_id).job_ids[0])
    assert job.status == "Complete" and job.labor_hours == 0  # the printer's hours are never counted as his labor
    product = shop.products.get_product(shop.craft_recipes.get_recipe(shop.recipe.recipe_id).product_id)
    assert product.quantity_in_stock == 4  # two prints, two planters each
    left = shop.materials.get_material(shop.material.material_id).quantity_on_hand
    assert left == pytest.approx(1000 - 69.2)  # the recipe's line for both prints; the failed one got 0% through
    assert [h["ok"] for h in print_queue.history(shop)] == [True, False, True]
    assert print_queue.entries(shop) == []


def test_a_print_the_queue_didnt_start_is_never_counted_as_its_plate(shop):
    order = _order(shop, 1)
    print_queue.queue_order(shop, order.order_id)
    t = datetime(2026, 11, 30, 8)
    print_queue.start_next(shop, now=t)
    assert print_queue.printed(shop, ok=True, now=t, file="a prototype") == ""  # another print's end
    assert print_queue.on_printer(shop)["printed"] == 0


def test_an_entry_left_printing_on_a_free_printer_is_put_back_and_said(shop):
    order = _order(shop, 1)
    print_queue.queue_order(shop, order.order_id)
    t = datetime(2026, 11, 30, 8)
    printer.watch(shop, t)
    print_queue.start_next(shop, now=t)
    shop.sim._change(gcode_state="IDLE")  # it ended while MIA wasn't watching
    _state(shop, "idle")
    said = printer.watch(shop, t + timedelta(hours=3))
    assert any("I lost track of Sarah's planters's print" in s for s in said)
    assert print_queue.up_next(shop)["status"] == "queued"


def test_a_stop_he_asked_for_puts_the_plate_back_without_a_failure(shop):
    from core.actions import ACTION_TYPES

    order = _order(shop, 1)
    print_queue.queue_order(shop, order.order_id)
    t = datetime.now()
    print_queue.start_next(shop, now=t)
    printer.watch(shop, t)
    ACTION_TYPES["printer.stop"].execute(shop, {})
    printer.watch(shop, t + timedelta(minutes=1))
    entry = print_queue.up_next(shop)
    assert entry["failed"] == 0 and entry["printed"] == 0 and print_queue.history(shop)[0]["stopped"]


def test_taking_one_out_cancels_its_build_and_reopens_the_order_and_a_requeue_prints_only_the_rest(shop):
    order = _order(shop, 3)
    print_queue.queue_order(shop, order.order_id)
    entry = print_queue.entries(shop)[0]
    assert print_queue.remove(shop, entry["entry_id"]).endswith("Its build is cancelled, and the order is open again.")
    order = shop.business.get_order(order.order_id)
    assert order.status == "Open" and order.job_ids == []
    print_queue.queue_order(shop, order.order_id)
    _print_one(shop, True, datetime(2026, 11, 30, 8))
    entry = print_queue.entries(shop)[0]
    assert "stays open with 1 printed" in print_queue.remove(shop, entry["entry_id"])
    assert print_queue.orders_to_print(shop)[0]["plates"] == 2  # only the rest
    assert print_queue.queue_order(shop, order.order_id).startswith("Queued 2 prints")


def test_print_next_starts_only_the_entry_he_saw_and_never_a_cancelled_orders(shop):
    from core.actions import ACTION_TYPES, ActionError

    order = _order(shop, 1)
    print_queue.queue_order(shop, order.order_id)
    print_queue.queue_file(shop, "planter.3mf", 1)
    first, second = print_queue.entries(shop)
    with pytest.raises(ActionError, match="The queue changed"):
        ACTION_TYPES["printqueue.next"].describe(shop, {"entry_id": second["entry_id"]})
    shop.business.update_order(order.order_id, status="Cancelled")
    with pytest.raises(ActionError, match="order is Cancelled"):
        ACTION_TYPES["printqueue.next"].describe(shop, {"entry_id": first["entry_id"]})


def test_stock_prints_from_pieces_and_filament_is_taken_when_the_recipe_names_no_spool(shop):
    plain = shop.craft_recipes.add_recipe("Hook", makes=1)  # no filament line at all
    _sliced(printer.prints_folder(shop) / "hook.3mf")
    print_queue.link_file(shop, plain.recipe_id, "hook.3mf")
    assert print_queue.queue_recipe(shop, shop.recipe.recipe_id, pieces=5) == \
        "Queued 3 prints of Mini planter for stock (6 pieces)."
    assert print_queue.queue_file(shop, "planter.3mf", 1) == "Queued 1 print of planter."
    for entry in print_queue.entries(shop):
        print_queue.remove(shop, entry["entry_id"])
    print_queue.queue_recipe(shop, plain.recipe_id, 1)
    _print_one(shop, True, datetime(2026, 11, 30, 8))
    left = shop.materials.get_material(shop.material.material_id).quantity_on_hand
    assert left == pytest.approx(1000 - 34.6)  # the sliced grams, from the loaded PLA spool
    with pytest.raises(ValueError, match="no print file"):
        print_queue.queue_recipe(shop, shop.craft_recipes.add_recipe("Bench").recipe_id, 1)
    with pytest.raises(ValueError, match="from 1 to 100"):
        print_queue.queue_recipe(shop, shop.recipe.recipe_id, "four")


def test_the_actions_say_what_theyll_do_and_print_next_is_the_printers_own_sentence(shop):
    from core.actions import ACTION_TYPES, ActionError

    assert ACTION_TYPES["printqueue.recipe"].describe(shop, {"recipe_id": shop.recipe.recipe_id, "plates": 2}) == \
        "Queue 2 prints of Mini planter for stock (4 pieces)"
    with pytest.raises(ActionError, match="Nothing is waiting"):
        ACTION_TYPES["printqueue.next"].describe(shop, {})
    ACTION_TYPES["printqueue.recipe"].execute(shop, {"recipe_id": shop.recipe.recipe_id, "plates": 2})
    sentence = ACTION_TYPES["printqueue.next"].describe(shop, {})
    assert sentence.startswith("Start \"planter\" on P1P (about 2 h 5 min")
    assert sentence.endswith("(Mini planter for stock, 1 of 2)")


def test_by_voice_the_queue_is_said_an_order_queued_at_once_and_the_next_print_a_card(shop):
    from core.actions import ActionCenter
    from core.assistant_printer_actions import _print_queue

    shop.actions = ActionCenter()
    _order(shop)
    said = _print_queue(shop, {"what": "list"})
    assert said == "The print queue is empty. Orders not queued yet: Sarah's planters (2 prints, 4 pieces of Mini " \
                   "planter)."
    assert _print_queue(shop, {"what": "order", "name": "sarah"}) == \
        "Queued 2 prints of Mini planter for Sarah's planters (4 pieces)."
    assert "Next up: Sarah's planters" in _print_queue(shop, {})
    said = _print_queue(shop, {"what": "next"})
    assert said.startswith("Start \"planter\" on P1P") and "waiting for your yes" in said
    assert shop.sim.state["gcode_state"] == "IDLE"  # nothing printed on the model's say-so
    assert _print_queue(shop, {"what": "stock", "name": "mini planters", "pieces": 6}) == \
        "Queued 3 prints of Mini planter for stock (6 pieces)."


def test_undoing_an_older_queue_action_never_loses_a_print_counted_since(shop):
    from core.actions import ActionCenter

    center = ActionCenter()
    order = _order(shop, 2)
    print_queue.queue_order(shop, order.order_id)
    card = center.propose(shop, "printqueue.file", {"file": "planter.3mf", "plates": 1})  # the change to undo
    center.approve(shop, card.proposal_id)
    _print_one(shop, True, datetime(2026, 11, 30, 8))  # Sarah's first plate, counted after it
    queue = print_queue.read_file(print_queue._path(shop))
    path = print_queue._path(shop)
    older = next(e for e in queue["entries"] if e["name"] == "planter")
    before = {"entries": [e for e in queue["entries"] if e["entry_id"] != older["entry_id"]], "history": []}
    sarah_before = next(e for e in before["entries"] if e["name"] == "Sarah's planters")
    sarah_before["printed"] = 0  # how it was when the file was queued
    merged = print_queue.merge_on_undo(path, __import__("json").dumps(before).encode(), "action_printqueue.file")
    from core import at_rest

    text = merged.decode()
    got = print_queue._parsed(__import__("json").loads(at_rest.unseal(text) if at_rest.is_sealed(text) else text))
    assert [e["name"] for e in got["entries"]] == ["Sarah's planters"]  # the undone file's entry taken out
    assert got["entries"][0]["printed"] == 1 and len(got["history"]) == 1  # the plate counted since, kept
    assert print_queue.merge_on_undo(path, b"{}", "printqueue_printed") == b"{}"  # undoing a count is whole


def test_another_of_something_printed_is_queued_and_its_real_time_is_said(shop):
    from core.actions import ACTION_TYPES
    from core.assistant_printer_actions import _print_queue

    print_queue.queue_recipe(shop, shop.recipe.recipe_id, 1)
    _print_one(shop, True, datetime(2026, 11, 30, 8))  # it really took 90 minutes; Bambu said 2 h 5 min
    assert print_queue.real_time(shop, "planter.3mf") == 90 * 60
    assert "it really took about 1 h 30 min last time" in ACTION_TYPES["printer.print"].describe(shop, {"file": "planter"})
    assert _print_queue(shop, {"what": "again", "name": "mini planters"}) == "Queued 1 print of Mini planter for stock " \
                                                                           "(2 pieces)."
    assert "I don't see a print called a dragon" in _print_queue(shop, {"what": "again", "name": "a dragon"})
