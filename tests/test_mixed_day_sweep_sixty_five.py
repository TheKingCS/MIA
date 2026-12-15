"""The sixty-fifth mixed day sweep: the summer vegetable garden said as it is.

What it is: the tests for a sixty-fifth mixed sweep (2026-12-15), in which 14 of 30 summer garden troubles said as
statements ("the beans stopped producing", "the okra is tough", "the garlic is ready") went to the model, five of them
with an answer MIA already had (split cabbage heads, herbs going to seed, pumpkins not setting fruit, holes in kale
and flea beetle holes in eggplant leaves, the last three once widened) and a drought row that now hears "too dry".
What it does: checks that each trouble has a route and its answer (new SPRING_GARDEN rows in core/crop_growing.py for
beans that stopped producing, cracking soil, a splitting cantaloupe, tough okra, garlic that's
ready, small beets and peas drying up; the peppers-not-setting row widened for "dropping their flowers"; eggplant added to garden_trouble's crops said as they are); that peas drying up
in summer are called normal; and that nearby everyday sentences aren't routed or answered.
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
    "garden_trouble": garden_trouble.trouble,
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the beans stopped producing': ('grow_rule', 'Beans that stopped producing: '),
    'the peppers are dropping their flowers': ('grow_rule', 'Peppers not setting fruit: hea'),
    'the soil is cracking': ('grow_rule', 'Cracking garden soil is clay d'),
    'the cantaloupe is splitting': ('grow_rule', 'A cantaloupe splitting: a big '),
    "the pumpkins aren't setting fruit": ('grow_rule', 'Squash flowers falling is norm'),
    'the okra is tough': ('grow_rule', 'Tough okra was picked too big:'),
    'the garlic is ready': ('grow_rule', 'Garlic is ready when the lower'),
    'the kale has holes in it': ('garden_trouble', 'Cabbage worms (green caterpill'),
    'the cabbage heads are splitting': ('garden_trouble', 'A split cabbage took up a lot '),
    'the eggplant has tiny holes in the leaves': ('garden_trouble', 'Flea beetles (tiny holes, like'),
    'the beets are small': ('grow_rule', 'Small beets: usually too crowd'),
    'the peas are drying up': ('grow_rule', 'Peas drying up in summer is no'),
    'the herbs are going to seed': ('garden_trouble', 'Herbs going to seed: pinch off'),
    'the garden is too dry': ('grow_rule', 'Keeping a garden alive in a dr'),
}

# everyday sentences near the new routes, none a garden trouble
NEARBY = [
    'the beans are up',
    'the peppers are red',
    'the soil is wet',
    'the cantaloupe is sweet',
    'the pumpkins are orange',
    'the okra is in the fridge',
    'the garlic is in the pantry',
    'the beets are in the soup',
    'the peas are in the freezer',
    'the garden is beautiful',
    'the kale is in the salad',
    'the eggplant is purple',
    'the herbs are on the windowsill',
    'the dinner is ready',
    'the kids are dropping their toys',
    'the sidewalk is cracking',
    'the phone screen is cracking',
    'my coffee is too dry',
    'the cake is ready',
    'the baby is small',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_summer_garden_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_summer_garden_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert all(answer(said) is None for answer in TOOLS.values())


def test_peas_drying_up_in_summer_are_called_normal():
    assert "normal" in crop_growing.grow_rule(None, "the peas are drying up")


def test_no_sixty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
