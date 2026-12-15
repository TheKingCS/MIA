"""The sixty-fourth mixed day sweep: barn chores said as they are.

What it is: the tests for a sixty-fourth mixed sweep (2026-12-15), in which 23 of 30 barn chores said as statements
("the manure pile is too big", "the bedding is always wet", "the hay loft is full of pigeons") went to the model,
eight of them with an answer MIA already had (hot hay bales, a rotting round bale, an ammonia smell, mice in the feed
bin, flies in the barn, a compost pile that won't heat and a wet compost pile).
What it does: checks that each chore has a route and its answer (new SPRING_STOCK rows in core/animal_facts.py for
dusty hay, a manure pile too big or smelly, always-wet bedding, a muddy stall floor, moldy feed, wet grain, a
waterer heater that stopped, a dusty barn, a leaking barn roof, pigeons in the loft, slipping stall mats, mites in
the straw, animals wasting hay and a wet coop floor; the coop ammonia row widened to "the chicken coop smells");
that a house water heater isn't taken for a waterer heater; and that nearby everyday sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_care, animal_facts, crop_growing, garden_trouble, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "animal_care": lambda said: animal_care.care_rule(None, said),
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": garden_trouble.trouble,
}

# chore -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the hay bales are hot': ('land_rule', 'Wet hay catches fire because m'),
    'the hay is dusty': ('animal_facts', 'Dusty hay: dust and mold spore'),
    'the barn smells like ammonia': ('animal_facts', 'A coop that smells of ammonia '),
    'there are too many flies in the barn': ('animal_care', 'Flies, by their source: clean '),
    'the manure pile is too big': ('animal_facts', "A manure pile that's too big: "),
    'the manure pile smells': ('animal_facts', 'A smelly manure pile is too we'),
    'the bedding is always wet': ('animal_facts', "Bedding that's always wet: fin"),
    'the stall floor is muddy': ('animal_facts', 'A muddy stall floor: dig out t'),
    'the feed is moldy': ('animal_facts', "Moldy feed: throw it out, don'"),
    'the feed bin has mice in it': ('animal_facts', 'Rats and mice in the chicken f'),
    'the grain got wet': ('animal_facts', 'Grain that got wet: use it wit'),
    'the waterer heater stopped working': ('animal_facts', 'A waterer heater that stopped '),
    'the barn is too dusty': ('animal_facts', 'A dusty barn: dust from hay an'),
    'the barn roof is leaking': ('animal_facts', 'A leaking barn roof: find it o'),
    'the hay loft is full of pigeons': ('animal_facts', 'Pigeons in the hay loft: their'),
    'the stall mats are slipping': ('animal_facts', 'Stall mats slipping: the base '),
    'the round bale is rotting on the bottom': ('land_rule', 'Round bales rotting on the bot'),
    'the straw has mites': ('animal_facts', 'Mites in the straw: straw itch'),
    'the animals are wasting hay': ('animal_facts', 'Animals wasting hay: goats and'),
    'the chicken coop smells': ('animal_facts', 'A coop that smells of ammonia '),
    'the coop floor is wet': ('animal_facts', 'A wet coop floor: find the wat'),
    "the compost pile isn't heating up": ('grow_rule', "A compost pile that won't heat"),
    'the compost is too wet': ('garden_trouble', 'Slimy compost: too wet and too'),
}

# everyday sentences near the new routes, none a chore that needs an answer
NEARBY = [
    'the hay is in the barn',
    'the barn is red',
    'the manure is on the garden',
    'the feed is in the bin',
    'the coop door is open',
    'my grain bowl is good',
    'the roof is leaking',
    'the basement floor is wet',
    'the compost is ready',
    'the bedding is clean',
    'the horses are eating',
    'we bought a round bale',
    'the barn cat had a mouse',
    'the stall is clean',
    'the straw is in the loft',
    'the kids are wasting food',
    'the pigeons are cooing',
    'the floor is muddy from the dog',
    'the water heater stopped working',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_barn_chore_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_barn_chore_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_a_house_water_heater_is_not_taken_for_a_waterer_heater():
    answer = animal_facts.say(None, "the water heater stopped working") or ""
    assert not answer.startswith("A waterer heater")


def test_no_sixty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
