"""The hundred-and-forty-fifth mixed day sweep: a dog's troubles, said as they are.

What it is: the tests for a hundred-and-forty-fifth mixed sweep (2026-12-17), in which 9 of 30 dog sentences went to
the model ("the dog is shaking his head", "the dog is eating poop", "the dog has a lump").
What it does: checks that each reaches core/animal_facts.pet_answer through the pet route (gated there), the new rows
(`PETS_FIVE`, last of the pets': barking reusing the older answer through `_pet`), and that plain statements and a bump
from knocking into something get none of them.
How: `_own_tool_for` picks the tool and `pet_answer` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import pet_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "the dog won't stop barking": 'Barking: find why first: bored',
    'the dog is shaking his head': 'A dog shaking its head or scra',
    "the dog's paws are cracked": "A dog's cracked paw pads: cold",
    'the dog is eating poop': 'A dog eating poop: common, and',
    'the dog is drinking a lot': 'A dog drinking a lot: hot weat',
    'the dog is losing hair': 'A dog losing hair: shedding in',
    'the dog has a lump': 'A lump on a dog: most are harm',
    'the dog is panting a lot': 'A dog panting a lot: after exe',
    'the dog has goopy eyes': 'A dog with goopy eyes: wipe th',
}

# plain statements and a knock, none given a dog trouble answer
NEARBY = ["the dog is sleeping", "the dog has a new collar", "the dog has a bump on the head from the door",
          "the dog is drinking from the pond"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_dog_trouble_said_as_it_is_gets_its_answer(said):
    # barking keeps the sixtieth sweep's animal_facts route, which answers it the same way
    assert _own_tool_for(SimpleNamespace(), said) in {("pet_care", True), ("animal_facts", True)}
    assert pet_answer(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_dog_statements_are_never_given_a_dog_trouble_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "pet_care"


def test_a_dog_that_wont_stop_barking_gets_the_older_barking_answer():
    assert pet_answer("the dog won't stop barking") == pet_answer("my dog barks at everything")
