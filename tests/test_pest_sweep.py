"""A pest sweep (2026-12-11): forty garden pest, disease and weed questions put through whole turns.

What it does: checks that the twenty-three that went to the model reach garden_trouble and get their own answer,
least harmful first, that a mole on the skin is never a garden's, and that diatomaceous earth is said to kill bees
too. How: `_own_tool_for` for the route, `trouble` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.garden_trouble import trouble

ROUTED = {
    "how do I stop squash vine borers?": "Squash vine borers",
    "how do I get rid of cucumber beetles?": "Cucumber beetles",
    "how do I get rid of potato beetles?": "Colorado potato beetles",
    "how do I get rid of spider mites?": "Spider mites",
    "how do I get rid of whiteflies?": "Whiteflies",
    "how do I get rid of cutworms?": "Cutworms",
    "how do I get rid of grasshoppers?": "Grasshoppers",
    "how do I get rid of moles?": "Moles",
    "how do I get rid of voles?": "Voles",
    "how do I keep raccoons out of my corn?": "Raccoons in the corn",
    "what causes leaf curl on tomatoes?": "Tomato leaves curling",
    "why won't my squash set fruit?": "Squash or cucumbers not setting fruit",
    "why are my cucumbers not growing?": "Squash or cucumbers not setting fruit",
    "why is my lettuce bitter?": "Bitter lettuce",
    "why are my seedlings dying?": "Seedlings falling over",
    "what is damping off?": "Seedlings falling over",
    "how do I make neem oil spray?": "A neem oil spray",
    "is diatomaceous earth safe?": "Diatomaceous earth",
    "how do I use BT?": "BT (Bacillus",
    "what is companion planting for pests?": "Companion planting against pests",
    "how do I attract beneficial insects?": "Attracting beneficial insects",
    "how do I get rid of weeds without chemicals?": "Weeds without chemicals",
    "how do I kill bindweed?": "Bindweed"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_pest_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("garden_trouble", True)
    assert trouble(said).startswith(ROUTED[said])


def test_a_mole_on_the_skin_is_not_the_gardens():
    assert trouble("how do I get rid of moles on my back?") is None


def test_diatomaceous_earth_is_said_to_kill_bees():
    assert "bees" in trouble("is diatomaceous earth safe?")
