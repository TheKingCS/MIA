"""The third cooking sweep: everyday cooking questions answered in code.

What it is: the tests for the third everyday cooking sweep (2026-12-13), in which 28 of 40 cooking questions went to
the model and "how do I cook quinoa?" got how to grow it.
What it does: checks each of those questions now has a route to making_food and the answer recorded
(kitchen_making's `COOKING`, and older rows for rice, a steak and chicken breast), that growing quinoa keeps its own
answer, and the food safety lines (rice, leftovers, thawing).
How: `_own_tool_for` picks the tool and `kitchen_making.making_food` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import kitchen_making
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I make soft boiled eggs?': 'Soft-boiled eggs: lower cold eg',
    'how do I poach an egg?': 'Poaching an egg: a pan of water',
    'how do I cook rice on the stove?': 'Rice on the stove: rinse 1 cup ',
    'how much water for rice?': 'Water for rice on the stove: lo',
    'how do I cook quinoa?': 'Cooking quinoa: rinse 1 cup wel',
    'how long do I cook pasta?': 'Cooking pasta: about 4 to 6 qua',
    'how do I keep pasta from sticking?': 'Keeping pasta from sticking: pl',
    'how do I cook a steak in a pan?': 'Cooking a steak: out of the fri',
    "how do I cook chicken breast so it's not dry?": 'Baking chicken pieces at 400 F:',
    'how do I bake a potato?': 'A baked potato: a russet, scrub',
    'how do I make mashed potatoes?': 'Mashed potatoes: peel and cut 2',
    'how do I steam broccoli?': 'Steaming vegetables: an inch of',
    'how do I cook bacon in the oven?': 'Bacon in the oven: lay it in on',
    'how do I fix soup that is too salty?': 'Too much salt: add more of ever',
    'how do I deglaze a pan?': 'Deglazing a pan: after searing ',
    'how do I chop an onion without crying?': 'Cutting an onion without tears:',
    'how do I mince garlic?': 'Mincing garlic: crush a clove u',
    'how do I make a vinaigrette?': 'A vinaigrette: 3 parts oil to 1',
    'how do I cook frozen vegetables?': 'Cooking frozen vegetables: stra',
    'how do I reheat rice safely?': 'Rice kept safe: cooked rice can',
    'how long do leftovers last in the fridge?': 'Leftovers in the fridge: 3 to 4',
    'how do I thaw chicken quickly?': 'Thawing fast: sealed in a leak-',
    'how do I make scrambled eggs fluffy?': 'Fluffy scrambled eggs: whisk th',
    'how do I make an omelet?': 'An omelet: 2 to 3 eggs whisked ',
    'how do I cook salmon?': 'Cooking salmon: pat it dry, oil',
    'how do I make chicken stock?': 'Making chicken stock: a carcass',
    'how do I keep avocado from turning brown?': 'Keeping a cut avocado green: le',
    'how do I ripen an avocado fast?': 'Ripening an avocado fast: put i',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_cooking_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert kitchen_making.making_food(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I grow quinoa?", "when do I plant quinoa?"])
def test_growing_quinoa_keeps_its_own_answer(question):
    """Cooking quinoa no longer gets the growing answer, and growing it still does."""
    assert kitchen_making.making_food(SimpleNamespace(), question).startswith("Growing quinoa")


def test_thawing_fast_never_says_the_counter_or_warm_water_is_fine():
    """Thawing on the counter or in warm water grows bacteria, so the fast way says cold water and never the counter."""
    answer = kitchen_making.making_food(SimpleNamespace(), "how do I thaw chicken quickly?")
    assert "cold water (never warm)" in answer and "Never on the counter" in answer


def test_rice_left_out_overnight_is_thrown_out():
    """Cooked rice left out can make people sick even after reheating, so the answer says to throw it out."""
    assert "throw it out" in kitchen_making.making_food(SimpleNamespace(), "how do I reheat rice safely?")
