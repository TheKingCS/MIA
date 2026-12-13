"""A second baking sweep (2026-12-13): forty everyday baking questions through whole turns; thirty-one had gone to the model.

What it does: checks the troubles and techniques now reach their own answers in core/kitchen_making.py's `BAKING`
(flat, hard and chewy cookies, a dry or sticking cake, runny frosting, a soggy crust, fluffy pancakes, dense muffins,
fudgy brownies, softening butter, measuring flour, soda against powder, a cracked cheesecake, whipped cream, melting
chocolate, caramel, how long cookies keep), and that whole recipes ("how do I make a cheesecake?") are still left to
the model, as the first baking sweep decided; that spreading cookies keep the first sweep's answer.
How: `_own_tool_for` for the route, `making_food` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

ROUTED = {
    'why are my cookies flat?': 'Flat cookies: butter too soft o',
    'why are my cookies hard?': 'Hard cookies: overbaked (take t',
    'how do I make chewy cookies?': 'Chewy cookies: more brown sugar',
    'why is my cake dry?': 'A dry cake: overbaked (start ch',
    'how do I keep a cake from sticking to the pan?': 'Keeping a cake from sticking: g',
    'why is my frosting runny?': 'Runny frosting: too much liquid',
    'how do I keep my pie crust from getting soggy?': 'A soggy pie crust: blind bake i',
    'how do I make pancakes fluffy?': 'Fluffy pancakes: fresh baking p',
    'why are my muffins dense?': 'Dense muffins: overmixed batter',
    'how do I make brownies fudgy?': 'Fudgy brownies: more fat and ch',
    'how do I soften butter quickly?': 'Softening butter fast: cut it i',
    'how do I measure flour correctly?': 'Measuring flour: weigh it (all-',
    'what is the difference between baking soda and baking powder?': 'Baking soda and baking powder: ',
    'why did my cheesecake crack?': 'A cracked cheesecake: overbaked',
    'how do I make whipped cream?': 'Whipped cream: cold heavy cream',
    'how do I melt chocolate?': 'Melting chocolate: chopped smal',
    'how do I make caramel?': 'Caramel: sugar and a little wat',
    'how long do cookies last?': 'How long cookies keep: most, in',
}

RECIPES = (
    'how do I make frosting?',
    'how do I make buttercream?',
    'how do I make a pie crust?',
    'how do I make an apple pie?',
    'how do I make pumpkin pie?',
    'how do I make biscuits?',
    'how do I make muffins?',
    'how do I make banana bread?',
    'how do I make cinnamon rolls?',
    'how do I make a cheesecake?',
    'how do I make a cobbler?',
    'how do I make scones?',
    'how do I make gluten free bread?',
)


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_baking_trouble_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert (making_food(None, question) or "").startswith(ROUTED[question])


@pytest.mark.parametrize("question", RECIPES)
def test_a_whole_recipe_is_still_the_models(question):
    assert making_food(None, question) is None


def test_caramel_says_its_burn():
    assert "burns badly" in making_food(None, "how do I make caramel?")
