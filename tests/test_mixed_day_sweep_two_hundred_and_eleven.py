"""A two-hundred-and-eleventh mixed day (2026-12-19): the truck and the garage.

What it is: sweep 211 found "the check engine light is on in the truck" and "the truck battery died this morning"
going to the model (the truck table had no row for either, though the equipment rules answer a check engine light),
and "what maintenance is due on the truck" going to the model while "what's due on the truck" was answered.
What it does: checks the check engine route takes the vehicle and "came on", the dead-battery row takes "died", and
due_for's pattern takes "what maintenance is due on". How: the `equipment_rule` route in core/assistant_turn,
core/truck_facts._DEAD_NOW and core/maintenance_said._DUE_FOR.
"""

from core import assistant_turn as turn
from core import maintenance_said, truck_facts


def _route(words):
    """The first own-tool route whose pattern finds these words."""
    return [n for n, p, _w in turn._OWN_TOOLS if p.search(words)]


def test_a_check_engine_light_in_the_truck_is_answered():
    for words in ("the check engine light is on in the truck", "the check engine light came on",
                  "my check engine light is on"):
        assert "equipment_rule" in _route(words), words


def test_a_battery_that_died_gets_the_jump_start():
    for words in ("the truck battery died this morning", "my battery died", "the battery is dead"):
        assert truck_facts.truck_rule(words).startswith("A dead battery"), words


def test_what_maintenance_is_due_on_a_thing_is_its_upkeep():
    found = maintenance_said._DUE_FOR.match("what maintenance is due on the truck")
    assert found and found.group("thing4") == "truck"
    assert maintenance_said._DUE_FOR.match("what's due on the truck?").group("thing") == "truck"
