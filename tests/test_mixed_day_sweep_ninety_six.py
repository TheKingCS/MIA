"""The ninety-sixth mixed day sweep: sheep, pigs and cattle said as they are.

What it is: the tests for a ninety-sixth mixed sweep (2026-12-16), in which 20 of 30 sheep, pig and cattle troubles
said as statements ("the sheep have flystrike", "the sow ate her piglets", "the heifer won't breed") went to the
model, several with an answer MIA already had (a rejected lamb, crushed piglets, a sunburned pig), and "the heifer
won't breed" had been given a cow's gestation.
What it does: checks that each has a route and its answer (STOCK_THREE rows in core/animal_facts.py for wool loss,
flystrike, an aggressive ram, pinkeye, mastitis, a pig's diarrhea, a sow savaging, pigs out, tail biting, a heifer
that won't breed, cattle through the fence, lice, bawling, a pushy bull and bark eating); that a Dodge Ram, guinea
pigs and people get none of the stock answers; and that nearby everyday sentences aren't routed to them.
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
    'the sheep are losing wool': ('animal_facts', 'Sheep losing wool: hair breeds'),
    'the ewe rejected her lamb': ('animal_facts', 'A rejected lamb: first make su'),
    "the lamb won't nurse": ('animal_facts', 'A rejected lamb: first make su'),
    'the sheep have flystrike': ('animal_facts', 'Flystrike (maggots in the wool'),
    'the sheep need shearing': ('animal_facts', 'Sheep with wool are shorn abou'),
    'the ram is aggressive': ('animal_facts', 'An aggressive ram: never turn '),
    'the sheep have pink eye': ('animal_facts', 'Pinkeye in sheep or cattle (a '),
    'the ewe has mastitis': ('animal_facts', 'Mastitis (a hot, hard, swollen'),
    'the pigs are rooting up the pasture': ('animal_facts', "Pigs root: it's what they're b"),
    'the pigs are fighting': ('animal_facts', 'Pigs fighting: some shoving so'),
    'the pig has diarrhea': ('animal_facts', 'A pig with diarrhea: keep it d'),
    'the piglets are getting crushed': ('animal_facts', 'A sow lying on her piglets: mo'),
    'the pig is sunburned': ('animal_facts', 'A sunburned pig: pigs have lit'),
    'the sow ate her piglets': ('animal_facts', 'A sow eating her piglets (sava'),
    'the pigs got out': ('animal_facts', 'Pigs out: they follow a feed b'),
    'the pigs are biting tails': ('animal_facts', 'Tail biting in pigs: boredom, '),
    "the cow won't let down her milk": ('animal_facts', "A cow that won't let her milk "),
    'the calf has scours': ('animal_facts', 'Scours (calf diarrhea): it kil'),
    'the cow has pink eye': ('animal_facts', 'Pinkeye in sheep or cattle (a '),
    'the cow is limping': ('animal_facts', 'A lame cow: pen her and look a'),
    "the heifer won't breed": ('animal_facts', "A heifer that won't breed: usu"),
    "the calf won't take the bottle": ('animal_facts', 'Bottle feeding a calf: colostr'),
    'the cows broke through the fence': ('animal_facts', 'Cattle through the fence: walk'),
    'the cattle have lice': ('animal_facts', 'Lice on cattle (rubbing, hair '),
    'the cow is bawling all night': ('animal_facts', 'A cow bawling all night: most '),
    'the bull is getting pushy': ('animal_facts', 'A pushy bull: never trust one,'),
    'the cows are eating the bark off trees': ('animal_facts', 'Stock eating bark: usually sho'),
}

# everyday sentences near the new routes, none a sheep, pig or cattle trouble
NEARBY = [
    'the kids have lice',
    'my daughter has lice',
    'the kid has pink eye',
    'I have pink eye',
    'my wife has mastitis',
    'the baby has diarrhea',
    'I have diarrhea',
    'the dog got out',
    'the kids got out of bed',
    'the guinea pigs got out',
    'the boss is getting pushy',
    'the salesman is getting pushy',
    "the ram truck won't start",
    'my ram is making a noise',
    'the dodge ram is aggressive on the highway',
    'the sweater is losing wool',
    'the wool sweater is pilling',
    'the dog is biting his tail',
    'the cat is losing hair',
    'the baby is bawling all night',
    "the neighbor's dog is barking all night",
    'the bull market is over',
    'the beavers are eating the bark off the trees',
    'the deer are eating the bark off the trees',
    'the rabbits are eating the bark off the trees',
    'the kids broke through the fence',
    'the storm broke through the fence',
    'the pig roast is saturday',
    'the piggy bank broke',
    'the sow thistle is spreading',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the dodge ram is aggressive on the highway", "the guinea pigs got out",
                                  "the kids have lice", "the baby has diarrhea", "my wife has mastitis"])
def test_trucks_guinea_pigs_and_people_get_no_stock_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("An aggressive ram", "Pigs out", "Lice on cattle", "A pig with", "Mastitis"))


def test_no_ninety_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
