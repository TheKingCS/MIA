"""The third chicken sweep: everyday chicken questions answered in code.

What it is: the tests for a chicken sweep (2026-12-13), in which 12 of 40 everyday chicken questions went to the
model and three got wrong answers: "tell a rooster from a hen" got roost spacing (the roost pattern took
"rooster"), "rats in the chicken feed" got the predators lesson, and "a good chicken feed" got "No flock in MIA yet".
What it does: checks each of those questions now has a route to animal_facts and the answer recorded (`HENS_THREE`
for a dust bath, the best layers, collecting eggs, an egg-bound hen and rats in the feed, and widened `HENS` rows),
that the roost lesson no longer takes "rooster", and that the egg-bound and rats answers keep their safety lines.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts, lesson_answer
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I tell a rooster from a hen?': 'Telling a cockerel from a pulle',
    'how do I keep rats out of the chicken feed?': 'Rats and mice in the chicken fe',
    "what's a good chicken feed?": 'What chickens eat: a complete l',
    'how do I make a dust bath for chickens?': 'A dust bath for chickens: a sha',
    'what can chickens not eat?': 'What not to feed chickens: raw ',
    'can chickens eat kitchen scraps?': 'Scraps for chickens: most green',
    'do my chickens need oyster shell?': 'Oyster shell: yes, for laying h',
    "why is my chicken's egg soft?": 'Thin or soft shells: usually no',
    'how do I clean eggs?': 'Fresh eggs: unwashed, they keep',
    'do I need to refrigerate fresh eggs?': 'Fresh eggs: unwashed, they keep',
    'how do I free range chickens safely?': 'Free ranging: yes, it cuts feed',
    'what breed of chicken lays the most eggs?': 'The best laying breeds: White L',
    'how do I collect eggs?': 'Collecting eggs: at least once ',
    'how many hours of light do hens need to lay?': 'Lights for winter laying: hens ',
    'how do I treat a chicken with an egg bound?': 'An egg-bound hen strains with h',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_chicken_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrong, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert animal_facts.say(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I tell a rooster from a hen?", "do my roosters crow at night?"])
def test_the_roost_lesson_no_longer_takes_rooster(question):
    """A roost word inside "rooster" isn't a question about roosts."""
    assert lesson_answer.find(question) != ("chickens", "space")


def test_an_egg_bound_hen_is_never_helped_by_breaking_the_egg():
    """A broken egg inside a hen can kill her, so the answer says never to, and when to see a vet."""
    answer = animal_facts.say(SimpleNamespace(), "how do I treat a chicken with an egg bound?")
    assert "Never break the egg inside her" in answer
    assert "a vet who treats poultry" in answer


def test_rats_in_the_feed_get_no_poison_near_the_flock():
    """Hens, cats and owls eat poisoned rats, so the answer rules poison out."""
    assert "no poison near a flock" in animal_facts.say(SimpleNamespace(), "how do I keep rats out of the chicken feed?")
