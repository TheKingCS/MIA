"""The egg sweep: eggs from the coop to the kitchen answered in code.

What it is: the tests for an egg sweep (2026-12-13), in which 11 of 30 everyday questions about eggs went to the
model.
What it does: checks each question kitchen_making or animal_facts answers has a route to it and the answer recorded
(kitchen_making's `EGGS`, checked first: peeling, freezing, drying, keeping and duck eggs; animal_facts' `HENS` rows on
yolks and fertile eggs, and its washing and freshness answers), and that drying raw eggs at home is never advised.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

TOOLS = {"making_food": making_food, "animal_facts": animal_facts.say}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'should I wash fresh eggs?': ('animal_facts', 'Fresh eggs: unwashed, they keep'),
    'do farm eggs need to be refrigerated?': ('making_food', 'Refrigerating eggs: store-bough'),
    'how do I tell if an egg is bad?': ('animal_facts', 'Telling if an egg is still good'),
    'how do I do the float test for eggs?': ('animal_facts', 'Telling if an egg is still good'),
    'how do I water glass eggs?': ('making_food', 'Water glassing eggs (an old met'),
    'how do I freeze eggs?': ('making_food', 'Freezing eggs: out of the shell'),
    'why are my hard boiled eggs hard to peel?': ('making_food', 'Fresh eggs peel hard because th'),
    'how do I hard boil fresh eggs so they peel?': ('making_food', 'Fresh eggs peel hard because th'),
    'how do I poach an egg?': ('making_food', 'Poaching an egg: a pan of water'),
    'how do I make scrambled eggs fluffy?': ('making_food', 'Fluffy scrambled eggs: whisk th'),
    'how do I dehydrate eggs?': ('making_food', 'Drying eggs at home: the USDA d'),
    'how do I clean dirty eggs?': ('animal_facts', 'Fresh eggs: unwashed, they keep'),
    'why are there blood spots in my eggs?': ('animal_facts', 'Blood spots inside an egg: a ti'),
    'why are my egg yolks pale?': ('animal_facts', "Yolk color is the hen's diet: g"),
    'why are my eggshells thin?': ('animal_facts', 'Thin or soft shells: usually no'),
    'is it safe to eat a fertilized egg?': ('animal_facts', 'Fertile eggs are safe to eat an'),
    'how do I candle eggs?': ('animal_facts', 'Candling eggs: in a dark room, '),
    'why do my eggs have double yolks?': ('animal_facts', 'Double yolks: two yolks release'),
    'why are my chickens eating their eggs?': ('animal_facts', 'Hens eating eggs usually starts'),
    'how do I store eggs for a long time?': ('making_food', 'Keeping eggs a long time: unwas'),
    'what can I make with duck eggs?': ('making_food', 'Duck eggs: bigger (about 70 g a'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_egg_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_drying_raw_eggs_at_home_is_never_advised():
    said = making_food(SimpleNamespace(), "how do I dehydrate eggs?")
    assert "doesn't recommend drying raw eggs" in said and "cook them first" in said


def test_hens_laying_and_eggs_in_the_coop_stay_off_the_keeping_row():
    for said in ("how do I keep my hens laying eggs in winter?", "how do I keep eggs from freezing in the coop in winter?"):
        assert not (making_food(SimpleNamespace(), said) or "").startswith("Keeping eggs a long time")
