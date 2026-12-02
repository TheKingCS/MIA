"""
tests.test_eighty_eighth_sweep
================================

A buying sweep (2026-12-02): "how much does a cow cost?", "how much are chicks?", "how much do bees cost?", "how much
does a tractor cost?", "how much does a 7000 watt generator cost?", "how much does a septic system cost?" and "how
much does it cost to keep a chicken?" each went to the model; now each is a typical price from a table in code
(core/buying_prices), a generator's by the watts said, keeping hens by the number said, while a goat's or a pig's
stays the farm table's and a cord of wood the firewood's.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, buying_prices


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_each_purchase_by_its_words():
    """Each routed and answered from its row; the rest stay with their own tables or the model."""
    for words, start in (("how much does a cow cost?", "For cattle: a weaned feeder calf $1,200 to $2,000"),
                         ("how much are chicks?", "For chicks: a straight-run day-old chick $3 to $5"),
                         ("how much do bees cost?", "For bees: a 3 lb package with a queen $150 to $225"),
                         ("how much does a solar panel cost?", "For solar panels: a 400 watt panel $100 to $250"),
                         ("how much does a septic system cost?", "For a septic system: a conventional tank"),
                         ("how much does a tractor cost?", "For a tractor: a new subcompact"),
                         ("how much does a chainsaw cost?", "For a chainsaw: a homeowner saw"),
                         ("how much does a 7000 watt generator cost?", "A portable generator, 5,000 to 8,000 watts: "
                                                                       "about $600 to $1,200"),
                         ("how much does a 20 kw generator cost?", "A standby generator, 14 to 26 kW")):
        assert buying_prices.say(E(), words).startswith(start), words
        assert _route(words) == ("buying_price", True), words
    assert "Installed with its automatic transfer switch, about $9,000 to $15,000" in buying_prices.say(
        E(), "how much does a 20 kw generator cost?")
    for words, route in (("how much does a goat cost?", "farm_price"), ("how much does a pig cost?", "farm_price"),
                         ("how much is a cord of firewood?", "firewood_price")):
        assert _route(words) == (route, True), words
    for words in ("how much does a generator cost to run?", "how much does a lawn tractor cost?",
                  "how much is my truck worth?", "how much does a chicken coop cost?", "how much does a generator cost?"):
        assert buying_prices.say(E(), words) is None, words


def test_keeping_hens_by_the_number_said():
    """A hen's year in feed and the rest, times the hens said."""
    one = buying_prices.say(E(), "how much does it cost to keep a chicken?")
    assert one.startswith("Keeping a laying hen runs about $37 to $60 a year: about 90 lb of layer feed")
    twelve = buying_prices.say(E(), "how much does it cost to keep 12 hens a year?")
    assert twelve.startswith("Keeping 12 laying hens runs about $444 to $726 a year: about 1,080 lb")
    assert _route("how much does it cost to keep 12 hens a year?") == ("buying_price", True)
