"""
tests/test_mixed_day_sweep_five_hundred_and_seventy_eight.py — mixed day sweep 578, mending (firewood first, all 14
already hers).

What it is: the fix from putting a day of mending questions through whole turns. What it does: checks that shrinking
a shirt or jeans on purpose gets core/craft_rules' new row, that shrinking a sweater back keeps the older unshrinking
row, and that shrinking a file is never clothes. How: the route list and craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_shrinking_clothes_on_purpose_gets_its_row():
    for said in ("how do I shrink a shirt", "how do I shrink my jeans"):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith("Shrinking clothes on purpose"), said


def test_shrinking_back_and_a_file_are_not_the_new_row():
    assert craft_rules.craft_rule(None, "how do I shrink a sweater back").startswith("Unshrinking a wool sweater")
    assert "craft_rule" not in _routes("how do I shrink a file")
