"""The ninety-third mixed day sweep: lawn and yard troubles said as they are.

What it is: the tests for a ninety-third mixed sweep (2026-12-15), in which 25 of 30 lawn and yard troubles said as
statements ("the new sod is dying", "the lawn has red thread", "the creeping charlie is everywhere") went to the
model, several with an answer MIA already had (yellowing, moss, grubs, clover, shade, and mushrooms, dog spots, a
bumpy lawn and a muddy yard, whose rows now take those words).
What it does: checks that each has a route and its answer (LAWN rows in core/land_rules.py for failed seed, dying
sod, weeds, thin grass, dollar spot, mildew, fairy rings, scalping, fast growth, snow mold, ant hills, chinch bugs,
zoysia, dormancy, red thread and creeping Charlie); that a loose red thread, a dollar and fairy lights get none of the
lawn answers; and that nearby everyday sentences aren't routed to them.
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
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": lambda said: garden_trouble.trouble(said),
    "land_rule": lambda said: land_rules.land_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the lawn has brown patches': ('land_rule', 'A lawn turning yellow or brown'),
    'the grass is turning yellow': ('land_rule', 'A lawn turning yellow or brown'),
    'the lawn has moss': ('land_rule', 'Moss in a lawn means the grass'),
    'the yard has mushrooms everywhere': ('land_rule', 'Mushrooms in a lawn: they come'),
    'the lawn has grubs': ('land_rule', 'Grubs (beetle larvae eating th'),
    'the moles are tearing up the yard': ('garden_trouble', 'Moles eat grubs and worms, not'),
    'the dog spots are killing the grass': ('land_rule', 'Dog urine spots: soak the spot'),
    "the grass won't grow under the tree": ('land_rule', 'Grass under a tree: shade and '),
    'the clover is taking over the lawn': ('land_rule', 'Clover in a lawn: many keep it'),
    'the dandelions are everywhere': ('land_rule', 'Dandelions: dig them out with '),
    'the lawn is full of weeds': ('land_rule', 'A lawn full of weeds is a thin'),
    "the grass seed didn't come up": ('land_rule', "Grass seed that didn't come up"),
    'the new sod is dying': ('land_rule', 'New sod dying: almost always w'),
    'the lawn is bumpy': ('land_rule', 'Leveling a yard: for small dip'),
    'the grass is thin': ('land_rule', 'Thin grass: shade, compacted s'),
    'the lawn has dollar spot': ('land_rule', 'Dollar spot (small straw-color'),
    'the grass has white powder on it': ('land_rule', 'White powder on grass is powde'),
    'the lawn has fairy rings': ('land_rule', 'Fairy rings (a ring of dark gr'),
    'the lawn mower is scalping the grass': ('land_rule', 'The mower scalping the grass: '),
    'the grass is growing too fast': ('land_rule', 'Grass growing too fast: spring'),
    'the lawn is patchy after winter': ('land_rule', 'A patchy lawn after winter is '),
    'the grass is dying in the shade': ('land_rule', 'Grass for shade: fine fescues '),
    'the lawn has ant hills': ('land_rule', 'Ant hills in the lawn: mostly '),
    'the yard is all mud': ('land_rule', 'A muddy, soggy yard: find wher'),
    'the lawn has chinch bugs': ('land_rule', 'Chinch bugs: tiny black bugs w'),
    'the zoysia is browning': ('land_rule', 'Zoysia and other warm-season g'),
    'the grass is going dormant': ('land_rule', 'Grass going dormant: in a summ'),
    'the lawn has red thread': ('land_rule', 'Red thread (pink or red thread'),
    'the creeping charlie is everywhere': ('land_rule', 'Creeping Charlie (ground ivy, '),
}

# everyday sentences near the new routes, none a lawn or yard trouble
NEARBY = [
    'the baby has red thread marks',
    'the sweater has a red thread loose',
    'the shirt is thin',
    'my hair is thinning',
    'the ice is thin',
    'the soup is thin',
    'the dog spots a squirrel',
    'the dog has spots on his belly',
    'the kids are growing too fast',
    'the bills are growing too fast',
    'the bear is going dormant',
    'the business is going dormant',
    'the mushrooms in the fridge are slimy',
    'the morels are in the yard',
    'the yard sale is saturday',
    'the yard stick broke',
    'the patchy wifi after the winter storm',
    'the chair is bumpy',
    'the road is bumpy',
    'the bugs are in the kitchen',
    'the new carpet is dying',
    'my phone is dying',
    'the battery is dying',
    'the creek is all mud',
    'the truck is all mud',
    'the dollar is weak',
    'the fairy lights are out',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the baby has red thread marks", "the sweater has a red thread loose",
                                  "the dollar is weak", "the fairy lights are out", "my hair is thinning"])
def test_threads_dollars_and_lights_get_no_lawn_answer(said):
    answer = land_rules.land_rule(None, said) or ""
    assert not answer.startswith(("Red thread", "Dollar spot", "Fairy rings", "Thin grass"))


def test_no_ninety_third_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
