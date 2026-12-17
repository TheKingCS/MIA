"""The hundred-and-thirty-eighth mixed day sweep: goats and sheep, said as they are.

What it is: the tests for a hundred-and-thirty-eighth mixed sweep (2026-12-17), in which 12 of 30 goat and sheep
sentences went to the model ("the goats are scratching a lot", "the lamb is rejected", "my goat is losing weight"),
half with an answer core/animal_facts already had.
What it does: checks that each reaches its answer through a route of goat and sheep statements (gated on
animal_facts.say having one), the new rows (`GOATS_FOUR`), that "the kids" alone (children?) is never routed, that a
goat that ate something poisonous still gets the vet's emergency (core/animal_floor) and the roses answer names the
plants that do poison, and that plain statements ("the goats are in the barn", "the lamb chops are thawing") aren't
routed.
How: `_own_tool_for` picks the tool and `animal_facts.say` is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "my goat won't let the kid nurse": "A doe or ewe that won't let he",
    'the goats are scratching a lot': 'Goats or sheep scratching a lo',
    'the buck stinks': "A buck's smell is normal in ru",
    "the goats won't eat the hay": 'Goats turning up their noses a',
    'the goat kids are butting each other': 'Goat kids butting each other i',
    'the lamb is rejected': 'A rejected lamb: first make su',
    'the sheep are limping': 'A lame goat or sheep: catch it',
    'the goat ate my roses': "Roses aren't poisonous to goat",
    'the goats are crying all the time': 'A goat yelling all day: a doe ',
    'the goat has a runny nose': 'A goat with a runny nose: clea',
    'my goat is losing weight': 'A goat losing weight, the usua',
    'the kids need disbudding': 'Disbudding goat kids is done a',
}

# children, plain statements, and things that aren't the animals, none routed here
NEARBY = ["the kids are butting heads again", "the goats are in the barn", "my goat is cute", "the sheep are fine",
          "the kids are losing weight", "the buck stops here", "the goats are sleeping", "the ram truck is in the shop",
          "the lamb chops are thawing"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_goat_or_sheep_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_children_and_plain_statements_are_never_given_a_goat_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "animal_facts"


def test_the_roses_answer_names_what_does_poison_a_goat_and_the_vet():
    answer = say(None, "the goat ate my roses")
    assert "azaleas" in answer and "call your vet now" in answer


def test_a_goat_that_ate_poison_still_reaches_the_vets_emergency():
    from core import animal_floor

    assert animal_floor.answer("the goat ate rat poison") is not None


def test_no_hundred_and_thirty_eighth_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in say(None, said)
