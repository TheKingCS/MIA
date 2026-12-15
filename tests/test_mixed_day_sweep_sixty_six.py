"""The sixty-sixth mixed day sweep: beekeeping said as it is.

What it is: the tests for a sixty-sixth mixed sweep (2026-12-15), in which 12 of 30 beekeeping troubles said as
statements ("the hive has wax moths", "the bees are hanging on the porch", "the honey super is full") went to the
model, five of them with an answer animal_facts already had (wax moths, a hive dying in winter, a light hive,
chalkbrood, bees in a house wall) and four more once widened (small hive beetles, a swarm clustered on a porch, a
sting, a full super).
What it does: checks that each trouble has a route and its answer (new BEES_FOUR rows in core/animal_facts.py for
cross comb and bees bringing in pollen); that a sting gets the sting answer; that "the smoker won't stay lit" stays
the model's, since it may be a meat smoker; and that nearby everyday sentences aren't routed or answered.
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
    'the hive has wax moths': 'Wax moths: their larvae tunnel',
    'the hive beetles are in the hive': 'Small hive beetle: a small dar',
    'the bees are dying in winter': 'Why a hive dies, most often: v',
    'the hive is light going into winter': 'A light hive: heft the back of',
    'the bees have chalkbrood': 'Chalkbrood: a fungus that turn',
    'the comb is cross-combed': 'Cross comb (comb built across ',
    'the bees are hanging on the porch': 'A swarm is the old queen and h',
    'the bees are bringing in yellow pollen': 'Bees bringing in pollen is a g',
    'the bees stung me': 'A bee sting: scrape the stinge',
    'the honey super is full': 'Supers: a strong hive in a goo',
    'the bees are in the wall of the house': "Honeybees in a wall: don't spr",
}

# everyday sentences near the new routes, none a beekeeping trouble
NEARBY = [
    'the bees are buzzing',
    'the hive is painted white',
    'the comb is in the jar',
    'the honey is on the table',
    'the bees are pretty',
    'the porch is clean',
    'the pictures are hanging on the porch',
    'the kids are hanging on the porch',
    'the wall of the house is cracked',
    'the super bowl is on',
    'the moths are flying around the light',
    'the winter is cold',
    'the dog stung me with a look',
    'the pollen count is high',
    'the hive mind agrees',
    'the beetles are in the garden',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_beekeeping_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert animal_facts.say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_beekeeping_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)
    answer = animal_facts.say(None, said)
    assert not answer or answer.startswith("Which animal")


def test_a_smoker_that_wont_stay_lit_stays_with_the_model_since_it_may_be_a_meat_smoker():
    assert _own_tool_for(SimpleNamespace(), "the smoker won't stay lit") is None


def test_no_sixty_sixth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in animal_facts.say(None, said)
