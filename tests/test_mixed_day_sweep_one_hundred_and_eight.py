"""The hundred-and-eighth mixed day sweep: the milk cow and beef cattle said as they are.

What it is: the tests for a hundred-and-eighth mixed sweep (2026-12-16), in which 24 of 30 milk cow and cattle troubles
said as statements ("the cow's teats are cracked", "the calf has a swollen navel", "the steer is ready to butcher")
went to the model, six with an answer MIA already had (kicking at milking, holding her milk, bawling, a cow in heat,
not settling, getting out).
What it does: checks that each has a route and its answer (CATTLE_TWO rows in core/animal_facts.py; the let-down row
widened to take holding her milk; the older calf-won't-nurse row leaves bucket feeding to its own answer); that a
person's chapped hands, a dog in heat and whipped cream get none of the new answers; and that nearby everyday sentences
aren't routed to them.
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
    'the cow is kicking when I milk her': ('animal_facts', 'An animal kicking at milking: '),
    'the cow is holding her milk': ('animal_facts', "A cow that won't let her milk "),
    "the cow's teats are cracked": ('animal_facts', 'Cracked or chapped teats: cold'),
    'the cow has a swollen teat': ('animal_facts', 'A cow with a swollen teat: squ'),
    'the cow is bawling for her calf': ('animal_facts', 'A cow bawling all night: most '),
    'the calf has scours': ('animal_facts', 'Scours (calf diarrhea): it kil'),
    "the calf won't drink from the bucket": ('animal_facts', 'Teaching a calf to drink from '),
    'the calf has a swollen navel': ('animal_facts', "A calf's swollen navel: hot, p"),
    "the cow's milk tastes like onions": ('animal_facts', 'Milk tasting of onion or garli'),
    'the cow has warts': ('animal_facts', 'Warts on cattle are a virus, m'),
    'the cow is limping': ('animal_facts', 'A lame cow: pen her and look a'),
    'the cow has pinkeye': ('animal_facts', 'Pinkeye in sheep or cattle (a '),
    'the cow is losing weight': ('animal_facts', 'A cow losing weight: check her'),
    'the cow is in heat': ('animal_facts', 'A cow in heat (every 21 days, '),
    "the cow won't settle": ('animal_facts', "A heifer that won't breed: usu"),
    'the cow retained her placenta': ('animal_facts', 'A retained placenta (not passe'),
    'the cow is mounting other cows': ('animal_facts', 'A cow in heat (every 21 days, '),
    'the cows got out': ('animal_facts', 'Cattle through the fence: walk'),
    'the cow has ringworm': ('animal_facts', 'Ringworm on cattle: round, cru'),
    'the cow has flies all over her': ('animal_facts', 'Flies on cattle: horn flies on'),
    'the cow is coughing': ('animal_facts', 'A coughing cow: take her tempe'),
    "the cow's cream won't rise": ('animal_facts', "Cream that won't rise: Holstei"),
    'the cow is eating dirt': ('animal_facts', 'Cattle eating dirt or chewing '),
    'the cow has a hard lump on her jaw': ('animal_facts', "A hard lump on a cow's jaw: a "),
    'the calf is sucking on the other calves': ('animal_facts', 'Calves sucking on each other: '),
    'the steer is ready to butcher': ('animal_facts', 'A steer ready to butcher: grai'),
    "the cow's hooves are long": ('animal_facts', "A cow's long hooves throw her "),
}

# everyday sentences near the new routes, none a cow or cattle trouble
NEARBY = [
    'my lips are cracked',
    'my hands are chapped',
    "the baby's belly button is swollen",
    'the milk tastes sour',
    'the soup tastes like onions',
    'I have warts on my hand',
    'the dog has warts',
    "I'm losing weight",
    'the dog is in heat',
    'the cat is in heat',
    'the dog is coughing',
    'the kid is coughing',
    'the house has flies all over',
    'the dog is eating dirt',
    'the toddler is eating dirt',
    "the whipped cream won't rise",
    "the bread won't rise",
    'the dog has a lump on her jaw',
    "the dog's nails are too long",
    'the kids got out',
    "the puppy won't drink",
    'the horse has flies all over him',
    'the pork is ready to butcher',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_cow_or_cattle_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_cow_or_cattle_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["my hands are chapped", "the dog is in heat", "the whipped cream won't rise",
                                  "I have warts on my hand", "the toddler is eating dirt", "the kid is coughing"])
def test_people_dogs_and_whipped_cream_get_no_new_cattle_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("Cracked or chapped teats", "A cow in heat (", "Cream that won't rise", "Warts on cattle",
                                  "Cattle eating dirt", "A coughing cow"))


def test_a_calf_that_wont_drink_from_a_bucket_gets_bucket_training_not_the_newborn_answer():
    assert animal_facts.say(None, "the calf won't drink from the bucket").startswith("Teaching a calf to drink")
    assert animal_facts.say(None, "the calf won't drink").startswith("A calf that won't nurse")


def test_no_hundred_and_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
