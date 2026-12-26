"""
tests/test_mixed_day_sweep_four_hundred_and_thirty_four.py — mixed day sweep 434, sharpening in the shop.

What it is: the fix from putting sharpening through whole turns. What it does: checks that a sharpening grit reaches
core/equipment_rules' new row (it went to the model, and craft_rules' sandpaper grits would have taken it), and that a
sandpaper grit keeps craft_rules' answer. How: the route list, equipment_rules.equipment_rule and
craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_sharpening_grit_is_not_a_sandpaper_grit():
    said = "what grit for sharpening a knife"
    assert "equipment_rule" in _routes(said)
    assert equipment_rules.equipment_rule(None, said).startswith("Sharpening grits")
    assert not (craft_rules.craft_rule(None, said) or "").startswith("Which grit")


def test_a_sandpaper_grit_keeps_its_answer():
    assert craft_rules.craft_rule(None, "what grit sandpaper for finishing").startswith("Which grit")
