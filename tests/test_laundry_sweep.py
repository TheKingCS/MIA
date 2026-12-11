"""A laundry and cleaning sweep (2026-12-11): forty stain, laundry and cleaning questions through whole turns; nineteen had
gone to the model.

What it does: checks each now reaches core/house_fixes.py's `CLEANING` with its own answer (grease, grass, sweat, red
wine, coffee, ink and mud stains, a down jacket, shrinking, wash temperature, whitening without bleach, drying in
winter, ironing, wrinkles without an iron, a smell in a car, a stained toilet, a glass stove top, an oven without
chemicals, disinfecting without bleach, a cast iron sink), that a cast iron sink is never the pan's answer, and that
the never-mix warnings are said. How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    "how do I get a grease stain out of a shirt?": "Grease or oil",
    "how do I get grass stains out?": "Grass stains: don't",
    "how do I get rid of sweat stains?": "Sweat stains: make",
    "how do I get red wine out of carpet?": "Red wine on",
    "how do I get coffee stains out?": "Coffee stains: on",
    "how do I get ink out of a shirt?": "Ink on fabric:",
    "how do I get mud out of clothes?": "Mud: let it",
    "how do I wash a down jacket?": "Washing a down",
    "how do I keep clothes from shrinking?": "Keeping clothes from",
    "what temperature should I wash clothes?": "Wash temperature: cold",
    "how do I whiten white clothes without bleach?": "Whitening without chlorine",
    "how do I hang dry clothes in winter?": "Drying clothes in",
    "how do I iron a shirt?": "Ironing a shirt:",
    "how do I get wrinkles out without an iron?": "Wrinkles without an",
    "how do I remove a smell from a car?": "A smell in",
    "how do I clean a stained toilet?": "A stained toilet:",
    "how do I clean a glass stove top?": "A glass stove",
    "how do I clean an oven without chemicals?": "Cleaning an oven,",
    "how do I disinfect without bleach?": "Disinfecting without bleach:",
    "how do I clean a cast iron sink?": "A cast iron"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_laundry_and_cleaning_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("house_fix", True)
    assert house_fix(None, said).startswith(ROUTED[said])


def test_a_cast_iron_sink_is_never_the_pans_answer():
    assert house_fix(None, "how do I clean a cast iron sink?").startswith("A cast iron sink or tub is enamel")
    assert house_fix(None, "how do I clean a cast iron pan?").startswith("Cast iron:")


def test_the_never_mix_warnings_are_said():
    assert "Never mix" in house_fix(None, "how do I clean a stained toilet?")
    assert "Never mix peroxide and vinegar" in house_fix(None, "how do I disinfect without bleach?")
