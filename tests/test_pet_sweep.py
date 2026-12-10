"""
tests.test_pet_sweep
======================

A sweep of everyday dog and cat questions (2026-12-10): 19 of 20 had gone to the model, and "my dog ate rat poison"
had got a person's poisoning steps, because the floor's person words matched "son" inside "poison". Each now
reaches core/animal_facts.PETS: an animal's poisoning or quills sent to the vet now, never a person's number; the
floor's person words need a word boundary, so a person named with the animal still gets the floor.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, assistant_turn, first_aid_floor  # noqa: E402

ROWS = (
    ("my dog ate chocolate", "Call your vet or an emergency vet now"),
    ("my dog ate rat poison", "Call your vet or an emergency vet now"),
    ("my dog drank antifreeze", "Call your vet or an emergency vet now"),
    ("my dog ate xylitol gum", "Call your vet or an emergency vet now"),
    ("can I give my dog tylenol", "No: never people's pain pills"),
    ("my dog got into a fight with a porcupine", "Porcupine quills"),
    ("can dogs eat chicken bones", "Cooked bones"),
    ("my dog is limping", "A limping dog"),
    ("my cat is throwing up", "A cat throwing up"),
    ("my dog keeps scratching his ears", "A dog scratching its ears"),
    ("how do I get rid of fleas on my dog", "Fleas:"),
    ("my dog has a tick", "A tick on a dog"),
    ("how much should I feed my dog", "Feeding a dog"),
    ("how often should I deworm my dog", "Deworming"),
    ("how often should I bathe my dog", "Bathing a dog"),
    ("why is my dog eating grass", "Dogs eating grass"),
    ("how do I trim my dogs nails", "Trimming a dog's nails"),
    ("can cats drink milk", "Cats and milk"),
    ("how often should I change the litter box", "The litter box"),
    ("how cold is too cold for my dog outside", "Too cold for a dog outside"),
    ("how do I stop my dog from chasing chickens", "Stopping a dog chasing chickens"),
    ("what shots does a puppy need", "A puppy's shots"),
    ("how do I house train a puppy", "House training a puppy"),
)


@pytest.mark.parametrize("said,opening", ROWS)
def test_each_pet_question_reaches_its_own_answer(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "animal_facts", (said, found)
    assert animal_facts.say(None, said).startswith(opening), said


def test_a_pets_emergency_is_the_vets_and_names_no_countrys_number():
    for pattern, answer in animal_facts.PETS:
        assert "911" not in answer and "999" not in answer and "112" not in answer, answer[:40]


def test_a_dog_that_ate_rat_poison_is_not_a_person():
    assert first_aid_floor.kinds("my dog ate rat poison") == []


@pytest.mark.parametrize("said", ("my son ate rat poison", "my dog and my son ate rat poison", "the kid swallowed pills"))
def test_a_person_named_still_gets_the_floor(said):
    assert "poison" in first_aid_floor.kinds(said), said


def test_a_dog_eating_something_harmless_stays_with_the_model():
    assert assistant_turn._own_tool_for(SimpleNamespace(), "my dog ate my sandwich") is None


def test_a_persons_own_nails_are_never_a_dogs():
    assert animal_facts.pet_answer("how do I trim my nails") is None
