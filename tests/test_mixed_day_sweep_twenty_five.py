"""The twenty-fifth mixed day sweep: 30 dog and cat troubles said as they are, each to its answer, and no gestation.

What it is: the tests for a twenty-fifth mixed sweep (2026-12-14), in which 24 of 30 dog and cat troubles said as
statements ("the dog keeps scratching", "the cat is hiding all the time") went to the model, and
core/animal_facts.say answered most of them, reached any way, with the animal's gestation ("the dog keeps shaking his
head": "A dog carries about 63 days"), or a cat's litter size for "the cat won't use the new litter".
What it does: checks each has a route and its answer: new PETS_THREE rows (scratching, licking paws, shaking its
head, diarrhea, bad breath, shedding, overweight, thunder, chewing, a smell, a new litter, hiding, meowing at night)
and rows widened to hear the statement (barking, puppy biting, a cat scratching the couch, jumping up, crying in the
crate, not coming when called); that `say` gives a gestation only when the words ask about carrying young, still asks
"which animal?" with none named, and never reads cat litter as a litter of kittens; and that everyday pet sentences
aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"animal_facts": lambda w: animal_facts.say(None, w), "shop_rule": shop_facts.shop_rule}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the dog keeps scratching': ('animal_facts', 'A dog that keeps scratching: f'),
    'the cat is peeing outside the litter box': ('animal_facts', 'A cat not using the litter box'),
    'the dog pulls on the leash': ('animal_facts', 'Leash pulling: stop the moment'),
    'the dog barks at everything': ('animal_facts', 'Barking: find why first: bored'),
    "the cat won't stop meowing at night": ('animal_facts', 'A cat meowing at night: play h'),
    'the dog has fleas': ('animal_facts', 'Fleas: treat every dog and cat'),
    'the cat is throwing up hairballs': ('animal_facts', 'A cat throwing up: once now an'),
    'the dog chews everything': ('animal_facts', 'A dog chewing everything: pupp'),
    'the puppy keeps biting': ('animal_facts', 'Puppy biting: normal, and they'),
    'the dog digs under the fence': ('shop_rule', 'Stopping a dog digging under a'),
    'the cat scratches the couch': ('animal_facts', 'Stopping a cat scratching furn'),
    'the dog has bad breath': ('animal_facts', 'Bad breath in a dog is usually'),
    'the dog is shedding a lot': ('animal_facts', 'Heavy shedding: most dogs and '),
    'the cat is overweight': ('animal_facts', 'An overweight cat or dog: meas'),
    'the dog jumps on people': ('animal_facts', 'Jumping up: give it nothing fo'),
    'the dog is scared of thunder': ('animal_facts', 'A dog scared of thunder or fir'),
    'the dog eats grass': ('animal_facts', 'Dogs eating grass is common an'),
    'the cat has worms': ('animal_facts', 'Deworming: puppies and kittens'),
    'the dog keeps licking his paws': ('animal_facts', 'A dog licking its paws: look b'),
    'the dog smells': ('animal_facts', 'A dog that smells: a bath with'),
    "the cat won't use the new litter": ('animal_facts', 'A cat refusing a new litter: s'),
    'the dog has a tick': ('animal_facts', 'A tick on a dog: fine-tipped t'),
    'the puppy cries in the crate': ('animal_facts', 'Crate training: a crate just b'),
    'the dog is limping': ('animal_facts', 'A limping dog: check the paw f'),
    'the cat is hiding all the time': ('animal_facts', 'A cat hiding all the time: aft'),
    "the dog won't come when called": ('animal_facts', 'Teaching come: start inside wi'),
    'the dog has diarrhea': ('animal_facts', 'A dog with diarrhea: a grown d'),
    'the dog keeps shaking his head': ('animal_facts', 'A dog shaking its head or scra'),
    'the dog is scooting on the floor': ('animal_facts', 'A dog scooting: usually full a'),
}

# everyday sentences near the new routes, none a pet trouble
NEARBY = ["the dog is asleep", "the cat is on the bed", "the dog loves the leash", "the puppy is so cute",
          "the cat is fat and happy", "the litter box is clean", "the dog is a lab", "the dog has a new toy",
          "my cat had kittens"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_dog_or_cat_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_pet_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["the dog keeps shaking his head", "the dog has diarrhea", "the cat is hiding",
                                  "my goat is coughing", "the dog barks at the mailman"])
def test_an_animal_named_without_asking_about_carrying_never_gets_a_gestation(said):
    assert " carries about " not in (animal_facts.say(None, said) or "")


@pytest.mark.parametrize("said", ["how long are dogs pregnant", "how long are goats pregnant", "when is my doe due",
                                  "how long does a cow carry", "what's a sheep's gestation"])
def test_asking_about_carrying_young_still_gets_the_gestation(said):
    assert " carries about " in animal_facts.say(None, said)


def test_with_no_animal_named_it_still_asks_which():
    assert animal_facts.say(None, "how do I treat for mites?").startswith("Which animal?")


@pytest.mark.parametrize("said", ["the cat won't use the new litter", "the litter box smells", "my cat hates the litter"])
def test_cat_litter_is_never_a_litter_of_kittens(said):
    assert "usually has" not in (animal_facts.say(None, said) or "")


def test_asking_a_litter_size_still_gets_it():
    assert animal_facts.say(None, "how many puppies in a litter").startswith("A dog usually has")


def test_no_twenty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
