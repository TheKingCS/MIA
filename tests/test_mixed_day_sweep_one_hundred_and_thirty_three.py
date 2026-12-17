"""The hundred-and-thirty-third mixed day sweep: keeping bees, said as it is.

What it is: the tests for a hundred-and-thirty-third mixed sweep (2026-12-17), in which 12 of 30 beekeeping sentences
went to the model ("there's a swarm in my tree", "I got stung", "the bees are dead in the hive", "the bees are all
over the hummingbird feeder"), most with an answer core/animal_facts already had.
What it does: checks that each reaches its answer through a route of bee statements (gated on animal_facts having
one), the new rows (`BEES_FIVE`: a hive that died, bees at a hummingbird feeder) and the widened ones (harvesting
honey "time to", bees needing treating for mites), that "I need to harvest honey" stays a job (`_COMMAND_FIRST`), that
a sting with swelling still reaches the floor's words rather than this route, and that nearby sentences ("my queen
bed is too soft", "my smoker keeps going out", "the honey jar is empty", "my dog is dead") aren't routed here.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn  # noqa: E402
from core.animal_facts import bee_answer, say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "there's a swarm in my tree": 'A swarm is the old queen and h',
    'I got stung': 'A bee sting: scrape the stinge',
    'the wax moths got into the frames': 'Wax moths: their larvae tunnel',
    "it's time to harvest the honey": 'Harvesting honey: take only ca',
    'the bees are dead in the hive': 'A hive that died: close it up ',
    'my bee smoker keeps going out': 'Using a smoker: light a little',
    'there are ants in the hive': 'Ants in a hive: a strong hive ',
    'the bees are all over the hummingbird feeder': 'Bees at the hummingbird feeder',
    'I want to start beekeeping': 'Starting with bees: join a loc',
    "the bees won't take the syrup": 'Feeding bees sugar syrup: plai',
    'a bear knocked over the hive': 'Keeping bears out of hives: an',
    'the bees are dying in front of the hive': 'Why a hive dies, most often: v',
    'the bees need treating for mites': 'Varroa mites kill more colonie',
}

# nearby sentences, none of them a bee trouble
NEARBY = ["the honey is in the pantry", "my queen bed is too soft", "the colony is doing great",
          "the queen is laying well", "my smoker keeps going out", "I need to treat for mites", "my dog is dead",
          "the brood is beautiful", "I got stung by a jellyfish", "there's a swarm of gnats in the kitchen",
          "the honey jar is empty", "I got stung and my throat is swelling"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_bee_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_never_given_a_bee_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_needing_to_harvest_honey_stays_a_job():
    assert assistant_turn._COMMAND_FIRST.match("I need to harvest honey")


def test_a_dead_hive_checks_for_foulbrood_before_reusing_anything():
    assert "American foulbrood" in bee_answer("the bees are dead in the hive")


def test_a_sting_answer_names_anaphylaxis_and_the_emergency_number():
    answer = say(None, "I got stung")
    assert "anaphylaxis" in answer and "emergency number" in answer


def test_dead_chickens_or_a_dog_never_get_the_dead_hive_answer():
    assert bee_answer("the chickens are dead") is None and bee_answer("my dog is dead") is None


def test_no_hundred_and_thirty_third_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in say(None, said)
