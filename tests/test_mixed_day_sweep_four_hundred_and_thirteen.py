"""
tests/test_mixed_day_sweep_four_hundred_and_thirteen.py — mixed day sweep 413, the wood stove.

What it is: the fixes from putting a winter at the wood stove through whole turns. What it does: checks that a stove
smoking into the house reaches core/fix_rules' answer no route reached, and that the stove's temperatures and the
time after a chimney fire reach core/woods_rules' new DEEP_COLD rows, each of which went to the model. How: the route
list, fix_rules.fix_rule and woods_rules.woods_rule.
"""

from core import assistant_turn, fix_rules, woods_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_a_stove_smoking_into_the_house_reaches_its_answer():
    said = "why is my stove smoking into the house"
    assert "fix_rule" in _routes(said)
    assert fix_rules.fix_rule(None, said).startswith("A stove smoking into the house")


def test_the_stoves_heat_and_a_past_chimney_fire_reach_their_rows():
    for said, start in (("what's a good stove top temperature", "A wood stove's temperatures"),
                        ("how hot should my stove get", "A wood stove's temperatures"),
                        ("my chimney had a fire", "After a chimney fire")):
        assert "woods_rule" in _routes(said), said
        assert woods_rules.woods_rule(None, said).startswith(start), said


def test_the_rooms_temperature_is_not_the_stoves():
    assert not (woods_rules.woods_rule(None, "what temperature should the room be") or "").startswith("A wood stove's")
