"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_eight.py — mixed day sweep 468, soap and candles.

What it is: the fixes from putting a soap and candle day through whole turns. What it does: checks that candles from
tallow reach core/craft_rules' candles row (widened), lye-heavy soap its harsh soap answer (no route reached it),
essential oils the scenting row (they got the base oils' answer), and bacon grease in soap a new row; the base oils
still answer for themselves. How: the route list and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soap_and_candles_reach_their_rows():
    for said, start in (("how do I make candles from tallow", "Candles at home"),
                        ("is my soap lye heavy", "Harsh soap"),
                        ("can I use bacon grease for soap", "Bacon grease in soap"),
                        ("what essential oils are safe for soap", "Scenting soap with essential oils")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_the_base_oils_still_answer_for_themselves():
    for said in ("what oils are best for soap", "can I use lard in soap"):
        assert craft_rules.craft_rule(None, said).startswith("Oils for soap"), said
