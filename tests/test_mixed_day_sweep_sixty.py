"""The sixtieth mixed day sweep: dog, cat and small pet troubles said as they are.

What it is: the tests for a sixtieth mixed sweep (2026-12-15), in which 20 of 30 pet troubles said as statements ("the
dog chewed up the couch", "the cat stopped eating", "the guinea pig isn't eating") went to the model, eight of them
with an answer animal_facts already had (barking, leash pulling, a limping dog, eating grass, a scratching cat, and
three once widened: a chewed couch, a puppy peeing in the house, a puppy biting).
What it does: checks that each trouble has a route and its answer (new PETS_THREE rows in core/animal_facts.py for
digging, a hot spot, a cat off its food, watery eyes, mice brought in, cats fighting, kitten diarrhea, a
biting hamster, a cloudy fish tank, feather plucking, a guinea pig off its food and a dog and cat that don't get
along); that a cat off its food is sent to the vet within a day; that a guinea pig no longer gets the guinea fowl
answer; and that nearby everyday sentences aren't routed.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its animal_facts answer, from the probe after the fix
ROUTED = {
    "the dog won't stop barking at night": 'Barking: find why first: bored',
    'the dog is pulling on the leash': 'Leash pulling: stop the moment',
    'the dog chewed up the couch': 'A dog chewing everything: pupp',
    'the dog is limping on his back leg': 'A limping dog: check the paw f',
    'the dog keeps digging holes': 'A dog digging holes: usually b',
    'the dog is eating grass': 'Dogs eating grass is common an',
    'the dog has a hot spot': 'A hot spot (a red, wet, raw pa',
    'the puppy keeps peeing in the house': 'House training a puppy: out fi',
    'the puppy is biting': 'Puppy biting: normal, and they',
    'the cat keeps scratching the furniture': 'Stopping a cat scratching furn',
    'the cat stopped eating': 'A cat that stopped eating need',
    "the cat's eyes are watery": 'A cat with watery eyes: clear ',
    'the cat keeps bringing in mice': 'A cat bringing in mice is natu',
    'the cats are fighting': 'Cats fighting: play fighting i',
    'the kitten has diarrhea': 'A kitten with diarrhea: worms,',
    'the hamster is biting': "A hamster biting: it's scared ",
    'the fish tank water is cloudy': 'Cloudy fish tank water: a whit',
    'the parakeet is plucking its feathers': 'A parakeet plucking its feathe',
    "the guinea pig isn't eating": "A guinea pig that isn't eating",
    "the dog and cat don't get along": "A dog and cat that don't get a",
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the dog is barking at the mailman',
    'the dog is on the leash',
    'the dog is on the couch',
    'the dog is sleeping',
    'the puppy is in the house',
    'the puppy is cute',
    'the cat is on the furniture',
    'the cat is eating',
    "the cat's eyes are green",
    'the cats are sleeping',
    'the kitten is playing',
    'the hamster is cute',
    'the fish tank is clean',
    'the guinea pig is eating hay',
    'the dog and cat are friends',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pet_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_pet_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)


def test_a_cat_off_its_food_is_sent_to_the_vet_within_a_day():
    assert "vet within a day" in animal_facts.say(None, "the cat stopped eating")


def test_a_guinea_pig_off_its_food_is_never_given_the_guinea_fowl_answer():
    assert not animal_facts.say(None, "the guinea pig isn't eating").startswith("Guinea fowl")


def test_no_sixtieth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.say(None, said)
