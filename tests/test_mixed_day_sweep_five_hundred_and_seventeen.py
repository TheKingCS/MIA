"""
tests/test_mixed_day_sweep_five_hundred_and_seventeen.py — mixed day sweep 517, kitchen care.

What it is: the fixes from putting a day of kitchen cleaning and cookware questions through whole turns. What it
does: checks that burnt food on the oven's bottom and a smelly microwave reach core/house_fixes' oven and microwave
rows (widened), food sticking to cast iron core/kitchen_making's new row, and kitchen scissors craft_rules' scissors
row; a rusty pan keeps its own row and a burnt pot isn't the oven's. How: the route list, house_fix, making_food and
craft_rule.
"""

from core import assistant_turn, craft_rules, house_fixes, kitchen_making


def _routes(said: str) -> list:
    """The tools whose routes take these words."""
    return [n for n, p, *_ in assistant_turn._OWN_TOOLS if p.search(said)]


def test_kitchen_care_questions_reach_their_rows():
    for said, start in (("the oven has burnt stuff on the bottom", "Cleaning an oven"),
                        ("the microwave smells", "Cleaning a microwave")):
        assert "house_fix" in _routes(said), said
        assert house_fixes.house_fix(None, said).startswith(start), said
    assert "making_food" in _routes("food sticks to my cast iron")
    assert kitchen_making.making_food(None, "food sticks to my cast iron").startswith("Food sticking to cast iron")
    assert craft_rules.craft_rule(None, "how do I sharpen kitchen scissors").startswith("Sharpening scissors")


def test_rust_keeps_its_row_and_a_burnt_pot_is_not_the_ovens():
    assert kitchen_making.making_food(None, "my cast iron is rusty").startswith("Rusty cast iron")
    assert not (house_fixes.house_fix(None, "how do I clean a burnt pot") or "").startswith("Cleaning an oven")
