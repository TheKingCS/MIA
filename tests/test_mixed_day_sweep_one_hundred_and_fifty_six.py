"""A hundred-and-fifty-sixth mixed day (2026-12-17): cattle said as they are.

What it is: thirty cattle sentences ("the cow has lice", "the calf is weak and cold", "the cow is pushing out her
uterus"), most of which went to the model though an answer was there. What it does: checks each reaches
animal_facts and gets its own answer (a prolapse says to call the vet now), and that nearby sentences (where the herd
is, beef, a bull market) aren't routed there. How: through `_own_tool_for` and `animal_facts.say`.
"""

from types import SimpleNamespace

import pytest

from core.animal_facts import say
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'the cow is limping': 'A lame cow: pen her and look a',
    'the calf has scours': 'Scours (calf diarrhea): it kil',
    'the cow has pinkeye': 'Pinkeye in sheep or cattle (a ',
    "the heifer won't take the bull": "A heifer that won't breed: usu",
    'the cow got out again': 'Cattle through the fence: walk',
    "the calf won't nurse": "A calf that won't nurse: the f",
    'the cow is bawling all night': 'A cow bawling all night: most ',
    'the cow has warts': 'Warts on cattle are a virus, m',
    "the cow's teat is swollen": 'A cow with a swollen teat: squ',
    'the calf is coughing': 'A coughing cow: take her tempe',
    'the cow has lice': 'Lice on cattle (rubbing, hair ',
    'the cows are eating the fence': 'Cattle reaching through or ove',
    'the cow is losing weight': 'A cow losing weight: check her',
    'the bull is getting aggressive': 'A pushy bull: never trust one,',
    'the cow has a retained placenta': 'A retained placenta (not passe',
    'the calf has a navel infection': "A calf's navel infected (swoll",
    'the cow is pushing out her uterus': 'A prolapse is an emergency: ca',
    'the cows are standing in the pond': 'Cattle standing in the pond: t',
    'the cow has foot rot': 'A lame cow: pen her and look a',
    'the cows have flies all over them': 'Flies on cattle: horn flies on',
    'the calf is weak and cold': 'A weak, cold calf: warm it fir',
    "the cow won't let down her milk": "A cow that won't let her milk ",
    'the cow is kicking when I milk her': 'An animal kicking at milking: ',
    'the heifer is due any day': 'A cow carries about 283 days (',
    'the cows are licking the salt block a lot': 'Cattle at the salt or mineral ',
    'the cow has ringworm': 'Ringworm on cattle: round, cru',
    'the calf has a hernia': 'A calf with an umbilical herni',
    "the steer won't gain weight": 'A cow losing weight: check her',
}

NEARBY = [
    'the cows are in the back pasture',
    'the beef cow is ready to butcher',
    'the calves are doing well',
    'the cow jumped over the moon',
    'the bull market is up',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_cattle_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_herd(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)
