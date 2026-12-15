"""The fifty-first mixed day sweep: harvest and produce troubles said as they are.

What it is: the tests for a fifty-first mixed sweep (2026-12-15), in which 19 of 30 harvest and produce troubles said
as statements ("the tomatoes won't ripen", "the corn isn't sweet", "the basil turned black") went to the model, eight
of them with an answer kitchen_making, garden_trouble or crop_growing already had.
What it does: checks that each trouble has a route and its answer (new TROUBLES rows in core/garden_trouble.py for
tomatoes not ripening, a huge zucchini, tough beans, corn not sweet, stringy sweet potatoes, a split cabbage, herbs
going to seed and black basil, its gate hearing sweet potatoes, herbs and basil; the blossom end rot row widened for
peppers rotting on the plant; new STORAGE rows in core/kitchen_making.py for green tomatoes rotting and stale dried
herbs; the stored squash row widened for soft pumpkins and spots); and that nearby everyday sentences (the tomatoes
are ripe, the corn is sweet) aren't routed. "The carrots went limp" meets first_aid_floor's unconscious answer, a
question for Zac, so it isn't here.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble, kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"making_food": lambda w: kitchen_making.making_food(None, w), "garden_trouble": garden_trouble.trouble,
         "grow_rule": lambda w: crop_growing.grow_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the potatoes turned green': ('making_food', 'Green potatoes: the green come'),
    'the pumpkins are getting soft': ('making_food', 'Squash rotting in storage: cur'),
    'the apples are getting mealy': ('making_food', 'Apples going soft: they keep b'),
    "the tomatoes won't ripen": ('garden_trouble', "Tomatoes that won't ripen: hea"),
    'the green tomatoes are rotting': ('making_food', 'Green tomatoes rotting while t'),
    'the lettuce is bitter': ('garden_trouble', 'Bitter lettuce: heat and long '),
    'the zucchini got huge': ('garden_trouble', "A zucchini that got huge: it's"),
    'the beans got tough': ('garden_trouble', 'Tough, stringy beans were left'),
    "the corn isn't sweet": ('garden_trouble', "Corn that isn't sweet: the sug"),
    'the peppers are rotting on the plant': ('garden_trouble', 'Blossom end rot (a dark, sunke'),
    'the sweet potatoes are stringy': ('garden_trouble', 'Stringy sweet potatoes: often '),
    "the melons aren't sweet": ('garden_trouble', "A watermelon that isn't sweet:"),
    'the cabbage split': ('garden_trouble', 'A split cabbage took up a lot '),
    'the broccoli flowered': ('garden_trouble', 'Broccoli flowering: it was lef'),
    'the strawberries are moldy': ('grow_rule', 'Strawberries rotting on the pl'),
    'the herbs went to seed': ('garden_trouble', 'Herbs going to seed: pinch off'),
    'the basil turned black': ('garden_trouble', 'Basil turning black is cold da'),
    'the dried herbs lost their smell': ('making_food', 'Dried herbs that lost their sm'),
    'the winter squash has spots': ('making_food', 'Squash rotting in storage: cur'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the potatoes are planted',
    'the pumpkins are orange',
    'the apples are delicious',
    'the tomatoes are ripe',
    'the green tomatoes are on the counter',
    'the lettuce is ready',
    'the zucchini is growing',
    'the beans are up',
    'the corn is tall',
    'the peppers are hot',
    'the sweet potatoes are curing',
    'the melons are huge',
    'the cabbage is ready',
    'the broccoli is ready',
    'the strawberries are ripe',
    'the herbs are drying',
    'the basil smells amazing',
    'the dried herbs are in jars',
    'the winter squash is stored',
    'my sweet tooth is bad',
    'the corn is sweet',
    'the beans are delicious',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_harvest_or_produce_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_harvest_or_produce_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_no_fifty_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
