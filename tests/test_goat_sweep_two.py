"""The second goat sweep: everyday goat questions answered in code.

What it is: the tests for a goat sweep (2026-12-13), in which 18 of 40 everyday goat questions went to the model.
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`GOATS_TWO`,
checked after `STOCK`, the escaping row widened, and older rows for FAMACHA, a birth, pasteurizing, fencing and
winter), that the copper answer warns that copper poisons sheep, and that a male goat straining to pee is an
emergency.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'do goats need grain?': "Grain for goats: most don't nee",
    "how do I check a goat's FAMACHA score?": 'FAMACHA scores anemia in goats ',
    'how do I prepare for kidding?': 'Getting ready for kidding: a cl',
    'how do I tell if a goat is in labor?': 'A goat, ewe or cow giving birth',
    'what do I do if a goat has trouble kidding?': 'A goat, ewe or cow giving birth',
    'when do baby goats start eating hay?': 'Kids start nibbling hay and bro',
    'should I pasteurize goat milk?': 'Pasteurizing milk at home: heat',
    'what fence keeps goats in?': 'Fencing for goats: they test ev',
    'how many goats should I get?': 'How many goats to start with: t',
    'what breed of goat is best for milk?': 'Dairy goat breeds: Nubians (ric',
    'what breed of goat is best for meat?': 'Meat goat breeds: Boers (the bi',
    'do goats need minerals?': 'Minerals for goats: a loose min',
    'why does my goat need copper?': 'Copper for goats: they need far',
    "how do I take a goat's temperature?": "Taking a goat's temperature: a ",
    'what is urinary calculi?': 'Urinary calculi: stones blockin',
    'how do I keep goats warm in winter?': 'Goats and sheep in winter: a dr',
    'how do I stop my goat from escaping?': 'Keeping goats in: they test eve',
    'what shelter do goats need?': 'Shelter for goats: three sides ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_goat_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


def test_copper_for_goats_warns_that_it_poisons_sheep():
    """Goat minerals kill sheep, so the copper answer says never to give them to sheep."""
    assert "copper poisons sheep" in animal_facts.say(SimpleNamespace(), "why does my goat need copper?")


def test_urinary_calculi_is_an_emergency():
    """A blocked male goat can die within hours, so the answer sends the person to a vet now."""
    answer = animal_facts.say(SimpleNamespace(), "what is urinary calculi?")
    assert "is an emergency: a vet now" in answer
