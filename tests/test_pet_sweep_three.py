"""The third pet sweep: everyday dog and cat questions answered in code.

What it is: the tests for the third pet sweep (2026-12-13), in which 14 of 40 everyday dog and cat questions went to
the model and "how much should I feed my cat?" got the dog's feeding answer.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded
(`PETS_THREE`, and the cat's own feeding row), and that the older litter box and new-cat rows still answer their own
questions.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how much should I feed my cat?': 'Feeding a cat: adults do well o',
    'how do I get my dog to stop pulling on the leash?': 'Leash pulling: stop the moment ',
    'how do I stop my dog from barking?': 'Barking: find why first: boredo',
    'how do I stop my puppy from biting?': 'Puppy biting: normal, and they ',
    'how do I teach my dog to sit?': 'Teaching sit: hold a treat at i',
    'how do I introduce a new cat to my dog?': 'A cat meeting a dog: keep them ',
    'how do I get my cat to use the litter box?': 'A cat not using the litter box:',
    'why does my cat scratch the furniture?': "Why cats scratch: it's natural ",
    'how do I check my dog for ticks?': 'Checking a dog for ticks: after',
    'can dogs eat peanut butter?': 'Peanut butter for dogs: yes, pl',
    'how often should my dog go to the vet?': 'Vet visits: puppies and kittens',
    'why is my dog scooting?': 'A dog scooting: usually full an',
    'how do I get rid of dog smell in the house?': 'Dog smell in the house: wash it',
    'how do I keep my cat entertained?': 'Keeping a cat entertained: two ',
    'how long can I leave my dog alone?': 'Leaving a dog alone: an adult d',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_pet_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrong, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question, start", [
    ("how often should I change the litter box?", "The litter box: scoop"),
    ("how do I introduce a new cat?", "Introducing a new cat"),
    ("how do I introduce two cats?", "Introducing a new cat"),
    ("how much should I feed my dog?", "Feeding a dog"),
    ("how much should I feed my puppy?", "Feeding a puppy"),
])
def test_older_pet_rows_still_answer_their_own_questions(question, start):
    """Narrowing the older rows left their own questions with them."""
    assert animal_facts.say(SimpleNamespace(), question).startswith(start)


def test_peanut_butter_always_warns_about_xylitol():
    """Xylitol in some peanut butters can kill a dog, so the yes always carries the warning."""
    assert "xylitol" in animal_facts.say(SimpleNamespace(), "can dogs eat peanut butter?")


def test_a_cat_missing_the_box_puts_a_blocked_male_first():
    """A male cat straining to pee can be an emergency, so the litter answer starts with illness."""
    assert "rule out illness first" in animal_facts.say(SimpleNamespace(), "how do I get my cat to use the litter box?")
