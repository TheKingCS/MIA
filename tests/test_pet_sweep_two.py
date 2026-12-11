"""A second pet sweep (2026-12-11): forty dog and cat questions through whole turns; thirty-two had gone to the model.

What it does: checks each now reaches core/animal_facts.py's `PETS_HOW` (after `PETS`' emergencies) with its own
answer (feeding a puppy and a cat, crate training, the leash, jumping, come, night barking, ears, teeth, toxic foods,
signs of sickness, exercise, introductions, warm and cool, digging, socializing, spaying, shots, a kitten's litter,
scratching, barn cats, poisonous plants, pills, dog years, a livestock guardian dog), that a cat's nails are never the
dog's answer, and that the vet is said where it matters. How: `_own_tool_for` for the route, `say` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ROUTED = {
    "how often should I feed my puppy?": "Feeding a puppy:",
    "how do I crate train a dog?": "Crate training: a",
    "how do I stop my dog from pulling on the leash?": "Leash pulling: never",
    "how do I stop my dog from jumping on people?": "Jumping up: give",
    "how do I teach my dog to come?": "Teaching come: start",
    "how do I stop my dog from barking at night?": "Barking at night:",
    "how do I clean my dog's ears?": "Cleaning a dog's",
    "how do I brush my dog's teeth?": "Brushing a dog's",
    "what human foods are toxic to dogs?": "Foods that poison",
    "how do I tell if my dog is sick?": "Signs a dog",
    "how much exercise does my dog need?": "Exercise for a",
    "how do I introduce a new dog to my other dog?": "Introducing dogs: meet",
    "how do I keep my dog warm in winter?": "Keeping a dog",
    "how do I keep my dog cool in summer?": "Keeping a dog",
    "how do I get my dog to stop digging?": "Stopping digging: most",
    "how do I socialize a puppy?": "Socializing a puppy:",
    "when should I spay my dog?": "When to spay",
    "how often does a dog need shots?": "Shots: puppies and",
    "how do I litter train a kitten?": "Litter training a",
    "how do I stop my cat from scratching furniture?": "Stopping a cat",
    "how often should I feed my cat?": "Feeding a cat:",
    "how do I trim my cat's nails?": "Trimming a cat's",
    "how do I introduce a new cat?": "Introducing a new",
    "is it ok to keep a barn cat?": "Barn cats: yes,",
    "how do I take care of a barn cat?": "Barn cats: yes,",
    "what plants are poisonous to cats?": "Plants poisonous to",
    "how do I give my dog a pill?": "Giving a dog",
    "how do I give my cat a pill?": "Giving a cat",
    "how old is my dog in human years?": "A dog's age",
    "how do I pick a livestock guardian dog?": "Picking a livestock",
    "how do I train a livestock guardian dog?": "Training a livestock"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pet_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(SimpleNamespace(), said).startswith(ROUTED[said])


def test_a_cats_nails_are_never_the_dogs_answer():
    assert say(SimpleNamespace(), "how do I trim my cat's nails?").startswith("Trimming a cat's nails")
    assert say(SimpleNamespace(), "how do I trim my dog's nails?").startswith("Trimming a dog's nails")


def test_the_vet_is_said_where_it_matters():
    for said in ("what human foods are toxic to dogs?", "what plants are poisonous to cats?", "how do I tell if my dog is sick?"):
        assert "vet" in say(SimpleNamespace(), said), said
    assert "parked car" in say(SimpleNamespace(), "how do I keep my dog cool in summer?")
