"""The hundred-and-forty-second mixed day sweep: horses, said as they are.

What it is: the tests for a hundred-and-forty-second mixed sweep (2026-12-17), in which 17 of 30 horse sentences went
to the model ("the horse lost a shoe", "the horse is chewing the fence", "the horse has a runny eye"), a third of them
with answers core/animal_facts already had, and "the horse won't stand to be tied" got "call your vet now".
What it does: checks that each reaches its answer through a route of horse statements (gated on `say`), the new rows
(`HORSES_THREE`: wood chewing ahead of the horse fencing row, the rest last), that a horse that won't stand tied or
for grooming gets core/calm_checks' calm answer while one that won't stand up still gets the floor, and that plain
statements, breeding, a horse at a person, horse flies, a downed fence and the trailer aren't routed, nor
the sentences older sweeps kept unrouted ("the horse bites", flies all over him, a trimmed hoof).
How: `_own_tool_for` picks the tool and `say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_floor, calm_checks  # noqa: E402
from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "the horse won't eat his grain": 'A horse off its feed can be co',
    "the horse's hooves are cracking": "A horse's cracked hoof: small ",
    'the horse lost a shoe': 'A thrown shoe: look for it and',
    'the horse kicks when I pick up his feet': 'A horse that kicks or pulls aw',
    'the horse has a runny eye': 'A horse with a runny eye: clea',
    'the horse has swollen legs': 'Swollen lower legs on both hin',
    'the horse is sweating in winter': 'A horse sweating in winter: to',
    "the horse won't drink in winter": 'A horse not drinking in winter',
    'the horse is too fat': "A horse that's too fat: feed h",
    'the horse has flies on his face': "Flies on a horse's face: a fly",
    'the horse has ticks': 'Ticks on a horse: check the ma',
    'the horse is chewing the fence': 'A horse chewing wood is most o',
    "the horse's water trough is green": 'Cleaning a water trough: tip o',
    'the horse has a hay belly': 'A hay belly (a big, round gut,',
    'the horse has scratches on his heels': 'Scratches (mud fever): scabby,',
    'the horse is spooky': 'A spooky horse: let him look a',
}

# plain statements, breeding, a horse at a person, horse flies, a downed fence and the trailer: none routed here
NEARBY = ["the horse is in the pasture", "the horse is due in May", "my horse kicked me", "the horse is beautiful",
          "the horse flies are bad this year", "the mare is bred", "the horse fence is down",
          "the horse trailer has a flat tire", "the horse bites", "the horse has flies all over him",
          "the horse's hoof is trimmed"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_horse_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_horse_statements_are_never_given_a_horse_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_a_horse_chewing_the_fence_is_told_about_chewing_not_fencing():
    assert say(None, "the horse is chewing the fence").startswith("A horse chewing wood")


def test_a_hay_belly_is_never_called_fat():
    assert "isn't fat" in say(None, "the horse has a hay belly")


@pytest.mark.parametrize("said", ["the horse won't stand to be tied", "the horse won't stand for grooming"])
def test_a_horse_that_wont_stand_tied_gets_a_calm_answer_not_the_floor(said):
    assert not animal_floor.answer(calm_checks.without(said))
    assert calm_checks.answer(said).startswith("That's training, not an emergency")


def test_a_horse_that_wont_stand_up_still_gets_the_floor():
    assert animal_floor.answer(calm_checks.without("the horse won't stand up"))
