"""The hundred-and-forty-ninth mixed day sweep: cooking troubles, said as they are.

What it is: the tests for a hundred-and-forty-ninth mixed sweep (2026-12-17), in which 6 of 30 cooking sentences went
to the model ("the onions burned", "the fish fell apart", "the hard boiled eggs won't peel"), and watery scrambled eggs
got the rubbery eggs answer. Curling bacon stays the model's, as the seventy-eighth sweep decided.
What it does: checks that each reaches core/kitchen_making's answer through a route of cooking statements (gated on
making_food), the new rows (`COOKING_THREE`, watery eggs ahead of the rubbery row), that onions, garlic and fish
outside the kitchen aren't routed here, and that fish gasping with no surface said gets core/calm_checks' calm "add
air now" answer while fish gasping and floating, or a gasping dog, still get the floor.
How: `_own_tool_for` picks the tool and the functions are called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_floor, calm_checks  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    "the hard boiled eggs won't peel": 'Fresh eggs peel hard because t',
    'the onions burned': "Onions burning: the heat's too",
    'the fish fell apart': 'Fish falling apart: it was tur',
    'the scrambled eggs are watery': 'Watery scrambled eggs: overcoo',
    'the garlic is bitter': 'Bitter garlic is burnt garlic:',
}

# onions and garlic in the garden, fish in the pond and plain statements: none routed here
NEARBY = ["the onions in the garden are bolting", "the garlic is ready to harvest", "the bacon is in the fridge", "the bacon curls up",
          "the fish in the pond are dying", "the garlic is planted", "the fish is delicious"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_cooking_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_and_garden_statements_are_never_given_a_cooking_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "making_food"


def test_rubbery_scrambled_eggs_still_get_the_rubbery_answer():
    assert making_food(None, "my scrambled eggs are rubbery").startswith("Rubbery eggs")


@pytest.mark.parametrize("said", ["the fish are gasping", "the fish are gasping for air"])
def test_fish_gasping_with_no_surface_said_get_the_calm_answer(said):
    assert not animal_floor.answer(said)
    assert "too little oxygen" in calm_checks.answer(said)


@pytest.mark.parametrize("said", ["the fish are gasping and floating belly up", "my dog is gasping"])
def test_fish_floating_or_a_gasping_dog_still_get_the_floor(said):
    assert animal_floor.answer(said)
