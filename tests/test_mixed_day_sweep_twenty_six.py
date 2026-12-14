"""The twenty-sixth mixed day sweep: 30 orchard and berry troubles said as they are, each to its answer.

What it is: the tests for a twenty-sixth mixed sweep (2026-12-14), in which 29 of 30 fruit tree and berry troubles
said as statements ("the apple tree didn't fruit this year", "the cherry tree is oozing sap", "the raspberries are
crumbly") went to the model, a third of them with an answer in core/land_rules.py that only a question reached.
What it does: checks each has a route and its answer: new ORCHARD rows (bearing every other year, small fruit, pears
rotting on the tree, a stone fruit tree oozing sap, holes in a peach trunk, suckers at the base, tent caterpillars, a
young tree leaning, blackberries taking over, small blueberries, crumbly raspberries, figs
that won't ripen, raspberries that didn't come back, an elderberry not flowering, a lemon tree dropping leaves) and
rows widened to hear the statement (a tree that didn't fruit, dropped its fruit, grapes splitting, a pear tree looking
burnt, black spots on apple leaves, white powder on leaves, a tree covered in aphids); and that everyday orchard
sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble, land_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"land_rule": lambda w: land_rules.land_rule(None, w), "garden_trouble": garden_trouble.trouble,
         "grow_rule": lambda w: crop_growing.grow_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the apple tree didn't fruit this year": ('land_rule', "A fruit tree that won't fruit,"),
    'the peach leaves are curling': ('land_rule', 'Peach leaf curl: red, puckered'),
    'the apples have worms in them': ('land_rule', 'Codling moth is the worm in th'),
    'the pears are rotting on the tree': ('land_rule', 'Pears rotting on the tree: Eur'),
    'the cherry tree is oozing sap': ('land_rule', 'A stone fruit tree oozing sap '),
    'the blueberries are small': ('land_rule', 'Small blueberries: dry soil wh'),
    'the raspberries are crumbly': ('land_rule', 'Crumbly raspberries (they fall'),
    'the strawberries are getting eaten': ('garden_trouble', 'Strawberries getting eaten, by'),
    'the grapes split': ('land_rule', 'Fruit splitting: uneven water.'),
    "the fig isn't ripening": ('land_rule', "Figs that won't ripen: too lit"),
    'the plum tree dropped all its fruit': ('land_rule', 'Fruit falling early: some drop'),
    'the apple tree has black spots on the leaves': ('land_rule', 'Black on apple leaves is usual'),
    'the young tree is leaning': ('land_rule', 'A young tree leaning: straight'),
    'deer are eating the fruit trees': ('land_rule', 'Protecting young trees from de'),
    'the bark is split on the apple tree': ('land_rule', 'A split tree trunk: a split wh'),
    'the blackberries are taking over': ('land_rule', 'Blackberries taking over: cut '),
    'the blueberry leaves are turning red': ('grow_rule', 'Red blueberry leaves: in fall '),
    'the apples are tiny': ('land_rule', 'Small fruit on a tree: too man'),
    'the peach tree has holes in the trunk': ('land_rule', 'Holes in a peach or plum trunk'),
    'the grape leaves have white powder': ('garden_trouble', 'Powdery mildew (white powder o'),
    'the tree has suckers at the base': ('land_rule', 'Suckers at the base of a fruit'),
    'the pear tree looks burnt': ('land_rule', 'Fire blight, a bacterial disea'),
    'the apple tree only fruits every other year': ('land_rule', 'A fruit tree bearing every oth'),
    'the cherries are cracking': ('land_rule', 'Fruit splitting: uneven water.'),
    "the raspberries didn't come back": ('land_rule', "Raspberries that didn't come b"),
    'the tree has tent caterpillars': ('land_rule', 'Tent caterpillars: pull the si'),
    "the elderberry isn't flowering": ('land_rule', 'An elderberry not flowering: i'),
    'the fruit tree is covered in aphids': ('garden_trouble', 'Aphids: knock them off with a '),
    'rabbits chewed the bark off the tree': ('land_rule', 'Keeping rabbits and voles off '),
    'the lemon tree is dropping leaves': ('land_rule', 'A lemon tree dropping leaves i'),
}

# everyday sentences near the new routes, none an orchard trouble
NEARBY = ["the apple tree is blooming", "the peaches are ripe", "the blueberries are delicious",
          "the strawberries are in a pot", "the grapes are sweet", "the fig tree is big", "the apples are in the cellar",
          "the young tree is planted", "the tree has a bird nest", "the lemon tree is on the porch",
          "the raspberries are ripe", "my phone is covered in dust", "the pears are on the counter",
          "the apples are small but sweet this year"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_orchard_or_berry_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_orchard_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_no_twenty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
