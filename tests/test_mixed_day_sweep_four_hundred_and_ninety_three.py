"""
tests/test_mixed_day_sweep_four_hundred_and_ninety_three.py — mixed day sweep 493, the car and cleaning the house.

What it is: the fixes from putting a day of car trouble (all 14 already answered in code) and house cleaning through
whole turns. What it does: checks that gum in hair and crayon on a wall get new core/house_fixes rows (hair got the
carpet's gum answer), a musty closet the musty-house row (widened; the basement's took it), a pet stain, floor grout
and a microfiber couch their older rows, and a water ring core/craft_rules' row; gum in a carpet and a musty
basement keep theirs. How: the route list, house_fixes.house_fix and craft_rules.craft_rule.
"""

from core import assistant_turn, craft_rules, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_cleaning_the_house_reaches_its_rows():
    for said, start in (("the carpet has a pet stain", "A carpet stain"),
                        ("how do I get gum out of hair", "Gum out of hair"),
                        ("how do I clean grout on the floor", "Cleaning grout"),
                        ("how do I get rid of a musty smell in the closet", "A musty-smelling house"),
                        ("how do I get crayon off the wall", "Crayon off a wall"),
                        ("how do I clean a microfiber couch", "Cleaning a couch")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    said = "there's a water ring on the wood table"
    assert "craft_rule" in _routes(said)
    assert craft_rules.craft_rule(None, said).startswith("White water rings")


def test_gum_in_a_carpet_and_a_musty_basement_keep_their_rows():
    assert house_fixes.house_fix(None, "how do I get gum out of the carpet").startswith("Gum out of carpet")
    assert house_fixes.house_fix(None, "the basement smells musty").startswith("A musty basement")
