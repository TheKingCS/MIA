"""The third goat sweep: everyday goat questions answered in code.

What it is: the tests for a third goat sweep (2026-12-13), in which 11 of 30 everyday goat questions went to the
model, a goat's grass clippings got the horses' answer and chicken feed for goats the flock's "no flock yet".
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (animal_facts'
`GOATS_THREE`, checked just after `PREDATORS`, and the older lone goat and dairy rows), that a horse's clippings keep
the horses' answer, and that clippings and chicken feed are a plain no for goats.
How: `_own_tool_for` picks the tool and `animal_facts.stock_answer` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'should I disbud my goats?': 'Disbudding is your choice, with',
    'what is CL in goats?': 'CL (caseous lymphadenitis) is a',
    'how long is a goat in heat?': "A doe's heat lasts about 12 to ",
    'when can a buckling breed?': 'Bucklings can breed far earlier',
    'how do I keep a buck from smelling?': "A buck's smell can't be stopped",
    'should I wether my goat?': "Wethering: if he isn't going to",
    'why is my goat yelling?': 'A yelling goat is usually hungr',
    "how do I trim a goat's beard?": "Trimming a goat's beard: it isn",
    'do goats need a companion?': "Goats can't live alone: they're",
    'how do I teach a goat to lead?': 'Teaching a goat to lead: a coll',
    "what's a good goat for milk?": 'Dairy goat breeds: Nubians (ric',
    'can goats eat grass clippings?': 'Grass clippings for goats: no: ',
    'can goats eat chicken feed?': 'Chicken feed for goats: no: lay',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_goat_question_goes_to_its_own_answer(question):
    """Each question the model (or the wrong animal) used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.stock_answer(question).startswith(ROUTED[question])


def test_a_horse_s_clippings_keep_the_horses_answer():
    """The horses' clippings row now skips other animals, but a horse still gets it."""
    assert animal_facts.stock_answer("can horses eat lawn clippings?").startswith("Never feed horses grass clippings")


@pytest.mark.parametrize("question", ["can goats eat grass clippings?", "can goats eat chicken feed?"])
def test_clippings_and_chicken_feed_are_a_plain_no_for_goats(question):
    """Both can make a goat sick, so the answer says no first."""
    assert ": no:" in animal_facts.stock_answer(question)[:40]
