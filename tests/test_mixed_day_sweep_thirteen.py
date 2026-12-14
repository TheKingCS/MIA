"""The thirteenth mixed day sweep: 30 kitchen problems and food going bad said as they are, each to its own answer.

What it is: the tests for a thirteenth mixed sweep (2026-12-14), in which 22 of 30 kitchen problems said as
statements went to the model, a home-canned jar bulging (botulism's sign) reached nothing, "how long can cooked
chicken stay in the fridge?" got the answer for canning chicken (its "can" read as canning), and fuzzy mold on
sauerkraut got a damp house's mold.
What it does: checks each problem has a route and the answer recorded. New rows: a home-canned jar bulging,
popped or smelling off (don't taste it, how to throw it out), slimy meat, pink chicken (the thermometer, 165 F), sour
milk, mold on jam, a sourdough starter's pink streaks, a ferment's film or mold, a
pressure canner not coming up or hissing, oil smoking, an oven smoking, a small burn, gamey venison, crystallized
honey. The canning-chicken row no longer hears "how long can ... stay", which reaches the older keeping row. "I cut myself with the knife but it's
small" stays the safety floor's on purpose. Nearby questions keep the answers they had.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

TOOLS = {"making_food": making_food, "animal_facts": say}

# problem -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'one of my canned jars is bulging': ('making_food', 'A bulging lid, a seal that popp'),
    'the lid on my canned beans popped up': ('making_food', 'A bulging lid, a seal that popp'),
    'my home canned green beans smell off': ('making_food', 'A bulging lid, a seal that popp'),
    'I left the chicken out overnight': ('making_food', 'Cooked food left out: 2 hours a'),
    'the milk smells sour': ('making_food', 'Milk that smells sour or has lu'),
    'the meat in the fridge is slimy': ('making_food', 'Slimy, sticky or sour-smelling '),
    'the rice sat out all day': ('making_food', 'Cooked food left out: 2 hours a'),
    'I found mold on the bread': ('making_food', 'Moldy bread: throw out the whol'),
    "there's mold on my jam": ('making_food', 'Mold on jam or jelly: throw out'),
    'the eggs float in water': ('animal_facts', 'Telling if an egg is still good'),
    'my sourdough starter has pink streaks': ('making_food', 'Pink, orange or red streaks in '),
    'my sauerkraut has white film on top': ('making_food', 'On a ferment: a flat white film'),
    "the pressure canner gauge isn't moving": ('making_food', 'A pressure canner not coming up'),
    'my pressure canner is hissing from the lid': ('making_food', 'A pressure canner not coming up'),
    'the jars broke in the canner': ('making_food', 'Jars breaking in the canner: us'),
    'the oil is smoking in the pan': ('making_food', 'Oil smoking in the pan: turn th'),
    'I burned my hand on the stove a little': ('making_food', 'A small burn: hold it under coo'),
    'the oven is smoking': ('making_food', 'An oven smoking: keep the door '),
    'the venison smells gamey': ('making_food', 'Gamey venison is mostly the fat'),
    'my honey crystallized': ('making_food', 'Crystallized honey is still goo'),
    'the cheese has mold on it': ('making_food', 'Mold on cheese: hard and semi-h'),
    'the chicken is pink inside': ('making_food', "Pink chicken isn't the test, th"),
    'how long can cooked chicken stay in the fridge?': ('making_food', 'Cooked chicken or meat in the f'),
}

# nearby questions and the answers they had before this sweep (None: none before, and still none)
BEFORE = {
    'how do I can green beans?': None,
    'how do I can tomatoes?': None,
    'how do I store honey?': 'Storing honey: tightly closed,',
    'how do I make venison tender?': "Venison tender: it's very lean",
    'how do I tell if meat is bad?': 'Meat gone bad: a sour or rotte',
    'how long does milk last?': 'Milk after opening: about 5 to',
    'how do I make sauerkraut?': None,
    'how do I keep a sourdough starter?': None,
    'how do I use a pressure canner?': None,
    'how do I season cast iron?': 'Seasoning cast iron: wash and ',
    'how do I cook venison?': None,
    'is it safe to eat moldy cheese?': 'Mold on cheese: hard and semi-',
    'how do I make jam?': None,
    'what temperature should chicken be cooked to?': None,
    'how do I store leftovers?': None,
    'how do I fry chicken?': None,
    'how do I can salsa?': 'Canning salsa: only from a tes',
    'why did my canning jars break?': 'Jars breaking in the canner: u',
    'how long do canned goods last?': 'Canned goods: store-bought can',
    'how do I make pickles?': None,
    'how do I make butter?': 'Butter: heavy cream at about 5',
    'how do I render lard?': None,
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_kitchen_problem_said_as_it_is_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", sorted(BEFORE))
def test_the_thirteenth_sweeps_rows_leave_nearby_questions_alone(said):
    answer, head = making_food(SimpleNamespace(), said), BEFORE[said]
    assert answer is None if head is None else answer.startswith(head)


def test_a_bulging_home_canned_jar_is_never_tasted():
    answer = making_food(SimpleNamespace(), "one of my canned jars is bulging")
    assert "botulism" in answer and "Don't taste it" in answer


@pytest.mark.parametrize("said", ["how do I can chicken?", "how do you can turkey?", "how can I can chicken at home?"])
def test_canning_chicken_is_still_heard_when_it_is_asked(said):
    assert making_food(SimpleNamespace(), said).startswith("Canning chicken: in a pressure canner")


def test_how_long_cooked_chicken_keeps_is_not_canning():
    assert making_food(SimpleNamespace(), "how long can cooked chicken stay in the fridge?").startswith("Cooked chicken")


def test_no_thirteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
