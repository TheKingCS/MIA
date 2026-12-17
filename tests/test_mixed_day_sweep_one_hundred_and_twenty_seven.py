"""The hundred-and-twenty-seventh mixed day sweep: the dog and the cat, said as they are.

What it is: the tests for a hundred-and-twenty-seventh mixed sweep (2026-12-17), in which 14 of 30 dog and cat
sentences went to the model: "the dog won't eat", "the dog threw up", "the dog got skunked", "the dog bit someone",
"the barn cat keeps disappearing" and others.
What it does: checks that each reaches core/animal_facts.pet_answer through a new read-only tool, `pet_care` (in the
Flock manifest), and a route of pet statements gated on the dog and cat tables having an answer (so a dog never gets a
livestock answer), the new rows (`PETS_FOUR`: a dog not eating, throwing up, digging, shaking, skunked, that bit
someone; `PETS_FIRST`: a barn cat that keeps disappearing; a cat peeing outside the box), that a bite puts the person
first, and that ordinary sentences about a pet ("the dog is sleeping", "the cat is fat and happy", a dated breeding) aren't
routed. Something eaten or drunk ("my dog drank pond water and is throwing up") stays the animal emergency's
(core/animal_floor), never the plain throwing-up answer.
How: `_own_tool_for` picks the tool and animal_facts.say is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "the dog won't eat": 'A dog not eating: a healthy gr',
    'the dog threw up': 'A dog that threw up once and i',
    'the dog keeps barking at night': 'Barking: find why first: bored',
    'the dog smells bad': 'A dog that smells: a bath with',
    "the dog's nails are too long": "Trimming a dog's nails: sharp ",
    'the dog keeps digging': "A dog that digs: it's bored, h",
    'the dog is shaking': 'A shaking dog: cold (small and',
    'the dog got skunked': 'A skunked dog: check its eyes ',
    'the cat keeps throwing up hairballs': 'A cat throwing up: once now an',
    'the cat is peeing outside the box': 'A cat not using the litter box',
    'the barn cat keeps disappearing': 'A barn cat that keeps disappea',
    'the cat brings in mice': 'A cat bringing in mice is natu',
    'the dog is getting fat': 'An overweight cat or dog: meas',
    'the dog bit someone': 'A dog bite: for the person, wa',
}

# ordinary sentences about a pet, none of them a trouble
NEARBY = ["the dog is sleeping", "the dog is in the truck", "my dog is a lab", "the cat is on the roof",
          "the dog likes the snow", "the dog is happy", "the dog got out", "the cat is fat and happy",
          "the barn cat had a mouse", "my cat was bred, the vet visit is due 12/15"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pet_trouble_said_as_it_is_gets_its_answer(said):
    # "the dog keeps digging" has an older animal_facts route, with the same dog answer
    assert _own_tool_for(SimpleNamespace(), said) in (("pet_care", True), ("animal_facts", True))
    assert animal_facts.pet_answer(said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_ordinary_sentences_about_a_pet_are_never_routed(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("pet_care", True)


def test_a_dog_bite_puts_the_person_first_and_never_names_a_number():
    answer = animal_facts.pet_answer("the dog bit someone")
    assert answer.startswith("A dog bite: for the person") and "your emergency number" in answer
    assert "911" not in answer


def test_a_skunk_mix_is_never_stored_closed():
    assert "never stored in a closed bottle" in animal_facts.pet_answer("the dog got skunked")


def test_no_hundred_and_twenty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.pet_answer(said)


def test_a_dog_shaking_its_head_is_never_the_shaking_answer():
    assert not (animal_facts.pet_answer("the dog is shaking his head") or "").startswith("A shaking dog")


def test_pet_care_is_read_only_in_the_flock_manifest():
    import json

    manifest = json.load(open("apps/flock/manifest.json"))
    assert "pet_care" in manifest["capabilities"]["tools"]
    assert manifest["capabilities"]["tiers"]["pet_care"] == "observe"


@pytest.mark.parametrize("said", ["my dog drank pond water and is throwing up", "the dog ate a sock and won't eat",
                                  "the cat got into the antifreeze"])
def test_something_eaten_or_drunk_stays_the_animal_emergencys(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("pet_care", True)
