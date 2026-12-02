"""
tests.test_sixty_fourth_sweep
===============================

A preparedness sweep (2026-12-02): hooking a generator to the house (a transfer switch or interlock, never a
backfeeding cord) and how much food to keep for an emergency (core/house_sums.RULES); how long a generator runs with no
fuel said, storing gasoline and how much to keep on hand (core/homestead_sums.generator_runtime), each where the model
had answered.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, homestead_sums, house_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_generator_s_hookup_and_emergency_food():
    """Never a suicide cord; Ready.gov's 3 days and 2 weeks."""
    said = house_sums.house_rule("how do I hook up a generator to my house?")
    assert said.startswith("Connect a generator to the house only through a transfer switch") and "backfeeds" in said
    assert "at least 3 days of food and water" in house_sums.house_rule("how much food should I have for an emergency?")


def test_fuel_kept_and_on_hand():
    """Storing gas is its keeping; on hand its own; no fuel said, the usual tank."""
    assert homestead_sums.generator_runtime(None, "how do I store gasoline long term?") == homestead_sums.FUEL_KEEPS
    assert homestead_sums.generator_runtime(None, "how much gas should I keep on hand?") == homestead_sums.GAS_ON_HAND
    assert "8 to 12 hours on its own tank" in homestead_sums.generator_runtime(None, "how long can a generator run?")


def test_the_preparedness_questions_route():
    """Each to its own answer."""
    for words, name in (("do I need a transfer switch for a generator?", "house_rule"),
                        ("how do I hook up a generator to my house?", "house_rule"),
                        ("how much food should I have for an emergency?", "house_rule"),
                        ("how long can a generator run?", "generator_runtime"),
                        ("how do I store gasoline long term?", "generator_runtime"),
                        ("how much gas should I keep on hand?", "generator_runtime")):
        assert _route(words) == (name, True), words
