"""
tests.test_thirty_eighth_sweep
================================

A sweep of his own records asked plainly (2026-12-01): "when is my next oil change?" with no vehicle named, from each
of his assets that has that task (core/assistant_turn._upkeep_reply, `_DUE_ANY`); "how much propane do I have
left?" from his own energy readings, only when he tracks propane (the get_energy route and its gate); "how much did
the eggs make this year?" as the eggs' part of what came in (core/money_periods.from_thing); and "what can I sell to
make money this month?" to the money moves. Placeholder figures only.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, money_periods
from core.assistant_energy_actions import _action_get_energy


def _route(words):
    """The first own-tool route his words take, or None."""
    return next((name for name, pattern, _ in assistant_turn._OWN_TOOLS if pattern.search(words)), None)


class _Actions:
    """The tool registry's execute, answering list_maintenance_tasks from fixed lines."""

    _actions = {"list_maintenance_tasks": 1}

    def __init__(self, lines):
        """Keeps the lines the listing gives."""
        self.lines = lines

    def execute(self, context, name, arguments):
        """The listing's lines, whatever the query."""
        return "\n".join(self.lines)


def _upkeep_context(lines, assets=("Truck", "Car")):
    """A context with these assets and these maintenance lines."""
    book = SimpleNamespace(all_assets=lambda: [SimpleNamespace(name=a) for a in assets])
    return SimpleNamespace(maintenance=book, assistant_actions=_Actions(lines))


def test_the_next_oil_change_with_no_vehicle_named_is_each_one_s():
    """Every asset with the task gets its line; a task nobody has goes on to the model."""
    context = _upkeep_context(["- Oil Change (Truck): due in 3 days", "- Oil Change (Car): due in 2 weeks",
                               "- Rotate Tires (Car): due in 1 month"])
    said = assistant_turn._upkeep_reply(context, "when is my next oil change?")
    assert said == "Oil Change (Truck): due in 3 days; Oil Change (Car): due in 2 weeks."
    assert assistant_turn._upkeep_reply(context, "when do I need to do the next tire rotation?") == \
        "Rotate Tires (Car): due in 1 month."
    assert assistant_turn._upkeep_reply(context, "when is my next paycheck?") is None
    no_reading = _upkeep_context(["- Oil Change (Truck): no readings logged"], assets=("Truck",))
    assert assistant_turn._upkeep_reply(no_reading, "when is my next oil change?").endswith(
        "Log its reading (its miles or hours) and I'll say when it's due.")


def test_the_propane_left_is_his_tank_s_reading_and_only_when_he_tracks_it(monkeypatch):
    """His words name the source the tool reads; with no propane tracked the route steps aside."""
    tank = SimpleNamespace(name="House tank", source_type="Propane")
    panels = SimpleNamespace(name="Roof array", source_type="Solar")
    store = SimpleNamespace(all_energy_sources=lambda: [tank, panels])
    monkeypatch.setattr("core.assistant_energy_actions._latest",
                        lambda store, s: ["Level 62% (Nov 28)"] if s is tank else ["Output 3.1 kWh (Nov 30)"])
    said = _action_get_energy(SimpleNamespace(energy=store), {"question": "how much propane do I have left?"})
    assert said == "House tank (Propane): Level 62% (Nov 28)."
    for words in ("how much propane do I have left?", "how full is the propane tank?", "what's the propane level?"):
        assert _route(words) == "get_energy", words
    actions = SimpleNamespace(_actions={"get_energy": 1})
    assert assistant_turn._own_tool_for(SimpleNamespace(energy=store, assistant_actions=actions),
                                        "how much propane do I have left?")[0] == "get_energy"
    no_propane = SimpleNamespace(energy=SimpleNamespace(all_energy_sources=lambda: [panels]), assistant_actions=actions)
    assert assistant_turn._own_tool_for(no_propane, "how much propane do I have left?") is None


def test_what_the_eggs_made_and_what_to_sell():
    """The thing as the subject is the thing; I and we are the whole; the farm stays the homestead's."""
    assert money_periods.from_thing("how much money did the eggs make this year?") == "eggs"
    assert money_periods.from_thing("how much did my honey bring in this year?") == "honey"
    assert money_periods.from_thing("how much did I make selling eggs this month?") == "eggs"
    assert money_periods.from_thing("how much money did we make this month?") == ""
    assert _route("how much money did the eggs make this year?") == "money_made"
    assert _route("how much did the farm make this year?") == "homestead_paying"
    assert _route("how much did my stocks make this year?") is None
    assert _route("what can I sell to make money this month?") == "money_moves"
