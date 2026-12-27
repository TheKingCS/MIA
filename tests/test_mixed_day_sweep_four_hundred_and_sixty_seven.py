"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_seven.py — mixed day sweep 467, dressing for the cold.

What it is: the fixes from putting a cold day's dressing through whole turns. What it does: checks that layers, a base
layer, cotton, warm hands, warm feet, wool socks and a phone in the cold reach core/offgrid_rules' older rows (two
widened), wet gloves, frostnip and a cold face new COLD_WEAR rows, and drying boots core/house_fixes' wet boots row
(widened); a base layer of gravel stays off the clothes, and numb fingers get no route of their own. How: the route
list, offgrid_rules.offgrid_rule and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_dressing_for_the_cold_reaches_its_rows():
    for said, start in (("what should I wear in the cold", "Dressing for the cold"),
                        ("what's a good base layer", "Dressing for the cold"),
                        ("should I wear cotton in the winter", "Dressing for the cold"),
                        ("how do I keep my hands warm working outside", "Warming cold hands"),
                        ("how do I keep my feet warm in boots", "Keeping feet warm"),
                        ("are wool socks worth it", "Keeping feet warm"),
                        ("how do I keep my phone from dying in the cold", "Keeping a phone's battery"),
                        ("my gloves are wet", "Wet gloves or mittens"),
                        ("what is frostnip", "Frostnip is the first stage"),
                        ("how do I keep my face warm", "Keeping your face warm")):
        assert "offgrid_rule" in _routes(said), said
        assert offgrid_rules.offgrid_rule(None, said).startswith(start), said
    said = "how do I dry my boots"
    assert "house_fix" in _routes(said)
    assert house_fixes.house_fix(None, said).startswith("Wet boots inside")


def test_gravel_and_numb_fingers_stay_off_the_new_rows():
    assert not (offgrid_rules.offgrid_rule(None, "put down a base layer of gravel") or "").startswith("Dressing")
    assert "offgrid_rule" not in _routes("my fingers are numb")
