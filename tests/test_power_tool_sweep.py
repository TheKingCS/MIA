"""A power tool sweep (2026-12-13): forty everyday power tool questions through whole turns; thirty-two had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py's `POWER_TOOLS` (a circular saw's cut,
blade and blade change, a miter saw, a 45, a jigsaw, a circle, a router and its feed, the drill and impact driver,
concrete, tile and straight holes, the angle grinder, oscillating tool and reciprocating saw, sanders, a planer, a
nail gun, a compressor, cordless batteries, a beginner's tools, hole saws, spade bits, countersinking) or its older
kickback, grit and workbench rows, and cutting metal in core/shop_facts.py; that a perfect 45 miter and a planer's
snipe keep the joinery answers; that a grinder's guard, a nail gun's trigger and a router's feed are said.
How: `_own_tool_for` for the route, `craft_rule` or `shop_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'how do I cut a straight line with a circular saw?': 'A straight cut with a circular ',
    'what blade should I use to cut plywood?': 'A blade for plywood: fine-tooth',
    'how do I change a circular saw blade?': 'Changing a circular saw blade: ',
    'how do I use a miter saw?': 'Using a miter saw: wood held fl',
    'how do I cut a 45 degree angle?': 'Cutting a 45: on a miter saw, s',
    'how do I use a jigsaw?': 'Using a jigsaw: the right blade',
    'how do I cut a circle in wood?': 'Cutting a circle in wood: small',
    'how do I use a router?': 'Using a router: unplugged to ch',
    'which way do I feed a router?': 'Using a router: unplugged to ch',
    'what is kickback on a table saw?': 'Preventing table saw kickback: ',
    'how do I use a drill driver?': 'Using a drill driver: the colla',
    'what is the difference between a drill and an impact driver?': 'A drill vs an impact driver: a ',
    'how do I drill into concrete?': 'Drilling into concrete or brick',
    'how do I drill into tile?': 'Drilling into tile: a diamond b',
    'how do I drill a straight hole?': 'Drilling a straight hole: a dri',
    'how do I use an angle grinder safely?': 'An angle grinder safely: the gu',
    'how do I use an oscillating tool?': 'Using an oscillating tool: the ',
    'how do I use a reciprocating saw?': 'Using a reciprocating saw: the ',
    'what sandpaper grit should I use?': 'Which grit: 60 to 80 to shape o',
    'how do I use an orbital sander?': 'Using an orbital sander: hook-a',
    'how do I use a nail gun?': 'Using a nail gun: glasses on, t',
    'what size air compressor do I need?': 'Sizing an air compressor by the',
    'how do I drain my air compressor?': 'Draining an air compressor, aft',
    'how do I use a belt sander?': 'Using a belt sander: it removes',
    'how do I use a planer?': 'Using a thickness planer: one f',
    'how do I take care of cordless tool batteries?': 'Cordless tool batteries: store ',
    'what power tools should a beginner buy?': "A beginner's first power tools:",
    'how do I use a hole saw?': 'Using a hole saw: the right siz',
    'how do I use a spade bit?': 'Using a spade bit: its point on',
    'how do I countersink a screw?': 'Countersinking a screw: a count',
    'how do I set up a workbench?': 'A first workbench: a thick, fla',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_power_tool_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert (craft_rule(None, question) or "").startswith(ROUTED[question])


def test_a_chop_saw_on_metal_is_the_metal_cutting_answer():
    question = "how do I use a chop saw to cut metal?"
    assert _own_tool_for(SimpleNamespace(), question) == ("shop_rule", True)
    assert shop_rule(question).startswith("Cutting metal without a torch")


def test_a_perfect_miter_and_planer_snipe_keep_the_joinery_answers():
    assert not craft_rule(None, "how do I cut a perfect 45 degree miter?").startswith("Cutting a 45")
    assert not craft_rule(None, "how do I use a planer without snipe?").startswith("Using a thickness planer")


def test_the_dangers_are_said():
    assert "guard on, always" in craft_rule(None, "how do I use an angle grinder safely?")
    assert "sequential" in craft_rule(None, "how do I use a nail gun?")
    assert "against the bit's spin" in craft_rule(None, "which way do I feed a router?")
