"""The hundred-and-eleventh mixed day sweep: garden troubles said as they are.

What it is: the tests for a hundred-and-eleventh mixed sweep (2026-12-16), in which 12 of 30 garden troubles said as
statements ("the beans aren't producing", "the pumpkin vines died", "the tomatoes have black bottoms") went to the
model, seven with an answer MIA already had (blossom end rot, cabbage worms, powdery mildew, hard soil, slugs, aphids,
weeds) that only took another form.
What it does: checks that each has a route and its answer (new rows in core/garden_trouble.py's TROUBLES), and that
nearby everyday sentences (a baby with worms, a wet basement, burnt cookies, a phone that died) aren't routed to it.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "garden_trouble": garden_trouble.trouble,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the tomatoes have black bottoms': ('garden_trouble', 'Blossom end rot (a dark, sunke'),
    "the beans aren't producing": ('garden_trouble', 'Beans not producing: heat is t'),
    'the corn has worms': ('garden_trouble', 'Worms in the tips of the ears '),
    'the cabbage has holes in the leaves': ('garden_trouble', 'Cabbage worms (green caterpill'),
    'the leaves have white powder on them': ('garden_trouble', 'Powdery mildew (white powder o'),
    'the soil is too hard': ('garden_trouble', "Hard, compacted soil: don't wo"),
    'the garden is too wet': ('garden_trouble', 'A garden that stays too wet: s'),
    'the plants are getting eaten by slugs': ('garden_trouble', 'Slugs: lay boards or overturne'),
    'there are aphids on the kale': ('garden_trouble', 'Aphids: knock them off with a '),
    'the pumpkin vines died': ('garden_trouble', 'Pumpkin or squash vines dying,'),
    'the tomato plants are tall and no fruit': ('garden_trouble', 'Tall tomato plants with no fru'),
    'the weeds are taking over': ('garden_trouble', 'A garden overrun with weeds: o'),
}

# everyday sentences near the new routes, none a garden trouble
NEARBY = [
    'the baby has worms',
    'the dog has worms',
    'my legs have holes in my jeans',
    'my hands have white powder on them',
    'the bed is too hard',
    'the basement is too wet',
    'the bathroom floor is too wet',
    'there are aphids',
    'there are ants in the kitchen',
    'my phone died',
    'my grandpa died',
    'the meeting had no fruit',
    'the emails are taking over',
    'the kids are taking over',
    'the beans are cooking',
    'the corn bread is dry',
    'the mattress is too hard',
    'the cake has black bottoms',
    'the cookies have black bottoms',
    'the dog is getting eaten by fleas',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_garden_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_garden_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_no_hundred_and_eleventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
