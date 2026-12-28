"""
tests/test_mixed_day_sweep_four_hundred_and_eighty_eight.py — mixed day sweep 488, the roof and outside.

What it is: the fixes from putting a day of roof, gutter and outside trouble through whole turns. What it does:
checks that a blown-off shingle and a foundation crack reach core/house_fixes' older rows (no route reached them),
pressure-washing siding a new row, and a leaky skylight and rotting deck boards core/shop_facts' older rows; cupping
boards and rotten deck steps keep their rows. How: the route list, house_fixes.house_fix and shop_facts.shop_rule.
"""

from core import assistant_turn, house_fixes, shop_facts


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_outside_trouble_reaches_its_rows():
    for said, start in (("a shingle blew off", "Replacing a shingle"),
                        ("there's a crack in the foundation", "A crack in the foundation"),
                        ("how do I pressure wash the siding", "Pressure washing siding")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    for said, start in (("how do I fix a leaky skylight", "A leaking skylight"),
                        ("the deck boards are rotting", "A rotting deck")):
        assert _routes(said)[0] == "shop_rule", said
        assert shop_facts.shop_rule(said).startswith(start), said


def test_cupping_boards_and_rotten_steps_keep_their_rows():
    assert house_fixes.house_fix(None, "the deck boards are cupping").startswith("Cupping deck boards")
    assert house_fixes.house_fix(None, "the deck steps are rotten").startswith("Rotten porch steps")
