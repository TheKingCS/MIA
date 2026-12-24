"""
tests/test_mixed_day_sweep_three_hundred_and_sixty_seven.py — mixed day sweep 367, Christmas Day and after.

What it is: the fixes from putting the day after Christmas through whole turns. What it does: checks that the turkey
left out reaches cooked food left out (it went to the model, or to butchering's resting a bird), the turkey carcass
reaches stock, and that the tree taken down and put out, wrapping paper, storing lights and candle wax reach new
core/house_fixes WINTER_HOUSE rows (each went to the model), while keeping the tree fresh keeps its own row. How:
reshaped, the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_the_turkey_left_out_and_its_carcass():
    for said in ("how long can the turkey sit out", "how long can I leave the ham out?"):
        assert assistant_turn.reshaped(said) == "how long can food sit out", said
    assert assistant_turn.reshaped("what do I do with the turkey carcass") == "how do I make turkey stock"


def test_after_christmas_reaches_the_house_rows():
    for said, start in (("when should I take the tree down", "Taking the tree down"),
                        ("can I put the Christmas tree in the woods", "An old Christmas tree"),
                        ("can chickens eat the Christmas tree", "An old Christmas tree"),
                        ("can I compost the Christmas tree", "An old Christmas tree"),
                        ("can I burn wrapping paper in the wood stove", "Don't burn wrapping paper"),
                        ("what do I do with the wrapping paper", "Don't burn wrapping paper"),
                        ("how do I store Christmas lights", "Storing Christmas lights"),
                        ("how do I get candle wax off the table", "Candle wax")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_keeping_the_tree_fresh_keeps_its_row():
    assert house_fixes.house_fix(None, "how do I keep the Christmas tree fresh").startswith("A cut Christmas tree")
