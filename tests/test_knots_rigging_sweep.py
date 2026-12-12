"""A knots and rigging sweep (2026-12-12): forty knot, rope and rigging questions through whole turns; thirty-two had gone to the model.

What it does: checks each now reaches its own answer: core/woods_rules.py's `KNOTS` (the taut-line hitch, square knot,
figure eight, sheet bend, timber hitch, Prusik, joining two ropes, a hammock, a slip knot, half hitches, a rope's end,
the strongest rope and knot, nylon against polyester, paracord, working load limit, coiling, a rope to a tree, a
knot that won't slip, the rolling, cleat and butterfly) and core/equipment_rules.py's `RIGGING` (a ratchet strap, a
come-along, pulleys, mechanical advantage, moving something heavy alone, a chain binder, chain grades, a carabiner,
a winch); that the Prusik and carabiner say climbing needs training and rated gear, and that the come-along and winch
say stay out of the cable's line.
How: `_own_tool_for` for the route, `woods_rule` or `equipment_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

KNOTS = {
    'how do I tie a taut line hitch?': 'A taut-line hitch',
    'how do I tie a square knot?': 'A square (reef)',
    'how do I tie a figure eight knot?': 'A figure-eight knot:',
    'how do I tie a sheet bend?': 'A sheet bend',
    'how do I tie a timber hitch?': 'A timber hitch',
    'how do I tie a prusik knot?': 'A Prusik knot',
    'how do I tie two ropes together?': 'Joining two ropes:',
    'what knot for a hammock?': 'Hanging a hammock:',
    'how do I tie a slip knot?': 'A slip knot:',
    'how do I tie a half hitch?': 'A half hitch:',
    'how do I whip the end of a rope?': 'Keeping a rope',
    'how do I keep rope from fraying?': 'Keeping a rope',
    'what rope is strongest?': 'Rope strength by',
    'nylon or polyester rope?': 'Nylon or polyester',
    'what is paracord good for?': 'Paracord (550 cord):',
    'what is working load limit?': 'The working load',
    'how do I coil a rope?': 'Coiling a rope:',
    'how do I tie a rope to a tree?': 'Tying a rope',
    "how do I tie a knot that won't slip?": 'A loop that',
    'what is the strongest knot?': 'The strongest common',
    'how do I tie a rolling hitch?': 'A rolling hitch',
    'how do I tie a cleat hitch?': 'A cleat hitch',
    'how do I tie a butterfly knot?': 'An alpine butterfly',
}

RIGGING = {
    'how do I use a ratchet strap?': 'A ratchet strap:',
    'how do I use a come along?': 'A come-along (cable',
    'how do I make a pulley system?': 'A pulley system:',
    'what is mechanical advantage?': 'Mechanical advantage is',
    'how do I lift something heavy alone?': 'Moving something heavy',
    'how do I use a chain binder?': 'A chain binder',
    'what grade chain should I use?': 'Chain grades, by',
    'what is a carabiner rated for?': "A carabiner's rating",
    'how do I use a winch safely?': 'Winching safely: gloves,',
}


@pytest.mark.parametrize("said", sorted(KNOTS))
def test_each_knot_and_rope_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(KNOTS[said])


@pytest.mark.parametrize("said", sorted(RIGGING))
def test_each_rigging_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(None, said).startswith(RIGGING[said])


def test_climbing_needs_training_and_a_loaded_cable_is_never_stood_in_line_with():
    assert "never from words alone" in woods_rule(None, "how do I tie a prusik knot?")
    assert "climbing gear and training" in equipment_rule(None, "what is a carabiner rated for?")
    assert "never stand in line with the cable" in equipment_rule(None, "how do I use a come along?")
    assert "everyone clear" in equipment_rule(None, "how do I use a winch safely?")
