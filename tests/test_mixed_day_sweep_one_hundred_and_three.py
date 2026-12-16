"""The hundred-and-third mixed day sweep: canning and preserving said as they are.

What it is: the tests for a hundred-and-third mixed sweep (2026-12-16), in which 17 of 30 canning, freezing and
drying troubles said as statements ("the jam is too stiff", "the lid popped after a week", "the garlic in the pickles
turned blue") went to the model, eight with an answer MIA already had (buckled lids, cracked jars, siphoning, cloudy
beans, a canner not coming up to pressure, mold on jam, sticky dried fruit, white residue).
What it does: checks that each has a route and its answer (CANNING rows in core/kitchen_making.py, and the canner
pressure row widened); that a trash can lid, frozen pizza, chia jam and salsa verde get none of the new answers; and
that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "making_food": lambda said: kitchen_making.making_food(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the jars didn't seal": ('making_food', "Jars that didn't seal: check t"),
    'the lids are buckling': ('making_food', 'Buckled canning lids: the band'),
    'the jars cracked in the canner': ('making_food', 'Jars breaking in the canner: u'),
    'the liquid siphoned out of the jars': ('making_food', 'Jars losing liquid (siphoning)'),
    'the pickles are soft': ('making_food', 'Soft pickles, by the usual cau'),
    'the pickles are hollow': ('making_food', 'Hollow pickles: the cucumbers '),
    "the jam didn't set": ('making_food', 'Runny jam: give it time first:'),
    'the jam is too stiff': ('making_food', 'Jam too stiff: it cooked too l'),
    'the jelly is cloudy': ('making_food', 'Cloudy jelly: the juice was sq'),
    'the canned peaches are floating': ('making_food', 'Fruit floating in the jars: it'),
    'the applesauce turned brown': ('making_food', 'Brown applesauce: the cut appl'),
    'the green beans in the jars look cloudy': ('making_food', 'A bulging lid, a seal that pop'),
    'the pressure canner gauge is off': ('making_food', 'A pressure canner gauge that r'),
    'the pressure canner is leaking steam': ('making_food', 'A pressure canner not coming u'),
    "the canner won't come up to pressure": ('making_food', 'A pressure canner not coming u'),
    'the lid popped after a week': ('making_food', 'A lid that came unsealed in st'),
    "there's mold on top of the jam": ('making_food', 'Mold on jam or jelly: throw ou'),
    'the sauerkraut is slimy': ('making_food', 'Sauerkraut gone wrong (the Nat'),
    'the sauerkraut has white film on top': ('making_food', 'On a ferment: a flat white fil'),
    'the fermented pickles are mushy': ('making_food', 'Soft pickles, by the usual cau'),
    'the canned tomatoes separated': ('making_food', 'Canned tomatoes separating (th'),
    'the garlic in the pickles turned blue': ('making_food', 'Blue or green garlic in pickle'),
    'the dehydrated apples are sticky': ('making_food', "Chewy dehydrated food: it isn'"),
    'the jerky is too dry': ('making_food', 'Jerky too dry: it went too lon'),
    'the frozen corn tastes like cardboard': ('making_food', 'Frozen vegetables tasting like'),
    'the freezer jam is runny': ('making_food', 'Runny jam: give it time first:'),
    'the salsa is too watery': ('making_food', 'Watery salsa: slicing tomatoes'),
    'the canning rings are rusty': ('making_food', 'Rusty canning rings: the rings'),
    'the canned chicken has fat on top': ('making_food', 'Fat on top of canned chicken o'),
    'the jars have white residue on the outside': ('making_food', 'White film on the outside of j'),
}

# everyday sentences near the new routes, none a canning or preserving trouble
NEARBY = [
    'the chia jam is too stiff',
    'the paint is too stiff',
    'my neck is stiff',
    'the peaches are floating in the pond',
    'the ducks are floating',
    'the sky turned brown',
    'the lawn turned brown',
    'the tire gauge is off',
    'the oil pressure gauge is off',
    'the lid popped off the paint can',
    'the lid popped off the trash can after a week',
    'the copper pipe turned green',
    'my hair turned green',
    'the frozen pizza tastes like cardboard',
    'the cheese dip salsa is runny',
    'the salsa verde is runny',
    'the gutter rings are rusty',
    'the bike chain is rusty',
    'the soup has fat on top',
    'the chicken soup has fat on top',
    'the jars are in the cupboard',
    'the gravy is too thick',
    'the frozen pond is thin',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_canning_or_preserving_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_canning_or_preserving_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the lid popped off the trash can after a week", "the frozen pizza tastes like cardboard",
                                  "the chia jam is too stiff", "the salsa verde is runny", "the copper pipe turned green"])
def test_trash_cans_pizza_and_other_jars_get_no_new_canning_answer(said):
    answer = kitchen_making.making_food(None, said) or ""
    assert not answer.startswith(("A lid that came unsealed", "Frozen vegetables tasting", "Jam too stiff",
                                  "Watery salsa", "Blue or green garlic"))


def test_no_hundred_and_third_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
