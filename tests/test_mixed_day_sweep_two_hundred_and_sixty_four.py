"""Mixed day sweep two hundred and sixty-four (2026-12-20), the truck: "when is the truck's next oil change", "how
many miles on the truck" (the reading kept only on the oil change) and "add a task to rotate the truck tires every
6 months" went to the model. Now the next oil change is said by its miles with how far off, the mileage falls back
to the reading the job was done at, and a machine named before the job ("the truck tires") gets the task.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_sixty_four.py
"""
from datetime import date

from tests import live_model_check
from core import assistant_turn


def _truck(context, name):
    """A truck of that name with an oil change every 5,000 miles, done today at 84,000 (the reading kept on the job only)."""
    store = context.maintenance
    asset = store.add_asset(name, category="Vehicle")
    task = store.add_task(asset.asset_id, "Oil Change", trigger_type="mileage", meter_unit="miles",
                          meter_interval=5000)
    store.mark_complete(task.task_id, completed_date=date.today().isoformat(), meter_value=84000)
    return asset


def test_the_next_mileage_job_is_said_by_its_miles_and_how_far_off():
    context = live_model_check._build_context()
    _truck(context, "Quillrover")
    for said in ("when is the quillrover's next oil change", "when is the next oil change on the quillrover"):
        assert assistant_turn._task_due(context, said) == \
            "Oil Change (Quillrover) is next due at 89,000 miles: 5,000 miles to go from 84,000.", said


def test_the_mileage_asked_falls_back_to_the_reading_the_job_was_done_at():
    context = live_model_check._build_context()
    _truck(context, "Quillbuggy")
    day = date.today()
    for said in ("how many miles on the quillbuggy", "what's the mileage on the quillbuggy"):
        assert assistant_turn._meter_ask(context, said) == f"The Quillbuggy: 84,000 miles, logged {day:%b} {day.day}."


def test_a_machine_named_before_the_job_gets_the_repeating_task():
    context = live_model_check._build_context()
    asset = _truck(context, "Quillskiff")
    said = assistant_turn._upkeep_every_said(context, "add a task to rotate the quillskiff tires every 6 months")
    assert said is not None and "Rotate tires" in said and "180 days" in said
    assert any(t.title == "Rotate tires" for t in context.maintenance.tasks_for_asset(asset.asset_id))
    assert assistant_turn._upkeep_every_said(context, "add a task to rotate the quillnothing tires every 6 months") is None
