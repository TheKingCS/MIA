"""The fifty-sixth mixed day sweep: goat, sheep, pig, cattle and horse troubles said as they are.

What it is: the tests for a fifty-sixth mixed sweep (2026-12-15), in which 19 of 30 large-livestock troubles said as
statements ("the goat's udder is hard and hot", "the sow is lying on her piglets", "the cattle are getting out") went
to the model, four of them with an answer animal_facts already had (calf scours, a calf off the bottle, calving, rain
rot).
What it does: checks that each trouble has a route and its answer (new STOCK_THREE rows in core/animal_facts.py for a
swollen jaw, grinding teeth, a doe or ewe refusing her baby, wool falling out, a scratching pig, piglet scours, a sow
lying on piglets, a lame cow, a horse's cracked hoof, cattle getting out and a sunburned pig; the goat and cow
mastitis rows widened to hear their signs, and the horse trailer row to hear "won't load"); that teeth grinding in a
buck or wether points to urinary stones; and that nearby everyday sentences aren't routed. "The kid is weak and won't
stand" stays the model's, since a kid can be a child.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its animal_facts answer, from the probe after the fix
ROUTED = {
    "the goat's udder is hard and hot": 'Mastitis in a goat: a hot, har',
    'my goat has a swollen jaw': 'A goat or sheep with a swollen',
    'the goat is grinding her teeth': 'A goat or sheep grinding its t',
    "the doe won't let her kid nurse": "A doe or ewe that won't let he",
    "the sheep's wool is falling out": 'A sheep losing wool: patchy wo',
    'the pig is scratching all the time': 'A pig scratching all the time:',
    'the piglets have diarrhea': 'Piglets with diarrhea (scours)',
    'the sow is lying on her piglets': 'A sow lying on her piglets: mo',
    'the cow is limping': 'A lame cow: pen her and look a',
    "the calf won't take the bottle": 'Bottle feeding a calf: colostr',
    'the calf has scours': 'Scours (calf diarrhea): it kil',
    "the cow's milk is clumpy": 'Mastitis in a cow: a hot, hard',
    'the heifer is having trouble calving': 'A goat, ewe or cow giving birt',
    "the horse's hoof is cracked": "A horse's cracked hoof: small ",
    'the horse has rain rot': 'Rain rot is a bacterial skin i',
    "the horse won't load in the trailer": 'Loading a horse into a trailer',
    'the cattle are getting out': 'Cattle getting out: walk the f',
    "the pig's ears are sunburned": 'A sunburned pig: pigs have lit',
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    "the goat's udder is full",
    'my goat has a new collar',
    'the goat is eating hay',
    'the doe let her kid nurse',
    "the sheep's wool is sold",
    'the pig is sleeping',
    'the piglets are growing',
    'the sow is lying down',
    'the cow is in the barn',
    'the calf took the bottle',
    "the cow's milk is in the fridge",
    "the horse's hoof is trimmed",
    'the horse loaded in the trailer',
    'the cattle are in the pasture',
    "I'm grinding my teeth at night",
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_large_livestock_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_large_livestock_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)


def test_teeth_grinding_points_to_urinary_stones_in_a_buck_or_wether():
    assert "urinary stones" in animal_facts.say(None, "the goat is grinding her teeth")


def test_a_weak_kid_stays_the_models_since_a_kid_can_be_a_child():
    assert _own_tool_for(SimpleNamespace(), "the kid is weak and won't stand") is None


def test_no_fifty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.say(None, said)
