"""An equipment sweep two (2026-12-11): forty tractor, implement and small engine questions through whole turns; twenty-one had gone to the model.

What it does: checks each now reaches core/equipment_rules.py with its own answer (a three-point hitch, a bush hog's
height and size, a loader, a box blade and leveling a drive, a rear blade, tilling, a disc harrow, plowing, cleaning a
carburetor, restringing a trimmer, a log splitter that won't split and its size, starting a snowblower and one not
throwing, ethanol-free gas, and the older cold diesel, gelled diesel, hydraulic fluid and tractor tire), that a
jammed snowblower says never your hand, and that a splitter that won't start or "discuss" isn't taken for these.
How: `_own_tool_for` for the route, `equipment_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402

ROUTED = {
    "what is a three point hitch?": "A three-point hitch",
    "how do I adjust a bush hog height?": "Setting a bush",
    "what size bush hog for my tractor?": "PTO horsepower for",
    "why won't my diesel start in the cold?": "A diesel hard",
    "what is gelled diesel?": "Keeping diesel from",
    "how do I check tractor hydraulic fluid?": "Checking a tractor's",
    "how do I change a tractor tire?": "A tractor tire:",
    "what is a loader bucket?": "A front loader",
    "how do I use a box blade?": "Using a box",
    "how do I level a driveway with a box blade?": "Using a box",
    "what is a rear blade used for?": "A rear blade",
    "how do I till with a tractor?": "Tilling with a",
    "what is a disc harrow?": "A disc harrow",
    "how do I plow a field?": "Plowing a field:",
    "how do I clean a carburetor on a small engine?": "Cleaning a small",
    "how do I restring a weed eater?": "Restringing a string",
    "how do I fix a log splitter that won't split?": "A log splitter",
    "what size log splitter do I need?": "Log splitter size:",
    "how do I start a snowblower?": "Starting a snowblower:",
    "why won't my snowblower throw snow?": "A snowblower not",
    "what is ethanol free gas?": "Ethanol-free gas (pure"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_equipment_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(None, said).startswith(ROUTED[said])


def test_a_jammed_snowblower_says_never_your_hand():
    assert "never your hand" in equipment_rule(None, "why won't my snowblower throw snow?")


def test_nearby_words_are_never_taken_for_these():
    assert not (equipment_rule(None, "why won't my log splitter start?") or "").startswith("A log splitter that")
    assert equipment_rule(None, "should we discuss the field?") is None
