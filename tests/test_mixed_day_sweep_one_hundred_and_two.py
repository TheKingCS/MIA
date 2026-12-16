"""The hundred-and-second mixed day sweep: berries, grapes, rhubarb and asparagus said as they are.

What it is: the tests for a hundred-and-second mixed sweep (2026-12-16), in which 23 of 30 troubles with strawberries,
blueberries, raspberries, blackberries, grapes, gooseberries, currants, rhubarb and asparagus said as statements ("the
blueberry leaves are turning yellow", "the grapes are sour", "the asparagus spears are thin") went to the model, nine
with an answer MIA already had (gray mold, runners, dying canes, birds, black rot, pruning, elderberry, rhubarb
flowers, renovating an old bed).
What it does: checks that each has a route and its answer (ORCHARD rows in core/land_rules.py, with the older rows
widened to take the plain sentence); that muffins, pies and lawn grubs get none of the new answers; and that nearby
everyday sentences aren't routed to them.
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
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": garden_trouble.trouble,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the strawberries are small': ('garden_trouble', 'Small strawberries: old plants'),
    'the strawberries are rotting on the plant': ('grow_rule', 'Strawberries rotting on the pl'),
    'the strawberry runners are everywhere': ('grow_rule', 'Strawberry runners: the long s'),
    'the strawberry leaves have red spots': ('land_rule', 'Red or purple spots on strawbe'),
    'the birds are eating the strawberries': ('land_rule', 'Keeping birds off berries: net'),
    "the blueberries aren't producing": ('land_rule', "Blueberries that won't produce"),
    'the blueberry leaves are turning yellow': ('land_rule', 'Yellow blueberry leaves: most '),
    'the blueberry bushes are dying': ('land_rule', 'Blueberry bushes dying: usuall'),
    'the raspberries are crumbly': ('land_rule', 'Crumbly raspberries (they fall'),
    'the raspberry canes are dying': ('grow_rule', 'Raspberry canes dying back: fi'),
    'the raspberries are spreading everywhere': ('land_rule', 'Raspberries spreading: they se'),
    'the blackberries are taking over': ('land_rule', 'Blackberries taking over: cut '),
    'the blackberry canes have orange spots': ('land_rule', 'Orange spots or powder under b'),
    'the grapes are splitting': ('land_rule', 'Fruit splitting: uneven water.'),
    'the grapes have black spots': ('land_rule', 'Grapes rotting on the vine: bl'),
    'the grape leaves have white powder': ('garden_trouble', 'Powdery mildew (white powder o'),
    "the grapes aren't ripening": ('land_rule', "Grapes that won't ripen or sta"),
    'the grapes are sour': ('land_rule', "Grapes that won't ripen or sta"),
    'the grapevine is growing too much': ('land_rule', 'Pruning grapes, in late winter'),
    'the japanese beetles are on the grapes': ('land_rule', 'Japanese beetles: knock them i'),
    "the elderberries aren't flowering": ('land_rule', 'An elderberry not flowering: i'),
    'the gooseberries have mildew': ('land_rule', 'Mildew on gooseberries is Amer'),
    'the currants have aphids': ('land_rule', 'Aphids on currants: the red, p'),
    'the rhubarb is flowering': ('land_rule', 'Rhubarb flowering is normal, o'),
    'the rhubarb stalks are thin': ('land_rule', 'Thin rhubarb stalks: the crown'),
    'the strawberry plants are old': ('land_rule', 'Renovating a June-bearing stra'),
    "the raspberry bushes didn't fruit this year": ('land_rule', "Raspberries that didn't fruit:"),
    "the blueberries are dropping before they're ripe": ('land_rule', 'Blueberries dropping before th'),
    'the grape clusters are thin': ('land_rule', 'Thin, loose grape clusters: po'),
    'the asparagus spears are thin': ('land_rule', 'Thin asparagus spears: stop pi'),
}

# everyday sentences near the new routes, none a berry, grape, rhubarb or asparagus trouble
NEARBY = [
    'the japanese beetle grubs are in the lawn',
    'I have japanese beetle grubs in the grass',
    'the strawberry jam is sour',
    'the grape juice is sour',
    'the milk is sour',
    'the strawberry smoothie has red spots',
    'the blueberry muffins are dropping',
    "the raspberry jam didn't set",
    'the grape jelly is too thin',
    'the blueberry pancakes are thin',
    'the asparagus soup is thin',
    'my hair is thin',
    'the rose leaves are turning yellow',
    'the dog has black spots',
    'the kids are spreading everywhere',
    'the rhubarb pie is runny',
    'the grapefruit is sour',
    'the birds are eating the chicken feed',
    'the currant buns are stale',
    'the gooseberry pie has mildew',
    'the rash is spreading everywhere',
    'the paint has black spots',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_berry_or_grape_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_berry_or_grape_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the blueberry muffins are dropping", "the gooseberry pie has mildew",
                                  "the japanese beetle grubs are in the lawn", "the asparagus soup is thin",
                                  "the rhubarb pie stalks are thin", "the strawberry jam leaves have red spots"])
def test_baking_and_lawn_grubs_get_no_new_berry_answer(said):
    answer = land_rules.land_rule(None, said) or ""
    assert not answer.startswith(("Blueberries dropping", "Mildew on gooseberries", "Japanese beetles:",
                                  "Thin asparagus", "Thin rhubarb", "Red or purple spots"))


def test_no_hundred_and_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
