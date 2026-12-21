"""Mixed day sweep two hundred and seventy-seven (2026-12-21), the garden: "I watered the tomato bed" went to the
model and "I watered the tomatoes" was only noted, though the bed's watering is one of his tracked tasks; "what needs
watering?" and "what needs to be done on the mower?" went to the model too. Now a job said as its verb, done to one of
his items, marks that item's one task of that job done; "what needs watering?" is the due upkeep for that job alone,
and "what needs to be done on the X" is that item's upkeep.
Run with: pytest tests/test_mixed_day_sweep_two_hundred_and_seventy_seven.py
"""
from types import SimpleNamespace

from core import assistant_turn, maintenance_said


def _context(ran):
    """His items: a bed with a watering task, a mower with a blade task; the actions record what runs."""
    bed = SimpleNamespace(asset_id="b", name="Quillbed Tomato")
    mower = SimpleNamespace(asset_id="m", name="Quillmow Mower")
    tasks = {"b": [SimpleNamespace(title="Water")], "m": [SimpleNamespace(title="Sharpen blades")]}
    maintenance = SimpleNamespace(all_assets=lambda: [bed, mower], tasks_for_asset=lambda i: tasks[i])
    actions = SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "done")
    return SimpleNamespace(maintenance=maintenance, assistant_actions=actions)


def test_a_job_said_as_its_verb_marks_the_item_s_task_done():
    ran = []
    context = _context(ran)
    assert assistant_turn._upkeep_on_item(context, "I watered the quillbed tomato today") == "done"
    assert assistant_turn._upkeep_on_item(context, "watered the quillbed") == "done"
    assert ran == [("complete_maintenance_task", {"title": "Water", "asset_name": "Quillbed Tomato"})] * 2


def test_no_item_or_no_task_of_that_job_is_left_to_the_note():
    ran = []
    context = _context(ran)
    for said in ("I watered the peppers", "I mowed the quillbed tomato", "I cleaned the kitchen",
                 "I watered the quillbed tomato and the peppers"):
        assert assistant_turn._upkeep_on_item(context, said) is None, said
    assert ran == []


def test_the_job_asked_keeps_only_its_tasks():
    assert maintenance_said._job_asked("what needs watering?") == "water"
    assert maintenance_said._job_asked("what maintenance is due") == ""
    routes = [name for name, rx, *rest in assistant_turn._OWN_TOOLS if rx.search("what needs watering")]
    assert routes == ["maintenance_due"]
    assert maintenance_said._DUE_FOR.match("what needs to be done on the mower").group("thing5") == "mower"
