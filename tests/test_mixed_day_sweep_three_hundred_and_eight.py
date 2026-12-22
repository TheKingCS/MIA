"""
tests/test_mixed_day_sweep_three_hundred_and_eight.py — mixed day sweep 308, the house and its upkeep.

What it is: the fix from putting everyday house sentences through whole turns. What it does: checks that "add a task
to clean the gutters every 6 months" (no machine of his named) becomes a repeating Maintenance task on his home (the
item filed as Property, or a new House when he has none) every 180 days, and that a job not on the house, or one in
miles, is left alone. How: _upkeep_every_said with a stand-in maintenance store and actions that record their calls.
"""

from types import SimpleNamespace

from core import assistant_turn


def _context(*assets):
    """A stand-in context: a maintenance store holding these assets, and actions that record and add a House."""
    kept = list(assets)
    calls = []

    def execute(context, name, args):
        """Records the call; adding an asset adds it to the store."""
        calls.append((name, args))
        if name == "add_maintenance_asset":
            kept.append(SimpleNamespace(name=args["name"], category=args["category"]))
        return f"{name} done."

    context = SimpleNamespace(maintenance=SimpleNamespace(all_assets=lambda: kept),
                              assistant_actions=SimpleNamespace(execute=execute))
    return context, calls


def test_a_house_job_goes_on_a_new_house():
    context, calls = _context(SimpleNamespace(name="Quillrover", category="Vehicle"))
    said = assistant_turn._upkeep_every_said(context, "add a task to clean the gutters every 6 months")
    assert said == "Added your House to Maintenance. add_maintenance_task done."
    assert calls == [("add_maintenance_asset", {"name": "House", "category": "Property"}),
                     ("add_maintenance_task", {"asset_name": "House", "title": "Clean gutters",
                                               "interval_days": 180})]


def test_a_house_job_goes_on_his_own_home_when_he_has_one():
    context, calls = _context(SimpleNamespace(name="Quillhollow farmhouse", category="Property"))
    assistant_turn._upkeep_every_said(context, "add a task to change the furnace filter every 3 months")
    assert calls == [("add_maintenance_task", {"asset_name": "Quillhollow farmhouse",
                                               "title": "Change furnace filter", "interval_days": 90})]


def test_other_jobs_are_left_alone():
    context, calls = _context()
    assert assistant_turn._upkeep_every_said(context, "add a task to call mom every week") is None
    assert assistant_turn._upkeep_every_said(context, "add a task to check the roof every 500 miles") is None
    assert calls == []
