"""
tests.test_hundred_twelfth_sweep
==================================

More of what he tells MIA as he goes (a whole-turn sweep, 2026-12-03): "changed the oil in the truck", "the truck is
at 84000 miles" and "I paid the electric bill $120" went to the model though a tool keeps each. Now
core/assistant_turn._told_reply reads them into complete_maintenance_task, log_maintenance_reading and mark_bill_paid,
each only when his own records hold the task, the machine or the bill, so "I changed the sheets on the bed" and "the
car is at 50000 miles" (no car of his) are never logged there.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn


class _Actions:
    """A stand-in registry with the three tools: keeps each call."""

    _actions = {n: 1 for n in ("complete_maintenance_task", "log_maintenance_reading", "mark_bill_paid")}

    def __init__(self):
        """No calls yet."""
        self.calls = []

    def execute(self, context, name, arguments):
        """Keeps the call."""
        self.calls.append((name, arguments))
        return "kept"


def _context(monkeypatch):
    """His records: a truck with an oil change, a mower, an electric bill."""
    from core import assistant_tools

    truck, mower = E(name="Truck", asset_id="a1"), E(name="Riding Mower", asset_id="a2")
    oil = E(title="Oil Change", asset_id="a1")

    def resolve(context, title, asset):
        """His one oil change on the truck, else none."""
        if "oil" in title.lower() and "truck" in asset.lower():
            return oil, None
        return None, "No such task."

    monkeypatch.setattr(assistant_tools.AssistantTools, "_resolve_maintenance_task_tolerant", staticmethod(resolve))
    return E(assistant_actions=_Actions(), maintenance=E(all_assets=lambda: [truck, mower]),
             budget=E(all_bills=lambda: [E(name="Electric")]))


def _told(context, words):
    """The tool call his words make, or None."""
    said = assistant_turn._told_reply(context, words)
    return context.assistant_actions.calls[-1] if said == "kept" else None


def test_upkeep_meters_and_bills_are_kept(monkeypatch):
    """Each into its tool with what he said, only for his own task, machine or bill."""
    context = _context(monkeypatch)
    assert _told(context, "changed the oil in the truck") == ("complete_maintenance_task", {
        "title": "oil", "asset_name": "truck"})
    assert _told(context, "I changed the oil in the truck for $45") == ("complete_maintenance_task", {
        "title": "oil", "asset_name": "truck", "cost": 45.0})
    assert _told(context, "the truck is at 84000 miles") == ("log_maintenance_reading", {
        "asset_name": "truck", "value": 84000.0, "unit": "miles"})
    assert _told(context, "my truck just hit 84,500 miles") == ("log_maintenance_reading", {
        "asset_name": "truck", "value": 84500.0, "unit": "miles"})
    assert _told(context, "the mower has 120 hours") == ("log_maintenance_reading", {
        "asset_name": "mower", "value": 120.0, "unit": "hours"})
    assert _told(context, "I paid the electric bill $120") == ("mark_bill_paid", {"name": "electric", "amount": 120.0})


def test_what_isnt_his_is_never_logged(monkeypatch):
    """No such task, machine or bill: never these tools."""
    context = _context(monkeypatch)
    for words in ("I changed the sheets on the bed", "I cleaned the gutters on the house", "the car is at 50000 miles",
                  "paid the doctor bill", "how many miles is the truck at?"):
        assert _told(context, words) is None, words


def test_what_the_review_found(monkeypatch):
    """A reading is never a cost; a day said is the model's; the verb fits the task and every word of the job is in its
    name; a bill paid this time round is refused again; a longer phrase is never the bill; a generator's hours go to
    its meter when the energy log has no generator."""
    from datetime import date

    from core import assistant_tools

    context = _context(monkeypatch)
    sharpen = E(title="Sharpen blades", asset_id="a2")
    oil = E(title="Oil Change", asset_id="a1")

    def resolve(ctx, title, asset):
        """The truck's oil change and the mower's blades."""
        if "oil" in title.lower() and "truck" in asset.lower():
            return oil, None
        if "blade" in title.lower() and "mower" in asset.lower():
            return sharpen, None
        return None, "No such task."

    monkeypatch.setattr(assistant_tools.AssistantTools, "_resolve_maintenance_task_tolerant", staticmethod(resolve))
    for words in ("I changed the oil in the truck at 84000", "I changed the oil in the truck yesterday",
                  "I changed the oil in the truck last month", "I inspected the oil on the truck",
                  "I cleaned the blades on the mower", "I changed the oil filter on the truck",
                  "I paid the electric bill yesterday", "I paid half the electric bill"):
        assert _told(context, words) is None, words
    assert _told(context, "I sharpened the blades on the mower") == ("complete_maintenance_task", {
        "title": "blades", "asset_name": "mower"})
    paid = E(name="Electric", recurrence="monthly", last_paid_date=date.today().isoformat())
    context.budget = E(all_bills=lambda: [paid])
    assert assistant_turn._told_reply(context, "I paid the electric bill $120").startswith(
        "Electric is already marked paid")
    context.maintenance = E(all_assets=lambda: [E(name="Generator", asset_id="g1")])
    context.assistant_actions._actions = dict(context.assistant_actions._actions, log_energy_reading=1)
    assert _told(context, "the generator is at 300 hours") == ("log_maintenance_reading", {
        "asset_name": "generator", "value": 300.0, "unit": "hours"})
