"""The thirty-fifth mixed day sweep: 30 vegetable garden troubles said as they are, each to its answer.

What it is: the tests for a thirty-fifth mixed sweep (2026-12-14), in which 23 of 30 crop troubles said as
statements ("the tomatoes are splitting", "the corn ears aren't filled out", "the beets are woody") went to the
model: core/garden_trouble.py heard "my tomatoes" but not "the tomatoes", so eight with an answer went unanswered.
What it does: checks each has a route and its answer: garden_trouble's gate now hears "the" and a crop, and new
TROUBLES rows (small onions, unfilled corn ears, radishes all leaves, flowering broccoli, cabbage worms, yellowing
peas, pumpkins not growing, a watermelon not sweet, small strawberries, bolting spinach, woody beets, black spots on
tomatoes, slimy compost, a raised bed drying out); bitter cucumbers and a smelly pile stay core/crop_growing.py's;
and that everyday garden sentences aren't routed, nor answered by garden_trouble.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"garden_trouble": garden_trouble.trouble, "grow_rule": lambda w: crop_growing.grow_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the tomatoes are splitting': ('garden_trouble', 'Tomatoes split when a lot of w'),
    'the tomato leaves are curling': ('garden_trouble', 'Tomato leaves curling: upward '),
    'the zucchini are rotting at the end': ('garden_trouble', 'Blossom end rot (a dark, sunke'),
    'the cucumbers are bitter': ('grow_rule', 'Bitter cucumbers come from str'),
    'the lettuce bolted': ('garden_trouble', 'Bitter lettuce: heat and long '),
    'the beans have holes in the leaves': ('garden_trouble', 'Holes in bean leaves, by the c'),
    'the onions are small': ('garden_trouble', 'Small onions: usually the wron'),
    "the corn ears aren't filled out": ('garden_trouble', 'Corn ears not filled out: poor'),
    'the seedlings fell over': ('garden_trouble', 'Seedlings falling over at the '),
    'the radishes are all leaves': ('garden_trouble', 'Radishes all leaves: too crowd'),
    'the broccoli is flowering': ('garden_trouble', 'Broccoli flowering: it was lef'),
    'the garlic leaves are yellow': ('garden_trouble', 'Yellow garlic leaves: in late '),
    'the cabbage has worms': ('garden_trouble', 'Cabbage worms (green caterpill'),
    'the peas are yellowing': ('garden_trouble', 'Peas yellowing: at the bottom '),
    "the pumpkins aren't growing": ('garden_trouble', 'Pumpkins not growing: little f'),
    "the watermelon isn't sweet": ('garden_trouble', "A watermelon that isn't sweet:"),
    'the strawberries are small': ('garden_trouble', 'Small strawberries: old plants'),
    'the spinach bolted': ('garden_trouble', 'Spinach bolting (sending up a '),
    'the beets are woody': ('garden_trouble', 'Woody beets: left too long, or'),
    'the compost is slimy': ('garden_trouble', 'Slimy compost: too wet and too'),
    'the compost smells like ammonia': ('grow_rule', 'A smelly compost pile: a rotte'),
    'the raised bed is drying out': ('garden_trouble', 'A raised bed drying out: they '),
    'the tomatoes have black spots': ('garden_trouble', 'Black spots on tomatoes: on th'),
}

# everyday sentences near the new routes, none a crop trouble
NEARBY = ["the tomatoes are ripe", "the lettuce is ready", "the onions are planted", "the corn is tall",
          "the broccoli is delicious", "the peas are up", "the pumpkins are orange", "the watermelon is huge",
          "the strawberries are sweet", "the beets are pickled", "the compost is ready", "the raised bed is built",
          "the tomatoes are in the fridge", "the kids have worms", "the cabbage is in the soup"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_crop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_garden_sentences_are_not_routed_or_answered_as_a_trouble(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}
    assert garden_trouble.trouble(said) is None


def test_no_thirty_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
