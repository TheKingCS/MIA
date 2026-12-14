"""The food safety sweep: what's still safe to eat, answered in code from the USDA's and the FDA's guidance.

What it is: the tests for a food safety sweep (2026-12-14), in which 23 of 30 everyday questions about whether food
is still safe went to the model.
What it does: checks each one has a route and the answer recorded (kitchen_making's `FOOD_SAFE` table and older
rows, the freezer's times and the safe temperatures); that rare venison is a doneness, never "eaten raw", however
it's asked, while raw venison still is; and that the cheese and bread rows say what goes in the trash.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.kitchen_sums import freezer_life, safe_temp  # noqa: E402

TOOLS = {"making_food": making_food, "freezer_life": freezer_life, "safe_temp": safe_temp}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'is it safe to eat chicken left out overnight?': ('making_food', 'Cooked food left out: 2 hours a'),
    'how long can cooked rice sit out?': ('making_food', 'Cooked rice: cool it within an '),
    'is it safe to eat moldy cheese if I cut the mold off?': ('making_food', 'Mold on cheese: hard and semi-h'),
    'how do I thaw a turkey safely?': ('making_food', 'Thawing a turkey: in the fridge'),
    'is it safe to eat raw cookie dough?': ('making_food', "Raw cookie dough isn't safe to "),
    'how long can milk sit out?': ('making_food', 'Milk, mayonnaise and other peri'),
    'can I eat eggs past the expiration date?': ('making_food', 'Eggs past the date on the carto'),
    'how do I know if meat has gone bad?': ('making_food', 'Meat gone bad: a sour or rotten'),
    'how long is canned food good for?': ('making_food', 'Canned goods: store-bought cans'),
    "what's the danger zone for food?": ('making_food', 'The danger zone for food is 40 '),
    'can I eat bread with a little mold on it?': ('making_food', 'Moldy bread: throw out the whol'),
    'how long can mayonnaise sit out?': ('making_food', 'Milk, mayonnaise and other peri'),
    'is pink pork safe to eat?': ('safe_temp', 'Safe to eat (USDA): whole cuts '),
    'how long does raw chicken last in the fridge?': ('making_food', 'Raw meat in the fridge, at 40 F'),
    'how do I cool a big pot of soup quickly?': ('making_food', 'Cooling a big pot quickly: spli'),
    'is it safe to reheat rice?': ('making_food', 'Rice kept safe: cooked rice can'),
    'can I eat potatoes with green spots?': ('making_food', 'Green potatoes: the green comes'),
    'is sprouted garlic safe to eat?': ('making_food', 'Sprouted garlic is safe to eat.'),
    'how do I wash vegetables properly?': ('making_food', 'Washing produce: under cool run'),
    'should I wash raw chicken before cooking?': ('making_food', "Don't wash raw chicken or other"),
    'how long is deer meat good in the freezer?': ('freezer_life', 'In a freezer at 0 F, the best q'),
    'is it safe to eat rare venison?': ('making_food', "Rare venison: the USDA's safe t"),
    'how long does homemade bread last?': ('making_food', 'Homemade bread keeps 2 to 3 day'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_food_safety_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_rare_venison_is_a_doneness_and_raw_venison_is_still_raw():
    assert safe_temp(SimpleNamespace(), "is rare venison safe?").startswith("Rare venison")
    assert safe_temp(SimpleNamespace(), "is raw venison safe?").startswith("Eaten raw")


def test_the_mold_answers_say_what_goes_in_the_trash():
    assert "trash" in making_food(SimpleNamespace(), "is it safe to eat moldy cheese if I cut the mold off?")
    assert "whole loaf" in making_food(SimpleNamespace(), "can I eat bread with a little mold on it?")


def test_keeping_bread_from_molding_keeps_its_own_answer():
    assert not making_food(SimpleNamespace(), "how do I store bread so it doesn't mold?").startswith("Moldy bread")
