"""
tests/test_mixed_day_sweep_five_hundred_and_forty_nine.py — mixed day sweep 549, woodworking.

What it is: the fixes from putting a day of woodworking questions through whole turns. What it does: checks that a
gap in a joint reaches core/craft_rules' new row (and a knee joint, a tile joint and a door frame don't), and the
glue for a cutting board its older glue-up row. How: the route list and craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_woodworking_questions_reach_their_rows():
    for said, start in (("what glue should I use for a cutting board", "Gluing up a cutting board"),
                        ("how do I fix a gap in a joint", "A gap in a joint")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_a_knee_a_tile_or_a_door_is_not_a_wood_joint():
    for said in ("there is a gap in my knee joint", "how do I fill the gap in the tile joint",
                 "fill the gap in the door frame"):
        assert not (craft_rules.craft_rule(None, said) or "").startswith("A gap in a joint"), said
