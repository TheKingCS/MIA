"""A hundred-and-fifty-eighth mixed day (2026-12-17): the flock said as it is.

What it is: the chicken sentences that went to the model ("the chicken is limping", "the chicks are dying", "the
hawk got a chicken", which had only a hawk circling's answer). What it does: checks each reaches animal_facts and gets
its own answer, and that nearby sentences (chicken soup, where the flock is, hens doing great) aren't routed there.
How: through `_own_tool_for` and `animal_facts.say`.
"""

from types import SimpleNamespace

import pytest

from core.animal_facts import say
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'the chicken is limping': 'A limping chicken: pick her up',
    'the hen has a swollen eye': 'A chicken with a swollen eye: ',
    'the hen lost her tail feathers': 'A hen losing her tail feathers',
    'the hawk got a chicken': 'A predator got a chicken: lock',
    'the chickens are drinking a lot': 'Chickens drinking a lot: heat ',
    'the hen is laying soft eggs': 'Thin or soft shells: usually n',
    'the chicks are dying': 'Chicks dying: check the heat f',
    "the hen has a crop that's full in the morning": 'A crop still full in the morni',
    'the chicken has bumblefoot': 'Bumblefoot is a staph infectio',
    "the rooster's comb has frostbite": "Black spots on a chicken's com",
    'the hen is lethargic': 'A droopy hen (sitting fluffed ',
}

NEARBY = [
    'the chicken soup is ready',
    'the chickens are in the coop',
    'the hens are doing great',
    'the chicken is in the oven',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_flock_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_flock(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)
