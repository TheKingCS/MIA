"""The seventy-seventh mixed day sweep: compost, mulch and soil said as they are.

What it is: the tests for a seventy-seventh mixed sweep (2026-12-15), in which 24 of 30 compost, mulch and soil
troubles said as statements ("the compost is full of flies", "the worm bin smells", "the topsoil washed away") went to
the model, several with an answer MIA already had (a smelly or dry pile, hot chicken manure, clay, sandy and acid
soil, a bokashi bucket, white grubs, hard soil) and fallen leaves and crusting soil once widened.
What it does: checks that each trouble has a route and its answer (new rows in core/crop_growing.py for flies and
maggots, rats, a smelly worm bin, worms escaping, low nitrogen, moldy mulch, mushrooms in mulch, slimy clippings,
smelly compost tea, clover in the garden and missing earthworms; in core/land_rules.py for soil washing away); that
garden_trouble now hears "the soil ..." said as it is; that growing mushrooms in wood chips and worms gone with no
garden word get none of these answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "garden_trouble": garden_trouble.trouble,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the compost pile stinks': ('grow_rule', 'A smelly compost pile: a rotte'),
    "the compost isn't heating up": ('grow_rule', "A compost pile that won't heat"),
    'the compost is too wet': ('garden_trouble', 'Slimy compost: too wet and too'),
    'the compost is full of flies': ('grow_rule', 'Flies and maggots in the compo'),
    'the compost has maggots in it': ('grow_rule', 'Flies and maggots in the compo'),
    'the rats are in the compost': ('grow_rule', 'Rats in the compost come for f'),
    'the compost is dry and dusty': ('grow_rule', 'Compost drying out: it should '),
    'the chicken manure burned the plants': ('grow_rule', 'Chicken manure is hot: fresh, '),
    'the worm bin smells': ('grow_rule', 'A worm bin that smells is too '),
    'the worms are escaping the bin': ('grow_rule', 'Worms leaving the bin are tell'),
    'the soil is hard as a rock': ('garden_trouble', "Hard, compacted soil: don't wo"),
    'the soil is all clay': ('grow_rule', 'Improving clay soil: organic m'),
    'the soil is too sandy': ('grow_rule', 'Improving sandy soil: organic '),
    'the soil test came back low in nitrogen': ('grow_rule', 'Soil low in nitrogen: work in '),
    'the soil is too acidic': ('grow_rule', 'Raising soil pH (less acid): t'),
    'the garden soil is crusting over': ('garden_trouble', "Hard, compacted soil: don't wo"),
    'the mulch is moldy': ('grow_rule', 'Mold on mulch is normal and ha'),
    'the wood chips are full of mushrooms': ('grow_rule', 'Mushrooms in mulch, wood chips'),
    'the leaves are piling up': ('grow_rule', 'Fallen leaves are free mulch a'),
    'the grass clippings are slimy': ('grow_rule', 'Slimy, smelly grass clippings:'),
    'the compost tea smells bad': ('grow_rule', 'Compost tea that smells bad (r'),
    'the bokashi bucket smells': ('grow_rule', 'Bokashi is fermenting food scr'),
    "the cover crop didn't come up": ('grow_rule', "A cover crop that didn't come "),
    'the clover is taking over the garden': ('grow_rule', "Clover in the garden isn't all"),
    'the raised beds are sinking': ('grow_rule', 'Raised beds sinking is normal:'),
    'the topsoil washed away': ('land_rule', 'Soil washing away: cover it, b'),
    'the garden has white grubs in the soil': ('garden_trouble', 'White grubs in the garden (the'),
    'the earthworms are gone from the garden': ('grow_rule', 'No earthworms in the garden: t'),
}

# everyday sentences near the new routes, none a compost or soil trouble
NEARBY = [
    'the soil is wet',
    'the soil is ready to plant',
    'the dirt road is muddy',
    'the soil bags are in the truck',
    'the compost is ready',
    'the compost bin is full',
    'the worms are in the fridge',
    'the mice are in the pantry',
    'the rats are in the barn',
    'the mulch is delivered',
    'the bark is peeling off the tree',
    'the dog ate a mushroom',
    'how do i grow mushrooms in wood chips',
    'the mushrooms in the fridge are slimy',
    'the clover is blooming in the lawn',
    'the leaves are changing color',
    'the grass clippings are in the bag',
    'the flies are bad in the barn',
    'the worms are out on the driveway after the rain',
    'the soil test came back',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_compost_or_soil_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_compost_or_soil_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_growing_mushrooms_in_wood_chips_gets_no_mushrooms_in_mulch_answer():
    answer = crop_growing.grow_rule(None, "how do i grow mushrooms in wood chips") or ""
    assert not answer.startswith("Mushrooms in mulch")


def test_worms_gone_with_no_garden_word_gets_no_earthworm_answer():
    assert not crop_growing.grow_rule(None, "the worms are gone")


def test_garden_trouble_hears_the_soil_said_as_it_is():
    assert garden_trouble.trouble("the soil is hard as a rock").startswith("Hard, compacted soil")


def test_no_seventy_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
