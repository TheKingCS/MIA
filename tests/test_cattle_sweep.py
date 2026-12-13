"""The cattle sweep: everyday questions about a family cow and beef cattle answered in code.

What it is: the tests for a cattle sweep (2026-12-13), in which 21 of 40 everyday cattle questions went to the model.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`CATTLE_TWO`,
each row naming cattle, checked just before `STOCK`; older rows widened for calving signs, scours and a beef steer),
that hand-milking still gets the milking answer, that the worming row isn't taken by worms in manure, and that a
cow's hooves are left to a trimmer with a chute.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what do cows eat?': 'What cattle eat: grass, mostly:',
    'do cows need grain?': "Grain for cattle: most don't ne",
    'how do I know when a cow is in heat?': 'A cow in heat (every 21 days, l',
    'what are the signs a cow is about to calve?': 'Signs a cow is about to calve: ',
    'what do I do if a cow has trouble calving?': 'A goat, ewe or cow giving birth',
    'when do I wean a calf?': 'A calf is weaned at 6 to 8 mont',
    'what breed of cow is best for a family milk cow?': 'A family milk cow: Jerseys are ',
    'what breed of cow is best for beef?': 'Beef cattle breeds: Angus (the ',
    'how do I raise a beef steer?': 'Raising a steer for beef: buy a',
    'what fence keeps cows in?': 'Fencing for cattle: 4 to 5 stra',
    'how do I train a cow to an electric fence?': 'Training cattle to an electric ',
    'what is milk fever?': 'Milk fever (low blood calcium, ',
    'how do I deworm cattle?': 'Worming cattle: worm by need: a',
    'do cows need minerals?': 'Minerals for cattle: a loose ca',
    'what is pinkeye in cattle?': 'Pinkeye in cattle: a weepy, squ',
    'what is scours in calves?': 'Scours (calf diarrhea): it kill',
    'do cows need shelter in winter?': 'Cattle in winter: they handle c',
    'how do I keep cows cool in summer?': 'Keeping cattle cool: shade (tre',
    "how do I trim a cow's hooves?": "Trimming a cow's hooves: most c",
    'what vaccines do cows need?': 'Vaccines for cattle: ask your v',
    'how do I castrate a calf?': 'Castrating a calf: best in the ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_cattle_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


def test_hand_milking_still_gets_the_milking_answer():
    """The family milk cow's breed row only takes breeds, so milking a cow keeps its own answer."""
    assert animal_facts.say(SimpleNamespace(), "how do I milk a cow by hand?").startswith("Milking a goat (or a cow")


def test_worms_in_manure_are_not_worming_cattle():
    """The worming row needs deworm, worming or a wormer, so a question about worms in manure isn't taken."""
    answer = animal_facts.say(SimpleNamespace(), "are there worms in cow manure?")
    assert not answer.startswith("Worming cattle")


def test_a_cows_hooves_are_left_to_a_trimmer_with_a_chute():
    """Cattle kick hard, so the answer sends the job to a professional with a tilt table or chute."""
    answer = animal_facts.say(SimpleNamespace(), "how do I trim a cow's hooves?")
    assert "A professional hoof trimmer with a tilt table or chute" in answer
