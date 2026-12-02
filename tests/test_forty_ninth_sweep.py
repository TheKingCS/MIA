"""
tests.test_forty_ninth_sweep
==============================

A land and livestock sweep (2026-12-02): a winter's bales "for a cow", a garden's gallons by its size, the rain it
wants and a sprinkler's time, an acre's orchard, the manure an animal makes and the fence around so many acres, each
in code (core/homestead_sums.hay_needed, core/more_sums) where the model had guessed.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, more_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_question_reaches_its_own_answer():
    """Bales for a cow, a garden's water, an acre's trees, manure and an acre's fence (bales for the garden are
    straw's since the fifty-third sweep)."""
    for words, name in (("how many bales of hay for a cow for the winter?", "hay_needed"),
                        ("how many bales for 2 horses for the winter?", "hay_needed"),
                        ("how much rain does my garden need a week?", "garden_water"),
                        ("how long to run a sprinkler for an inch of water?", "garden_water"),
                        ("how many gallons to water a 20 by 40 garden?", "garden_water"),
                        ("how many trees per acre for an orchard?", "fruit_trees"),
                        ("how many apple trees can I plant on an acre?", "fruit_trees"),
                        ("how much manure does a cow produce?", "manure_made"),
                        ("how much manure do 20 chickens make a year?", "manure_made"),
                        ("how much fence for 5 acres?", "fence_for_acres"),
                        ("how much barbed wire for 5 acres?", "fence_for_acres")):
        assert _route(words) == (name, True), words
    for words in ("how many bales for a dog?", "how much does a manure spreader cost?"):
        assert _route(words) is None, words


def test_the_sums_themselves():
    """An acre's orchard by rootstock, manure a day and a year, a square's perimeter and its rolls."""
    assert more_sums.fruit_trees(None, "how many trees per acre for an orchard?").startswith(
        "An acre of orchard: standard trees at 30 by 30 ft about 48; semi-dwarf trees at 15 by 20 ft about 145")
    assert more_sums.manure_made(None, "how much manure does a cow produce?").startswith(
        "A cow makes about 80 to 100 lb of fresh manure a day, 14.6 to 18.2 tons a year")
    assert more_sums.manure_made(None, "how much manure does a rabbit make?").startswith(
        "A rabbit makes about 0.25 to 0.33 lb")
    assert "only hot-composted" in more_sums.manure_made(None, "how much manure does a pig make?")
    said = more_sums.fence_for_acres(None, "how much fence for 5 acres?")
    assert said.startswith("5 acres taken square is about 467 ft a side, 1,867 ft of fence all round")
    assert "about 6 rolls of 330 ft woven wire" in said and "about 156 T-posts" in said
    assert "4 strands of barbed wire: about 6 rolls of 1,320 ft" in more_sums.fence_for_acres(
        None, "how much barbed wire for 5 acres?")
    assert more_sums.garden_water(None, "how long should I run the sprinkler?").startswith("Most sprinklers put down")
