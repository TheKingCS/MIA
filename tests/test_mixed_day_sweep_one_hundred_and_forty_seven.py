"""The hundred-and-forty-seventh mixed day sweep: ducks and geese, said as they are.

What it is: the tests for a hundred-and-forty-seventh mixed sweep (2026-12-17), in which 17 of 30 duck and goose
sentences went to the model ("the duck's eyes are crusty", "the ducklings are piling up", "the duck has bumblefoot"),
seven of them with answers core/animal_facts already had, the rest asked "which animal?".
What it does: checks that each reaches its answer through a route of duck and goose statements (gated on `say`), the
new rows (`DUCKS_THREE`, last of the herd's), and that plain statements, duck as food, a rubber duck and a bite
aren't routed.
How: `_own_tool_for` picks the tool and `say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'the ducks made the pen a mud pit': 'Ducks turn any pen to mud: the',
    'the duck has a droopy wing': 'A duck or goose with a droopin',
    "the duck's eyes are crusty": 'A duck with crusty or swollen ',
    "the ducks' pool is filthy": "A ducks' pool gets dirty in a ",
    'the duck is laying eggs in the pond': 'Ducks laying in the pond: they',
    'the duck has bumblefoot': 'A limping duck: look at the fo',
    'the goose is attacking people': 'Aggressive geese, most of all ',
    'the goslings are eating grass': 'Goslings eating grass is just ',
    'the duck is wheezing': 'A duck wheezing or sneezing: f',
    'the ducks are pulling out feathers': 'Ducks pulling feathers: too li',
    'the duck has angel wing': "Angel wing: a duck's or goose'",
    'the ducklings are piling up': 'Ducklings piling up are cold: ',
    "the ducks won't go in at night": 'Getting ducks in at night: mak',
    'the duck is losing weight': 'A duck losing weight: feel the',
    'the ducks are eating the slugs': 'Ducks and slugs: yes, ducks ar',
    'the drake has a curly tail feather': 'A curly tail feather is a drak',
    "the duck's feet are frostbitten": 'Frostbitten duck feet: pale, t',
}

# plain statements, duck as food, a rubber duck and a bite: none routed here
NEARBY = ["the duck is in the pond", "the roast duck is ready", "the rubber duck is in the tub", "the ducks are swimming",
          "the goose bit me", "the geese flew over", "the duck eggs are in the fridge", "the ducks are laying well"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_duck_or_goose_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_duck_statements_are_never_given_a_duck_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_no_duck_trouble_is_asked_which_animal_it_is():
    for said in ROUTED:
        assert not say(None, said).startswith("Which animal?")
