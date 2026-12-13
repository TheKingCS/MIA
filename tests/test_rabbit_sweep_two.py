"""The second rabbit sweep: everyday rabbit questions answered in code.

What it is: the tests for a rabbit sweep (2026-12-13), in which 16 of 40 everyday rabbit questions went to the
model, "make a nest box for rabbits" got the hens' nest box lesson, and "when do baby rabbits open their eyes?" got
the gestation answer.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded
(`RABBITS_TWO`, checked just before `RABBITS`, and older rows), that the hens' lesson still answers a chicken's space
and nesting boxes (the exclusion names a doe, never the verb "does"), that flystrike is an emergency, and that a
rabbit is never lifted by its ears.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts, lesson_answer
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what vegetables can rabbits eat?': 'Greens for rabbits: about a pac',
    'what can rabbits not eat?': "What rabbits shouldn't eat: ice",
    'how much pellet food should I give my rabbit?': 'Pellets for a rabbit: for a pet',
    'should I keep rabbits in a hutch or colony?': 'A rabbit colony is rabbits rais',
    'can rabbits live outside in winter?': 'Rabbits handle cold far better ',
    'when can I breed my rabbit again?': 'Rebreeding a rabbit: on a homes',
    'what breed of rabbit is best for meat?': 'Meat rabbit breeds: New Zealand',
    'how long does it take to raise meat rabbits?': 'Raising meat rabbits: about 31 ',
    'how do I treat ear mites in rabbits?': 'Ear mites in rabbits: brown cru',
    'what is wry neck in rabbits?': 'Wry neck (head tilt) in rabbits',
    'why does my rabbit have a wet bottom?': "A rabbit's wet or dirty bottom:",
    'how do I keep flies off my rabbits?': 'Keeping flies off rabbits: flys',
    'how do I clean a rabbit hutch?': 'Cleaning a rabbit hutch: daily,',
    'can rabbits live with chickens?': 'Rabbits and chickens together: ',
    'how do I handle a rabbit?': 'Handling a rabbit: one hand und',
    'why is my rabbit losing fur?': 'A rabbit losing fur: molting (i',
    'how do I make a nest box for rabbits?': 'A nest box for a rabbit: a wood',
    'when do baby rabbits open their eyes?': 'Kits open their eyes at about 1',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_rabbit_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrong, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how much space does a chicken need?", "how many nesting boxes do I need?"])
def test_the_hens_lesson_keeps_its_own_questions(question):
    """The rabbit exclusion names a doe, not the verb "does", so the hens' space lesson still answers these."""
    assert lesson_answer.find(question) == ("chickens", "space")


def test_flystrike_is_an_emergency():
    """Maggots on a rabbit can kill in a day, so the answer sends the person to a vet now."""
    assert "Any maggot is an emergency: a vet now" in animal_facts.say(SimpleNamespace(), "how do I keep flies off my rabbits?")


def test_a_rabbit_is_never_lifted_by_its_ears():
    """A rabbit's back breaks if it kicks unsupported, so the answer supports the back legs and never the ears."""
    answer = animal_facts.say(SimpleNamespace(), "how do I handle a rabbit?")
    assert "Never lift by the ears" in answer
