"""The thirty-third mixed day sweep: 30 everyday cooking troubles said as they are, each to its answer.

What it is: the tests for a thirty-third mixed sweep (2026-12-14), in which 13 of 30 kitchen troubles said as
statements ("the rice is crunchy", "the sauce broke", "the mashed potatoes are gluey") went to the model, four of
them with an answer in core/kitchen_making.py that no route reached (and gluey potatoes there got a recipe).
What it does: checks each has a route and its answer: new COOKING rows (crunchy rice, dry chicken or pork, rubbery
eggs, a broken sauce, soggy fries, undercooked meat with its safe temperatures, gluey potatoes, a bland stew, a
curdled custard); and that everyday kitchen sentences, a hen's or a person's ("my chickens are dry", "my skin is
dry"), aren't routed.
How: `_own_tool_for` picks the tool and making_food is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its answer, from the probe after the fix
ROUTED = {
    'the soup is too salty': 'Too much salt: add more of eve',
    'the rice is crunchy': 'Crunchy rice: the water ran ou',
    'my cookies spread flat': 'Flat cookies: butter too soft ',
    'the chicken is dry': 'Dry chicken or pork: it was co',
    'the pasta is sticky': 'Keeping pasta from sticking: p',
    'the eggs are rubbery': 'Rubbery eggs: too much heat fo',
    'the sauce broke': 'A broken sauce: start over in ',
    'the fries are soggy': 'Soggy fries: soak cut potatoes',
    'the roast is undercooked': 'Undercooked meat: put it back ',
    'the mashed potatoes are gluey': 'Gluey mashed potatoes: overwor',
    'the stew is bland': 'A bland stew: salt first, a pi',
    'the custard curdled': 'A curdled custard: get it off ',
    'the frosting is runny': 'Runny frosting: too much liqui',
}

# everyday sentences near the new routes, none a cooking trouble
NEARBY = ["the soup is ready", "the rice is done", "my cookies are delicious", "the chicken is in the oven",
          "the pasta is boiling", "the eggs are fresh", "my chickens are dry", "the sauce is good", "the fries are hot",
          "the roast is resting", "the stew is perfect", "the custard is set", "my skin is dry"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_cooking_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert kitchen_making.making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_cooking_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)


def test_undercooked_meat_gives_the_safe_temperatures():
    answer = kitchen_making.making_food(None, "the roast is undercooked")
    assert "165 F" in answer and "145 F" in answer


def test_no_thirty_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in kitchen_making.making_food(None, said)
