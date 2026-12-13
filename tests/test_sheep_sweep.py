"""The sheep sweep: everyday sheep questions answered in code.

What it is: the tests for a sheep sweep (2026-12-13), in which 25 of 40 everyday sheep questions went to the model
and a sheep's hooves got the goats' answer.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (animal_facts'
`SHEEP_TWO`, checked just before `CATTLE_TWO`, and the older fencing and wool rows), that sheep are warned off goat feed for copper, that a hay question
keeps the hay sums instead of the winter row, and that goats never get the sheep's hoof answer.
How: `_own_tool_for` picks the tool and `animal_facts.stock_answer` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what do sheep eat?': 'What sheep eat: grass and other',
    'when should I shear my sheep?': 'Shearing sheep: once a year, in',
    "what's the best sheep breed for meat?": 'Meat sheep breeds: Suffolk and ',
    'what are hair sheep?': 'Hair sheep grow hair instead of',
    'how do I know my ewe is about to lamb?': 'Signs a ewe is close to lambing',
    'what do I do if a lamb is rejected?': 'A rejected lamb: first make sur',
    'how much milk replacer does a bottle lamb need?': 'Feeding a bottle lamb: colostru',
    'when do I dock lamb tails?': "Docking lambs' tails: in the fi",
    'can sheep eat goat feed?': 'Goat feed for sheep: often no: ',
    'why is copper bad for sheep?': 'Copper and sheep: sheep store c',
    'what minerals do sheep need?': 'Minerals for sheep: a loose min',
    'what is foot rot in sheep?': 'Foot rot in sheep: a contagious',
    'how do I treat foot rot?': 'Treating foot rot: pull the lam',
    "what does a sheep's normal temperature run?": "A sheep's normal temperature is",
    'do I need a guardian dog for sheep?': 'A guardian for sheep: not requi',
    'what fence works for sheep?': 'Fencing for sheep: woven wire a',
    'can sheep and goats live together?': 'Sheep and goats together: yes, ',
    'can sheep be kept alone?': 'A sheep alone: no: sheep are fl',
    'how do I catch a sheep?': 'Catching a sheep: move the floc',
    'what age to butcher a lamb?': 'Butchering a lamb: usually at 6',
    'what do I do with the wool?': 'Raw wool: first skirt it: sprea',
    'how do I flush ewes before breeding?': 'Flushing ewes: better feed for ',
    'when do I put the ram in?': 'When to put the ram in: count b',
    'how many ewes per ram?': 'Ewes to a ram: a mature ram cov',
    'do sheep need shelter in winter?': 'Sheep in winter: wool sheep han',
    'how do I trim sheep hooves?': 'Trimming sheep hooves: check th',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_sheep_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.stock_answer(question).startswith(ROUTED[question])


def test_sheep_are_warned_off_goat_feed_for_copper():
    """Goat feed often carries added copper, which poisons sheep, so the answer says no and why."""
    answer = animal_facts.stock_answer("can sheep eat goat feed?")
    assert answer.startswith("Goat feed for sheep: often no") and "copper" in answer


def test_a_hay_question_about_sheep_in_winter_skips_the_winter_row():
    """How much hay a sheep needs in winter is the hay sums' question, never the shelter answer."""
    assert not str(animal_facts.stock_answer("how much hay does a sheep need in winter?")).startswith("Sheep in winter")


def test_goats_never_get_the_sheep_hoof_answer():
    """The sheep hoof row names sheep, so a goat's hooves never get the sheep's answer."""
    assert not str(animal_facts.stock_answer("how do I trim goat hooves?")).startswith("Trimming sheep")
