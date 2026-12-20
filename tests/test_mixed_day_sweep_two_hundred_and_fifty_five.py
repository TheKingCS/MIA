"""Mixed day sweep two hundred and fifty-five (2026-12-20), the truck and the mower: "add a task to change the truck's
air filter every 6 months" became a mission, "what maintenance is due this week" listed a job due in 12 days, and
"when is the mower blade sharpening due" went to the model. "Add a task to <job> the <machine>'s <part> every ..." is
an upkeep task on that machine, what's due "this week" is the next 7 days ("today" today, "this month" 31), and a job
is named whatever its words' forms. Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_fifty_five.py
"""
from datetime import date, timedelta

from tests import live_model_check
from core import assistant_turn, maintenance_said


def test_a_task_to_do_a_machines_job_every_so_often_is_upkeep_on_it():
    found = assistant_turn._TASK_TO_EVERY.match("add a task to change the truck's air filter every 6 months")
    assert (found.group("verb"), found.group("a"), found.group("t")) == ("change", "truck", "air filter")
    found = assistant_turn._TASK_TO_EVERY.match("add a task to grease the bearings on the riding mower every 50 hours")
    assert (found.group("t2"), found.group("a2")) == ("bearings", "riding mower")
    context = live_model_check._build_context()
    context.maintenance.add_asset("Quillcart", category="Vehicle")
    said = assistant_turn._upkeep_every_said(context, "add a task to oil the quillcart's quillhinge every 2 weeks")
    assert said.startswith("Added 'Oil quillhinge' for Quillcart, repeating every 14 days")
    assert assistant_turn._upkeep_every_said(context, "add a task to call quillmom every week") is None


def test_whats_due_this_week_is_the_next_seven_days():
    assert maintenance_said._span_days("what maintenance is due this week") == 7
    assert maintenance_said._span_days("what maintenance is due today") == 0
    assert maintenance_said._span_days("what maintenance is due this month") == 31
    assert maintenance_said._span_days("what maintenance is due") is None
    context = live_model_check._build_context()
    rig = context.maintenance.add_asset("Quillrig", category="Vehicle")
    context.maintenance.add_task(rig.asset_id, "Quillplug Swap", interval_days=30,
                                 last_completed=(date.today() - timedelta(days=18)).isoformat())
    assert "Quillrig's quillplug swap due in 12 days" not in maintenance_said.due(context, within=7)
    assert "Quillrig's quillplug swap due in 12 days" in maintenance_said.due(context)


def test_a_job_is_named_whatever_its_words_forms():
    context = live_model_check._build_context()
    saw = context.maintenance.add_asset("Quillchainsaw", category="Equipment")
    context.maintenance.add_task(saw.asset_id, "Sharpen quillchains", interval_days=30)
    assert assistant_turn._task_due(context, "when is the quillchainsaw quillchain sharpening due").startswith(
        "Sharpen quillchains (Quillchainsaw) has never been logged as done")
