"""A horse sweep (2026-12-12): forty horse-keeping questions through whole turns; thirty-five had gone to the model.

What it does: checks each now reaches its own answer in core/animal_facts.py's `HORSES` (the yearly cost, picking out
hooves, thrush, colic, worming, vaccines, floating and aging by teeth, laminitis, grass clippings, poisonous plants,
a shelter, a stall and mucking it, bedding, catching, leading, tying, grooming, saddling and bridling, vital signs,
body condition, sharing pasture with cattle, a new horse, trailer loading, Coggins, strangles), and that the older
blanket and fence rows still answer; that colic and laminitis say call the vet now, and the cost names US figures.
How: `_own_tool_for` for the route, `stock_answer` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import stock_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    'how much does it cost to keep a horse?': 'Keeping a horse, a yea',
    "how do I pick out a horse's hooves?": 'Picking out hooves',
    'what is thrush in horses?': 'Thrush is a bacterial infectio',
    'what are signs of colic in a horse?': 'Colic (belly pain) is an emerg',
    'what do I do if my horse has colic?': 'Colic (belly pain) is an emerg',
    'how often should I deworm a horse?': 'Deworming horses',
    'what vaccines does a horse need?': 'Horse vaccines',
    'how often do horses need their teeth floated?': 'Floating teeth (filing',
    "how do I tell a horse's age by its teeth?": 'Aging a horse by its teeth (ro',
    'what is laminitis?': 'Laminitis (founder) is',
    'what is founder in horses?': 'Laminitis (founder) is',
    'can horses eat grass clippings?': 'Never feed horses grass clippi',
    'what plants are poisonous to horses?': 'Plants poisonous to horses',
    'how do I build a horse shelter?': 'A horse shelter',
    'how big should a horse stall be?': 'A horse stall',
    'how do I clean a horse stall?': 'Mucking a stall',
    'what bedding is best for horses?': 'Horse bedding',
    "how do I catch a horse that won't be caught?": "A horse that won't be caught",
    'how do I teach a horse to lead?': 'Teaching a horse to lead',
    'how do I tie a horse safely?': 'Tying a horse safely',
    'how do I groom a horse?': 'Grooming a horse',
    'how do I saddle a horse?': 'Saddling a horse',
    'how do I bridle a horse?': 'Bridling a horse',
    "how do I check a horse's vital signs?": "A horse's vital signs, at rest",
    'how do I tell if a horse is underweight?': "A horse's body conditi",
    'what is a body condition score for horses?': "A horse's body conditi",
    'can horses and cattle share a pasture?': 'Horses and cattle can ',
    'how do I introduce a new horse to the herd?': 'Introducing a new horse',
    'how do I load a horse into a trailer?': 'Loading a horse into a trailer',
    'what is a coggins test?': 'A Coggins test is a bl',
    'what is strangles?': 'Strangles is a contagi',
    'does my horse need a blanket?': 'Horse blankets',
    'what is the best fence for horses?': 'Fencing for horses',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_horse_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert stock_answer(said).startswith(ROUTED[said])


def test_colic_and_founder_say_call_the_vet_now_and_the_cost_names_us_figures():
    assert "Call your vet now" in stock_answer("what do I do if my horse has colic?")
    assert "Call your vet now" in stock_answer("what is laminitis?")
    cost = stock_answer("how much does it cost to keep a horse?")
    assert "typical US figures" in cost and "$" not in cost.replace("US$", "")
