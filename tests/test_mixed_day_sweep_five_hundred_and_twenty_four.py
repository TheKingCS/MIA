"""
tests/test_mixed_day_sweep_five_hundred_and_twenty_four.py — mixed day sweep 524, the orchard.

What it is: the fixes from putting a day of fruit tree questions through whole turns. What it does: checks that a
fruit tree that didn't fruit reaches core/land_rules' older won't-fruit row (widened) and thinning the apples its older
thinning row; applesauce, a tomato plant and
thinning carrots stay out. How: the route list and land_rules.land_rule.
"""

from core import assistant_turn, land_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_orchard_questions_reach_their_rows():
    for said, start in (("why didn't my apple tree fruit", "A fruit tree that won't fruit"),
                        ("the peach tree won't bear", "A fruit tree that won't fruit"),
                        ("should I thin the apples", "Thinning apples"),
                        ("how do I thin peaches", "Thinning apples")):
        assert "land_rule" in _routes(said), said
        assert land_rules.land_rule(None, said).startswith(start), said


def test_applesauce_tomatoes_and_carrots_are_not_these_rows():
    for said in ("how do I thin applesauce", "the tomato plant has no fruit", "how do I thin the carrots"):
        assert not (land_rules.land_rule(None, said) or "").startswith(("A fruit tree", "Thinning apples")), said
