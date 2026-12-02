"""
tests.test_seventy_fourth_sweep
=================================

A money sweep of the homestead's enterprises (2026-12-02): what meat chickens, pigs, honey, garlic, a market garden,
hay, timber, cow-calf, plant starts and woodworking goods usually make less their costs (core/enterprise_sums), and
the small place's best bets, each where the model had answered; "selling eggs" still his own flock's answer, and
stocks, a job's pay and a food truck never these; and a fresh review's cases (hay's bales, garlic beds an acre,
guinea pigs, beeswax candles, his own takings).
"""

from __future__ import annotations

from types import SimpleNamespace

from core import assistant_turn, enterprise_sums


def _route(words):
    """The own-tool route his words take, or None."""
    return assistant_turn._own_tool_for(SimpleNamespace(), words)


def test_each_enterprise_by_its_words():
    """Each enterprise's sums, routed; every figure is money said through the region (no bare numbers for dollars)."""
    for words, start in (("how much can I make with meat chickens?", "Meat chickens, a batch of 50"),
                         ("how much can I make raising pigs?", "Pigs, a feeder raised"),
                         ("how much can I make from honey?", "Honey, an established hive"),
                         ("how much can I make per acre growing garlic?", "Garlic, by the 100 ft bed"),
                         ("how much money can I make from a market garden?", "A market garden"),
                         ("how much does hay sell for?", "Hay: a good grass"),
                         ("how much is an acre of timber worth?", "Standing timber varies"),
                         ("how much can I make from a cow calf operation?", "Cow-calf"),
                         ("how much can I make selling plants?", "Plant starts"),
                         ("how much does a cutting board sell for?", "Woodworking goods")):
        assert enterprise_sums.enterprise(None, words).startswith(start), words
        assert _route(words) == ("enterprise_sums", True), words
    assert "consulting forester" in enterprise_sums.enterprise(None, "how much is an acre of timber worth?")


def test_the_best_bets_and_what_is_never_these():
    """Crops or animals by the words; stocks, an hour's pay and a food truck never an enterprise."""
    assert enterprise_sums.best_bets(None, "what are the most profitable crops to grow?").startswith("For a small place, the crops")
    assert enterprise_sums.best_bets(None, "what's the most profitable small farm animal?").startswith(
        "For a small place, the animals")
    assert _route("what are the most profitable crops to grow?") == ("best_bets", True)
    for words in ("how much can I make on the stock market?", "how much can I make per hour?",
                  "how much can I make with a food truck?"):
        assert enterprise_sums.enterprise(None, words) is None or _route(words) is None, words
        assert _route(words) is None, words
    assert _route("how much can I make selling eggs?") is None  # his flock's own answer (core/egg_sales)


def test_the_review_of_the_enterprise_round():
    """Hay's bales agree with its tons, an acre holds 80 to 100 garlic beds, calves at today's prices; guinea pigs,
    beeswax candles, hay rides, garlic powder, a calf's milk, house plants and sourdough starts never these; his own
    takings ("how much do I make from my hives?") his records' (the review, 2026-12-02)."""
    hay = enterprise_sums.enterprise(None, "how much does hay sell for?")
    assert "about 40 to 100 small square bales" in hay
    assert "80 to 100 such beds" in enterprise_sums.enterprise(None, "how much can I make growing garlic?")
    assert "a pound" in enterprise_sums.enterprise(None, "how much can I make from a cow calf operation?")
    for words in ("how much can I make from guinea pigs", "how much can I make with bees wax candles",
                  "how much can I make selling hay rides", "how much can I make selling garlic powder",
                  "how much can I make from my calves' milk", "how much can I make selling house plants",
                  "how much can I make selling starts of sourdough", "how much do I make from my hives",
                  "how much do I make from my pigs", "how much do people make from pork belly futures"):
        assert enterprise_sums.enterprise(None, words) is None, words
    assert enterprise_sums.enterprise(None, "how much can I make selling plants?").startswith("Plant starts")
