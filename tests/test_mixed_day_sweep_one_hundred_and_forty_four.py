"""The hundred-and-forty-fourth mixed day sweep: pigs, said as they are.

What it is: the tests for a hundred-and-forty-fourth mixed sweep (2026-12-17), in which 12 of 30 pig sentences went to
the model ("the pigs' water froze", "the pig pen is a mud pit", "the sow is off her feed after farrowing"), a third of
them with answers core/animal_facts already had, and a sow off her feed after farrowing would have been told how long
a pig carries.
What it does: checks that each reaches its answer through a route of pig statements (gated on `say`), the new rows
(`PIGS_THREE`, last of the herd's, not gaining reusing the older answer through `_pig`), and that plain statements,
pork, a guinea pig, a piggy bank, a due date and a bite aren't routed.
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
    "the pigs aren't gaining weight": 'A pig losing weight or not gro',
    "the pigs' water froze": "Pigs' water frozen: they need ",
    "the pigs are chewing on each other's ears": 'Pigs biting ears: the same cau',
    'the pig pen is a mud pit': 'A pig pen turned to mud: give ',
    'the pigs are knocking over their feeder': 'Pigs tipping the feeder: faste',
    'the pigs keep testing the fence': 'Pigs testing the fence: pigs l',
    'the sow is off her feed after farrowing': 'A sow off her feed after farro',
    'the pig is breathing hard': 'A pig breathing hard: hot weat',
    'the pig is shivering': 'A shaking pig: take its temper',
    'the piglets are scouring': 'Piglets with diarrhea (scours)',
    'the pigs are ready to butcher': 'A pig takes about 6 months fro',
    'the pigs are eating dirt': 'Pigs eating their bedding or c',
}

# plain statements, pork, a guinea pig, a piggy bank, a due date and a bite: none routed here
NEARBY = ["the pig is in the barn", "the pork chops are thawing", "the guinea pig is squeaking", "the pigs are sleeping",
          "the sow is due next week", "the pigs are cute", "the boar bit me", "the piggy bank is full",
          "the pigs are eating", "the hogs are ready"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pig_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_pig_statements_are_never_given_a_pig_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_a_sow_off_her_feed_after_farrowing_is_never_told_how_long_a_pig_carries():
    answer = say(None, "the sow is off her feed after farrowing")
    assert "114 days" not in answer and "temperature" in answer
