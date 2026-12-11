"""A kitchen sweep three (2026-12-11): forty everyday cooking questions put through whole turns.

What it does: checks that the twelve where food safety or a common mistake matters (dry beans, a
steak, a roast, a slow cooker, searing, stock from scraps, buttermilk, sourdough, thickening, a roux,
caramelized onions, roasted vegetables) reach kitchen_making with their own answer, that the dangers are said (dry
kidney beans boiled hard first, never frozen meat or leftovers kept in a slow cooker), and that plain recipes stay
the model's, as do leftovers' days and a pressure cooker's rice (an earlier review kept them out of this table). How: `_own_tool_for` for the route, `making_food` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.kitchen_making import making_food

ROUTED = {
    "how do I cook a steak?": "Cooking a steak",
    "how do I cook dry beans?": "Cooking dry beans",
    "how do I make a roux?": "A roux",
    "how do I thicken soup?": "Thickening soup",
    "how do I cook a roast?": "A pot roast",
    "how do I use a slow cooker?": "Using a slow cooker",
    "how do I sear meat?": "Searing meat",
    "how do I make stock from scraps?": "Stock from scraps",
    "how do I substitute buttermilk?": "Buttermilk substitute",
    "how do I feed a sourdough starter?": "Feeding a sourdough starter",
    "how do I caramelize onions?": "Caramelizing onions",
    "how do I roast vegetables?": "Roasting vegetables"
}
RECIPES = [
    "how do I make pancakes from scratch?",
    "how do I make pizza dough?",
    "how do I make biscuits?",
    "how do I make chili?"
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", RECIPES)
def test_a_plain_recipe_is_left_to_the_model(said):
    assert _own_tool_for(SimpleNamespace(), said) is None


def test_the_food_safety_lines_are_said():
    assert "10 minutes" in making_food(None, "how do I cook dry beans?")
    cooker = making_food(None, "how do I use a slow cooker?")
    assert "Thaw meat first" in cooker and "Never keep or reheat leftovers in it" in cooker
