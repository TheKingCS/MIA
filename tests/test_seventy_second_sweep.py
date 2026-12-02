"""
tests.test_seventy_second_sweep
=================================

A land and power sweep (2026-12-02): wood ash, a soil test, lime, cover crops, fruit trees' spacing (from core/orchard's
kinds), grafting, a swale, a pond's depth and stocking, a greenhouse's size and keeping the harvest
(core/land_rules); a panel to recharge a battery (core/power_sums.panel_for_battery); a generator's own watts against
a load, and how long it runs one (core/homestead_estimates.generator_can), each where the model had answered (or a
lesson on drying herbs, for storing potatoes); and a fresh review's cases (a 1,200 watt generator's
false "No", a 0 watt one, "keep" as "store", a koi pond, a loved one's ashes, a 12.8 V battery).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, homestead_estimates, land_rules, power_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_the_land_s_rules():
    """Each by its words, routed."""
    for words, start in (("how much wood ash can I put on my garden?", "Wood ash raises"),
                         ("how do I test my soil ph?", "The best soil test"),
                         ("how much lime do I need for my garden?", "Lime by a soil test"),
                         ("what's the best cover crop for winter?", "Winter cover crops"),
                         ("when should I plant a cover crop?", "Winter cover crops"),
                         ("how far apart should I plant apple trees?", "Apple trees need about"),
                         ("how far apart should fruit trees be?", "Fruit trees by their size"),
                         ("how do I graft a fruit tree?", "Grafting a fruit tree"),
                         ("how do I make a swale?", "A swale is a level ditch"),
                         ("how deep should a pond be for fish?", "A pond for fish"),
                         ("how many fish can I put in my pond?", "Stocking a new pond"),
                         ("how big should a greenhouse be?", "A first greenhouse"),
                         ("what's the best way to store potatoes?", "Potatoes: cure them"),
                         ("how do I store carrots for the winter?", "Carrots, beets"),
                         ("how should I store butternut squash?", "Winter squash"),
                         ("how do I store sweet potatoes?", "Sweet potatoes: cure them"),
                         ("how do I store apples?", "Apples: only unbruised")):
        assert land_rules.land_rule(None, words).startswith(start), words
        assert _route(words) == ("land_rule", True), words
    assert "never on potatoes" in land_rules.land_rule(None, "how much wood ash can I put on my garden?").lower() or \
        "Never on potatoes" in land_rules.land_rule(None, "how much wood ash can I put on my garden?")
    assert "811" in land_rules.land_rule(None, "how do I make a swale?")
    # years to fruit stay the orchard's own tool (core/orchard.say_bearing), "produces fruit" now among its words
    assert _route("how long until an apple tree produces fruit?") == ("fruit_bearing", True)
    assert _route("how long until my apple trees produce?") == ("fruit_bearing", True)


def test_a_panel_for_a_battery():
    """Lithium's 90% or lead's half, in about 50 W steps; the assumption said; asked for without the amp-hours."""
    said = power_sums.panel_for_battery(None, "what size solar panel to charge a 100ah battery?")
    assert "1,080 Wh" in said and "400 W" in said and "I took lithium" in said
    lead = power_sums.panel_for_battery(None, "what size panel to charge a 100ah lead acid battery?")
    assert "600 Wh" in lead and "200 W" in lead and "I took lithium" not in lead
    assert power_sums.panel_for_battery(None, "how many solar panels to charge a 12v battery?").startswith("How big")
    assert _route("what size solar panel to charge a 100ah battery?") == ("panel_for_battery", True)


def test_a_generator_s_own_watts():
    """Running and starting against its rating; how long a light load runs it; a load it doesn't know asked for."""
    pump = [{"name": "well pump", "watts": 1000.0}]
    assert homestead_estimates.generator_can(3500, pump, False, "can a 3500 watt generator run my well pump").startswith("Yes")
    assert homestead_estimates.generator_can(2500, pump, False, "can a 2500 watt generator run my well pump").startswith(
        "Running, yes")
    assert homestead_estimates.generator_can(900, pump, False, "can a 900 watt generator run my well pump").startswith("No")
    freezer = [{"name": "chest freezer", "watts": 80.0}]
    assert "light load" in homestead_estimates.generator_can(2000, freezer, False,
                                                             "how long will a 2000 watt generator run a chest freezer")
    assert homestead_estimates.generator_can(2000, [], False, "can a 2000 watt generator run it").startswith("I don't know")
    for words in ("can a 3500 watt generator run my well pump?", "how long will a 2000 watt generator run a chest freezer?"):
        assert _route(words) == ("generator_size", True), words


def test_the_review_of_the_land_and_power_round():
    """A 1,200 watt generator runs a 1,000 watt pump (its start the question), a 0 watt one is asked for, an unknown
    load's watts asked for, the house its essentials, more than it gives said so; "keep" as good as "store"; a koi
    pond, a loved one's ashes and a bare "how much lime" never these; potatoes at 40 to 45 F, acorn squash uncured;
    a 12.8 V battery 12 V, deep cycle lead-acid (the review, 2026-12-02)."""
    pump = [{"name": "well pump", "watts": 1000.0}]
    assert homestead_estimates.generator_can(1200, pump, False, "can a 1200 watt generator run my well pump").startswith(
        "Running, yes")
    assert homestead_estimates.generator_can(1100, [{"name": "space heater", "watts": 1000.0}], True,
                                             "can it run my space heater").startswith("Just")
    assert homestead_estimates.generator_can(0, pump, False, "how long will a 0 watt generator run it").startswith("How many")
    assert homestead_estimates.generator_can(2000, [], False, "can a 2000 watt generator run my microwave").startswith(
        "I don't know that load's watts")
    assert homestead_estimates.generator_can(1000, pump + [{"name": "refrigerator", "watts": 150.0}], False,
                                             "how long will a 1000 watt generator run my well pump and fridge"
                                             ).startswith("It can't run it")
    assert homestead_estimates.generator_size(None, "can a 2000 watt generator run my house").startswith("Running, yes")
    assert _route("will a 3500 watt generator run a 240v well pump") == ("generator_size", True)
    assert _route("how long will a 2000 watt generator run on a gallon") != ("generator_size", True)
    for words in ("where should I keep my apples", "how do I keep sweet potatoes", "how do I keep my carrots over winter"):
        assert _route(words) == ("land_rule", True), words
    for words in ("how many fish can I put in my koi pond", "can we spread ashes in our garden?", "how much lime do I need?"):
        assert _route(words) is None, words
    potatoes = land_rules.land_rule(None, "how do I store potatoes")
    assert "40 to 45 F" in potatoes and "38" not in potatoes
    assert "acorn squash skips the cure" in land_rules.land_rule(None, "how do I store squash")
    assert "12 V" in power_sums.panel_for_battery(None, "what size panel for a 100ah 12.8v lithium battery")
    assert "lead-acid" in power_sums.panel_for_battery(None, "what size panel for a 100ah deep cycle battery")
    assert power_sums.panel_for_battery(None, "what size panel for a 0ah battery").startswith("How big")
