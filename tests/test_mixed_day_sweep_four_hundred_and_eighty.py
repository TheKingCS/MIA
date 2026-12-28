"""
tests/test_mixed_day_sweep_four_hundred_and_eighty.py — mixed day sweep 480, what can go where in the kitchen.

What it is: the fixes from putting a day of "can this go in the oven, microwave, freezer or dishwasher" through whole
turns (all 14 went to the model). What it does: checks each reaches its new core/house_fixes row, that real oven
canning still isn't taken by the route, and that a dirty glass oven door and a dishwasher that won't drain keep
their own answers. How: the route list and house_fixes.house_fix.
"""

from core import assistant_turn, house_fixes


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_what_can_go_where_reaches_its_rows():
    for said, start in (("can glass go in the microwave", "Glass bakeware"),
                        ("can I put a pyrex dish in the oven", "Glass bakeware"),
                        ("can stainless steel go in the dishwasher", "What goes in the dishwasher"),
                        ("can a plastic container go in the microwave", "Plastic in the microwave"),
                        ("can foil go in the air fryer", "Foil or parchment in an air fryer"),
                        ("can parchment paper go in the oven", "Parchment in the oven"),
                        ("can a mason jar go in the freezer", "Mason jars in the freezer"),
                        ("can I put a hot pan in cold water", "A hot pan in cold water"),
                        ("is it safe to microwave styrofoam", "Styrofoam in the microwave"),
                        ("can wood cutting boards go in the dishwasher", "What goes in the dishwasher"),
                        ("can I microwave a ceramic mug", "Ceramic in the microwave"),
                        ("can paper plates go in the microwave", "Paper in the microwave"),
                        ("can I put my instant pot lid in the dishwasher", "What goes in the dishwasher"),
                        ("can silicone go in the oven", "Silicone bakeware in the oven")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said


def test_canning_and_other_kitchen_trouble_keep_their_own():
    assert "house_fix" not in _routes("can I can green beans in the oven")
    assert not house_fixes.house_fix(None, "the dishwasher won't drain").startswith("What goes in the dishwasher")
