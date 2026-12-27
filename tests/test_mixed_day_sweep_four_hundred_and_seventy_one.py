"""
tests/test_mixed_day_sweep_four_hundred_and_seventy_one.py — mixed day sweep 471, garden tools.

What it is: the fixes from putting a day of garden tools through whole turns. What it does: checks that a wheelbarrow
tire, oiling a handle and sharpening a shovel reach core/equipment_rules' older rows (no route reached them), loppers
that won't cut the pruner sharpening row (widened), sticky pruners, tools put away for winter, a rake missing teeth
and a leaking hose nozzle new rows, and a hose in winter core/offgrid_rules' row; a sprayer's nozzle and a mower in
winter keep their own answers. How: the route list, equipment_rules.equipment_rule and offgrid_rules.offgrid_rule.
"""

from core import assistant_turn, equipment_rules, offgrid_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_garden_tools_reach_their_rows():
    for said, start in (("how do I store garden tools for winter", "Putting garden tools away for winter"),
                        ("my pruners are sticky", "Sticky pruners"),
                        ("how do I fix a wheelbarrow tire that keeps going flat", "A wheelbarrow tire"),
                        ("the rake is missing teeth", "A rake missing teeth"),
                        ("how do I oil a wooden handle", "Oiling wooden handles"),
                        ("should I sharpen my shovel", "Sharpening a shovel or a hoe"),
                        ("the hose nozzle leaks", "A leaking hose nozzle"),
                        ("my loppers won't cut", "Sharpening pruners")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said
    said = "how do I store a hose in winter"
    assert "offgrid_rule" in _routes(said)
    assert offgrid_rules.offgrid_rule(None, said).startswith("Winterizing garden hoses")


def test_a_sprayer_and_a_mower_keep_their_own_answers():
    assert equipment_rules.equipment_rule(None, "the sprayer nozzle drips").startswith("A sprayer dripping")
    assert equipment_rules.equipment_rule(None, "store the mower for winter").startswith("Storing a mower")
