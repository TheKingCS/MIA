"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_five.py — mixed day sweep 375, the shop on a winter workday.

What it is: the fixes from putting a woodworking day through whole turns. What it does: checks that the grit to sand
to, a food-safe finish and a smooth poly finish reach the answers core/craft_rules had (no route reached them), that
glue for outdoor furniture reaches a new core/shop_facts row (never a pipe's or a shoe's glue), and that the shop
rusting the tools is read as keeping tools from rusting (each went to the model). How: the route list, reshaped,
craft_rules.craft_rule and shop_facts.shop_rule.
"""

from core import assistant_turn, craft_rules, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_finishing_answers_are_routed():
    for said, start in (("what grit should I sand to", "Which grit"),
                        ("what finish is food safe for a cutting board", "Food-safe finishes"),
                        ("how do I get a smooth finish with poly", "A glass-smooth finish")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_outdoor_glue_has_its_own_row():
    said = "what's the best glue for outdoor furniture"
    assert "shop_rule" in _routes(said)
    assert shop_facts.shop_rule(said).startswith("Glue for outdoor wood")
    assert not (shop_facts.shop_rule("what glue for PVC pipe outside") or "").startswith("Glue for outdoor wood")


def test_the_shop_rusting_the_tools_is_keeping_tools_from_rust():
    assert assistant_turn.reshaped("how do I keep the shop from rusting my tools") == \
        "how do I keep my tools from rusting"
