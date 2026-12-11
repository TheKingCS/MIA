"""A baking sweep (2026-12-11): forty baking questions through whole turns; thirty-three had gone to the model.

What it does: checks the nineteen troubleshooting and technique questions now reach core/kitchen_making.py with their
own answer (bread that didn't rise, done, kneading, by hand, flat biscuits, a tough pie crust, blind baking, a sunken
cake, a done cake, egg substitutes, bread flour, storing bread, freezing dough, rising in a cold house, high altitude,
chewy cookies, spreading cookies, hard brown sugar, grinding flour), and that a whole recipe ("how do I make
biscuits") stays the model's, which has his own recipes. How: `_own_tool_for` for the route, `making_food` for the
answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

ROUTED = {
    "why didn't my bread rise?": "Bread that didn't",
    "how do I know when bread is done?": "Bread is done",
    "how long should I knead bread?": "Kneading: about 10",
    "how do I make bread without a mixer?": "Bread by hand:",
    "why are my biscuits flat?": "Flat biscuits: the",
    "why is my pie crust tough?": "A tough pie",
    "how do I blind bake a pie crust?": "Blind baking: roll",
    "why did my cake sink in the middle?": "A cake that",
    "how do I know when a cake is done?": "A cake is",
    "how do I substitute eggs in baking?": "Egg substitutes, each",
    "how do I make bread flour from all purpose?": "Bread flour from",
    "how do I store bread so it doesn't mold?": "Storing bread: at",
    "how do I freeze bread dough?": "Freezing bread dough:",
    "how do I proof bread in a cold house?": "Rising dough in",
    "how do I bake at high altitude?": "Baking above about",
    "how do I make cookies chewy?": "Chewy cookies: more",
    "why are my cookies spreading?": "Cookies that spread:",
    "how do I soften brown sugar?": "Softening brown sugar:",
    "how do I grind my own flour?": "Grinding flour: a"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_baking_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


def test_a_whole_recipe_stays_the_models():
    for said in ("how do I make biscuits?", "how do I make pie crust?", "how do I make banana bread?", "how do I make bagels?"):
        assert _own_tool_for(SimpleNamespace(), said) is None, said
