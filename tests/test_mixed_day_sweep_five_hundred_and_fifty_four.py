"""
tests/test_mixed_day_sweep_five_hundred_and_fifty_four.py — mixed day sweep 554, the truck.

What it is: the fix from putting a day of truck questions through whole turns. What it does: checks that "when
should I replace my wiper blades" is never a riding mower's Sharpen Blades (core/maintenance_said's `_OWN_PART`) and
gets the usual wiper interval instead, while the mower's blades keep his own task. How: a stand-in maintenance store
and how_often.
"""

from types import SimpleNamespace

from core import maintenance_said


def _context():
    """A stand-in store: a riding mower with Sharpen Blades every 30 days."""
    mower = SimpleNamespace(asset_id="a1", name="Riding Mower")
    task = SimpleNamespace(task_id="t1", title="Sharpen blades", interval_days=30, meter_interval=None,
                           meter_unit=None, calendar_fallback_days=None, last_completed=None)
    store = SimpleNamespace(all_assets=lambda: [mower], tasks_for_asset=lambda _id: [task],
                            readings_for_task=lambda _id: [])
    return SimpleNamespace(maintenance=store)


def test_wiper_blades_are_not_the_mowers_blades():
    answer = maintenance_said.how_often(_context(), "when should I replace my wiper blades")
    assert answer.startswith("Wiper blades: about every 6 to 12 months")


def test_the_mower_blades_keep_his_own_task():
    answer = maintenance_said.how_often(_context(), "how often should I sharpen the mower blades")
    assert answer.startswith("Sharpen blades on the Riding Mower: every month")
