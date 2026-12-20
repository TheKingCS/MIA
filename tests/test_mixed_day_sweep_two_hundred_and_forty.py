"""Mixed day sweep two hundred and forty (2026-12-20): the house and his machines said in everyday words.

What it is: checks of `assistant_turn._upkeep_reply` ("add a brake job to the X"), `_told_reply` (a part replaced
with no task for it, a part's size kept and asked) and the maintenance_due route, each of which had gone to the model.
What it does: checks "add a brake job to the X" adds a one-time job; "I replaced the battery in the X" with no
battery task is a dated note on it, while "I replaced the sheets on the bed" is never noted on a garden bed; "the
X's tires are 265/70R17" is kept and "what size tires does the X have" reads it back; "what's overdue on the house"
reaches maintenance_due.
How: `live_model_check._build_context()`, a machine of its own per test (the store is shared between tests).
"""
from tests import live_model_check
from core import assistant_turn


def _ctx(name, category="Vehicle"):
    """A throwaway context with this machine, nothing tracked on it yet."""
    ctx = live_model_check._build_context()
    asset = ctx.maintenance.add_asset(name=name, category=category)
    return ctx, asset


def test_a_job_added_to_a_machine_is_a_one_time_task():
    """"Add a brake job to the X" is the job, one-time, on his machine."""
    ctx, asset = _ctx("Quillcamper")
    reply = assistant_turn._upkeep_reply(ctx, "add a brake job to the quillcamper")
    assert reply == "Added 'Brake job' for Quillcamper (one-time)."
    assert [t.title for t in ctx.maintenance.tasks_for_asset(asset.asset_id)] == ["Brake job"]


def test_a_part_replaced_with_no_task_is_noted_on_the_machine():
    """The battery replaced is a dated note on the machine; a bed of sheets is never a garden bed's note."""
    ctx, asset = _ctx("Quillskidder")
    reply = assistant_turn._told_reply(ctx, "I replaced the battery in the quillskidder")
    assert reply == "Noted on Quillskidder: Replaced the battery"
    assert "Replaced the battery" in ctx.maintenance.get_asset(asset.asset_id).notes
    ctx.maintenance.add_asset(name="Quill Bed", category="Garden/Plant")
    assert not str(assistant_turn._told_reply(ctx, "I replaced the sheets on the quill bed") or "").startswith("Noted on")


def test_a_parts_size_is_kept_and_read_back():
    """"The X's tires are 265/70R17" is kept; asked, it's read back with the day it was noted."""
    ctx, asset = _ctx("Quillroadster")
    assert assistant_turn._told_reply(ctx, "the quillroadster's tires are 265/70R17") == "Noted on Quillroadster: Tires: 265/70R17"
    answer = assistant_turn._told_reply(ctx, "what size tires does the quillroadster have")
    assert answer.startswith("Quillroadster's tires: 265/70R17 (noted ")
    assert assistant_turn._told_reply(ctx, "what size battery does the quillroadster have") is None


def test_whats_overdue_on_the_house_reaches_the_upkeep_due():
    """The house's overdue and this week's jobs reach maintenance_due."""
    for said in ("what's overdue on the house", "what needs done around the house this week",
                 "what has to be done on the farm"):
        assert "maintenance_due" in [n for n, p, w in assistant_turn._OWN_TOOLS if p.search(said)], said
