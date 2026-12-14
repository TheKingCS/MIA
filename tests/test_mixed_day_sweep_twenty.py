"""The twentieth mixed day sweep: 30 kitchen mishaps said as they are, each to its answer.

What it is: the tests for a twentieth mixed sweep (2026-12-14), in which 24 of 30 kitchen mishaps said as statements
("the gravy is lumpy", "the chocolate seized", "the beans are still hard") went to the model, ten of them with an
answer in core/kitchen_making.py that only a question reached.
What it does: checks each has a route to making_food and its answer: new COOKING rows (lumpy gravy, mushy rice, eggs
stuck to the pan, a grainy cheese sauce, seized chocolate, too spicy, beans still hard, a weeping meringue, a dry
roast, sticky dough, chicken skin that won't crisp, dry muffins, butter that won't cream); cookies spreading, a cake
sinking, a sauce too thin and pasta stuck together widened to the statement; lumpy gravy no longer gets the gravy
recipe; nearby kitchen sentences left alone.
How: `_own_tool_for` picks the tool and `making_food` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

# mishap -> the start of its answer, from the probe after the fix
ROUTED = {
    'my cookies spread too much': 'Cookies that spread: butter to',
    'the cake sank in the middle': 'A cake that sinks: usually und',
    'the pie crust is soggy': 'A soggy pie crust: blind bake ',
    'the gravy is lumpy': 'Lumpy gravy: whisk it hard off',
    'the rice is mushy': 'Mushy rice: too much water or ',
    'the steak is tough': 'Tough meat, by the cut: tender',
    'the sauce is too thin': 'Thickening soup or stew: a slu',
    'the eggs are stuck to the pan': 'Eggs sticking: the pan too hot',
    'the cheese sauce is grainy': 'A grainy cheese sauce: the hea',
    "the butter won't cream": "Butter that won't cream: it's ",
    'the chocolate seized': 'Seized chocolate (thick and gr',
    'the caramel crystallized': 'Caramel: sugar and a little wa',
    'the soup is too spicy': 'Too spicy: add more of everyth',
    'the beans are still hard': 'Beans still hard after cooking',
    'the meringue is weeping': 'A weeping meringue: beads of s',
    'the pancakes are flat': 'Fluffy pancakes: fresh baking ',
    'the roast is dry': 'A dry roast: slice it thin acr',
    'the dough is too sticky': 'Dough too sticky: knead a few ',
    'the cookies are hard as rocks': 'Hard cookies: overbaked (take ',
    "the chicken skin isn't crispy": "Chicken skin that won't crisp:",
    "the yogurt didn't set": 'Runny yogurt, the usual causes',
    'the muffins are dry': 'Dry muffins: overbaked or over',
    'the frosting is too runny': 'Runny frosting: too much liqui',
    'the pasta stuck together': 'Keeping pasta from sticking: p',
    'the cast iron is rusty': 'Rusty cast iron: scrub the rus',
}

# everyday kitchen sentences, none a mishap
NEARBY = ["the bread is in the oven", "the cookies are done", "the gravy is on the stove", "the rice is cooked",
          "the soup is ready", "the dough is rising", "the roast is in the slow cooker", "the pasta is for dinner",
          "my cake is in the fridge"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_mishap_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(SimpleNamespace(), said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_kitchen_sentences_are_not_mishaps(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)


def test_making_gravy_still_gets_the_recipe():
    assert making_food(SimpleNamespace(), "how do I make gravy from drippings?").startswith("Gravy from drippings")


def test_no_twentieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in making_food(SimpleNamespace(), said)
