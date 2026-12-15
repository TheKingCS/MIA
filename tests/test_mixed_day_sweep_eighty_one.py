"""The eighty-first mixed day sweep: butchering and processing meat said as it is.

What it is: the tests for an eighty-first mixed sweep (2026-12-15), in which 27 of 30 butchering and processing
troubles said as statements ("the feathers won't come off", "the gall bladder broke", "the lard smells like pork")
went to the model, a few with an answer MIA already had (bursting casings, freezer paper, freezer burn, a deer
hanging).
What it does: checks that each has a route and its answer (new MEAT rows in core/kitchen_making.py for scalding and
plucking, pin feathers, a gizzard, a gall bladder, a full crop, rigor, a dull knife, a hog or turkey too big to scald,
hog hair, gamey meat, bone dust, mushy ground meat, lard, tallow, a processing day, a vacuum sealer and a cooler too
warm to hang meat; FOOD_SAFE rows for tough chicken and spots on a liver); that a person's liver or gall bladder and a
plain dull knife get none of these answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import butchering, kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "making_food": lambda said: kitchen_making.making_food(None, said),
    "hang_time": lambda said: butchering.hang_time(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the feathers won't come off": ('making_food', "Feathers that won't pull out m"),
    'the skin tore while plucking': ('making_food', 'Skin tearing at plucking means'),
    'the plucker is ripping the skin': ('making_food', 'Skin tearing at plucking means'),
    'the pin feathers are everywhere': ('making_food', 'Pin feathers are new feathers '),
    'the gizzard is hard to clean': ('making_food', 'Cleaning a gizzard: cut around'),
    'the gall bladder broke': ('making_food', 'A broken gall bladder: the gre'),
    'the crop was full when I butchered': ('making_food', 'A full crop at butchering is j'),
    'the birds are stiff after butchering': ('making_food', 'Stiff birds after butchering a'),
    'the chicken meat is tough': ('making_food', 'Tough chicken: a home-processe'),
    'the bird had a green spot on the liver': ('making_food', 'A green spot on a liver is usu'),
    'the knife is too dull to butcher': ('making_food', 'A dull knife makes butchering '),
    'the hog is too big to scald': ('making_food', 'A hog too big for your scaldin'),
    "the hair won't scrape off the hog": ('making_food', "Hog hair that won't scrape off"),
    'the meat is gamey': ('making_food', 'Gamey taste comes mostly from '),
    'the cooler is too warm for hanging meat': ('making_food', 'Meat hangs safely only at 34 t'),
    'the deer is hanging in the barn': ('hang_time', 'Deer: 3 to 7 days at 34 to 40 '),
    'the bone dust is on the steaks': ('making_food', 'Bone dust from a band saw spoi'),
    'the sausage casing keeps bursting': ('making_food', 'Sausage casings bursting: stuf'),
    'the ground meat is mushy': ('making_food', 'Mushy ground meat got too warm'),
    'the bacon is too salty': ('making_food', 'Too-salty homemade bacon: slic'),
    'the lard smells like pork': ('making_food', 'Lard that smells of pork came '),
    'the tallow is grainy': ('making_food', 'Grainy tallow cooled too slowl'),
    'the chickens have to be processed this weekend': ('making_food', 'Processing chickens, the plan:'),
    'the freezer paper is tearing': ('making_food', 'Wrapping meat for the freezer:'),
    "the vacuum sealer won't seal": ('making_food', "A vacuum sealer that won't sea"),
    'the meat got freezer burned': ('making_food', "Preventing freezer burn: it's "),
    'the turkey is too big for the scalder': ('making_food', 'A turkey too big for the scald'),
}

# everyday sentences near the new routes, none a butchering trouble
NEARBY = [
    'my liver numbers are high',
    'my gall bladder hurts',
    'the feathers are on the floor',
    'the chicken is in the oven',
    'the hen is broody',
    'the birds are singing',
    'the knife is sharp',
    'the hog is getting big',
    'the hair dryer is broken',
    'the meat is in the freezer',
    'the lard is in the fridge',
    'the sausage is done',
    'the cooler is full of drinks',
    'the turkey is in the oven',
    'the crop is ready to harvest',
    'the skin on my hands is cracked',
    'the pins are in the drawer',
    'the vacuum is broken',
    'the deer are in the field',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_butchering_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_butchering_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["my liver has spots", "my gall bladder burst", "the knife is dull"])
def test_a_persons_organs_and_a_plain_dull_knife_get_no_butchering_answer(said):
    answer = kitchen_making.making_food(None, said) or ""
    assert not answer.startswith(("A green spot on a liver", "A broken gall bladder", "A dull knife makes butchering"))


def test_no_eighty_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
