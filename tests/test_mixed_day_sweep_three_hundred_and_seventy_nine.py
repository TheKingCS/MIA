"""
tests/test_mixed_day_sweep_three_hundred_and_seventy_nine.py — mixed day sweep 379, the days after Christmas.

What it is: the fixes from putting the week after the holiday through whole turns. What it does: checks that
recycling the old tree, storing the decorations, the oven after the ham, gravy out of the tablecloth, a live tree
kept to plant and a tree dropping needles reach core/house_fixes' rows (each went to the model), and that the
leftover turkey bones read as making stock. How: the route list, reshaped and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_week_after_reaches_its_rows():
    for said, start in (("where do I recycle the christmas tree", "An old Christmas tree on a homestead"),
                        ("how do I store the christmas decorations", "Storing seasonal decorations"),
                        ("how do I clean the oven after the ham", "Cleaning an oven"),
                        ("how do I get gravy out of the tablecloth", "Grease or oil out of clothes"),
                        ("how do I store a live christmas tree for planting", "A live Christmas tree to plant"),
                        ("the tree is dropping needles everywhere", "A cut Christmas tree")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_the_leftover_turkey_bones_are_stock():
    assert assistant_turn.reshaped("what can I do with the leftover turkey bones") == "how do I make turkey stock"
