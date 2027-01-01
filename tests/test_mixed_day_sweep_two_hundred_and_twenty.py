"""A two-hundred-and-twentieth mixed day (2026-12-19): Saturday errands and the truck.

What it is: sweep 220 found "I changed the oil in the truck today at 41,200 miles" going to the model (a job done
with its miles), "how many miles until the next oil change" then saying "no readings logged", "the truck
registration is due March 15" and "when is the truck registration due" going to the model, and "how much feed did
I buy this month" too.
What it does: checks a job done with its miles keeps that reading and says the reading it's next due at, a renewal's
due date goes on the calendar and is read back (never another renewal's), and buying is read as spending. How: the
turn's `_UPKEEP_DONE`, list_maintenance_tasks, core/renewal_said and `_BOUGHT_ASK`, on the whole app's context
(tests/live_model_check) with a "Quilltruck" of its own.
"""

from datetime import date

import pytest

from core import assistant_turn as turn
from core import renewal_said


@pytest.fixture()
def context():
    """The whole app's context, with a Quilltruck whose oil is changed every 5,000 miles."""
    from tests import live_model_check

    ctx = live_model_check._build_context()
    if not any(a.name == "Quilltruck" for a in ctx.maintenance.all_assets()):
        asset = ctx.maintenance.add_asset("Quilltruck", category="Vehicle")
        ctx.maintenance.add_task(asset.asset_id, "Oil Change", trigger_type="mileage", meter_unit="miles",
                                 meter_interval=5000)
    return ctx


def test_a_job_done_with_its_miles_says_when_it_is_next_due(context):
    found = turn._UPKEEP_DONE.match("I changed the oil in the Quilltruck today at 41,200 miles")
    assert found.group("asset") == "Quilltruck" and found.group("meter") == "41,200"
    said = context.assistant_actions.execute(context, "complete_maintenance_task", {
        "title": "oil", "asset_name": "Quilltruck", "meter_value": 41200})
    assert said.startswith("Marked 'Oil Change' complete for Quilltruck")
    listed = context.assistant_actions.execute(context, "list_maintenance_tasks", {"query": "Quilltruck"})
    assert "done at 41,200 miles, next due at 46,200 miles" in listed



def _pin_calendar_clock(monkeypatch, today):
    """Pins core/calendar_move's clock to the test's day, so the year said with a date follows it (the calendar tool
    reads the real clock; these had broken when the year turned, 2027-01-01)."""
    import datetime as _dt

    class _Day(_dt.date):
        """A date whose today() is the test's day."""

        @classmethod
        def today(cls):
            """The test's day."""
            return today

    monkeypatch.setattr("core.calendar_move.date", _Day)

def test_a_renewal_s_due_date_is_kept_and_read_back(context, monkeypatch):
    """A renewal's due date goes on the calendar and is read back, the year said by the test's day (its clock pinned)."""
    today = date(2026, 12, 19)
    _pin_calendar_clock(monkeypatch, today)
    said = renewal_said.answer(context, "the Quilltruck registration is due March 15", today=today)
    assert said.startswith("Added \"Quilltruck registration due\" to your calendar for Monday, Mar 15, 2027")
    said = renewal_said.answer(context, "when is the Quilltruck registration due", today=today)
    assert said.startswith("Quilltruck registration due: March 15, 2027 (86 days away)")
    assert renewal_said.answer(context, "when is the Quillboat insurance due", today=today).startswith(
        "I don't have the Quillboat insurance on your calendar.")
    assert renewal_said.answer(context, "the meeting is due March 15", today=today) is None


def test_buying_is_read_as_spending():
    found = turn._BOUGHT_ASK.match("how much feed did I buy this month")
    assert found.group("what") == "feed" and found.group("when") == "this month"
    assert turn._BOUGHT_ASK.match("how much did I buy") is None
