"""
tests/test_mixed_day_sweep_three_hundred_and_fifty_one.py — mixed day sweep 351, everyday health in the snow.

What it is: the fixes from putting everyday health through whole turns. What it does: checks that a fall followed by
confusion ("my husband slipped on the ice and he is not making sense") gets the floor's injury steps (it had gone
quiet), never a figure of speech ("I fell asleep and threw up", "the plan fell through"), nor an animal's fall; and
that a sore back from shoveling, the flu, a small cut, a bump on the head and lifting safely reach core/body_sums
(each went to the model). How: core/first_aid_floor.kinds, body_rule and the route list.
"""

from core import assistant_turn, body_sums, first_aid_floor


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_fall_then_confusion_gets_the_floor():
    assert first_aid_floor.kinds("my husband slipped on the ice and he is not making sense") == ["injury"]
    assert first_aid_floor.kinds("grandma fell in the bathroom and she is confused") == ["injury"]
    for said in ("I fell asleep and threw up", "the plan fell through and I am confused",
                 "the dog slipped on the ice and he is confused", "my son fell and he is fine"):
        assert first_aid_floor.kinds(said) == [], said


def test_everyday_aches_reach_their_rows():
    for said, start in (("I think I have the flu", "The flu"), ("I cut my thumb a little", "A small cut"),
                        ("I slipped on the ice and hit my head", "A bump on the head"),
                        ("how do I lift without hurting my back", "Lifting without hurting"),
                        ("my back hurts from shoveling", "Back pain")):
        assert "body_rule" in _routes(said), said
        assert body_sums.body_rule(said).startswith(start), said
