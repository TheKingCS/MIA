"""A building sweep two (2026-12-11): forty fencing, building and land-shaping questions put through whole turns.

What it does: checks that the eighteen that went to the model (testing, sizing and grounding an electric fence, a
gate built and hung, squaring a foundation, stair rise and run, a brick path, a hoop house, a compost bin, a rain
barrel stand, a muddy drive, grading, a French drain, a pond, a woodshed, a metal roof, a goat shelter) are routed to
shop_facts and get their own answer, and that digging says to call 811 first. How: `_own_tool_for` for the route,
`shop_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.shop_facts import shop_rule

ROUTED = {
    "how do I test an electric fence?": "Testing an electric fence",
    "how many joules does my fence charger need?": "Sizing a fence charger",
    "how do I ground an electric fence?": "Grounding an electric fence",
    "how do I build a gate?": "Building a wooden gate",
    "how do I hang a gate so it doesn't sag?": "A gate that won't sag",
    "how do I square a foundation?": "Squaring a foundation",
    "how do I calculate stair rise and run?": "Stairs",
    "how do I lay a brick path?": "Laying a brick or paver path",
    "how do I build a hoop house?": "Building a hoop house",
    "how do I build a compost bin?": "Building a compost bin",
    "how do I build a rain barrel stand?": "A rain barrel stand",
    "how do I fix a muddy driveway?": "Fixing a muddy driveway",
    "how do I grade a yard for drainage?": "Grading for drainage",
    "how do I build a french drain?": "A French drain",
    "how do I dig a pond?": "Digging a pond",
    "how do I build a woodshed?": "Building a woodshed",
    "how do I put up a metal roof?": "Putting on a metal roof",
    "how do I build a goat shelter?": "A goat shelter"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_building_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("shop_rule", True)
    assert shop_rule(said).startswith(ROUTED[said])


def test_each_dig_answer_says_to_call_before_digging():
    for said in ("how do I build a french drain?", "how do I dig a pond?", "how do I grade a yard for drainage?",
                 "how do I ground an electric fence?"):
        assert "811" in shop_rule(said)


def test_a_sagging_gate_keeps_its_own_answer():
    assert shop_rule("how do I make my gate stop sagging?").startswith("A gate that won't sag")
