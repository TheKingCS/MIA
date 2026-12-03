"""
tests.test_ninetieth_sweep
============================

A making-money sweep (2026-12-02): "how do I make money on a homestead?", "how can I make money from my land?" and
"what's the most profitable thing to grow on an acre?" went to the model; now they're core/enterprise_sums.best_bets:
the usual ways a homestead earns, quickest first, each pointing at a question her own code answers (what a side job
charges, selling bread from home, what an enterprise makes), and the crops per acre. And its fresh review's cases:
"to raise" the animals, every earner offered reaching her sums, his own best seller said.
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


def test_the_review_of_the_money_round():
    """The fresh review's cases (2026-12-02): "the most profitable thing to raise" is the animals, "a crop to raise"
    still the crops; every earner the money answer offers sums for reaches her own sums; soap isn't a food rule's;
    his own best seller is said when he's logged sales; "make money raising animals" is the animals'."""
    for words in ("what's the most profitable thing to raise?", "what's the most profitable thing to raise on an acre?"):
        assert enterprise_sums.best_bets(E(), words).startswith("For a small place, the animals"), words
    assert enterprise_sums.best_bets(E(), "what's the most profitable crop to raise?").startswith(
        "For a small place, the crops")
    assert enterprise_sums.best_bets(E(), "how can I make money raising animals?").startswith(
        "For a small place, the animals")
    for thing in ("raising pigs", "raising meat chickens", "with bees", "growing garlic", "from a market garden",
                  "selling plant starts", "selling hay", "from timber"):
        assert _route(f"how much can I make {thing}?") == ("enterprise_sums", True), thing
    assert "soap and candles under their own" in enterprise_sums.MAKE_MONEY
    import core.money_periods as money_periods

    real = money_periods.best_sellers
    money_periods.best_sellers = lambda context, words="", today=None: "Your best seller this year is Jam: 40 sold."
    try:
        mine = enterprise_sums.best_bets(E(), "how do I make money on a homestead?")
    finally:
        money_periods.best_sellers = real
    assert mine.endswith(" Your best seller this year is Jam: 40 sold.")
