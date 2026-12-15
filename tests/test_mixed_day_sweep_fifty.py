"""The fiftieth mixed day sweep: chickens, ducks, rabbits and turkeys said as they are.

What it is: the tests for a fiftieth mixed sweep (2026-12-15), in which 18 of 30 poultry and rabbit troubles said as
statements ("the ducks aren't laying", "the doe killed her babies", "the coop smells like ammonia") went to the model,
nine of them with an answer animal_facts or animal_care already had, and "there's blood in the eggs" would have met
the answer for blood on the shell.
What it does: checks that each trouble has a route and its answer (new rows in core/animal_facts.py for a muddy duck
pen, ducks not laying, a rabbit's runny eyes and long teeth, a doe and her kits, a frozen waterer, an ammonia coop,
eggs not hatching and a sick turkey; the pecking, ear mite and dirty egg rows widened); that blood in the eggs gets
the answer for blood spots inside; that a waterer heater warns of coop fires; and that nearby everyday sentences (the
ducks are laying well, the eggs are hatching today) aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"animal_facts": lambda w: animal_facts.say(None, w), "animal_care": lambda w: animal_care.care_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the chickens are pecking each other': ('animal_facts', 'Chickens pecking each other: s'),
    "there's blood in the eggs": ('animal_facts', 'Blood spots inside an egg: a t'),
    'a chicken has a swollen foot': ('animal_facts', 'Bumblefoot is a staph infectio'),
    'the eggs are dirty': ('animal_facts', 'Fresh eggs: unwashed, they kee'),
    'a chick has pasty butt': ('animal_facts', 'Pasty butt is droppings dried '),
    'the ducks made the pen muddy': ('animal_facts', 'Ducks turn any pen to mud: the'),
    "the ducks aren't laying": ('animal_facts', 'Ducks that stopped laying: sho'),
    'the rabbit has runny eyes': ('animal_facts', 'A rabbit with runny eyes: wipe'),
    "the rabbit's teeth are too long": ('animal_facts', "A rabbit's teeth grow all its "),
    'the doe killed her babies': ('animal_facts', 'A doe that killed or ate her k'),
    'the rabbit is shaking its head': ('animal_facts', 'Ear mites in rabbits: brown cr'),
    'the chicken waterer froze': ('animal_facts', 'A frozen chicken waterer: brin'),
    'the coop smells like ammonia': ('animal_facts', 'A coop that smells of ammonia '),
    'there are mites on the chickens': ('animal_facts', 'Mites or lice on chickens: che'),
    "the chickens won't go in the coop at night": ('animal_care', "Chickens that won't go into a "),
    'the chicken has a runny nose': ('animal_care', 'A sneezing or wheezing chicken'),
    "the eggs aren't hatching": ('animal_facts', "Eggs that aren't hatching: can"),
    'the turkey is sick': ('animal_facts', 'A sick turkey: separate it int'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the chickens are pecking at the grass',
    'the eggs are in the fridge',
    'the chick is so cute',
    'the ducks are swimming',
    'the ducks are laying well',
    'the rabbit has soft fur',
    "the rabbit's teeth are white",
    'the doe had her babies',
    'the rabbit is eating hay',
    'the waterer is full',
    'the coop smells fine',
    'the eggs are hatching today',
    'the turkey is huge',
    'the chickens went in the coop',
    'the chicken has a new friend',
    'the eggs are brown',
    'the dog is shaking his head',
    'the coop is clean',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_poultry_or_rabbit_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_poultry_or_rabbit_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_blood_in_the_eggs_gets_the_answer_for_blood_spots_inside():
    assert animal_facts.say(None, "there's blood in the eggs").startswith("Blood spots inside an egg")


def test_a_waterer_heater_answer_warns_of_coop_fires():
    assert "barn fires" in animal_facts.say(None, "the chicken waterer froze")


def test_no_fiftieth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
