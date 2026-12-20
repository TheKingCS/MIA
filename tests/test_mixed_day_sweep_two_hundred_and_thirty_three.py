"""Mixed day sweep two hundred and thirty three (2026-12-20): the truck's miles, its oil change and its costs.

What it is: checks of `log_maintenance_reading`, `add_expense` and the routes in `assistant_turn` on throwaway data.
What it does: checks "I changed the oil" then "the truck is at 84,500 miles" takes that reading as the one it was
done at and says when it's next due (it had kept asking for the miles), "how many miles are on the truck?" answers
the highest reading, "I spent $120 on truck parts" counts toward the truck, and "what needs to be done this week"
goes to get_week in code.
How: `live_model_check._build_context()`, an item and its oil change added through the context's own store.
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn


def _ctx(name):
    """A throwaway context with this truck and a 5,000-mile oil change done today with no reading (a name of its own
    per test: the context's store is shared between tests)."""
    ctx = live_model_check._build_context()
    asset = ctx.maintenance.add_asset(name=name, category="Vehicle")
    task = ctx.maintenance.add_task(asset.asset_id, f"{name} oil change", trigger_type="mileage", meter_unit="miles",
                                    meter_interval=5000)
    ctx.maintenance.mark_complete(task.task_id, completed_date=date.today().isoformat())
    ctx.maintenance.update_task(task.task_id, last_completed_meter_value=None)
    return ctx, asset, task


def test_a_reading_said_the_day_it_was_done_is_the_done_at_reading():
    """The reading is joined to today's oil change, and the reply says when it's next due."""
    ctx, asset, task = _ctx("Quillvan")
    reply = ctx.assistant_actions.execute(ctx, "log_maintenance_reading", {"title": "Quillvan oil change", "value": "84,500",
                                                                          "unit": "miles"})
    assert "next due at 89,500 miles" in reply
    assert ctx.maintenance.get_task(task.task_id).last_completed_meter_value == 84500


def test_how_many_miles_answers_the_highest_reading():
    """"how many miles are on the quillpickup?" and "what's the mileage on the quillpickup?" name it."""
    ctx, asset, task = _ctx("Quillpickup")
    ctx.maintenance.log_reading(task.task_id, 84500, unit="miles")
    assert assistant_turn._meter_ask(ctx, "how many miles are on the quillpickup?").startswith("The Quillpickup: 84,500 miles")
    assert "84,500" in assistant_turn._meter_ask(ctx, "what's the mileage on the quillpickup")
    assert assistant_turn._meter_ask(ctx, "how many miles are on the quillboat?") is None


def test_an_expense_naming_an_item_counts_toward_it():
    """"quilljeep parts" is counted toward the Quilljeep; "groceries" toward nothing."""
    ctx, asset, task = _ctx("Quilljeep")
    reply = ctx.assistant_actions.execute(ctx, "add_expense", {"amount": 120, "category": "Maintenance",
                                                              "description": "quilljeep parts"})
    assert "toward the Quilljeep" in reply
    reply = ctx.assistant_actions.execute(ctx, "add_expense", {"amount": 30, "category": "Groceries",
                                                              "description": "groceries"})
    assert "toward" not in reply


def test_what_needs_to_be_done_this_week_is_the_week():
    """It goes to get_week in code."""
    said = "what needs to be done this week"
    assert "get_week" in [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(said)]
