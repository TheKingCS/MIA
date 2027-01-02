"""
tests/test_mixed_day_sweep_six_hundred_and_seven.py — mixed day sweep 607, first aid.

What it is: the fix from putting a day of first aid questions through whole turns. What it does: checks that a
sprained ankle and a sunburn reach core/fix_rules' older rows and a concussion's signs its new row, through a new
route, while a head blow with vomiting still reaches the emergency floor's head kind. How: the route list,
fix_rules.fix_rule and first_aid_floor.kinds.
"""

from core import assistant_turn, first_aid_floor, fix_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_first_aid_question_gets_its_row():
    for said, start in (("what do I do for a sprained ankle", "A sprain"),
                        ("what's good for a sunburn", "Sunburn"),
                        ("how do I know if I have a concussion", "Signs of a concussion"),
                        ("what are the signs of a concussion", "Signs of a concussion")):
        assert "fix_rule" in _routes(said), said
        assert fix_rules.fix_rule(None, said).startswith(start), said


def test_a_head_blow_with_vomiting_is_still_the_emergency_floor():
    assert first_aid_floor.kinds("he hit his head and is throwing up")
