"""A shop sweep two (2026-12-11): forty small engine, generator and tractor questions put through whole turns.

What it does: checks that the seventeen that went to the model (the gas-oil mix, oil changes, a surging engine, a
fouled plug, fuel stabilizer, a generator's safety, a tractor's hydraulic fluid and safety, what a PTO is, a brush
hog's hookup and blades, a riding mower's and a tractor's tire, smoke by its color, a diesel's cold start, a block
heater) are routed to equipment_rules and get their own answer, with the safety lines, and that chimney smoke isn't an
engine's. How: `_own_tool_for` for the route, `equipment_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.equipment_rules import equipment_rule

ROUTED = {
    "what's the gas oil mix for a chainsaw?": "Two-stroke fuel mix",
    "how do I change the oil in my lawn mower?": "Changing oil",
    "why does my small engine surge?": "A small engine surging",
    "what does a fouled spark plug look like?": "Checking a spark plug",
    "what is fuel stabilizer?": "Fuel stabilizer",
    "how do I run a generator safely?": "Running a generator safely",
    "how do I change the oil in my tractor?": "Changing oil",
    "how do I check hydraulic fluid on a tractor?": "Checking a tractor's hydraulic fluid",
    "how do I use a tractor safely?": "Tractor safety",
    "what is a PTO?": "A PTO (power take-off)",
    "how do I hook up a brush hog?": "Hooking up a brush hog",
    "how do I sharpen a brush hog blade?": "Sharpening a brush hog blade",
    "how do I change a tire on a riding mower?": "A riding mower's tire",
    "how do I patch a tractor tire?": "Patching a tractor tire",
    "why does my diesel smoke?": "Engine smoke by its color",
    "how do I start a diesel in the cold?": "A diesel hard to start",
    "what is a block heater?": "A block heater"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_shop_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(None, said).startswith(ROUTED[said])


def test_a_generator_answer_warns_of_carbon_monoxide_and_backfeeding():
    said = equipment_rule(None, "how do I run a generator safely?")
    assert "carbon monoxide" in said and "backfeeding" in said


def test_tractor_safety_puts_rollovers_and_the_pto_first():
    said = equipment_rule(None, "how do I use a tractor safely?")
    assert "rollover" in said.lower() and "PTO" in said


def test_smoke_from_a_chimney_is_not_an_engines():
    assert equipment_rule(None, "why is there black smoke from my chimney?") is None
