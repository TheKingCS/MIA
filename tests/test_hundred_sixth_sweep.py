"""
tests.test_hundred_sixth_sweep
================================

The poultry, bees and garden's open questions (2026-12-03): a duck's, quail's or goose's feed, quail for a family's
eggs and when quail and ducks start laying (core/livestock_sums.bird_feed, through lay_rate), what starting bees takes,
a hive's harvest and hives an acre (core/more_sums.hives_for_honey), a tomato's water and feeding (core/crop_growing),
a root cellar's depth (core/land_rules) and a used tractor's price (core/buying_prices) each went to the model.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, buying_prices, crop_growing, land_rules, livestock_sums, more_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_ducks_and_quail():
    """Feed a day for the birds counted, quail for a family's eggs, and when they start laying; the eggs a duck lays
    keep their own answer."""
    for words in ("how much do ducks eat?", "how much feed do 10 ducks eat a day?", "how many quail do I need?",
                  "how many quail do I need for a family of 4?", "how long do quail take to lay?",
                  "when do ducks start laying?", "how much do geese eat?"):
        assert _route(words) == ("lay_rate", True), words
    assert livestock_sums.lay_rate(E(), "how much do ducks eat?").startswith(
        "A grown duck eats about 0.33 to 0.4 lb of feed a day (about 10 to 12 lb a month)")
    assert livestock_sums.lay_rate(E(), "how much feed do 10 ducks eat a day?").startswith(
        "10 ducks eat about 3.3 to 4 lb of feed a day")
    assert "about 10 laying quail" in livestock_sums.lay_rate(E(), "how many quail do I need?")
    assert "about 24 laying quail" in livestock_sums.lay_rate(E(), "how many quail do I need for a family of 4?")
    assert livestock_sums.lay_rate(E(), "how long do quail take to lay?").startswith("Coturnix quail start laying")
    assert livestock_sums.lay_rate(E(), "how many eggs does a duck lay?").startswith("A laying duck gives about 150")
    for words in ("how many ducks should I get?", "how much does a duck cost?"):
        assert _route(words) != ("lay_rate", True), words


def test_bees():
    """What starting takes (with its cost), a hive's harvest, hives an acre."""
    for words, start in (("what do I need to start beekeeping?", "Starting 2 hives"),
                         ("how much honey can I harvest?", "An established hive gives about 40 lb"),
                         ("how many hives per acre?", "Bees forage 2 to 3 miles")):
        assert _route(words) == ("hives_for_honey", True), words
        assert more_sums.hives_for_honey(E(), words).startswith(start), words
    assert _route("how much honey do I have left?") is None


def test_tomatoes_a_root_cellar_and_a_used_tractor():
    """A tomato's water and feeding, a root cellar's depth, a used tractor's price; growing tomatoes keeps its own."""
    for words, start in (("how often should I water tomatoes?", "Tomatoes: about 1 to 2 inches of water a week"),
                         ("how much water do tomatoes need?", "Tomatoes: about 1 to 2 inches of water a week"),
                         ("when should I fertilize tomatoes?", "Feeding tomatoes")):
        assert _route(words) == ("grow_rule", True), words
        assert crop_growing.grow_rule(E(), words).startswith(start), words
    assert crop_growing.grow_rule(E(), "how do I grow tomatoes?").startswith("Tomatoes: start seed indoors")
    assert _route("how deep should a root cellar be?") == ("land_rule", True)
    assert land_rules.land_rule(E(), "how deep should a root cellar be?").startswith("A root cellar wants its floor")
    assert _route("how much should I pay for a used tractor?") == ("buying_price", True)
    assert "a used compact $10,000 to $25,000" in buying_prices.say(E(), "how much should I pay for a used tractor?")
    assert _route("when should I water the garden?") is None


def test_what_the_review_found():
    """Big counts said plainly and a week when asked; how long they lay, when they stop, eggs asked, a cage or a recipe
    never the feed's or the start's; counts in words; hives an acre never honey or clover; "need to start" only
    starting; seedlings never the grown plant's (watering them is their own answer since a watering sweep,
    2026-12-13); a frost line or a well never the cellar's depth."""
    said = lambda w: livestock_sums.lay_rate(E(), w)  # noqa: E731
    assert said("how much do 1000 ducks eat").startswith("1000 ducks eat about 330 to 400 lb of feed a day")
    assert "3.15 to 3.85 lb a week" in said("how much do 10 quail eat a week")
    for words in ("how long do ducks lay eggs for", "when do ducks stop laying", "when do ducks start laying again "
                  "after molt", "how many eggs do turkeys lay for food", "how many eggs do 10 quail lay for a family of 4",
                  "how many quail can I keep in a cage", "how many quail eggs do I need for a recipe"):
        assert not said(words).startswith(("Ducks start", "Coturnix quail start", "Quail eggs are", "A grown")), words
    assert said("how much do a dozen ducks eat").startswith("12 ducks eat")
    assert "about 24 laying quail" in said("how many quail do I need for a family of four")
    assert more_sums.hives_for_honey(E(), "how many hives for 100 lb of honey on 5 acres").startswith(
        "For 100 lb of honey a year, 3 hives")
    for words in ("how many acres of clover for my hives", "what do I need to start my hive's winter prep",
                  "what do I need to keep bees in winter"):
        assert not more_sums.hives_for_honey(E(), words).startswith(("Bees forage", "Starting 2 hives")), words
    assert crop_growing.grow_rule(E(), "why are my tomato seedlings leggy after feeding").startswith("Leggy seedlings")
    # never the grown tomato's watering; since a watering sweep (2026-12-13) the seedlings' own answer
    assert crop_growing.grow_rule(E(), "how often should I water tomato seedlings").startswith("Watering seedlings")
    for words in ("how deep is the frost line for my root cellar", "what's the depth of my well near the root cellar"):
        assert land_rules.land_rule(E(), words) is None, words
