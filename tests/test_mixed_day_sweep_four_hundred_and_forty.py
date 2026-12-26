"""
tests/test_mixed_day_sweep_four_hundred_and_forty.py — mixed day sweep 440, soap and candles.

What it is: the fixes from putting a soap and candle day through whole turns. What it does: checks that tunneling and
fragrance reach core/craft_rules' answers no route reached, and that a beginner's soap recipe and which candle wax reach
new SOAP rows (cracked soap reaches sweep 104's answer), each of which went to the model; the recipe's lye, at 5% superfat, is checked against
the oils' saponification values. How: the route list and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_soap_and_candles_reach_their_rows():
    for said, start in (("what's a good soap recipe for beginners", "A first cold-process soap"),
                        ("why did my soap crack", "Crumbly or cracked soap"),
                        ("what wax is best for candles", "Candle wax"),
                        ("why are my candles tunneling", "Tunneling"),
                        ("how much fragrance oil in candles", "Fragrance in candles")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_the_beginner_recipes_lye_matches_its_oils():
    lye = (16 * 0.1353 + 9 * 0.183 + 7 * 0.1382) * 0.95  # olive, coconut, lard (NaOH values) at 5% superfat
    assert round(lye, 1) == 4.5
    assert "about 4.5 oz lye" in craft_rules.craft_rule(None, "what's a good soap recipe for beginners")
