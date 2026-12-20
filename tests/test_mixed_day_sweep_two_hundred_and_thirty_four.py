"""Mixed day sweep two hundred and thirty four (2026-12-20): upkeep added by voice with its interval, and done.

What it is: checks of `add_maintenance_task`'s meter intervals and the routes in `assistant_turn` on throwaway data.
What it does: checks "add an air filter change every 12000 miles for the X" adds a task due by miles, "... every 25
hours" by engine hours, "every 6 months" in days, that an item he doesn't have is left alone, and that "I rotated the
tires on the X" completes the task "Tire rotation" (the plural and the verb had kept it from matching).
How: `live_model_check._build_context()`, an item of its own per test (the store is shared between tests).
"""
from tests import live_model_check
from core import assistant_turn


def _ctx(name):
    """A throwaway context with this item, nothing tracked on it yet."""
    ctx = live_model_check._build_context()
    asset = ctx.maintenance.add_asset(name=name, category="Vehicle")
    return ctx, asset


def _task(ctx, asset, title):
    """The item's task with this title, or None."""
    return next((t for t in ctx.maintenance.tasks_for_asset(asset.asset_id) if t.title == title), None)


def test_every_so_many_miles_is_a_mileage_task():
    """The air filter is due every 12,000 miles by its meter."""
    ctx, asset = _ctx("Quillsedan")
    reply = assistant_turn._upkeep_every_said(ctx, "add an air filter change every 12000 miles for the quillsedan")
    assert "every 12,000 miles" in reply
    task = _task(ctx, asset, "Air filter change")
    assert task.is_meter_task and task.meter_interval == 12000 and task.meter_unit == "miles"


def test_hours_and_months_are_read():
    """"needs a blade sharpening every 25 hours" by engine hours; "every 6 months" is 180 days."""
    ctx, asset = _ctx("Quillmower")
    reply = assistant_turn._upkeep_every_said(ctx, "the quillmower needs a blade sharpening every 25 hours")
    assert "done at 120 hours" in reply and _task(ctx, asset, "Blade sharpening").meter_unit == "hours"
    assistant_turn._upkeep_every_said(ctx, "add a tire rotation for the quillmower every 6 months")
    assert _task(ctx, asset, "Tire rotation").interval_days == 180


def test_an_item_he_doesnt_have_is_left_alone():
    """No item of his named: the route steps aside."""
    ctx, asset = _ctx("Quillwagon")
    assert assistant_turn._upkeep_every_said(ctx, "add a reminder every 2 weeks for the quillboat") is None


def test_rotated_the_tires_completes_the_tire_rotation():
    """"I rotated the tires on the quillcoupe" marks "Tire rotation" done."""
    ctx, asset = _ctx("Quillcoupe")
    ctx.maintenance.add_task(asset.asset_id, "Tire rotation", interval_days=180)
    reply = assistant_turn._told_reply(ctx, "I rotated the tires on the quillcoupe")
    assert reply == "Marked 'Tire rotation' complete for Quillcoupe."
    assert _task(ctx, asset, "Tire rotation").last_completed
