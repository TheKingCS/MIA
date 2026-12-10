"""
tests.test_firewood_sweep
===========================

A sweep of everyday firewood, wood heat and tool questions (2026-12-10): firewood dry enough, a cord, burning pine,
splitting and stacking, creosote, lighting a wood stove, keeping it going all night, black stove glass and the
extension cord a table saw needs had gone to the model, and "how do I start a fire in the wood stove" had set off the
emergency floor's house fire. Each now reaches its row in core/offgrid_rules.py; the floor stands aside for lighting
a stove on purpose, and still catches a fire said to be spreading beside it.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import assistant_turn, first_aid_floor, lesson_answer, offgrid_rules  # noqa: E402

ROWS = (
    ("how do I know if my firewood is dry enough", "Firewood dry enough to burn"),
    ("what's a cord of wood", "A cord of firewood"),
    ("can I burn pine in my wood stove", "Pine and other softwoods"),
    ("how do I split wood easier", "Splitting wood easier"),
    ("how do I stack firewood so it dries", "Stacking firewood so it dries"),
    ("what's creosote", "Creosote:"),
    ("how do I start a fire in the wood stove", "Lighting a wood stove"),
    ("how do I keep my wood stove burning all night", "Keeping a wood stove going all night"),
    ("my wood stove glass keeps getting black", "Wood stove glass going black"),
    ("what size extension cord do I need for my table saw", "An extension cord for a tool"),
)


@pytest.mark.parametrize("said,opening", ROWS)
def test_each_firewood_question_reaches_its_own_row(said, opening):
    found = assistant_turn._own_tool_for(SimpleNamespace(), said)
    assert found is not None and found[0] == "offgrid_rule", (said, found)
    assert offgrid_rules.offgrid_rule(None, said).startswith(opening), said


@pytest.mark.parametrize("said", ("how do I start a fire in the wood stove", "how do I light a fire in my fireplace",
                                  "how do I get a fire going in the wood stove"))
def test_lighting_a_stove_on_purpose_is_not_a_house_fire(said):
    assert "fire" not in first_aid_floor.kinds(said), said


@pytest.mark.parametrize("said", ("how do I start a fire in the wood stove its spreading to the floor",
                                  "how do I start a fire in the fireplace it is out of control",
                                  "how do I start a fire in the wood stove the room is full of smoke",
                                  "keep the fire in the fireplace, its spreading",
                                  "fire in the wood stove is out of control",
                                  "theres a fire in the kitchen"))
def test_a_fire_said_to_be_spreading_beside_it_still_gets_the_floor(said):
    assert "fire" in first_aid_floor.kinds(said), said


def test_the_campfire_lesson_stands_aside_for_a_wood_stove():
    assert lesson_answer.NOT_ASKS[("bushcraft", "fire")].search("how do I start a fire in the wood stove")
    assert not lesson_answer.NOT_ASKS[("bushcraft", "fire")].search("how do I start a fire in the rain")


def test_the_wood_heat_answers_keep_their_safety_lines():
    assert "carbon monoxide alarm" in offgrid_rules.offgrid_rule(None, "how do I keep my wood stove burning all night")
    assert "never fully shut" in offgrid_rules.offgrid_rule(None, "how do I keep my wood stove burning all night")
    assert "space heater never on a cord" in offgrid_rules.offgrid_rule(
        None, "what size extension cord do I need for my table saw")
    assert "chimney fires" in offgrid_rules.offgrid_rule(None, "what's creosote")
