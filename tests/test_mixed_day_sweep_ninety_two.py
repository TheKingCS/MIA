"""The ninety-second mixed day sweep: seed starting, sweet corn and weeds said as they are.

What it is: the tests for a ninety-second mixed sweep (2026-12-15), in which 23 of 30 seed starting, sweet corn and
weed troubles said as statements ("the seeds came up then disappeared", "the sweet corn isn't sweet", "the nutsedge
keeps coming up") went to the model, several with an answer MIA already had (damping off, sunburned seedlings, fungus
gnats, leggy seedlings, wind-flattened corn, crabgrass, landscape fabric).
What it does: checks that each has a route and its answer (GARDEN_SEASON rows in core/crop_growing.py for curling
and stunted seedlings, vanished sprouts, early tassels, earworms, starchy corn, rolling leaves, raccoons, short corn,
bindweed, quackgrass, thistles, purslane, poison ivy, nutsedge and seeding weeds; the fungus gnat row now takes seed
trays); that canned corn, chowder and popcorn get none of the corn answers; and that nearby everyday sentences aren't
routed to them.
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
    "garden_trouble": lambda said: garden_trouble.trouble(said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the seedlings fell over at the soil line': ('garden_trouble', 'Seedlings falling over at the '),
    "the seeds didn't come up": ('grow_rule', "Seeds that didn't come up, the"),
    'the seedlings are turning purple': ('grow_rule', 'Purple tomato seedlings (purpl'),
    'the seedlings have white fuzz on the soil': ('grow_rule', 'White fuzz or mold on seed sta'),
    'the seedlings are yellow': ('grow_rule', 'Seedlings turning yellow: once'),
    'the seedlings got sunburned when I put them out': ('grow_rule', 'Seedlings sunburned (white or '),
    'the seed trays have fungus gnats': ('grow_rule', 'Fungus gnats: they breed in we'),
    'the seedlings are stretching toward the window': ('grow_rule', 'Leggy seedlings want more ligh'),
    'the seedling leaves are curling': ('grow_rule', 'Seedling leaves curling: under'),
    'the transplants are wilting': ('grow_rule', 'Transplants wilting after plan'),
    'the seeds came up then disappeared': ('grow_rule', 'Seedlings that came up and the'),
    'the seedlings are stunted': ('grow_rule', 'Stunted seedlings: usually hun'),
    'the corn has smut': ('land_rule', 'Smut in grain: the black, powd'),
    "the corn ears aren't filled out": ('garden_trouble', 'Corn ears not filled out: poor'),
    'the corn tassels came out early': ('grow_rule', 'Corn tasseling early, while sh'),
    'the corn blew over': ('grow_rule', 'Corn knocked down by wind: you'),
    'the corn has earworms': ('grow_rule', 'Corn earworms eat the tip of t'),
    "the sweet corn isn't sweet": ('grow_rule', "Sweet corn that isn't sweet wa"),
    'the corn leaves are rolling': ('grow_rule', 'Corn leaves rolling up is the '),
    'the raccoons got the corn': ('grow_rule', 'Raccoons take sweet corn the n'),
    'the corn is short': ('grow_rule', 'Short or yellowish corn is usu'),
    'the bindweed is taking over': ('grow_rule', 'Bindweed: its roots go down 10'),
    'the quackgrass is in the beds': ('grow_rule', 'Quackgrass in the beds spreads'),
    'the thistles keep coming back': ('grow_rule', 'Thistles in the garden: Canada'),
    'the crabgrass is everywhere': ('land_rule', "Crabgrass: it's an annual from"),
    'the purslane is all over the garden': ('grow_rule', 'Purslane: pull it before it fl'),
    'the poison ivy is on the fence': ('grow_rule', 'Poison ivy (leaves of three, s'),
    'the nutsedge keeps coming up': ('grow_rule', 'Nutsedge (shiny grass-like lea'),
    'the weeds are going to seed': ('grow_rule', 'Weeds going to seed: cut the s'),
    "the landscape fabric isn't stopping the weeds": ('grow_rule', 'Keeping weeds down: mulch thic'),
}

# everyday sentences near the new routes, none a seedling, corn or weed trouble
NEARBY = [
    "the popcorn isn't popping",
    'the cornbread is short and dense',
    'the canned corn is bland',
    'the corn chowder is bland',
    'the corn tortillas are curling',
    'the kid is short',
    'the cat disappeared',
    'my keys disappeared',
    'the money disappeared',
    'the leaves are curling on the maple',
    'the paper is curling',
    'the raccoons are in the attic',
    'the corn snake is shedding',
    'my corn on my foot hurts',
    'the weeds in my lawn',
    'the bindweed flowers are pretty',
    'the thistle seed feeder is empty',
    'the finches like the thistle seed',
    'the poison control number',
    'the poison ivy rash is spreading',
    'the rash is spreading',
    'the grass seed came up then washed away',
    'the lawn is stunted',
    'the kids are stunted from screens',
    'the tassels on the curtains came off',
    'the corn maze is open',
    'the corn dog was cold',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the canned corn is bland", "the corn chowder is bland",
                                  "the popcorn isn't popping", "the cornbread is short and dense",
                                  "the corn tortillas are curling"])
def test_canned_corn_chowder_and_popcorn_get_no_garden_corn_answer(said):
    answer = crop_growing.grow_rule(None, said) or ""
    assert not answer.startswith(("Sweet corn that", "Short or yellowish corn", "Corn leaves rolling"))


def test_no_ninety_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
