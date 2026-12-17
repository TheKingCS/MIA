"""A hundred-and-fifty-first mixed day (2026-12-17): garden pests and diseases said as they are.

What it is: thirty garden troubles said the way a person mentions them ("the aphids are all over the kale", "the
tomatoes have blight"), which went to the model. What it does: checks each now reaches its own tool, and that nearby
sentences (pests gone, deer just standing in the yard, ants in the pantry) don't get a garden answer. How: through
`_own_tool_for`, as the earlier sweeps do.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for

ROUTED = {
    'the squash bugs are back': 'garden_trouble',
    'the cabbage worms are eating everything': 'garden_trouble',
    'the potato beetles are on the plants': 'garden_trouble',
    'the aphids are all over the kale': 'garden_trouble',
    'the japanese beetles are eating the roses': 'land_rule',
    'the tomato hornworms are back': 'garden_trouble',
    'the deer ate the beans': 'garden_trouble',
    'the slugs are eating the lettuce': 'garden_trouble',
    'the squirrels are digging up the bulbs': 'garden_trouble',
    'the cucumber beetles are everywhere': 'garden_trouble',
    'the corn has worms in the ears': 'garden_trouble',
    'the flea beetles made holes in the eggplant': 'garden_trouble',
    'the cutworms cut down my seedlings': 'garden_trouble',
    'the vine borers got the zucchini': 'garden_trouble',
    'the powdery mildew is on the squash': 'garden_trouble',
    'the tomatoes have blight': 'garden_trouble',
    'the peppers have spots on the leaves': 'garden_trouble',
    'the beans have rust': 'garden_trouble',
    'the birds are eating the strawberries': 'land_rule',
    'the voles are eating the roots': 'garden_trouble',
    'the groundhog is eating the garden': 'garden_trouble',
    'the rabbits ate the peas': 'garden_trouble',
    'the whiteflies are in the greenhouse': 'garden_trouble',
    'the spider mites are on the beans': 'garden_trouble',
    'the grasshoppers are eating everything': 'garden_trouble',
    'the ants are farming aphids': 'garden_trouble',
    'the stink bugs are on the tomatoes': 'garden_trouble',
    'the leaf miners are in the spinach': 'garden_trouble',
    'the raccoons got the sweet corn': 'garden_trouble',
}

NEARBY = [
    'the aphids are gone',
    'the deer are in the yard',
    'the ants are in the pantry',
]


@pytest.mark.parametrize("said, tool", sorted(ROUTED.items()))
def test_each_garden_trouble_said_as_it_is_reaches_its_tool(said, tool):
    assert (_own_tool_for(SimpleNamespace(), said) or (None,))[0] == tool


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_get_no_garden_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or (None,))[0] != "garden_trouble"
