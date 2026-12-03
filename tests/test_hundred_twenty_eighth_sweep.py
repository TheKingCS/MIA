"""
tests.test_hundred_twenty_eighth_sweep
========================================

"What can I sell this weekend?" got a plan about the weekend (a whole-turn sweep, 2026-12-03), and "what do I have to
sell?" went to the model; both are what he has on hand to sell, market_offer's answer from his records.
"""

from __future__ import annotations

from core import assistant_turn


def test_whats_on_hand_to_sell_reaches_the_market_offer():
    """Each way of asking what he can sell now; making money in general stays the best bets'."""
    for said in ("what can I sell this weekend?", "what do I have to sell?", "what do I have in stock to sell?",
                 "what should I bring to the farmers market?", "what can we sell right now?"):
        assert "market_offer" in [n for n, rx, *rest in assistant_turn._OWN_TOOLS if rx.search(said)], said
    assert "market_offer" not in [n for n, rx, *rest in assistant_turn._OWN_TOOLS
                                  if rx.search("what can I sell to make money?")]
