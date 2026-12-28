"""
tests/test_mixed_day_sweep_five_hundred.py — mixed day sweep 500, mending and the sewing machine.

What it is: the fixes from putting a day of mending questions through whole turns (11 of 14 already answered in
code). What it does: checks that thread that keeps breaking, the needle for denim and a seam that came apart reach
core/craft_rules' older rows, which no route reached. How: the route list and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_mending_reaches_its_rows():
    for said, start in (("the sewing machine thread keeps breaking", "Thread that keeps breaking"),
                        ("what needle do I use for denim", "Sewing machine needles by fabric"),
                        ("how do I fix a seam that came apart", "A ripped seam")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_a_needle_for_something_else_is_not_sent_there():
    assert "craft_rule" not in _routes("what needle do I use for a flu shot")
