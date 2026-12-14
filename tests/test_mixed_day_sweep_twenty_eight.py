"""The twenty-eighth mixed day sweep: 30 bee troubles said as they are, each to its answer.

What it is: the tests for a twenty-eighth mixed sweep (2026-12-14), in which 29 of 30 beekeeping troubles said as
statements ("the bees are aggressive", "the honey isn't capped", "the hive got knocked over") went to the model, and
core/animal_facts.say answered most of them "Which animal?".
What it does: checks each is routed to animal_facts and gets its answer: new BEES_FOUR rows (aggressive bees, dead bees
in front, not drawing comb, uncapped honey, a light hive, a drone-laying queen, queen cells, a spotty brood pattern,
stuck frames, wet honey, an unused super, orientation flights, burr comb, ants in a hive, fanning, bees at a pool,
fermented honey, bees crawling, a hive knocked over, bees not flying, chalkbrood) and rows widened to hear the
statement (a dying hive, small hive beetles, a sour smell); and that everyday bee sentences, and other animals
called aggressive, aren't routed.
How: `_own_tool_for` picks the tool and animal_facts.say is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its answer, from the probe after the fix
ROUTED = {
    'the bees are aggressive': 'Bees turned aggressive: check ',
    'the hive is queenless': 'Signs a hive is queenless: no ',
    'the bees are robbing the other hive': 'Robbing: bees from other hives',
    'there are small hive beetles in the hive': 'Small hive beetle: a small dar',
    'the bees are bearding on the front': 'Bees in the heat: bees cooling',
    'the hive smells sour': 'Foulbrood: American foulbrood ',
    'there are dead bees in front of the hive': 'Dead bees in front of the hive',
    "the bees aren't drawing comb": 'Bees not drawing comb: they on',
    "the honey isn't capped": 'Honey not capped: the bees cap',
    'the bees swarmed': 'A swarm is the old queen and h',
    'the hive is light': 'A light hive: heft the back of',
    'there are wax moths in the frames': 'Wax moths: their larvae tunnel',
    'the queen is laying drones': 'Only drones hatching (raised b',
    'the bees are making queen cells': 'Queen cells: where they are te',
    'the brood pattern is spotty': 'A spotty brood pattern: a fail',
    'the bees are dying': 'Why a hive dies, most often: v',
    'the frames are stuck together': 'Frames stuck together: the bee',
    'the honey is too wet': 'Honey too wet (over about 18.5',
    "the bees aren't using the super": 'Bees not moving into the super',
    'the bees are flying in circles': 'Bees hovering and flying in ci',
    'there are mites on the bees': 'Varroa mites kill more colonie',
    'the bees are building comb in the lid': 'Comb in the lid or between fra',
    'the hive is full of ants': 'Ants in a hive: a strong hive ',
    'the bees are fanning at the entrance': 'Bees fanning at the entrance: ',
    'the bees are drinking from the pool': 'Bees drinking from a pool or a',
    'the honey has fermented': 'Fermented honey (foamy, sour o',
    'the bees are crawling on the ground': 'Bees crawling on the ground, u',
    'the hive got knocked over': 'A hive knocked over: suit up, ',
    "the bees aren't flying": 'Bees not flying: below about 5',
    'the hive has chalkbrood': 'Chalkbrood: a fungus that turn',
}

# everyday sentences near the new route, none a bee trouble
NEARBY = ["the bees are busy today", "the hive is in the orchard", "the honey is delicious", "the bees are on the clover",
          "the queen is marked", "the frames are in the shed", "the super is full", "the hive is painted white",
          "the honey is in jars", "the lid is on the hive", "the light is on in the barn", "the goats are aggressive",
          "the dog is aggressive", "the house is full of ants"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_bee_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_bee_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)


def test_no_twenty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.say(None, said)
