"""
tests/test_mixed_day_sweep_three_hundred_and_ninety_four.py — mixed day sweep 394, soap and candles.

What it is: the fixes from putting a day of soap and candle making through whole turns. What it does: checks that
white powder on soap, oils for a hard bar and a sooting candle reach core/craft_rules answers no route reached, and that
a candle's fragrance load and soy against paraffin reach new rows, each of which went to the model. How: the route list
and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soap_and_candles_reach_their_rows():
    for said, start in (("why does my soap have white powder on it", "White powder on top of soap"),
                        ("what oils make a hard bar of soap", "Oils for soap"),
                        ("why is my candle sooting", "A smoking candle"),
                        ("how much fragrance oil per pound of wax", "Fragrance in candles"),
                        ("soy or paraffin wax", "Soy or paraffin")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said
