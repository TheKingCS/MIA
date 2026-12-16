"""The hundred-and-tenth mixed day sweep: sheep said as they are.

What it is: the tests for a hundred-and-tenth mixed sweep (2026-12-16), in which 16 of 30 sheep troubles said as
statements ("the ewe is straining", "the sheep is on its back", "the lamb has a sore mouth") went to the model, four
with an answer MIA already had (a cold lamb, worms, pale eyelids, falling wool) that only took another form.
What it does: checks that each has a route and its answer (SHEEP_THREE rows in core/animal_facts.py); that people,
dogs, goats and lamb on the plate get none of the sheep answers; and that nearby everyday sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "animal_facts": lambda said: animal_facts.say(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the ewe has a cough': ('animal_facts', 'A sheep with a cough or a runn'),
    'the sheep has a runny nose': ('animal_facts', 'A sheep with a cough or a runn'),
    'the lamb is cold': ('animal_facts', 'A weak lamb or kid: feel insid'),
    'the sheep has diarrhea': ('animal_facts', 'A sheep with diarrhea: worms ('),
    'the sheep has worms': ('animal_facts', 'Worm goats by need, not by the'),
    "the sheep's eyelids are pale": ('animal_facts', 'Pale eyelids in a goat or shee'),
    'the sheep is scratching': ('animal_facts', 'A sheep scratching, rubbing on'),
    'the ewe has a lump on her udder': ('animal_facts', "A lump on a ewe's udder: feel "),
    'the ewe is straining': ('animal_facts', "A ewe straining: if she's lamb"),
    'the wool is falling out': ('animal_facts', 'Sheep losing wool: hair breeds'),
    'the sheep is on its back': ('animal_facts', 'A sheep stuck on its back (cas'),
    'the sheep got out': ('animal_facts', 'Sheep out: walk calmly around '),
    'the sheep are eating the trees': ('animal_facts', 'Sheep strip bark and eat low b'),
    'the lamb has a sore mouth': ('animal_facts', "Crusty scabs on a lamb's lips "),
    'the sheep is losing weight': ('animal_facts', 'A sheep losing weight: check i'),
    'the lamb is ready to butcher': ('animal_facts', 'Lambs are usually butchered at'),
}

# everyday sentences near the new routes, none a sheep trouble
NEARBY = [
    'my hair is falling out',
    'I have a cough',
    'the baby has a runny nose',
    'my son has diarrhea',
    'the dog has worms',
    'my eyelids are pale',
    'the dog is scratching',
    'I have a lump on my breast',
    'I am straining',
    'the turtle is on its back',
    'the dog got out',
    'the deer are eating the trees',
    'I have a sore mouth',
    'I am losing weight',
    'the lamb chops are ready',
    'the lamb stew is cold',
    'my computer needs more ram',
    'the guinea pig has diarrhea',
    'the goats got out',
    'the kid has a sore mouth',
]

SHEEP_HEADS = ("A sheep", "A ewe", "A lump on a ewe", "Sheep out", "Sheep strip", "Crusty scabs", "Lambs are")


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_sheep_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_sheep_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", NEARBY)
def test_people_dogs_goats_and_lamb_on_the_plate_get_no_sheep_answer(said):
    assert not (animal_facts.say(None, said) or "").startswith(SHEEP_HEADS)


def test_no_hundred_and_tenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
