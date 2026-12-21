"""Mixed day sweep two hundred and eighty-seven (2026-12-21), the truck.

What it is: sweep 287 found "I renewed the truck tags" and "add wiper blades to the truck list" going to the model,
and "what does the truck need?" saying "next by its miles: log a reading" for an oil change done at a logged reading.
What it does: checks the item said before a word of the task's name marks that task done (never a task without that
word), "the truck list" is the truck's jobs, and a mileage job done at a reading is said by the reading it's next due
at. How: `_upkeep_on_item` and `_ADD_JOB_TO` on stand-ins, and core/maintenance_said.due_for on a stand-in store.
"""

from types import SimpleNamespace

from core import assistant_turn, maintenance_said
from core.maintenance_manager import MaintenanceTask


def _context(ran):
    """His Quillhauler with a tags task and an oil change; the actions record what runs."""
    truck = SimpleNamespace(asset_id="t", name="Quillhauler")
    tasks = {"t": [SimpleNamespace(title="Renew Tags"), SimpleNamespace(title="Oil Change")]}
    maintenance = SimpleNamespace(all_assets=lambda: [truck], tasks_for_asset=lambda i: tasks[i])
    actions = SimpleNamespace(execute=lambda c, n, a: ran.append((n, a)) or "done")
    return SimpleNamespace(maintenance=maintenance, assistant_actions=actions)


def test_the_item_and_a_word_of_its_task_mark_that_task_done():
    ran = []
    context = _context(ran)
    assert assistant_turn._upkeep_on_item(context, "I renewed the quillhauler tags") == "done"
    assert assistant_turn._upkeep_on_item(context, "I renewed the quillhauler insurance") is None
    assert ran == [("complete_maintenance_task", {"title": "Renew Tags", "asset_name": "Quillhauler"})]


def test_the_truck_list_is_the_truck_s_jobs():
    found = assistant_turn._ADD_JOB_TO.match("add wiper blades to the truck list")
    assert found and found.group("asset") == "truck" and found.group("what") == "wiper blades"


def test_a_mileage_job_done_at_a_reading_says_where_it_s_next_due():
    truck = SimpleNamespace(asset_id="t", name="Quillhauler", category="Vehicle")
    oil = MaintenanceTask(task_id="o", asset_id="t", title="Oil Change", last_completed="2026-12-01",
                          trigger_type="meter", meter_unit="miles", meter_interval=5000.0,
                          last_completed_meter_value=84000.0)
    maintenance = SimpleNamespace(all_assets=lambda: [truck], tasks_for_asset=lambda i: [oil],
                                  readings_for_task=lambda i: [])
    said = maintenance_said.due_for(SimpleNamespace(maintenance=maintenance), "what does the quillhauler need")
    assert said and "done at 84,000 miles, next due at 89,000 miles" in said, said
    assert "log a reading" not in said
