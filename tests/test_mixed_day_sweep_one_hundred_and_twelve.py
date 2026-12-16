"""The hundred-and-twelfth mixed day sweep: preserving troubles said as they are.

What it is: the tests for a hundred-and-twelfth mixed sweep (2026-12-16), in which 10 of 30 canning, fermenting and
keeping troubles said as statements ("the lid popped up", "the jerky is moldy", "the milk soured") went to the model,
and "the kombucha has mold" got the reply for mold in the house; seven had an answer MIA already had (a popped seal,
runny jelly, siphoning, a broken jar, floating eggs, off meat, a vinegar mother).
What it does: checks that each has a route and its answer (core/kitchen_making.py's PRESERVING_TWO rows, the vinegar
mother and scoby rows widened); that mold in the house stays the house's; and that nearby everyday sentences aren't routed here.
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
    'the lid popped up': ('making_food', 'A bulging lid, a seal that pop'),
    'the jelly is runny': ('making_food', 'Runny jam: give it time first:'),
    'the jar lost liquid in the canner': ('making_food', 'Jars losing liquid (siphoning)'),
    'the jar broke in the canner': ('making_food', 'Jars breaking in the canner: u'),
    'the kraut smells bad': ('making_food', 'Sauerkraut always smells stron'),
    'the jerky is moldy': ('making_food', 'Moldy jerky: throw out everyth'),
    'the milk soured': ('making_food', 'Raw milk that soured by itself'),
    'the eggs float': ('making_food', "An egg that floats: it's older"),
    'the meat smells off': ('making_food', 'Slimy, sticky or sour-smelling'),
    'the vinegar has a mother': ('making_food', 'A vinegar mother is the slimy,'),
    'the kombucha has mold': ('making_food', 'A black or fuzzy kombucha scob'),
}

# everyday sentences near the new routes, none a preserving trouble
NEARBY = [
    'the bathroom has mold',
    'the shower has mold',
    'the basement has mold',
    'my mother has a cold',
    'the toast popped up',
    'an ad popped up',
    'the boat floats',
    'the dog smells bad',
    'the room smells off',
    'my breath smells bad',
    'the car smells funny',
    'my milk supply dropped',
    'the baby is runny',
    'my nose is runny',
    'the window broke',
    'the pipe broke',
    'the ice cream melted',
    'the jar is stuck',
    'the trash smells bad',
    'the fridge smells bad',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_preserving_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_preserving_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_moldy_kombucha_gets_the_kombucha_answer_and_a_moldy_bathroom_the_houses():
    assert TOOLS["making_food"]("the kombucha has mold").startswith("A black or fuzzy kombucha scoby")
    assert _own_tool_for(SimpleNamespace(), "the bathroom has mold") == ("house_fix", True)


def test_no_hundred_and_twelfth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
