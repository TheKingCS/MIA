"""
tests.test_sixty_fourth_sweep
===============================

A preparedness sweep (2026-12-02): hooking a generator to the house (a transfer switch or interlock, never a
backfeeding cord) and how much food to keep for an emergency (core/house_sums.RULES); how long a generator runs with no
fuel said, storing gasoline and how much to keep on hand (core/homestead_sums.generator_runtime), each where the model
had answered; and a fresh review's cases (an ignition interlock, a dog's food, diesel and propane, a truck's tank).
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
    """Storing gas is its practice and its keeping; on hand its own; no fuel said, the usual tank."""
    assert homestead_sums.generator_runtime(None, "how do I store gasoline long term?").endswith(homestead_sums.FUEL_KEEPS)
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


def test_the_review_s_cases():
    """An ignition interlock, pavers or a solar switch never the generator's answer; a dog's or a party's food never
    an emergency's; diesel and propane their own; a truck's tank or winter's heat never the stockpile; storing gas its
    practice; both suffixes routed (the review, 2026-12-02)."""
    for words in ("do I need an ignition interlock", "interlock pavers for the patio", "transfer switch for solar",
                  "how much food does my dog need on hand", "how much food for a storm party"):
        assert house_sums.house_rule(words) is None, words
    assert homestead_sums.generator_runtime(None, "how much diesel should we store") == homestead_sums.DIESEL_KEEPS
    for words in ("how much propane should I keep on hand", "how do I store propane",
                  "how long will my generator run on propane"):
        assert homestead_sums.generator_runtime(None, words) == homestead_sums.PROPANE_KEEPS, words
    for words in ("how much gas does my truck have", "how much fuel should I store for the winter"):
        assert homestead_sums.generator_runtime(None, words) != homestead_sums.GAS_ON_HAND, words
    assert homestead_sums.generator_runtime(None, "how do I store gasoline long term?").startswith(
        "Storing gasoline: in approved, sealed cans filled to about 95%")
    for words in ("how much gas should I keep on hand for the generator",
                  "how long will my propane generator run on a 20 lb tank"):
        assert _route(words) == ("generator_runtime", True), words
    assert _route("how much gas does my truck have") is None
