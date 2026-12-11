"""
tests.test_seventy_seventh_sweep
==================================

A growing sweep (2026-12-02): how to grow potatoes, tomatoes, peppers, carrots, onions from seed, strawberries,
blueberries (and their pH), raspberries and asparagus (and when to cut it); forked carrots, peppers not setting,
squash flowers falling and leggy seedlings; companions and tomatoes' bad neighbors (core/crop_growing), each where the
model had answered; and raspberries' pruning (core/orchard.BRAMBLES), where "prune" had been read as the plums';
and a fresh review's cases (a tomato business, companions for kids, two crops at once, split carrots, brambles).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, crop_growing, orchard


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_crop_and_trouble_by_its_words():
    """Each by its crop, routed; sweet potatoes their own since a second garden sweep (2026-12-11)."""
    for words, start in (("how do I grow potatoes?", "Potatoes: plant certified seed"),
                         ("how do I grow tomatoes?", "Tomatoes: start seed indoors"),
                         ("how do I grow peppers?", "Peppers: start seed indoors"),
                         ("how do I grow carrots?", "Carrots: sow seed"),
                         ("how do I grow onions from seed?", "Onions from seed"),
                         ("how do I grow strawberries?", "Strawberries: plant crowns"),
                         ("how far apart should I plant strawberries?", "Strawberries: plant crowns"),
                         ("what ph do blueberries need?", "Blueberries need acid soil"),
                         ("how do I grow blueberries?", "Blueberries: acid soil is everything"),
                         ("how do I grow raspberries?", "Raspberries: plant canes"),
                         ("how do I grow asparagus?", "Asparagus: a 20-year crop"),
                         ("when can I harvest asparagus?", "Asparagus: don't cut it the first year"),
                         ("why are my carrots forked?", "Forked or twisted carrots"),
                         ("why are my peppers not producing?", "Peppers not setting fruit"),
                         ("why are my squash flowers falling off?", "Squash flowers falling"),
                         ("why are my seedlings leggy?", "Leggy seedlings"),
                         ("what can I plant together?", "Good neighbors in the garden"),
                         ("what shouldn't I plant next to tomatoes?", "Keep from tomatoes")):
        assert crop_growing.grow_rule(None, words).startswith(start), words
        assert _route(words) == ("grow_rule", True), words
    # sweet potatoes kept away here until a second garden sweep gave them their own answer (2026-12-11)
    assert crop_growing.grow_rule(None, "how do I grow sweet potatoes?").startswith("Growing sweet potatoes")
    for words in ("why are my kids together?", "how do I start a business together?"):
        assert _route(words) is None, words


def test_raspberries_are_pruned_as_canes_never_as_plums():
    """"Prune" is never the plums' prunes; a plum still its own."""
    assert orchard.prune_when(None, "when do I prune raspberries?") == orchard.BRAMBLES
    assert _route("when do I prune raspberries?") == ("prune_when", True)
    assert orchard.prune_when(None, "when should I prune my plum trees?").startswith("Plum trees")
    assert orchard.kind_in(orchard.without_prune("when do I prune my roses")) is None


def test_the_review_of_the_growing_round():
    """A tomato business, money, pigs, companions for kids or a dog, two crops at once, onion sets and scallions
    never a crop's guide (a bucket its own answer since a second garden sweep, 2026-12-11); "together" the companions'; "can't plant next to", "which plants are bad", "aren't
    producing" and pepper blossoms answered; split carrots from water; potatoes at pH 5 to 6; brambles each their own
    pruning, never rose canes (the review, 2026-12-02)."""
    for words in ("how do I start a tomato business", "how do I grow tomatoes for profit",
                  "how do I raise money for tomato seeds", "how do we raise pigs on potatoes",
                  "what are good companions for my kids", "what are good companions for a dog",
                  "how do i plant onions and potatoes", "how do I grow onions from sets", "how do I grow green onions"):
        assert crop_growing.grow_rule(None, words) is None, words
        assert _route(words) is None, words
    # a bucket kept away until a second garden sweep gave it its own answer (2026-12-11)
    assert crop_growing.grow_rule(None, "how do i grow potatoes in a bucket").startswith("Potatoes in a bucket")
    assert crop_growing.grow_rule(None, "how do I grow potatoes and tomatoes together").startswith("Good neighbors")
    for words, start in (("what can't I plant next to tomatoes", "Keep from tomatoes"),
                         ("which plants are bad companions for tomatoes", "Keep from tomatoes"),
                         ("why are my pepper blossoms dropping", "Peppers not setting fruit"),
                         ("why aren't my peppers producing", "Peppers not setting fruit"),
                         ("why are my carrots splitting", "Split or cracked carrots come from water")):
        assert crop_growing.grow_rule(None, words).startswith(start), words
        assert _route(words) == ("grow_rule", True), words
    assert "5.0 to 6.0" in crop_growing.grow_rule(None, "how do I grow potatoes?")
    assert "Erect blackberries" in orchard.BRAMBLES and "Black raspberries" in orchard.BRAMBLES
    assert _route("how do I prune my blackberry bushes") == ("prune_when", True)
    assert orchard.prune_when(None, "when do I prune my rose canes") != orchard.BRAMBLES
