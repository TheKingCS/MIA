"""The hundredth mixed day sweep: geese, guineas, quail, turkeys and ducks said as they are.

What it is: the tests for a hundredth mixed sweep (2026-12-16), in which 29 of 30 troubles with geese, guineas, quail,
turkeys and ducks said as statements ("the gander is aggressive", "the guinea keets are dying", "the ducks are laying
in the pond") went to the model, most getting "which animal?", several with an answer MIA already had (loud guineas,
hatching, blackhead, a broody hen, a lame duck, dirty eggs).
What it does: checks that each has a route and its answer (FOWL_TWO rows in core/animal_facts.py; poults dying now reach the
older poults answer past the general sick turkey one); that a tomcat, a person named Tom and duck sauce get none of the
fowl answers; and that nearby everyday sentences aren't routed to them.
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
    'the geese are attacking people': ('animal_facts', 'Aggressive geese, most of all '),
    'the goose is limping': ('animal_facts', 'A limping goose: check the foo'),
    'the geese are honking all night': ('animal_facts', 'Geese honking all night are on'),
    'the goose is sitting on eggs': ('animal_facts', 'A goose sitting on eggs: leave'),
    'the gander is aggressive': ('animal_facts', 'Aggressive geese, most of all '),
    'the guineas are too loud': ('animal_facts', 'Guinea fowl are very loud: the'),
    "the guineas won't come home": ('animal_facts', "Guineas that won't come home o"),
    'the guineas are roosting in the trees': ('animal_facts', "Guineas that won't come home o"),
    'the guinea keets are dying': ('animal_facts', 'Guinea keets dying: they chill'),
    'the quail are pecking each other': ('animal_facts', 'Quail pecking each other: crow'),
    'the quail stopped laying': ('animal_facts', 'Quail that stopped laying: too'),
    "the quail eggs won't hatch": ('animal_facts', "Eggs that aren't hatching: can"),
    'the quail are flying out': ('animal_facts', 'Quail flying out: coturnix sho'),
    'the turkeys are fighting': ('animal_facts', 'Turkeys fighting: toms fight t'),
    'the turkey poults are dying': ('animal_facts', 'Poults dying: the usual cause '),
    'the turkey has blackhead': ('animal_facts', 'Blackhead (histomoniasis) is a'),
    'the turkey is limping': ('animal_facts', 'A limping turkey: heavy breeds'),
    "the turkeys won't go in the coop": ('animal_facts', "Turkeys that won't go in at ni"),
    'the tom is attacking me': ('animal_facts', 'A tom attacking people sees yo'),
    'the turkey hen is broody': ('animal_facts', 'A broody hen stays on the nest'),
    'the ducks are dirty': ('animal_facts', 'Dirty ducks: they need water d'),
    'the duck has a limp': ('animal_facts', 'A limping duck: look at the fo'),
    "the duck can't walk": ('animal_facts', 'A limping duck: look at the fo'),
    'the ducklings are wet and cold': ('animal_facts', 'Wet, cold ducklings can die of'),
    'the drake is too rough with the hens': ('animal_facts', 'A drake too rough with the hen'),
    'the ducks muddy the water': ('animal_facts', 'Ducks muddy any water: give th'),
    'the duck eggs are dirty': ('animal_facts', 'Fresh eggs: unwashed, they kee'),
    'the ducks are laying in the pond': ('animal_facts', 'Ducks laying in the pond: they'),
    'the muscovy is flying away': ('animal_facts', 'Muscovies fly well, especially'),
    'the geese are eating the garden': ('animal_facts', 'Geese in the garden: they graz'),
}

# everyday sentences near the new routes, none a goose, guinea, quail, turkey or duck trouble
NEARBY = [
    'the kids are dirty',
    'my hands are dirty',
    'the dishes are dirty',
    'the car is muddy',
    'the boots are muddy',
    'the boss is attacking me',
    'the tom cat is attacking me',
    'my cousin tom is attacking me',
    'the neighbors are fighting',
    'the kids are fighting',
    'the cars are honking all night',
    'my knee is limping',
    'the toddler is wet and cold',
    'the laundry is wet and cold',
    'the quail recipe is too dry',
    'the goose down jacket is torn',
    'the turkey sandwich is cold',
    'the thanksgiving turkey is too big',
    'the duck sauce is too sweet',
    'the roast duck is greasy',
    'the guinea pig is loud',
    "the guinea pigs won't come out",
    'the birds are flying away',
    'the planes are flying out',
    'the deer are eating the garden',
    'the kids are eating the garden peas',
    'the hens are laying in the barn',
    "the duck tape won't stick",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the tom cat is attacking me", "my cousin tom is attacking me",
                                  "the kids are dirty", "the toddler is wet and cold", "the guinea pigs won't come out"])
def test_tomcats_people_and_guinea_pigs_get_no_fowl_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("A tom attacking", "Dirty ducks", "Wet, cold ducklings", "Guineas that"))


def test_no_hundredth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
