"""
tests/test_mixed_day_sweep_four_hundred_and_five.py — mixed day sweep 405, the day after Christmas.

What it is: the fixes from putting the day after Christmas through whole turns. What it does: checks that the tree
after Christmas and in the chicken run, composting wrapping paper and leftover ham reach answers no route reached
(core/house_fixes' rows widened), that a poinsettia's care, a ham bone and eggnog's keeping reach new rows, and that a
ham bone is no longer reshaped into turkey stock while a turkey carcass still is. How: reshaped, the route list,
house_fixes.house_fix and kitchen_making.making_food.
"""

from core import assistant_turn, house_fixes, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(assistant_turn.reshaped(said))]


def test_the_house_side_of_the_day_after_reaches_its_rows():
    for said, start in (("what do I do with the christmas tree after christmas", "An old Christmas tree"),
                        ("can I put the christmas tree in the chicken run", "An old Christmas tree"),
                        ("can I compost wrapping paper", "Don't burn wrapping paper"),
                        ("how long do poinsettias live", "A poinsettia after Christmas")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_the_kitchen_side_of_the_day_after_reaches_its_rows():
    for said, start in (("how long is leftover ham good", "Leftovers in the fridge"),
                        ("what do I do with the ham bone", "A ham bone"),
                        ("how long is eggnog good in the fridge", "Eggnog in the fridge")):
        assert "making_food" in _routes(said), said
        assert kitchen_making.making_food(None, said).startswith(start), said


def test_a_ham_bone_is_soup_and_a_turkey_carcass_is_still_stock():
    assert assistant_turn.reshaped("what do I do with the ham bone") == "what do I do with the ham bone"
    assert assistant_turn.reshaped("what do I do with the turkey carcass") == "how do I make turkey stock"
