"""The hundred-and-sixth mixed day sweep: chickens and the coop said as they are.

What it is: the tests for a hundred-and-sixth mixed sweep (2026-12-16), in which 16 of 30 chicken and coop troubles
said as statements ("the chick has spraddle leg", "the coop is damp", "the hens are laying in the bushes") went to the
model, most getting "which animal?", six with an answer MIA already had (pasty butt, molting, a pale comb, pale yolks,
blood spots, huddling chicks).
What it does: checks that each has a route and its answer (FOWL_TWO rows in core/animal_facts.py, and the older
chicken rows widened to take the plain sentence); that a beekeeper's comb, a person's swollen eye and a wheat crop get
none of the new answers; and that nearby everyday sentences aren't routed to them. A bare "the comb is pale" stays with
the model, since it could be honeycomb.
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
    'the eggs have thin shells': ('animal_facts', 'Thin or soft shells: usually n'),
    'the chickens are pecking each other': ('animal_facts', 'Chickens pecking each other: s'),
    'the rooster is crowing all night': ('animal_facts', 'A rooster crowing all night: l'),
    'the rooster is attacking me': ('animal_facts', 'A rooster that attacks people:'),
    'the hen is broody': ('animal_facts', 'A broody hen stays on the nest'),
    'the chicks are pasty': ('animal_facts', 'Pasty butt is droppings dried '),
    'the chick has spraddle leg': ('animal_facts', "Spraddle leg (a chick's legs s"),
    'the hen has a bare back': ('animal_facts', 'A hen with a bare back: most o'),
    'the chickens are molting': ('animal_facts', 'Molting: once a year, usually '),
    "the hen's comb is pale": ('animal_facts', "A pale comb: a hen that's stop"),
    "the hen's comb has black spots": ('animal_facts', "Black spots on a chicken's com"),
    'the chicken has a swollen eye': ('animal_facts', 'A chicken with a swollen eye: '),
    'the chicken has a swollen foot': ('animal_facts', 'Bumblefoot is a staph infectio'),
    'the chickens have mites': ('animal_facts', 'Mites or lice on chickens: che'),
    'the coop smells like ammonia': ('animal_facts', 'A coop that smells of ammonia '),
    'the coop is damp': ('animal_facts', 'A damp coop sickens chickens: '),
    'the water froze in the coop': ('animal_facts', 'Chicken water freezing: a heat'),
    'the eggs are dirty': ('animal_facts', 'Fresh eggs: unwashed, they kee'),
    'the yolks are pale': ('animal_facts', "Yolk color is the hen's diet: "),
    'the eggs have blood spots': ('animal_facts', 'Blood spots inside an egg: a t'),
    'the hens are laying in the bushes': ('animal_facts', 'Hens laying in the bushes: kee'),
    'the chickens are scratching up the garden': ('animal_facts', 'Chickens scratching up the gar'),
    "the chicken has a crop that's full in the morning": ('animal_facts', 'A crop still full in the morni'),
    'the chickens are eating the feed too fast': ('animal_facts', 'Chicken feed going too fast: a'),
    'the chicks are huddling under the lamp': ('animal_facts', 'Chicks tell you the heat: hudd'),
}

# everyday sentences near the new routes, none a chicken or coop trouble
NEARBY = [
    'the comb is pale',
    'the honey comb has black spots',
    'my hair comb is broken',
    'the baby is crowing',
    "the neighbor's rooster is crowing",
    'my kid has a swollen eye',
    'the dog has a swollen eye',
    'the towels are damp',
    "the dog's water froze",
    'the kids are laying in the bushes',
    'the dog is digging up the garden',
    'the deer are eating the garden',
    'the crop is full of weeds',
    'the wheat crop is full',
    'the cat is eating too fast',
    'the paste is pasty',
    'my skin is pasty',
    'the snake is molting',
    'I have a bare back',
    'the eggs are in the fridge',
    'the soup has spots',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_chicken_or_coop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_chicken_or_coop_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the honey comb has black spots", "my kid has a swollen eye", "the wheat crop is full",
                                  "the basement is damp", "the dog is digging up the garden", "the snake is molting"])
def test_honeycomb_people_and_field_crops_get_no_new_chicken_answer(said):
    answer = animal_facts.say(None, said) or ""
    assert not answer.startswith(("Black spots on a chicken", "A chicken with a swollen eye", "A crop still full",
                                  "A damp coop", "Chickens scratching", "Molting:"))


def test_no_hundred_and_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
