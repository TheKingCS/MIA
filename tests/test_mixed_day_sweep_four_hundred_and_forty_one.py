"""
tests/test_mixed_day_sweep_four_hundred_and_forty_one.py — mixed day sweep 441, selling handmade work at a fair.

What it is: the fixes from putting a craft fair day through whole turns. What it does: checks that a first market, the
booth, how much to bring, a juried show, discounts and insurance reach core/money_rules' answers no route reached,
that pricing boards, spoons and bowls reaches core/craft_rules' pricing (the 100th sweep's, widened), and that displaying wood, what sells best, haggling and a booth sign reach new MARKET rows, each of
which went to the model; sales tax and Etsy's fees stay out of the pricing answer. How: the route list,
money_rules.money_rule and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_craft_fair_day_reaches_the_market_answers():
    for said in ("how do I price my cutting boards", "how much should I charge for a hand carved spoon"):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith("Pricing handmade work: materials"), said
    for said, start in (("what should I bring to a craft fair", "A first market"),
                        ("how do I set up a craft fair booth", "A market booth that sells"),
                        ("how many items should I bring to a craft show", "How much to bring to a fair"),
                        ("how do I display wooden bowls", "Displaying wooden bowls"),
                        ("what sells best at craft fairs", "What sells at craft fairs"),
                        ("how do I get into a juried craft show", "Getting into a big show"),
                        ("should I offer discounts at the end of the day", "A discount that doesn't lose money"),
                        ("how do I handle a customer haggling", "A customer haggling"),
                        ("do I need insurance for a craft fair", "Insurance for a market"),
                        ("how do I make a booth sign", "A booth sign")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith(start), said


def test_tax_and_fees_are_not_pricing_the_work():
    for said in ("do I need to charge sales tax at a craft fair", "how much does etsy charge to sell candles"):
        assert not (craft_rules.craft_rule(None, said) or "").startswith("Pricing handmade work"), said
