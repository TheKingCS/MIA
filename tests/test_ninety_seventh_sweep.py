"""
tests.test_ninety_seventh_sweep
=================================

A garden and yard sweep (2026-12-02): "will it freeze tonight?", "how long can I store seeds?", "are my old seeds
still good?", a pond's gallons and what a cubic yard of compost or gravel weighs each went to the model; now they
reach the forecast's frost, core/garden_facts' seed years, and core/house_sums.water_volume and .yard_weight through
core/assistant_turn._size_reply. And its fresh review's cases: a tank stays the fish pond's, each size's unit read,
a bed's watering or soil never a volume, a seed "still good" only with "still" or "old".
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, garden_facts, house_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_freezing_tonight_and_seeds():
    """Freezing tonight is the frost's; storing seeds and old seeds are the seed years, by crop when named."""
    for words in ("will it freeze tonight?", "is it going to freeze tonight?"):
        assert _route(words) == ("frost_tonight", True), words
    for words in ("how long can I store seeds?", "are my old seeds still good?"):
        assert garden_facts.garden_numbers(E(), words).startswith("Most vegetable seed keeps 3 to 4 years"), words
        assert _route(words) == ("garden_numbers", True), words
    assert garden_facts.garden_numbers(E(), "how long are tomato seeds good for?").startswith(
        "Tomato seed keeps about 4 years")


def test_a_ponds_gallons_and_a_yards_weight():
    """A pond by its three sizes (a dug pond's sloped sides said), its depth asked when missing; a yard of compost and
    of gravel by the pound; each through the size reply."""
    assert house_sums.water_volume("how many gallons in a 10 by 10 by 3 foot pond?").startswith(
        "10 by 10 by 3 feet is 300 cubic feet: about 2,244 gallons")
    assert "half to two-thirds" in house_sums.water_volume("how many gallons in a 20x40 pond 6 feet deep?")
    assert house_sums.water_volume("how many gallons is a 10x10 pond?").startswith("How deep?")
    assert house_sums.yard_weight("how much does a cubic yard of compost weigh?").startswith(
        "A cubic yard of compost weighs about 1,000 to 1,600 lb")
    assert house_sums.yard_weight("how much does a yard of gravel weigh?").startswith(
        "A cubic yard of gravel weighs about 2,400 to 3,000 lb")
    for words in ("how many gallons is a 10x10 pond?", "how much does a yard of gravel weigh?"):
        assert assistant_turn._size_reply(E(), words), words
    assert house_sums.yard_weight("how much does a yard of fabric weigh?") is None
    assert house_sums.water_volume("how many gallons of gas in my truck?") is None


def test_the_review_of_the_garden_and_yard_round():
    """The fresh review's cases (2026-12-02): a tank or a trough stays the fish pond's (its inches and its fish), a
    bed's watering or soil never a volume; inches read as inches, a unit said once at the end the depth's; commas
    read; a size of 0, metres, a round pond and chlorine never these; "the sand in my yard" never a cubic yard; "how
    heavy" said; a seed "still good" only with "still" or "old" (never "are pumpkin seeds good?")."""
    for words in ("how many gallons in a 4x8 tank 18 inches deep?", "how many gallons is a 4 by 8 by 24 inch tank?"):
        assert assistant_turn._size_reply(E(), words) is None and _route(words) == ("fish_pond", True), words
    for words in ("how many gallons in a 2x8x24 inch bed?", "how many gallons to water a 4 by 8 bed?",
                  "how many gallons in a 0 by 10 by 3 pond?", "how many gallons in a 3 by 4 by 1 meter pond?",
                  "how many gallons does an 8 ft by 2 ft round pond hold?",
                  "how many gallons of chlorine for a 15x30 pool?", "how much does the sand in my yard weigh"):
        assert assistant_turn._size_reply(E(), words) is None, words
    assert house_sums.water_volume("how many gallons in a 10 by 20 pond 18 inches deep?").startswith(
        "10 by 20 by 1.5 feet is 300 cubic feet")
    assert house_sums.water_volume("how many gallons in a 4 by 8 by 24 inch pool?").startswith(
        "4 by 8 by 2 feet is 64 cubic feet: about 479 gallons")
    assert house_sums.water_volume("how many gallons in a 1,000 by 2 by 3 pond?").startswith(
        "1000 by 2 by 3 feet is 6,000 cubic feet")
    assert assistant_turn._size_reply(E(), "how heavy is a yard of gravel").startswith("A cubic yard of gravel")
    for words in ("are pumpkin seeds good?", "are grape seeds ok?"):
        assert _route(words) is None, words
    assert garden_facts.garden_numbers(E(), "are my tomato seeds still good?").startswith("Tomato seed keeps about 4")
