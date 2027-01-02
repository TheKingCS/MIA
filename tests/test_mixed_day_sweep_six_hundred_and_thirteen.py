"""
tests/test_mixed_day_sweep_six_hundred_and_thirteen.py — mixed day sweep 613, woodstoves (all code), then cleaning.

What it is: the fix from putting a day of cleaning questions through whole turns. What it does: checks that a wine
stain and greasy kitchen cabinets get core/house_fixes' new rows and a musty smell its musty house row (widened),
through a new route, while red wine on carpet, a musty basement and painting cabinets keep their own rows. How: the
route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_each_cleaning_question_gets_its_row():
    for said, start in (("how do I remove a wine stain", "A red wine stain on clothes"),
                        ("how do I get rid of a musty smell", "A musty-smelling house"),
                        ("how do I get grease off kitchen cabinets", "Grease on kitchen cabinets")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_carpet_basement_and_painting_keep_their_own_rows():
    for said, start in (("how do I get red wine out of carpet", "Red wine on carpet"),
                        ("my basement smells musty", "A musty basement"),
                        ("how do I paint kitchen cabinets", "Painting cabinets")):
        assert house_fixes.house_fix(None, said).startswith(start), said
