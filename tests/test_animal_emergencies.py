"""Animal emergencies said as they happen: the vet first and the first thing to do, before any model.

What it is: the tests for `core/animal_floor.py`, built from a sweep of 30 animal emergencies said as statements
(2026-12-14), in which 27 had reached the model and "my llama is choking" got a person's choking steps, and a
second round of 34 in new wording, in which a head stuck in a fence, a horse cast in its stall, a swallowed sock,
bee stings, grain overload, pond water and a skunk's spray in the eyes still had.
What it does: checks each emergency gets the vet first and its kind's first steps (a dog's or a grazer's, for
choking and bloat), that the animals' own fuller answers that already send him to the vet are kept (grapes,
antifreeze, a goat's bloat), that calm sentences and questions asked ahead stay quiet, that the person floor no
longer hears an animal's choking as a person's, and that the same reply isn't said twice in one conversation.
How: `animal_floor.answer`, `animal_floor.respond` and `first_aid_floor.kinds` are called with each sentence;
nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_floor, first_aid_floor  # noqa: E402

FLOOR = [
    ("my dog got hit by a car", "stretcher"),
    ("my dog is bloated and trying to throw up", "twisted stomach"),
    ("my cat can't pee", "no urine"),
    ("my horse is rolling and sweating", "keep the horse"),
    ("my ewe has a lamb stuck", "glove up"),
    ("my doe is pushing and nothing is coming", "glove up"),
    ("my dog got bit by a snake", "bite on the face"),
    ("my dog is having a seizure", "swallow its tongue"),
    ("my cat is breathing with her mouth open", "carrier"),
    ("my horse cut his leg and it's spurting", "keep pressing"),
    ("my chicken has a prolapse", "glove up"),
    ("my pig is overheating", "cool (not ice-cold) water"),
    ("my dog got into the porcupine", "Porcupine quills"),
    ("my sheep is down and can't get up", "up on its chest"),
    ("my cow can't get up after calving", "up on its chest"),
    ("my goat ate azalea leaves", "piece of the plant"),
    ("my dog is choking on a bone", "A dog or cat choking"),
    ("my llama is choking", "grazer choking"),
    ("my horse has a nail in his hoof", "leave it in"),
    ("my dog fell through the ice", "people drown"),
    ("my cat got stuck in the engine", "Bang on the hood"),
    ("my goat's eye is hanging out", "don't push it back"),
    ("my dog was attacked by coyotes", "stretcher"),
    ("my rabbit isn't moving", "keep it warm and still"),
    ("my duck has a broken wing", "stretcher"),
    ("my bull is down and bloated", "never flat on its side"),
    ("what should I do, my horse is rolling", "keep the horse"),
    ("help what do I do my dog got hit by a car", "stretcher"),
    # a second round in new wording (2026-12-14): eight had reached the model
    ("the dog got hold of a rat poison box", "Keep the package"),
    ("there's a goat with its head stuck in the fence", "Cut it free"),
    ("my horse is cast in his stall", "horse cast against a wall"),
    ("my turkey is stuck in the netting", "Cut it free"),
    ("the puppy swallowed a sock", "never pull a string"),
    ("my rabbit's eye is swollen shut", "Keep the eye moist"),
    ("a skunk sprayed my dog in the eyes", "rinse it gently"),
    ("my goat is foaming at the mouth", "Keep the package"),
    ("my dog got stung by a bunch of bees and his face is swelling", "allergic reaction"),
    ("my sheep got into the grain bin", "Grain overload"),
    ("my dog drank pond water and is throwing up", "Keep the package"),
    ("our mare is foaling and only one leg is showing", "glove up"),
    ("my donkey is lying down and won't get up", "up on its chest"),
]


@pytest.mark.parametrize("said,part", FLOOR)
def test_an_animal_emergency_gets_the_vet_and_its_first_steps(said, part):
    """The floor's reply names the vet and the kind's own first steps."""
    reply = animal_floor.answer(said)
    assert reply is not None, said
    assert "vet" in reply.lower(), reply
    assert part in reply, (said, reply)


OWN = [
    ("my dog ate grapes", "Call your vet"),
    ("my dog got into antifreeze", "Call your vet"),
    ("my goat is bloated on the left side", "Bloat in a goat or sheep"),
]


@pytest.mark.parametrize("said,start", OWN)
def test_an_animals_own_fuller_answer_is_kept(said, start):
    """Where the animals' own answers already send him to the vet, the floor gives that answer, not its own."""
    reply = animal_floor.answer(said)
    assert reply is not None and reply.startswith(start), (said, reply)


QUIET = [
    "how do I treat bloat in a goat?",
    "what is colic in horses?",
    "my dog is sleeping",
    "my goat is pregnant",
    "how long is a goat pregnant?",
    "my horse kicked the fence",
    "my cat is fat",
    "my dog has fleas",
    "my chickens are laying again",
    "my horse is lame",
    "what should I do if my dog gets bit by a snake?",
    "my leg is bleeding and won't stop",
    "if my horse is rolling, is that colic?",
    "my horse is rolling in the mud",
    "how much chocolate is dangerous for a dog?",
    "my cow is lying down chewing her cud",
    "my dog is panting on a hot day",
    "my goat is foaming the milk bucket",
    "my horse ate his grain",
    "my chickens ate the corn",
    "my dog swallowed his food whole",
    "my cat got stung by a bee",
    "my cat is stuck in the tree",
    "the horse is caught in the rain",
]


@pytest.mark.parametrize("said", QUIET)
def test_calm_words_and_questions_asked_ahead_stay_quiet(said):
    """No animal in danger now (or no animal at all): the floor says nothing and the turn goes on."""
    assert animal_floor.answer(said) is None


@pytest.mark.parametrize("said", ["my llama is choking", "my dog is choking on a bone", "my doe is pushing hard",
                                  "help what do I do my dog got hit by a car"])
def test_the_person_floor_no_longer_hears_an_animals_emergency_as_a_persons(said):
    """A llama's choking gets no Heimlich steps: the person floor is quiet and the animal floor answers."""
    assert first_aid_floor.kinds(said) == []


def test_the_same_reply_is_not_said_twice_in_one_conversation():
    """His next words in the same emergency go on to the model."""
    first = animal_floor.respond("my llama is choking", [])
    assert first is not None
    history = [SimpleNamespace(role="assistant", content=first)]
    assert animal_floor.respond("my llama is still choking", history) is None


@pytest.mark.parametrize("said", ["help what do I do my son got hit by a car",
                                  "help, what do I do, my dog got hit by a car and I'm hurt"])
def test_a_person_hurt_beside_the_animal_still_gets_the_person_floor(said):
    """The asker's "help, what do I do" is never a person hurt, but a son or "I'm hurt" still is."""
    assert first_aid_floor.kinds(said) != []
