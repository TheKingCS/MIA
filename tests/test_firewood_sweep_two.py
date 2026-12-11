"""A second firewood and wood-stove sweep (2026-12-11): forty questions through whole turns; nineteen had gone to the model.

What it does: checks each now reaches code with its own answer: core/offgrid_rules.py (dry firewood, covering the
pile, a maul, a top-down fire, creosote, the damper, stove pipe heat and its thermometer, the glass, ashes, a hearth
pad, the door gasket, a catalytic stove, pallets, cooking on it, firewood indoors without bugs), core/equipment_rules.py
(chainsaw kickback and safety gear) and core/firewood.py (the best firewood). Also that the ashes answer says a metal
can, the pallets answer warns off MB pallets, kickback says your emergency number, and nearby questions (wood ash in
the garden, washing a car) don't get the ashes answer. How: `_own_tool_for` for the route, each module's own function
for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules, firewood, offgrid_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ANSWER = {"offgrid_rule": offgrid_rules.offgrid_rule, "equipment_rule": equipment_rules.equipment_rule,
          "firewood_species": firewood.say_species}

ROUTED = {
    "how do I know if firewood is dry?": ("offgrid_rule", "Firewood dry enough"),
    "what is the best firewood to burn?": ("firewood_species", "The hottest firewood,"),
    "should I cover my firewood pile?": ("offgrid_rule", "Stacking firewood so"),
    "what is the best maul for splitting?": ("offgrid_rule", "A splitting maul:"),
    "what is a kickback on a chainsaw?": ("equipment_rule", "Chainsaw kickback: when"),
    "what chainsaw safety gear do I need?": ("equipment_rule", "Chainsaw safety gear:"),
    "how do I do a top down fire?": ("offgrid_rule", "Lighting a wood"),
    "how do I prevent creosote buildup?": ("offgrid_rule", "Creosote: tar from"),
    "how do I use the damper on a wood stove?": ("offgrid_rule", "Using a wood"),
    "how hot should my stove pipe be?": ("offgrid_rule", "Stove pipe temperature:"),
    "what is a stove pipe thermometer?": ("offgrid_rule", "Stove pipe temperature:"),
    "how do I clean the glass on a wood stove?": ("offgrid_rule", "Wood stove glass"),
    "what do I do with wood stove ashes?": ("offgrid_rule", "Wood stove ashes:"),
    "what is a hearth pad?": ("offgrid_rule", "A hearth pad"),
    "how do I replace the gasket on a wood stove door?": ("offgrid_rule", "Replacing a wood"),
    "what is a catalytic wood stove?": ("offgrid_rule", "A catalytic wood"),
    "can I burn pallets in my wood stove?": ("offgrid_rule", "Pallets in a"),
    "can I cook on a wood stove?": ("offgrid_rule", "Cooking on a"),
    "how do I store firewood indoors without bugs?": ("offgrid_rule", "Keeping bugs out")
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wood_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](None, said).startswith(start)


def test_the_ashes_pallets_and_kickback_answers_say_their_warnings():
    assert "metal can" in offgrid_rules.offgrid_rule(None, "what do I do with wood stove ashes?")
    assert "MB" in offgrid_rules.offgrid_rule(None, "can I burn pallets in my wood stove?")
    assert "your emergency number" in equipment_rules.equipment_rule(None, "what is a kickback on a chainsaw?")


def test_nearby_questions_never_get_the_ashes_answer():
    for said in ("can I put wood ash in the garden?", "how do I wash my car?", "how much cash do I need for a cord?"):
        assert not (offgrid_rules.offgrid_rule(None, said) or "").startswith("Wood stove ashes")
