"""The second duck sweep: everyday duck questions answered in code.

What it is: the tests for a duck sweep (2026-12-13), in which 21 of 40 everyday duck questions went to the model,
and duck water, ducks in the garden and grit got the wrong rows (the ducklings' or the chickens' answers).
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`DUCKS_TWO`,
each row naming a duck, checked before `FOWL`, and older rows), that chickens keep their own grit answer, that
ducklings never swim unattended, and that duck eggs are cooked through.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what breed of duck lays the most eggs?': 'Ducks lay well: laying breeds (',
    'do ducks need a coop?': 'A house for ducks: yes, a dry, ',
    'do ducks need niacin?': 'Ducklings need niacin (vitamin ',
    'what temperature do ducklings need?': "Ducklings' temperature: about 9",
    'when can ducklings swim?': 'Ducklings swimming: brooder duc',
    'when can ducklings go outside?': 'Ducklings can go outside full t',
    'how many drakes per duck?': 'Drakes to ducks: one drake for ',
    'how do I keep duck water clean?': 'Keeping duck water clean: ducks',
    "how do I clip a duck's wing?": "Clipping a duck's wing: most do",
    'can ducks fly away?': 'Can ducks fly? Most domestic br',
    'what can ducks not eat?': "What ducks shouldn't eat: bread",
    'how do I get my ducks to go in at night?': 'Getting ducks in at night: make',
    'are duck eggs better than chicken eggs?': 'Duck eggs and chicken eggs: a d',
    'can I eat duck eggs?': 'Duck eggs: yes, eat them like c',
    'how do I keep ducks out of my garden?': 'Keeping ducks out of a garden: ',
    'are ducks good for slug control?': 'Ducks and slugs: yes, ducks are',
    'what bedding is best for ducks?': 'Bedding for ducks: straw or pin',
    'how often should I clean the duck house?': 'Keeping a duck house clean: put',
    'do ducks need grit?': 'Grit for ducks: yes, ducks need',
    'why is my duck sneezing?': 'A duck sneezing: a few sneezes ',
    'how do I give my ducks a bath?': 'A bath for ducks: they bathe th',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_duck_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrongly, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


def test_chickens_keep_their_own_grit_answer():
    """The duck grit row names a duck, so a chicken's grit question still gets the chickens' answer."""
    assert animal_facts.say(SimpleNamespace(), "how do I give my chickens grit?").startswith("Grit for chickens")


def test_ducklings_never_swim_unattended():
    """Brooder ducklings have no waterproofing and can chill or drown, so swims are short and watched."""
    assert "Never unattended, never cold water" in animal_facts.say(SimpleNamespace(), "when can ducklings swim?")


def test_duck_eggs_are_cooked_through():
    """A duck egg can carry salmonella, so the answer says to cook it until set."""
    assert "Cook them until the white is firm and the yolk set" in animal_facts.say(SimpleNamespace(), "can I eat duck eggs?")
