"""
tests.test_ninetieth_sweep
============================

A making-money sweep (2026-12-02): "how do I make money on a homestead?", "how can I make money from my land?" and
"what's the most profitable thing to grow on an acre?" went to the model; now they're core/enterprise_sums.best_bets:
the usual ways a homestead earns, quickest first, each pointing at a question her own code answers (what a side job
charges, selling bread from home, what an enterprise makes), and the crops per acre.
"""

from __future__ import annotations

from types import SimpleNamespace as E

from core import assistant_turn, enterprise_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(E(), words)


def test_making_money_on_the_place():
    """Each way of asking reaches best_bets; the money answer names its ways and the questions it points at reach
    her own answers; making money with no place named, or from his truck, stays the model's."""
    for words in ("how do I make money on a homestead?", "how can I make money from my land?",
                  "what's the best way to make money on a small farm?",
                  "what's the most profitable thing to grow on an acre?", "what are the most profitable crops?"):
        assert _route(words) == ("best_bets", True), words
    money = enterprise_sums.best_bets(E(), "how do I make money on a homestead?")
    assert money.startswith("The usual ways a homestead earns, roughly from quickest to slowest: services")
    for asked, route in (("what should I charge for brush hogging?", "service_rate"),
                         ("can I sell bread from home?", "money_rule"),
                         ("how much can I make raising pigs?", "enterprise_sums")):
        assert asked in money and _route(asked) == (route, True), asked
    assert enterprise_sums.best_bets(E(), "what's the most profitable thing to grow on an acre?").startswith(
        "For a small place, the crops")
    for words in ("how do I make money?", "how can I make money from my truck?"):
        assert _route(words) is None, words
