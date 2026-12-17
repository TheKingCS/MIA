"""The hundred-and-forty-sixth mixed day sweep: a cat's troubles, said as they are.

What it is: the tests for a hundred-and-forty-sixth mixed sweep (2026-12-17), in which 18 of 30 cat sentences went to
the model ("the cat has an abscess", "the cat is yowling at night", "the cat is constipated"), a limping cat got the
dog's limp answer, and ear mites in a cat would have got the rabbit's.
What it does: checks that each reaches core/animal_facts.pet_answer through the pet route (gated there), the new rows
(`PETS_SIX`: the cat limp row ahead of everything but a poisoning, the rest last), that plain cat statements get none,
and that core/animal_floor never lets an answer about something else said in the same breath stand in for a
poisoning's ("my cat ate a lily and is limping" had got a limp's answer, not the vet now).
How: `_own_tool_for` picks the tool and `pet_answer` and `animal_floor.answer` are called with the words; nothing
touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_floor  # noqa: E402
from core.animal_facts import pet_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the cat is limping': 'A limping cat: look at the paw',
    'the cat has an abscess': 'A cat abscess: a soft, warm sw',
    'the cat is drooling': 'A cat drooling: purring and kn',
    'the cat is sneezing': 'A cat sneezing or with a runny',
    'the cat is losing weight': 'A cat losing weight: in an old',
    'the cat is drinking a lot': 'A cat drinking a lot: cats usu',
    'the cat has ear mites': 'Ear mites in a cat: dark, crum',
    'the cat is yowling at night': 'A cat yowling at night: an uns',
    'the cat has dandruff': 'A cat with dandruff: dry winte',
    'the cat is grooming too much': 'A cat grooming too much (thin ',
    'the cat is biting me when I pet her': 'A cat that bites while you pet',
    'the cat has a runny nose': 'A cat sneezing or with a runny',
    'the cat is pooping on the floor': 'A cat pooping outside the box:',
    'the cat is constipated': 'A constipated cat: no poop for',
    'the cat has bad breath': 'A cat with bad breath is almos',
    'the cat keeps getting out': 'A cat that keeps getting out: ',
    'the cat is in heat': 'A cat in heat: yowling, rollin',
    "the cat won't use the cat door": 'Teaching a cat the cat door: t',
    "the cat is fighting the neighbor's cat": "A cat fighting a neighbor's or",
    'the cat has a lump': 'A lump on a cat: in cats more ',
}

# plain statements about a cat, none given a cat trouble answer
NEARBY = ["the cat is sleeping on the bed", "the cat has a new toy", "the cat is in the barn", "the cat food is low",
          "the cat is purring"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_cat_trouble_said_as_it_is_gets_its_answer(said):
    # a limping cat keeps the older animal_facts route, which answers it through the same pet table
    assert _own_tool_for(SimpleNamespace(), said) in {("pet_care", True), ("animal_facts", True)}
    assert pet_answer(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_cat_statements_are_never_given_a_cat_trouble_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "pet_care"


def test_a_limping_dog_still_gets_the_dogs_answer():
    assert pet_answer("the dog is limping").startswith("A limping dog")


@pytest.mark.parametrize("said", ["my cat ate a lily and is limping", "my dog licked antifreeze and is limping"])
def test_a_poisoning_said_with_a_limp_still_sends_him_to_the_vet_now(said):
    answer = animal_floor.answer(said)
    assert answer and "vet" in answer and "now" in answer and not answer.startswith(("A limping", "A limp"))
