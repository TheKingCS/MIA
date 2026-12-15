"""The eighty-sixth mixed day sweep: bread, sourdough and baking said as they are.

What it is: the tests for an eighty-sixth mixed sweep (2026-12-15), in which 22 of 30 baking troubles said as
statements ("the starter has pink streaks", "the loaf spread flat", "the pizza dough keeps shrinking back") went to
the model, a few with an answer MIA already had (a starter that won't rise, moldy bread, flat biscuits, a dry cake,
raw banana bread). "The dough rose too much and collapsed" meets the collapse floor, reported to Zac rather than
narrowed.
What it does: checks that each has a route and its answer (BAKING rows in core/kitchen_making.py for pink streaks and
hooch in a starter, gummy sourdough, a flat loaf, a hard or pale crust, a hole under the crust, dough that won't
rise, a yeasty taste, burned bottoms, a loaf cracked on the side, rock-hard rolls, shrinking pizza dough,
cracking tortillas, wrinkly bagels and dry cinnamon rolls; the old pie crust row widened for one that shrank); that a car's starter gets none of the
starter answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "making_food": lambda said: kitchen_making.making_food(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the sourdough starter smells like nail polish': ('making_food', 'A sourdough starter smelling o'),
    'the starter has a layer of liquid on top': ('making_food', 'Liquid on top of a starter is '),
    "the starter isn't rising": ('making_food', "A sourdough starter that won't"),
    'the starter has pink streaks': ('making_food', 'Pink, orange or red streaks in'),
    'the sourdough is too sour': ('making_food', 'Sourdough too sour: use the st'),
    'the sourdough is gummy inside': ('making_food', 'Gummy sourdough: usually cut t'),
    'the loaf spread flat': ('making_food', 'A loaf that spread flat: overp'),
    'the crust is too hard': ('making_food', 'A crust too hard: baked too lo'),
    'the crust is too pale': ('making_food', "A pale crust: the oven's too c"),
    'the bread is dense': ('making_food', 'Dense bread, by the usual caus'),
    'the bread has big holes under the crust': ('making_food', 'A big hole under the crust (a '),
    'the dough is too sticky': ('making_food', 'Dough too sticky: knead a few '),
    "the dough won't rise": ('making_food', "Dough that won't rise: the yea"),
    'the bread tastes yeasty': ('making_food', 'A yeasty or beery taste: too m'),
    'the bread went moldy in two days': ('making_food', 'Moldy bread: throw out the who'),
    'the bottom of the bread burned': ('making_food', "Burned bottoms: the pan's too "),
    'the bread cracked on the side': ('making_food', 'A loaf that cracked on the sid'),
    'the biscuits came out flat': ('making_food', 'Flat biscuits: the butter got '),
    'the pie crust is tough': ('making_food', 'A tough pie crust comes from t'),
    'the pie crust shrank': ('making_food', 'A tough pie crust comes from t'),
    'the cookies spread too much': ('making_food', 'Cookies that spread: butter to'),
    'the cake sank in the middle': ('making_food', 'A cake that sinks: usually und'),
    'the cake is dry': ('making_food', 'A dry cake: overbaked (start c'),
    'the banana bread is raw in the middle': ('making_food', 'Gummy bread in the middle: und'),
    'the rolls are hard as rocks': ('making_food', 'Rolls hard as rocks: overbaked'),
    'the pizza dough keeps shrinking back': ('making_food', 'Dough that keeps shrinking bac'),
    'the tortillas are cracking': ('making_food', 'Cracking tortillas: for corn, '),
    'the bagels are wrinkly': ('making_food', 'Wrinkly bagels: they were over'),
    'the cinnamon rolls are dry': ('making_food', 'Dry cinnamon rolls: overbaked '),
}

# everyday sentences near the new routes, none a baking trouble
NEARBY = [
    'the red wire on the starter is loose',
    'the starter is clicking',
    'the soil has a hard crust',
    'the crust on the snow is hard',
    'the tortilla chips are stale',
    'the cake is in the oven',
    'the bread is in the freezer',
    'the pizza place is closed',
    'the rolls of paper are wet',
    'the dough is in the fridge',
    'the bottom of the pan is burned',
    'my skin is cracking',
    "the dog's paws are cracking",
    'the paint is cracking on the side',
    'the bagel shop is closed',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_baking_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_baking_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the red wire on the starter is loose", "the starter is clicking"])
def test_a_cars_starter_gets_no_sourdough_answer(said):
    assert not (kitchen_making.making_food(None, said) or "").startswith(("Pink, orange or red", "Liquid on top"))


def test_no_eighty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
