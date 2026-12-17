"""The hundred-and-twenty-fifth mixed day sweep: everyday cooking, said as it is.

What it is: the tests for a hundred-and-twenty-fifth mixed sweep (2026-12-17), in which 14 of 30 kitchen sentences
went to the model: "the rice came out mushy", "my steak is always tough", "I burned the beans", "the eggs stick to the
pan", "I don't know what to cook tonight" and others.
What it does: checks that each kitchen trouble said as a statement reaches core/kitchen_making's answer (a new
`COOKING_TWO` table: a scorched pot, dry meat, boiled eggs' time, mushy pasta, patties that fall apart), that "I don't
know what to cook tonight" and "what's a quick lunch" reach the recipe suggestions, and that nearby sentences (a live
chicken, a dry pasture, a bread truck, a pie chart) don't.
How: `_own_tool_for` picks the tool and making_food is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the rice came out mushy': 'Mushy rice: too much water or ',
    'my steak is always tough': 'Tough meat, by the cut: tender',
    'the cookies spread too flat': 'Flat cookies: butter too soft ',
    'how long do hard boiled eggs take': 'Boiled eggs: put them in a pot',
    'how do I keep the cast iron from rusting': 'Rusty cast iron: scrub the rus',
    'the eggs stick to the pan': 'Eggs sticking: the pan too hot',
    'how long does cooked chicken keep in the fridge': 'Cooked chicken or meat in the ',
    'I burned the beans': "A scorched pot: don't stir it ",
    "I'm out of buttermilk": 'Buttermilk substitute: 1 table',
    'the meat is too dry': 'Dry meat: slice it thin across',
    'the pasta is mushy': 'Mushy pasta: it cooked too lon',
    'the burgers fell apart': 'Patties that fall apart: too l',
}

# nearby sentences, none of them the kitchen's
NEARBY = [
    "the chicken is dry and has no feathers",
    "the pasture is dry",
    "the bread truck is stuck",
    "my pie chart is flat",
    "the dog burned his paw",
    "the beef cattle are thin",
    "how long does the truck keep running",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_kitchen_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)


@pytest.mark.parametrize("said", ["I don't know what to cook tonight", "what's a quick lunch",
                                  "I don't know what to make for dinner"])
def test_not_knowing_what_to_cook_gets_her_recipe_ideas(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("suggest_recipes", False)


def test_a_scorched_pot_says_not_to_scrape_the_bottom():
    assert "don't scrape the bottom" in making_food(None, "I burned the beans")


def test_no_hundred_and_twenty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in making_food(None, said)
