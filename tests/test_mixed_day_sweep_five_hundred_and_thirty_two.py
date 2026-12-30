"""
tests/test_mixed_day_sweep_five_hundred_and_thirty_two.py — mixed day sweep 532, mending.

What it is: the fixes from putting a day of sewing and mending questions through whole turns. What it does: checks
that thread bunching under the fabric reaches core/craft_rules' older bird's nest row, a zipper off one side its
zipper row (widened, with how to put the slider back), and sewing or ironing on a patch a new row; mending a hole
in a jacket keeps the patching row, and a tire patch and a nicotine patch stay out. How: the route list and
craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_mending_questions_reach_their_rows():
    for said, start in (("the thread keeps bunching under the fabric", "Thread bunching underneath"),
                        ("the zipper came off one side", "A zipper"),
                        ("how do I sew on a patch", "Putting on a patch"),
                        ("how do I iron on a patch", "Putting on a patch")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said
    assert "Off one side" in craft_rules.craft_rule(None, "the zipper came off one side")


def test_a_hole_a_tire_and_a_nicotine_patch_are_not_the_new_row():
    assert craft_rules.craft_rule(None, "how do I patch a hole in a jacket").startswith("Patching clothes")
    for said in ("how do I patch a tire", "I put a nicotine patch on"):
        assert not (craft_rules.craft_rule(None, said) or "").startswith("Putting on a patch"), said
