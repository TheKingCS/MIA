"""The eighty-ninth mixed day sweep: squash, cucumbers and melons said as they are.

What it is: the tests for an eighty-ninth mixed sweep (2026-12-15), in which 26 of 30 squash, cucumber and melon
troubles said as statements ("the zucchini are rotting at the tip", "the watermelon is white inside", "the squash has
a hole at the base of the stem") went to the model, several with an answer MIA already had (wilting squash, squash
bugs, cucumber beetles, a huge zucchini, flowers falling, a split melon). "The vines are dying back early" could be
any vine, so it stays with the model.
What it does: checks that each has a route and its answer (GARDEN_SEASON rows in core/crop_growing.py for rotting
tips, curled and hollow cucumbers, a cantaloupe's ripeness, rot on the ground, the vine borer, leaf spots, a sprawling
vine, drying gourds, winter squash ripeness, yellow cucumbers, shriveling fruit, pale pumpkins, a white watermelon,
no female flowers, vines dying back, spots on a butternut and stringy spaghetti squash); that leaves, potato and
grape vines and pumpkin pie get none of the fruit answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": lambda said: garden_trouble.trouble(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the squash plants wilted overnight': ('garden_trouble', 'A squash or cucumber wilting, '),
    'the zucchini are rotting at the tip': ('grow_rule', 'Zucchini rotting at the tip: a'),
    'the squash flowers fall off without fruit': ('grow_rule', 'Squash flowers falling is norm'),
    'the cucumbers are bitter': ('grow_rule', 'Bitter cucumbers come from str'),
    'the cucumbers are curled': ('grow_rule', 'Curled or crooked cucumbers: p'),
    'the cucumber leaves have white powder': ('garden_trouble', 'Powdery mildew (white powder o'),
    'the cucumber vines are wilting': ('garden_trouble', 'A squash or cucumber wilting, '),
    'the melons split open': ('grow_rule', 'A cantaloupe splitting: a big '),
    "the watermelons aren't sweet": ('garden_trouble', "A watermelon that isn't sweet:"),
    "the cantaloupe isn't ripening": ('grow_rule', 'A cantaloupe is ripe when it s'),
    'the pumpkins are rotting on the ground': ('grow_rule', 'Pumpkins rotting on the ground'),
    'the squash bugs are everywhere': ('garden_trouble', 'Squash bugs: every few days ch'),
    'the cucumber beetles are on the plants': ('garden_trouble', 'Cucumber beetles (yellow with '),
    'the zucchini got huge overnight': ('garden_trouble', "A zucchini that got huge: it's"),
    'the squash has a hole at the base of the stem': ('grow_rule', 'A hole at the base of a squash'),
    'the pickling cucumbers are hollow': ('grow_rule', 'Hollow pickling cucumbers come'),
    'the melon leaves have brown spots': ('grow_rule', 'Spots on squash, melon and cuc'),
    'the pumpkin vine is taking over the yard': ('grow_rule', 'A pumpkin vine taking over: pi'),
    "the gourds won't dry": ('grow_rule', 'Drying gourds takes months: le'),
    "the winter squash isn't ripe yet": ('grow_rule', 'Winter squash is ripe when the'),
    'the cucumbers turned yellow': ('grow_rule', 'Yellow cucumbers are overripe:'),
    'the squash leaves have yellow spots': ('grow_rule', 'Spots on squash, melon and cuc'),
    'the zucchini is shriveling': ('grow_rule', 'A young zucchini that shrivels'),
    'the pumpkins are pale': ('grow_rule', 'Pale pumpkins: picked early, o'),
    'the watermelon is white inside': ('grow_rule', 'A watermelon white inside was '),
    'the cucumber plants have no female flowers': ('grow_rule', 'No female flowers yet is usual'),
    "the squash leaves are huge and there's no fruit": ('grow_rule', 'Squash flowers falling is norm'),
    'the butternut squash has spots': ('grow_rule', 'Spots on a butternut: pale pat'),
    'the spaghetti squash is stringy': ('grow_rule', 'Spaghetti squash is meant to b'),
}

# everyday sentences near the new routes, none a squash or melon trouble
NEARBY = [
    'the cucumber leaves are yellow',
    'the potato vines are dying back',
    'the grape vines are dying back',
    'the pumpkin pie is pale',
    'the zucchini bread is dry',
    'the cucumber salad is watery',
    'the squash soup is bland',
    'the watermelon is in the fridge',
    'the gourd birdhouse is cracked',
    'the melon ball scoop is lost',
    'the pumpkin spice latte is too sweet',
    'the spaghetti is stringy',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the cucumber leaves are yellow", "the pumpkin leaves have white powder",
                                  "the zucchini leaves are shriveling", "the potato vines are dying back",
                                  "the grape vines are dying back", "the pumpkin pie is pale"])
def test_leaves_other_vines_and_a_pie_get_no_squash_fruit_answer(said):
    answer = crop_growing.grow_rule(None, said) or ""
    assert not answer.startswith(("Yellow cucumbers", "Pale pumpkins", "A young zucchini", "Vines dying back"))


def test_no_eighty_ninth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
