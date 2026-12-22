"""
tests/test_mixed_day_sweep_three_hundred_and_twenty_seven.py — mixed day sweep 327, the truck and the garage.

What it is: the fixes from putting a garage morning's sentences through whole turns. What it does: checks that "I put
15 gallons in the truck for 48 dollars" is a fill-up (it was only noted) and gallons of water aren't; that "when did I
last rotate the tires" finds the dated note "Rotated the tires" kept on the truck (it said "that isn't one of your
upkeep tasks"), on the item said too ("on the truck") and never another item's; and that "when was the last time I
rotated the tires" is reshaped as "when did I last rotate the tires". How: fuel_log.parse, maintenance_said.last_noted
with stand-in items, and reshaped.
"""

from datetime import date
from types import SimpleNamespace

from core import assistant_turn, fuel_log, maintenance_said


def test_gallons_put_in_the_truck_are_a_fill_up():
    assert fuel_log.parse("I put 15 gallons in the truck for 48 dollars")["gallons"] == 15
    assert fuel_log.parse("I put 5 gallons of water in the truck") is None
    assert fuel_log.parse("I put 15 gallons in the pond") is None


def _items():
    """His items: the truck with a tire note, the mower with a blade note."""
    truck = SimpleNamespace(name="Quill Truck", category="Vehicle", notes="2026-12-01: Rotated the tires")
    mower = SimpleNamespace(name="Quill Mower", category="Equipment", notes="2026-12-10: Sharpened the blade")
    return SimpleNamespace(maintenance=SimpleNamespace(all_assets=lambda: [truck, mower]))


def test_the_last_time_comes_from_a_note_on_his_item():
    today = date(2026, 12, 22)
    said = maintenance_said.last_noted(_items(), "when did I last rotate the tires", today=today)
    assert said == "Rotated the tires, on the Quill Truck: Dec 1, 2026 (21 days ago)."
    assert maintenance_said.last_noted(_items(), "when did I last rotate the tires on the truck", today=today) == said
    assert maintenance_said.last_noted(_items(), "when did I last rotate the tires on the mower", today=today) is None
    assert maintenance_said.last_noted(_items(), "when did I last wax the boat", today=today) is None


def test_when_was_the_last_time_is_reshaped():
    assert assistant_turn.reshaped("when was the last time I rotated the tires on the truck") == (
        "when did I last rotate the tires on the truck")
    assert assistant_turn.reshaped("when was the last time I visited Rome") == "when was the last time I visited Rome"
