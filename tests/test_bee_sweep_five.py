"""The fifth bee sweep: everyday beekeeping questions answered in code.

What it is: the tests for a beekeeping sweep (2026-12-13), in which 10 of 40 everyday beekeeping questions went to
the model.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`BEES_FOUR`
for brood, drones and selling honey; older rows widened for a mite count, treating and crystallized honey; and the
swarm, syrup and sting answers), that "mites" with no animal named still asks which animal and hens' mites get the
chickens' answer (since a seventh mixed sweep, 2026-12-14), never varroa's, and that the sting answer names anaphylaxis and the person's emergency number.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what do I do if my bees swarm?': 'A swarm is the old queen and ha',
    'how do I check for varroa mites?': 'A mite count (an alcohol wash, ',
    'how do I treat my hive for mites?': 'Varroa mites kill more colonies',
    'when should I feed my bees sugar water?': 'Feeding bees sugar syrup: plain',
    'how do I make sugar syrup for bees?': 'Feeding bees sugar syrup: plain',
    'how do I keep honey from crystallizing?': 'Crystallized honey is still goo',
    'what does a bee sting allergy look like?': 'A bee sting: scrape the stinger',
    'what is brood?': 'Brood is the young bees: eggs (',
    'how do I tell drones from workers?': 'Drones and workers: drones are ',
    'can I sell my honey?': 'Selling honey: in many places a',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_beekeeping_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I treat for mites?"])
def test_mites_without_bees_named_still_ask_which_animal(question):
    """Hens and goats get mites too, so the bee rows need varroa, bees or a hive named."""
    assert animal_facts.say(SimpleNamespace(), question).startswith("Which animal?")


def test_mites_on_hens_get_the_chickens_answer_never_the_bees():
    """Hens' mites have their own answer since a seventh mixed sweep (2026-12-14), and it's never varroa's."""
    answer = animal_facts.say(SimpleNamespace(), "how do I check my hens for mites?")
    assert answer.startswith("Mites or lice on chickens") and "varroa" not in answer.lower()


def test_a_sting_allergy_names_anaphylaxis_and_the_emergency_number():
    """An allergic reaction to a sting can kill, so the answer says what it looks like and to call for help."""
    answer = animal_facts.say(SimpleNamespace(), "what does a bee sting allergy look like?")
    assert "anaphylaxis" in answer
    assert "call your emergency number" in answer
