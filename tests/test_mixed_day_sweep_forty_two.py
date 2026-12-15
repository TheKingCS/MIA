"""The forty-second mixed day sweep: orchard and fruit troubles said as they are.

What it is: the tests for a forty-second mixed sweep (2026-12-15), in which 19 of 30 orchard and fruit troubles said
as statements ("the rabbits chewed the bark", "the graft failed", "the fruit tree is leaning") went to the model,
eight with an answer in core/land_rules.py that no route reached, and a leaning fruit tree would have met
craft_rules' answer for felling a leaning tree.
What it does: checks each of those 19 now has a route and its answer (new ORCHARD rows for blueberries not producing,
rotting grapes, black knot, a tree oozing sap, a young tree that died, yellow citrus leaves, a branch broken by fruit
and a failed graft; the chewed bark, leaning young tree, apple scab, suckers, overgrown grapevine and birds at the
fruit rows widened; garden_trouble's gate hears "the fruit tree"); that a tomato's suckers, a pet
rabbit and a big tree leaning toward the house never get an orchard answer; and that nearby sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import garden_trouble, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"land_rule": lambda w: land_rules.land_rule(None, w), "garden_trouble": garden_trouble.trouble}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the apple tree isn't fruiting": ('land_rule', "A fruit tree that won't fruit,"),
    'the apples are dropping early': ('land_rule', 'Fruit falling early: some drop'),
    'the pear tree has fire blight': ('land_rule', 'Fire blight, a bacterial disea'),
    'the plums are rotting on the tree': ('land_rule', 'Stone fruit rotting on the tre'),
    'the fruit tree is leaning': ('land_rule', 'A young tree leaning: straigh'),
    'the bark is splitting on the tree': ('land_rule', 'A split tree trunk: a split wh'),
    'the rabbits chewed the bark': ('land_rule', 'Keeping rabbits and voles off'),
    'the tree has suckers': ('land_rule', 'Suckers at the base of a fruit'),
    "the blueberries aren't producing": ('land_rule', "Blueberries that won't produce"),
    'the grapes are rotting': ('land_rule', 'Grapes rotting on the vine: bl'),
    'the grapevine is too big': ('land_rule', 'Pruning grapes, in late winter'),
    "the fig won't ripen": ('land_rule', "Figs that won't ripen: too lit"),
    'the tree has black knot': ('land_rule', 'Black knot on plum or cherry: '),
    'the apples have spots': ('land_rule', 'Apple scab (olive-brown spots'),
    'the tree is dripping sap': ('land_rule', 'A tree oozing or dripping sap:'),
    'the young tree died': ('land_rule', 'A young tree that died, the us'),
    'the fruit tree has aphids': ('garden_trouble', 'Aphids: knock them off with a '),
    'the birds are eating the cherries': ('land_rule', 'Keeping birds off berries: net'),
    'the citrus leaves are yellow': ('land_rule', 'Yellow citrus leaves: yellow b'),
    'the tree is oozing': ('land_rule', 'A tree oozing or dripping sap:'),
    'the branch broke from too much fruit': ('land_rule', 'A branch broken by the weight '),
    'the graft failed': ('land_rule', "A graft that didn't take: the "),
}

# everyday sentences near the new routes, none an orchard trouble
NEARBY = ["the tree is leaning", "the big oak is leaning toward the house", "the tower is leaning",
          "my tomato has suckers", "the tomato plant has suckers", "the kids are eating the cherries",
          "the apples are in the basket", "the apples are on sale", "my phone died", "the young dog died",
          "the dog has spots", "my face has spots", "the birds are eating the seed", "the branch broke in the storm",
          "the lemon is sour", "the leaves are yellow", "the rabbits are in the hutch", "my rabbits chewed the cage",
          "the grapes are in the fridge"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_orchard_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_orchard_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


@pytest.mark.parametrize("said", ["my tomato has suckers", "the big oak is leaning toward the house",
                                  "my rabbits chewed the cage", "the dog has spots", "the young dog died"])
def test_a_tomato_a_big_tree_a_pet_or_a_dog_never_gets_an_orchard_answer(said):
    answer = land_rules.land_rule(None, said) or ""
    assert not answer.startswith(("Suckers at the base", "A young tree leaning", "Keeping rabbits",
                                  "Apple scab", "A young tree that died"))


def test_a_tree_heaving_at_its_base_is_an_arborists_call():
    assert "arborist" in land_rules.land_rule(None, "the fruit tree is leaning")


def test_no_forty_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
