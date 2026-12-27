"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_four.py — mixed day sweep 474, power tools.

What it is: the fixes from putting a day of drills and saws through whole turns. What it does: checks that concrete
and tile drilling and plywood blades reach core/craft_rules' older rows (no route reached them), squaring a board and
miters that won't close its widened rows, a drywall anchor core/house_fixes' new row and changing a jigsaw blade
core/equipment_rules' new row; a heavy mirror and a square corner keep their own. How: the route list and the three
modules' rule functions.
"""

from core import assistant_turn, craft_rules, equipment_rules, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_power_tools_reach_their_rows():
    for said, start in (("what drill bit for concrete", "Drilling into concrete"),
                        ("how do I drill through tile", "Drilling into tile"),
                        ("what blade for cutting plywood", "A blade for plywood"),
                        ("how do I square a board", "Squaring a board"),
                        ("my miter cuts aren't closing", "A tight 45-degree miter")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said
    said = "what size anchor for drywall"
    assert "house_fix" in _routes(said)
    assert house_fixes.house_fix(None, said).startswith("Drywall anchors by weight")
    said = "how do I change a jigsaw blade"
    assert "equipment_rule" in _routes(said)
    assert equipment_rules.equipment_rule(None, said).startswith("Changing a jigsaw blade")


def test_a_heavy_mirror_and_a_square_corner_keep_their_own():
    assert house_fixes.house_fix(None, "how do I hang a heavy mirror").startswith("Hanging something heavy")
    assert not (craft_rules.craft_rule(None, "how do I square a corner") or "").startswith("Squaring a board")
