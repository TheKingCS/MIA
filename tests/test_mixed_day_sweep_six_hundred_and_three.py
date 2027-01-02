"""
tests/test_mixed_day_sweep_six_hundred_and_three.py — mixed day sweep 603, the maker's business.

What it is: the fix from putting a day of questions about selling handmade work through whole turns. What it does:
checks that a custom piece's price and an hourly rate reach core/craft_rules' pricing row, that materials' cost gets
its new row, and that product photos, Etsy or a website, more Etsy sales, a bad review and when to post reach
core/money_rules' rows (two new), through new routes; a custom quilt stays the model's. How: the route list,
craft_rules.craft_rule and money_rules.money_rule.
"""

from core import assistant_turn, craft_rules, money_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_selling_question_gets_its_row():
    for said, start in (("how much should I charge for a custom table", "Pricing handmade work"),
                        ("what should I charge per hour for woodworking", "Pricing handmade work"),
                        ("how do I figure my cost of materials", "Materials' cost for one piece")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said
    for said, start in (("how do I take good photos of my products", "Product photos"),
                        ("should I sell on etsy or my own website", "Your own website"),
                        ("how do I get more sales on etsy", "More Etsy sales"),
                        ("how do I handle a bad review", "A bad review"),
                        ("what's the best time to post on instagram", "When to post")):
        assert "money_rule" in _routes(said), said
        assert money_rules.money_rule(None, said).startswith(start), said


def test_a_custom_quilt_is_not_priced_as_woodwork():
    said = "how much should I charge for a custom quilt"
    assert "craft_rule" not in _routes(said)
    assert not (craft_rules.craft_rule(None, said) or "").startswith("Pricing handmade work")
