"""The seventieth mixed day sweep: the garden in fall and the harvest in storage said as they are.

What it is: the tests for a seventieth mixed sweep (2026-12-15), in which 24 of 30 fall garden and storage troubles
said as statements ("the frost killed the tomatoes", "the garlic I planted is coming up already", "the potatoes are
rotting in storage") went to the model, two of them with an answer MIA already had (apples going soft, a rain barrel
about to freeze) and two more once widened (strawberries needing mulch, soil too wet to work).
What it does: checks that each trouble has a route and its answer (new SPRING_GARDEN rows in core/crop_growing.py
for frost-killed plants, green tomatoes that won't ripen, carrots frozen in the ground, leaves piling up, bare beds,
garlic up in fall, frozen kale, small Brussels sprouts, a cover crop that didn't come up, hoses left out, brown
asparagus ferns, herbs and rhubarb dying back, sinking raised beds and wet seeds; STORAGE rows in
core/kitchen_making.py for potatoes rotting, moldy sweet potatoes and rotting pumpkins); that garlic up in fall is
called normal; that "the tool shed is a mess" stays the model's; and that nearby everyday sentences aren't routed
or answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, kitchen_making, land_rules, offgrid_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "making_food": lambda said: kitchen_making.making_food(None, said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
    "offgrid_rule": lambda said: offgrid_rules.offgrid_rule(None, said),
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the frost killed the tomatoes': ('grow_rule', 'Frost-killed tender plants (to'),
    "the green tomatoes won't ripen": ('grow_rule', 'Green tomatoes ripening indoor'),
    'the squash got frost bit': ('grow_rule', 'Frost-killed tender plants (to'),
    'the potatoes are rotting in storage': ('making_food', 'Potatoes rotting in storage: p'),
    'the apples are going soft in the cellar': ('making_food', 'Apples going soft: they keep b'),
    'the carrots in the ground are frozen': ('grow_rule', 'Carrots frozen in the ground a'),
    "the cover crop didn't come up": ('grow_rule', "A cover crop that didn't come "),
    'the leaves are piling up in the garden': ('grow_rule', 'Fallen leaves are free mulch a'),
    'the garden beds are bare for winter': ('grow_rule', 'Bare garden beds over winter l'),
    'the garlic I planted is coming up already': ('grow_rule', 'Garlic sprouting in the fall i'),
    'the kale froze': ('grow_rule', 'Frozen kale usually recovers: '),
    'the brussels sprouts are small': ('grow_rule', 'Small Brussels sprouts: they n'),
    'the sweet potatoes are getting moldy': ('making_food', 'Sweet potatoes getting moldy: '),
    'the pumpkins are rotting on the porch': ('making_food', 'Pumpkins rotting: on a porch, '),
    'the hoses are still out': ('grow_rule', 'Hoses left out in winter: drai'),
    'the rain barrel is going to freeze': ('offgrid_rule', 'Winterizing a rain barrel: bef'),
    'the asparagus ferns are brown': ('grow_rule', 'Brown asparagus ferns in fall '),
    'the strawberries need mulch': ('grow_rule', 'Winterizing strawberries: wait'),
    'the raised beds are sinking': ('grow_rule', 'Raised beds sinking is normal:'),
    'the soil is too wet to work': ('land_rule', 'A field too wet to cut or work'),
    'the herbs are dying back': ('grow_rule', 'Herbs dying back in fall: pere'),
    'the rhubarb leaves are dead': ('grow_rule', 'Dead rhubarb leaves in fall ar'),
    'the seeds got wet': ('grow_rule', "Seeds that got wet: if they've"),
}

# everyday sentences near the new routes, none a garden or storage trouble
NEARBY = [
    'the tomatoes are ripe',
    'the frost is pretty',
    'the potatoes are in the oven',
    'the pumpkins are on the porch',
    'the leaves are pretty this year',
    'the beds are made',
    'the kale is in the soup',
    'the hoses are in the shed',
    'the seeds are planted',
    'the herbs are in the kitchen',
    'the kids beds are bare',
    'the cover is on the grill',
    'the soil is dark',
    'the apples are in the cellar',
    'the green tomatoes are in the box',
    'my phone got wet',
    'the dog got wet',
    'the carrots are in the fridge',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fall_garden_or_storage_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_fall_garden_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert not crop_growing.grow_rule(None, said) and not kitchen_making.making_food(None, said)


def test_garlic_up_in_the_fall_is_called_normal():
    assert "normal" in crop_growing.grow_rule(None, "the garlic I planted is coming up already")


def test_a_messy_tool_shed_stays_with_the_model():
    assert _own_tool_for(SimpleNamespace(), "the tool shed is a mess") is None


def test_no_seventieth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
