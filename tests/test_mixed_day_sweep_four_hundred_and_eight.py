"""
tests/test_mixed_day_sweep_four_hundred_and_eight.py — mixed day sweep 408, soap and candles to sell.

What it is: the fixes from putting a winter of soap and candle making through whole turns. What it does: checks that
lard in soap (core/craft_rules' oils row, widened), the lye for a pound of oil, tallow soap, a candle's wet spots (that
row widened) and pricing soap reach answers no route reached, each of which went to the model. How: the route list and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soap_and_candles_to_sell_reach_their_rows():
    for said, start in (("can I use lard in soap", "Oils for soap"),
                        ("how much lye for a pound of oil", "Calculating lye for soap"),
                        ("how do I make tallow soap", "Making soap (cold process)"),
                        ("my candle has wet spots on the glass", "A candle pulling away from the jar"),
                        ("how do I price soap to sell", "Pricing handmade soap")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said
