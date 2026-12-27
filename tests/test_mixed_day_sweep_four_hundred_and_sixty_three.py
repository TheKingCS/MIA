"""
tests/test_mixed_day_sweep_four_hundred_and_sixty_three.py — mixed day sweep 463, sharpening.

What it is: the fixes from putting a day of sharpening through whole turns. What it does: checks that honing and a
dished whetstone reach core/equipment_rules' answers (no route reached them) and knives in the dishwasher its knife
care row (widened), and that a dishwasher that won't drain stays off the knives. How: the route list and
equipment_rules.equipment_rule.
"""

from core import assistant_turn, equipment_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_sharpening_reaches_its_answers():
    for said, start in (("how often should I hone my knife", "Honing a knife"),
                        ("can I put my knives in the dishwasher", "Keeping knives sharp"),
                        ("my whetstone is dished", "Flattening a whetstone")):
        assert "equipment_rule" in _routes(said), said
        assert equipment_rules.equipment_rule(None, said).startswith(start), said


def test_a_dishwasher_that_wont_drain_is_not_the_knives():
    assert not (equipment_rules.equipment_rule(None, "my dishwasher won't drain") or "").startswith("Keeping knives sharp")
