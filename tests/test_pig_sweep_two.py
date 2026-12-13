"""The pig sweep: everyday pig questions answered in code.

What it is: the tests for a pig sweep (2026-12-13), in which 16 of 40 everyday pig questions went to the model,
a pig's shot got the cow, goat and sheep answer, and "how many pigs" got the costs overview.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`PIGS_TWO`,
checked after `GOATS_TWO`, and older rows widened for moving a pig and its butcher weight), that a pig's shot goes
in the neck and never the ham, that the cattle shot answer no longer takes pigs, that a pig's sense of smell isn't
taken for keeping smell down, and that the feeding answer warns about meat scraps.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what can pigs not eat?': "What pigs shouldn't eat: meat, ",
    'what weight do you butcher a pig at?': 'A pig takes about 6 months from',
    'how do I train pigs to an electric fence?': 'Training pigs to an electric fe',
    'do pigs need a wallow?': "A wallow: pigs can't sweat, so ",
    'how do I castrate a piglet?': 'Castrating is best done young, ',
    'do piglets need iron shots?': 'Iron for piglets: piglets raise',
    'should I raise pigs on pasture?': 'Pigs on pasture: yes, they do w',
    'how do I move a pig?': "Moving pigs: they're hard to pu",
    'how do I load a pig into a trailer?': 'Loading a pig into a trailer: f',
    'what shelter do pigs need?': 'Shelter for pigs: a dry, draft-',
    'how do I keep pig smell down?': 'Keeping pig smell down: give th',
    'can pigs live with chickens?': "Pigs and chickens together: it'",
    'what is a feeder pig?': 'A feeder pig is a young pig, we',
    'what are signs of heat stress in pigs?': 'Heat stress in pigs: fast, open',
    'can pigs eat grass?': 'Pigs and grass: yes, they graze',
    'what do I do with pig manure?': 'Pig manure: compost it before i',
    'how many pigs should I raise?': 'How many pigs to raise: two at ',
    'how do I give a pig a shot?': 'Giving a pig a shot: read the l',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_pig_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got loosely, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


def test_a_pigs_shot_goes_in_the_neck_never_the_ham():
    """A shot in the ham scars the meat, so the pig answer names the neck behind the ear."""
    answer = animal_facts.say(SimpleNamespace(), "how do I give a pig a shot?")
    assert "behind and below the ear, never the ham" in answer


def test_the_cattle_shot_answer_still_takes_cows_and_goats():
    """Taking pigs out of the older shot row left it with its own animals."""
    assert animal_facts.say(SimpleNamespace(), "how do I give a goat a shot?").startswith("Giving a shot to a cow")


def test_a_pigs_sense_of_smell_is_not_keeping_smell_down():
    """The smell row needs a keep, reduce or stop word, so a question about a pig's nose isn't the pen's odor."""
    answer = animal_facts.say(SimpleNamespace(), "how good is a pig's sense of smell?")
    assert not answer.startswith("Keeping pig smell down")


def test_what_pigs_cannot_eat_warns_about_meat_scraps():
    """Feeding meat spreads swine diseases and is against the law in many places, so the answer says so first."""
    answer = animal_facts.say(SimpleNamespace(), "what can pigs not eat?")
    assert answer.startswith("What pigs shouldn't eat: meat, or food that touched meat")
