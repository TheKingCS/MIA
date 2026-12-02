"""
tests.test_seventy_seventh_sweep
==================================

A growing sweep (2026-12-02): how to grow potatoes, tomatoes, peppers, carrots, onions from seed, strawberries,
blueberries (and their pH), raspberries and asparagus (and when to cut it); forked carrots, peppers not setting,
squash flowers falling and leggy seedlings; companions and tomatoes' bad neighbors (core/crop_growing), each where the
model had answered; and raspberries' pruning (core/orchard.BRAMBLES), where "prune" had been read as the plums'.
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, crop_growing, orchard


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_crop_and_trouble_by_its_words():
    """Each by its crop, routed."""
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
    for words in ("how do I grow sweet potatoes?", "why are my kids together?", "how do I start a business together?"):
        assert _route(words) is None, words


def test_raspberries_are_pruned_as_canes_never_as_plums():
    """"Prune" is never the plums' prunes; a plum still its own."""
    assert orchard.prune_when(None, "when do I prune raspberries?") == orchard.BRAMBLES
    assert _route("when do I prune raspberries?") == ("prune_when", True)
    assert orchard.prune_when(None, "when should I prune my plum trees?").startswith("Plum trees")
    assert orchard.kind_in(orchard.without_prune("when do I prune my roses")) is None
