"""
tests.test_ninety_first_sweep
===============================

A house and body sweep (2026-12-02): a room's square feet, a slab's concrete, walls' R-value, the BTU to heat a
house, a wood stove's size and how long to nap each went to the model; now a room is its length times width and a
slab its concrete through the calculate_concrete tool (core/assistant_turn._size_reply), the house's rules of thumb
are core/house_sums's (a heat load worked out for the square feet said), and a nap is core/body_sums's.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, body_sums, house_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


class _Actions:
    """The concrete tool, recorded."""

    _actions = {"calculate_concrete": 1}

    def __init__(self):
        """Nothing run yet."""
        self.ran = []

    def execute(self, context, name, args):
        """Records the call and says it."""
        self.ran.append((name, args))
        return "1.36 cu yd (36.7 cu ft), or 62 bags of 80 lb mix."


def test_a_room_and_a_slab_in_code():
    """A room's square feet by its sizes; a slab's concrete through the tool, 4 inches when none is said; a room
    asked any other way, never these."""
    assert assistant_turn._size_reply(E(), "how many square feet is a 10 by 12 room?") == (
        "10 by 12 feet is 120 square feet.")
    assert assistant_turn._size_reply(E(), "how many square feet is a 24x32 house?") == (
        "24 by 32 feet is 768 square feet.")
    context = E(assistant_actions=_Actions())
    said = assistant_turn._size_reply(context, "how many yards of concrete for a 20x20 slab 6 inches thick?")
    assert context.assistant_actions.ran == [("calculate_concrete", {"length_ft": 20.0, "width_ft": 20.0,
                                                                     "thickness_in": 6.0})]
    assert not said.startswith("At 4 inches")
    said = assistant_turn._size_reply(context, "how much concrete for a 10x10 pad?")
    assert said.startswith("At 4 inches thick: ") and context.assistant_actions.ran[-1][1]["thickness_in"] == 4.0
    assert assistant_turn._size_reply(context, "how big is a 10 by 12 room?") is None


def test_the_house_and_a_nap():
    """Walls' R-value ("r value" too); a house's heat load worked out for its square feet, the rule without one; a
    wood stove's size; a nap; each routed."""
    assert house_sums.house_rule("what r value for walls?").startswith("Walls: R-13 to R-15 in 2x4 framing")
    load = house_sums.house_rule("how many btus to heat a 1500 square foot house?")
    assert load.startswith("A 1,500 sq ft house wants roughly 30,000 to 67,500 BTU an hour")
    assert house_sums.house_rule("how many btus to heat a house?").startswith("A rough heat load")
    assert house_sums.house_rule("what size wood stove for 1500 square feet?").startswith("Size a wood stove")
    assert body_sums.body_rule("how long should I nap?").startswith("A nap of 10 to 20 minutes")
    for words, route in (("what r value for walls?", "house_rule"),
                         ("how many btus to heat a 1500 square foot house?", "house_rule"),
                         ("what size wood stove for 1500 square feet?", "house_rule"),
                         ("how big a wood stove do I need for my cabin?", "house_rule"),
                         ("how long should I nap?", "body_rule"), ("is a nap bad for me?", "body_rule"),
                         ("how long is a nap supposed to be?", "body_rule")):
        assert _route(words) == (route, True), words
