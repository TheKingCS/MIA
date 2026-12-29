"""
tests/test_mixed_day_sweep_five_hundred_and_twenty.py — mixed day sweep 520, woodworking.

What it is: the fixes from putting a day of woodworking questions through whole turns. What it does: checks that
stain gone too dark and clamp marks reach core/craft_rules' new rows, filling a knot hole its epoxy knot row
(widened), and a smooth finish its older glass-smooth row; walnut keeps its own row, and a coffee stain, a dent in a
truck door and tying a knot stay out. How: the route list and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_woodworking_questions_reach_their_rows():
    for said, start in (("the stain is too dark", "Stain too dark"),
                        ("how do I fill a knot hole", "Filling knots with epoxy"),
                        ("how do I get a smooth finish", "A glass-smooth finish"),
                        ("the clamp marks won't come out", "A dent or clamp mark")):
        assert "craft_rule" in _routes(said), said
        assert craft_rules.craft_rule(None, said).startswith(start), said


def test_walnut_coffee_trucks_and_rope_are_not_these_rows():
    assert craft_rules.craft_rule(None, "the walnut is too dark").startswith("Walnut too dark")
    for said in ("the coffee stain is too dark", "there is a dent in the truck door", "how do I tie a knot"):
        assert not (craft_rules.craft_rule(None, said) or "").startswith(("Stain too dark", "A dent", "Filling knots")), said
