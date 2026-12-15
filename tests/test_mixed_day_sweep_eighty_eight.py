"""The eighty-eighth mixed day sweep: potatoes, onions, garlic and root crops said as they are.

What it is: the tests for an eighty-eighth mixed sweep (2026-12-15), in which 23 of 30 root crop troubles said as
statements ("the potatoes have scab", "the onion necks won't dry", "the garlic scapes are curling") went to the
model, a few with an answer MIA already had (cracked carrots, small beets, yellowing garlic). It also found "the hash
browns are falling apart" getting the "do you want me to just listen" menu meant for a person.
What it does: checks that each has a route and its answer (GARDEN_SEASON rows in core/crop_growing.py for potato
scab, vines falling over, hollow heart, blight, potato beetles, thick onion necks, onions rotting in the ground,
garlic rounds and rust, curling scapes, hairy and green-shouldered carrots, woody radishes, root maggots, cracked
sweet potatoes, wilting slips, parsnips, thin leeks, shallots and bitter rutabagas); that a thing falling apart no
longer sounds heavy (core/support_choice.py) while a life or a marriage still does; that leek soup and a carrot's
green tops get none of these answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, garden_trouble, support_choice  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "grow_rule": lambda said: crop_growing.grow_rule(None, said),
    "garden_trouble": lambda said: garden_trouble.trouble(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the potatoes have scab': ('grow_rule', 'Potato scab: rough, corky patc'),
    'the potato plants are falling over': ('grow_rule', 'Potato plants falling over: la'),
    'the potatoes have hollow centers': ('grow_rule', 'Hollow heart in potatoes: a ho'),
    'the potato leaves have black spots': ('grow_rule', 'Black spots on potato leaves: '),
    'the potato beetles are back': ('grow_rule', 'Colorado potato beetles: hand-'),
    'the onions are bolting': ('garden_trouble', 'Onions bolting (a thick seed s'),
    "the onion necks won't dry": ('grow_rule', "Onion necks that won't dry: th"),
    'the onions are rotting in the ground': ('grow_rule', 'Onions rotting in the ground: '),
    'the onions are small': ('garden_trouble', 'Small onions: usually the wron'),
    'the garlic is yellowing in spring': ('garden_trouble', 'Yellow garlic leaves: in late '),
    "the garlic didn't form cloves": ('grow_rule', 'Garlic with no cloves (a round'),
    'the garlic has rust': ('grow_rule', 'Garlic rust: orange spots on t'),
    'the garlic scapes are curling': ('grow_rule', 'Garlic scapes curling is right'),
    'the carrots are forked': ('grow_rule', 'Forked or twisted carrots come'),
    'the carrots are hairy': ('grow_rule', 'Hairy carrots: lots of fine si'),
    'the carrots have green shoulders': ('grow_rule', 'Green shoulders on carrots: th'),
    'the carrots are cracked': ('grow_rule', 'Split or cracked carrots come '),
    'the beets are all tops': ('grow_rule', 'Small beets: usually too crowd'),
    'the radishes are woody': ('grow_rule', 'Woody or pithy radishes were l'),
    'the radishes are all leaves': ('garden_trouble', 'Radishes all leaves: too crowd'),
    'the turnips have worms': ('grow_rule', 'Worms tunneling in turnips or '),
    'the sweet potatoes are cracking': ('grow_rule', 'Cracked sweet potatoes come fr'),
    'the sweet potato slips are wilting': ('grow_rule', 'Wilting sweet potato slips: tr'),
    "the parsnips won't come up": ('grow_rule', "Parsnips not coming up: they'r"),
    'the leeks are thin': ('grow_rule', 'Thin leeks: too crowded, too l'),
    'the shallots are splitting': ('grow_rule', 'Shallots splitting into a clus'),
    'the rutabagas are bitter': ('grow_rule', 'Bitter rutabagas grew in heat '),
}

# everyday sentences near the new routes, none a root crop trouble
NEARBY = [
    'the carrots have green tops',
    'the mashed potatoes are lumpy',
    'the potato salad is in the fridge',
    'the onions are in the pan',
    'the garlic bread burned',
    'my scab is itching',
    'the beetles are on the roses',
    'the radishes are spicy',
    'the potatoes are in the oven',
    'the leek soup is thin',
    'the dog has worms',
    'the onion rings are soggy',
    'the carrots are in the stew',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_root_crop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_root_crop_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the leek soup is thin", "the carrots have green tops"])
def test_leek_soup_and_a_carrots_tops_get_no_root_crop_trouble_answer(said):
    assert not (crop_growing.grow_rule(None, said) or "").startswith(("Thin leeks", "Green shoulders"))


@pytest.mark.parametrize("said", ["the hash browns are falling apart", "the fence is falling apart"])
def test_a_thing_falling_apart_does_not_sound_heavy(said):
    assert not support_choice.sounds_heavy(said)


@pytest.mark.parametrize("said", ["my life is falling apart", "the marriage is falling apart",
                                  "everything is falling apart", "I am falling apart"])
def test_a_life_or_a_person_falling_apart_still_sounds_heavy(said):
    assert support_choice.sounds_heavy(said)


def test_no_eighty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
