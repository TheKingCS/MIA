"""A fire cooking sweep (2026-12-12): forty questions on cooking over fire, coals and smoke through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer in core/kitchen_making.py's `FIRE` (rusty cast iron, soap
on cast iron, a Dutch oven over coals, a campfire and a cooking fire, wood for cooking, a wood cookstove, a pit or
earth oven, a reflector oven, a haybox cooker, bannock, hardtack, johnnycakes, plank fish, a spit, cowboy coffee,
foil packets, a smokehouse, cold and hot smoking, smoking woods, a steady smoker and a charcoal chimney), and that
charcoal and smoke answers name carbon monoxide.
How: `_own_tool_for` for the route, `making_food` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

ROUTED = {
    'how do I fix rusty cast iron?': 'Rusty cast iron: scrub the rus',
    'can I use soap on cast iron?': 'Soap on cast iron: yes, a litt',
    'how do I cook with a dutch oven over a fire?': 'A Dutch oven over coals: for b',
    'how many coals for a dutch oven?': 'A Dutch oven over coals: for b',
    'how do I bake bread in a dutch oven over coals?': 'A Dutch oven over coals: for b',
    'how do I cook over a campfire?': 'Cooking over a campfire: let i',
    'how do I build a cooking fire?': 'A cooking fire: on bare ground',
    'what wood is best for cooking?': 'Wood for cooking: dry hardwood',
    'how do I make a fire pit for cooking?': 'A cooking fire: on bare ground',
    'how do I cook on a wood cookstove?': 'Cooking on a wood cookstove: s',
    'how do I control the temperature of a wood cookstove?': 'Cooking on a wood cookstove: s',
    'how do I bake in a wood cookstove oven?': 'Cooking on a wood cookstove: s',
    'how do I build an earth oven?': 'A pit or earth oven (a pig in ',
    'how do I roast a pig in the ground?': 'A pit or earth oven (a pig in ',
    'how do I cook in a pit?': 'A pit or earth oven (a pig in ',
    'how do I make a reflector oven?': 'A reflector oven: a box of shi',
    'how do I make a haybox cooker?': 'A haybox (retained-heat) cooke',
    'what is a retained heat cooker?': 'A haybox (retained-heat) cooke',
    'how do I make bannock?': 'Bannock: 2 cups flour, 1 table',
    'how do I make hardtack?': 'Hardtack: 2 cups flour, 1/2 to',
    'how do I make johnnycakes?': 'Johnnycakes: 1 cup cornmeal, 1',
    'how do I cook fish on a plank?': 'Plank-cooking fish: soak an un',
    'how do I make a spit for roasting?': 'A spit for roasting: two forke',
    'how do I make coffee over a fire?': 'Cowboy coffee: bring water to ',
    'how do I cook in foil packets?': 'Foil packets: heavy-duty foil ',
    'how do I smoke meat in a smokehouse?': 'A smokehouse: a small wooden b',
    'how do I build a smokehouse?': 'A smokehouse: a small wooden b',
    'what is cold smoking vs hot smoking?': 'Cold smoking is smoke at under',
    'what wood chips for smoking?': 'Woods for smoking: hickory and',
    'how do I keep my smoker temperature steady?': 'Keeping a smoker steady: contr',
    'how do I use a charcoal chimney?': 'A charcoal chimney starter: fi',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_fire_cooking_question_reaches_its_own_answer(question):
    """Routed to making_food, and answered by its own FIRE row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert making_food(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I use a charcoal chimney?", "how do I build a smokehouse?",
                                      "how do I keep my smoker temperature steady?"])
def test_charcoal_and_smoke_answers_warn_of_carbon_monoxide(question):
    """Coals and smoke indoors kill quietly: those answers say so."""
    assert "carbon monoxide" in making_food(SimpleNamespace(), question)


def test_cooking_on_a_wood_cookstove_indoors_asks_for_a_co_alarm():
    """A cookstove burns indoors, so its answer asks for a CO alarm in the kitchen."""
    assert "CO alarm" in making_food(SimpleNamespace(), "how do I cook on a wood cookstove?")
