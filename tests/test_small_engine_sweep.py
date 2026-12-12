"""A small engine sweep (2026-12-12): forty small engine questions through whole turns; twenty had gone to the model.

What it does: checks each now reaches core/equipment_rules.py's `ENGINE` with its own answer (a chainsaw's carburetor,
a mower's oil, an air filter, a fuel line, an engine that starts then dies, a primer bulb, compression, a flooded
engine, a riding mower's belt, one that won't move, jumping one, its deck height, a log splitter's and a
snowblower's upkeep, tiller tines, a generator's oil and how often to run it, two-stroke against four-stroke, a
leaking carburetor); that a generator never runs indoors, a hydraulic leak is never felt for by hand, and a
snowblower jam is never cleared by hand.
How: `_own_tool_for` for the route, `equipment_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402

ROUTED = {
    'how do I adjust a chainsaw carburetor?': 'Adjusting a chainsaw',
    'what oil goes in a lawn mower?': 'Oil for a',
    'how do I clean an air filter?': "A small engine's",
    'how do I replace a fuel line?': 'Replacing a small',
    'why does my engine run then die?': 'An engine that',
    'what is a primer bulb?': 'A primer bulb',
    'how do I check compression?': 'Checking a small',
    'how do I fix a flooded engine?': 'A flooded small',
    'how do I change a riding mower belt?': 'Changing a riding',
    "why won't my riding mower move?": 'A riding mower',
    'how do I jump a riding mower battery?': 'Jumping a riding',
    'how do I adjust riding mower deck height?': "A riding mower's",
    'how do I maintain a log splitter?': "A log splitter's",
    'how do I change tiller tines?': 'Changing tiller tines:',
    'how do I maintain a snow blower?': 'Snowblower upkeep before',
    'how do I change generator oil?': "Changing a generator's",
    'how often should I run my generator?': 'Run a portable',
    'what is a two stroke engine?': 'A two-stroke engine',
    'how do I tell if an engine is two stroke or four stroke?': 'Telling two-stroke from',
    'how do I fix a leaking carburetor?': 'A carburetor leaking',
    'why does my mower start then die?': 'An engine that',
    'what oil should I use in my generator?': 'Oil for a',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_small_engine_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(None, said).startswith(ROUTED[said])


def test_the_dangerous_ways_are_each_ruled_out():
    assert "never run it indoors" in equipment_rule(None, "how do I change generator oil?")
    assert "never feel for a leak with a hand" in equipment_rule(None, "how do I maintain a log splitter?")
    assert "Never clear a jam with hands" in equipment_rule(None, "how do I maintain a snow blower?")
