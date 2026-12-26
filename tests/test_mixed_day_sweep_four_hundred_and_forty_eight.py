"""
tests/test_mixed_day_sweep_four_hundred_and_forty_eight.py — mixed day sweep 448, the wood shop in winter.

What it is: the fixes from putting a winter day in the wood shop through whole turns. What it does: checks that poly in
a cold garage and lumber's moisture content reach core/shop_facts' answers, warping and oiling a cutting board
and gluing up in a cold shop and tools rusting in winter shop_facts' older rows (answers no route reached), and that
rust on a table saw reaches a new WINTER_SHOP row. How: the route list, shop_facts.shop_rule and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_cold_shop_reaches_its_rows():
    for said, start in (("can I use polyurethane in a cold garage", "Most finishes want"),
                        ("what moisture content should lumber be", "Wood's moisture content"),
                        ("can I glue up in a cold shop", "Most wood glue needs about 50"),
                        ("how do I keep tools from rusting in winter", "Keeping tools from rusting"),
                        ("how do I stop rust on my table saw", "Rust on a table saw")):
        assert "shop_rule" in _routes(said), said
        assert shop_facts.shop_rule(said).startswith(start), said


def test_warping_and_oiling_a_cutting_board_reach_their_answers():
    for said, start in (("why is my board warping", "Warping is wood"),
                        ("how often do I oil a cutting board", "Oiling a cutting board")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said

