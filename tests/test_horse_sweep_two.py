"""The second horse sweep: everyday horse questions answered in code.

What it is: the tests for a second horse sweep (2026-12-13), in which 16 of 40 everyday horse questions went to the
model.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (animal_facts'
`HORSES_TWO`, checked just after `HORSES`, the clippings row widened to lawn clippings, and older horse rows), that
barbed wire is a plain no for horses, that colic still says to call the vet now, and that a cow's fence keeps its own
answer.
How: `_own_tool_for` picks the tool and `animal_facts.stock_answer` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    "how often should a farrier trim my horse's hooves?": "A horse's hooves are trimmed ev",
    'does my horse need shoes?': 'Shoes for a horse: many do fine',
    'what is colic?': 'Colic (belly pain) is an emerge',
    "what's a horse's normal heart rate?": "A horse's vital signs, at rest:",
    'do horses need salt?': 'Salt for horses: yes, always: a',
    'can a horse live alone?': "A horse alone: it can, but it's",
    'is barbed wire safe for horses?': "Barbed wire and horses: no: it'",
    'how do I know if my horse is too thin?': "A horse's body condition (the H",
    'can horses eat lawn clippings?': 'Never feed horses grass clippin',
    "how do I clean a horse's sheath?": "Cleaning a gelding's sheath: on",
    'how do I lead a horse?': 'Leading a horse: walk at its le',
    'what is a quick release knot?': 'A quick-release knot holds unde',
    'how often should I groom my horse?': 'Grooming a horse: a curry comb ',
    'how do I put on a halter?': 'Putting on a halter: stand at t',
    "what's the best horse for a beginner?": 'A horse for a beginner: an olde',
    'what is rain rot?': 'Rain rot is a bacterial skin in',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_horse_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.stock_answer(question).startswith(ROUTED[question])


def test_barbed_wire_is_a_plain_no_for_horses():
    """Barbed wire tears horses badly, so the answer starts with no."""
    assert animal_facts.stock_answer("is barbed wire safe for horses?").startswith("Barbed wire and horses: no")


def test_colic_still_says_to_call_the_vet_now():
    """Colic is an emergency, however it's asked."""
    assert "Call your vet now" in animal_facts.stock_answer("what is colic?")


def test_a_cow_fence_keeps_its_own_answer():
    """The horse rows name a horse, so fencing for cattle never gets a horse's answer."""
    assert animal_facts.stock_answer("what fence keeps cows in?").startswith("Fencing for cattle")
