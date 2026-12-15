"""The forty-first mixed day sweep: beekeeping troubles said as they are.

What it is: the tests for a forty-first mixed sweep (2026-12-15), in which 15 of 30 beekeeping troubles said as
statements ("the hive is weak", "the bees are starving", "the bees are in my wall") went to the model, four with an
answer core/animal_facts.py's bee_answer already had.
What it does: checks each of those 15 now has a route to animal_facts and its answer (new BEES_FOUR rows for runny
honey, bubbles in honey, a weak hive, bees that left, bees clustering outside, a starving hive, a hive too heavy to
lift and honeybees in a wall; the small hive beetle, smoker and beeswax rows widened); that a meat smoker, candle or
ear wax, a heavy box, runny soup and starving people never get a bee answer; and that nearby sentences aren't routed.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of animal_facts' answer, from the probe after the fix
ROUTED = {
    'there are mites in the hive': 'Varroa mites kill more colonie',
    'the honey is runny': 'Runny honey is often just how ',
    'the honey is fermenting': 'Fermented honey (foamy, sour o',
    'the hive is weak': 'A weak hive: open it on a warm',
    'there are small hive beetles': 'Small hive beetle: a small dar',
    'the brood looks spotty': 'A spotty brood pattern: a fail',
    'the bees are building comb on the lid': 'Comb in the lid or between fra',
    'the hive is too heavy to lift': 'A hive too heavy to lift is fu',
    'the bees left the hive': 'Bees that leave a hive with br',
    'the bees are clustering outside': 'Bees clustering on the front o',
    'the bees are starving': 'A starving hive needs food tod',
    "the bee smoker won't stay lit": 'Using a smoker: light a little',
    'the beeswax is dirty': 'Rendering beeswax: melt the co',
    'the honey has bubbles': 'Bubbles in fresh honey are air',
    'the bees are in my wall': "Honeybees in a wall: don't spr",
}

# everyday sentences near the new routes, none a bee trouble
NEARBY = ["the smoker won't stay lit", "my meat smoker won't stay lit", "the wax is dirty", "the car wax is dirty",
          "the soup is runny", "the paint is runny", "my nose is runny", "the kids are starving", "I'm starving",
          "the dog is starving", "the team is weak", "my wifi is weak", "my legs are weak",
          "the box is too heavy to lift", "the couch is too heavy to lift", "the soda has bubbles"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_bee_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_bee_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)


@pytest.mark.parametrize("said", ["my smoker keeps going out", "the candle wax is dirty", "my ear wax is dirty",
                                  "the box is too heavy to lift", "the soup is runny", "the kids are starving",
                                  "my legs are weak"])
def test_a_meat_smoker_wax_a_box_soup_or_people_never_get_a_bee_answer(said):
    assert animal_facts.bee_answer(said) is None


def test_bees_in_a_wall_are_never_sprayed_or_sealed():
    answer = animal_facts.say(None, "the bees are in my wall")
    assert "don't spray" in answer and "don't seal" in answer


def test_no_forty_first_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.say(None, said)
