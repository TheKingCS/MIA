"""A predator sweep (2026-12-12): forty guardian animal, coop, coyote, garden critter and wildlife-law questions through whole turns; twenty-two had gone to the model.

What it does: checks each now reaches its own answer in core/animal_facts.py's `PREDATORS` (a guardian dog
introduced, a donkey or llama guarding, coyotes, hardware cloth, a coop's apron, predator lights, trapping a
groundhog, shooting a coyote, stray dogs, mountain lions, owls, electric poultry netting, skunks, squirrels and cats
in the garden, a fox den, kids and lambs, feral pigs), checked before the gestation answers that had been taking
"can a donkey guard sheep?" as a sheep's; and that the law is said as each state's, rabies carriers keep their
warning, and owls and hawks are never trapped or shot. The chicken course's predator lesson and the older garden
critter rows keep theirs.
How: `_own_tool_for` for the route, `animal_facts.say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    'how do I introduce a guardian dog to goats?': 'Introducing a guardian dog to ',
    'can a donkey guard sheep?': 'A guard donkey: one jenny or g',
    'can a llama guard goats?': 'A guard llama: one gelded male',
    'how do I keep coyotes away from my sheep?': 'Keeping coyotes off sheep and ',
    'what is hardware cloth?': 'Hardware cloth is a stiff weld',
    'how do I build an apron around a coop?': 'An apron around a coop: lay ha',
    'do motion lights keep predators away?': 'Motion and flashing predator l',
    'how do I trap a groundhog?': 'Trapping a groundhog: a large ',
    'is it legal to shoot a coyote on my property?': 'Shooting a coyote on your prop',
    'how do I keep stray dogs away from my livestock?': 'Stray dogs and livestock: dogs',
    'how do I keep mountain lions away from livestock?': 'Mountain lions and livestock: ',
    'how do I keep owls from killing my chickens?': 'Owls and chickens: owls hunt a',
    'what is an electric poultry net?': 'Electric poultry netting: a po',
    'how do I keep skunks away?': 'Keeping skunks away: take away',
    'how do I get rid of a skunk under my porch?': 'A skunk under the porch: wait ',
    'how do I keep squirrels out of the garden?': 'Squirrels in the garden: cover',
    'how do I keep cats out of the garden?': 'Cats in the garden: they want ',
    'what does a fox den look like?': 'A fox den: a hole about 8 to 1',
    'how do I protect baby goats from predators?': 'Protecting kids and lambs from',
    'how do I protect a garden from wild pigs?': 'Wild (feral) pigs in the garde',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_predator_question_reaches_its_own_answer(question):
    """Routed to animal_facts, and answered by its own PREDATORS row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("animal_facts", True)
    assert say(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I keep skunks away?", "how do I get rid of a skunk under my porch?"])
def test_skunk_answers_keep_the_rabies_warning(question):
    """A skunk out in daylight acting tame may be rabid; a bite sees a doctor that day."""
    assert "rabies" in say(SimpleNamespace(), question) and "see a doctor that day" in say(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["is it legal to shoot a coyote on my property?", "how do I trap a groundhog?",
                                      "how do I keep stray dogs away from my livestock?"])
def test_shooting_trapping_and_dogs_are_each_states_law(question):
    """The law varies: each answer says to check the state's."""
    assert "state" in say(SimpleNamespace(), question)


def test_owls_are_never_trapped_or_shot():
    """Owls and hawks are federally protected."""
    assert "never trap or shoot them" in say(SimpleNamespace(), "how do I keep owls from killing my chickens?")
