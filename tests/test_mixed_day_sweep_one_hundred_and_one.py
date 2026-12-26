"""The hundred-and-first mixed day sweep: rabbits said as they are.

What it is: the tests for a hundred-and-first mixed sweep (2026-12-16), in which 22 of 30 rabbit troubles said as
statements ("the doe pulled out all her fur", "the kits' eyes are crusted shut", "the rabbit is grinding its teeth")
went to the model, ten with an answer MIA already had (snuffles, head tilt, ear mites, stasis, sore hocks, fur loss,
a dirty bottom, false pregnancy, weepy eyes, nails).
What it does: checks that each has a route and its answer (RABBITS_TWO rows in core/animal_facts.py, and the older
rabbit rows widened to take the plain sentence); that a bare buck or doe, which could be a goat, a kitten's eyes and a
person's teeth get none of the new answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the doe pulled out all her fur': ('animal_facts', "A doe pulling her fur: she's l"),
    'the doe had her kits on the wire': ('animal_facts', 'Kits born on the wire: get the'),
    'the doe is not feeding the kits': ('animal_facts', "A doe looking like she isn't f"),
    'one of the kits is cold': ('animal_facts', 'A cold baby rabbit: warm it no'),
    'the doe ate her babies': ('animal_facts', 'A doe that killed or ate her k'),
    "the rabbit buck won't breed the doe": ('animal_facts', "A rabbit buck that won't breed"),
    "the rabbit doe won't let the buck mount her": ('animal_facts', "A doe that won't accept the bu"),
    'the rabbit has a runny nose': ('animal_facts', 'Snuffles is Pasteurella, a bac'),
    "the rabbit's head is tilted to one side": ('animal_facts', 'Wry neck (head tilt) in rabbit'),
    'the rabbit has crusty ears': ('animal_facts', 'Ear mites in rabbits: brown cr'),
    "the rabbit's teeth are too long": ('animal_facts', "A rabbit's teeth grow all its "),
    "the rabbit isn't pooping": ('animal_facts', "GI stasis is a rabbit's gut sl"),
    'the rabbit has a sore on its hock': ('animal_facts', 'Sore hocks: sores and lost fur'),
    "the rabbit's fur is falling out in patches": ('animal_facts', 'A rabbit losing fur: molting ('),
    'the rabbit has a lump on its jaw': ('animal_facts', "A lump on a rabbit's jaw is mo"),
    "the kits' eyes are crusted shut": ('animal_facts', 'Kits with crusted, swollen eye'),
    'the rabbit doe missed her due date': ('animal_facts', 'A rabbit doe past her due date'),
    "the doe is building a nest but she's not pregnant": ('animal_facts', 'A false pregnancy in a doe: af'),
    'the rabbit has poop stuck to its bottom': ('animal_facts', "A rabbit's wet or dirty bottom"),
    'the rabbit is grinding its teeth': ('animal_facts', 'A rabbit grinding its teeth: a'),
    'the kits are dying after weaning': ('animal_facts', 'Kits dying after weaning: usua'),
    'the rabbit water bottle froze': ('animal_facts', "A rabbit's water freezing"),  # its own row since sweep 446
    "the rabbit's eye is weepy": ('animal_facts', 'A rabbit with runny eyes: wipe'),
    "the rabbit's nails are too long": ('animal_facts', "Trimming a rabbit's nails: hol"),
    'the rabbit chewed through the cage': ('animal_facts', 'A rabbit chewing through its c'),
}

# everyday sentences near the new routes, none a rabbit trouble
NEARBY = [
    'the goat doe missed her due date',
    "the buck won't breed the doe",
    "the doe won't let the buck mount her",
    'the dog has a runny nose',
    'my kid has a runny nose',
    'the picture is tilted to one side',
    'the bread has crusty ears',
    "the baby isn't pooping",
    'I have a sore on my heel',
    "the cat's fur is falling out",
    'the dog has a lump on its jaw',
    "the kittens' eyes are crusted shut",
    'the chick has poop stuck to its bottom',
    "I'm grinding my teeth at night",
    'the kittens are cold',
    'the puppies are dying after weaning',
    'the chicken water froze',
    'the dog chewed through the fence',
    'the doe deer is in the garden',
    "the dog's nails are too long",
    'the goat doe pulled out her hair',
    'one of the kittens is cold',
    'the hose froze',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_rabbit_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_rabbit_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the buck won't breed the doe", "the doe won't let the buck mount her", "the goat doe missed her due date",
                                  "the kittens' eyes are crusted shut", "I'm grinding my teeth at night",
                                  "the puppies are dying after weaning", "the dog chewed through the fence"])
def test_goats_kittens_puppies_and_people_get_no_new_rabbit_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("A rabbit buck", "A doe that won't accept", "A rabbit doe past", "Kits with crusted", "A rabbit grinding",
                                  "Kits dying after", "A rabbit chewing"))


def test_no_hundred_and_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
