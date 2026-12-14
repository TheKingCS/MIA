"""The fifth mixed day sweep: 30 more everyday homestead questions, the five the model had each given its own answer.

What it is: the tests for a fifth mixed sweep (2026-12-14), in which 5 of 30 questions went to the model.
What it does: checks each of the five has a route and the answer recorded (new rows: a leaky toilet sorted by where
it leaks, telling whether a hen is laying, a broken fence wire, a chicken tractor; keeping bees from swarming now goes
to the preventing-swarms answer, not the one for a swarm already out), and that nearby questions keep the answers
they had: a running toilet, a toilet leaking at the base, a swarm in a tree, preventing a swarm, a loose fence post,
when pullets start laying.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

TOOLS = {"animal_facts": say, "craft_rule": craft_rule, "house_fix": house_fix, "land_rule": land_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "how do I fix a leaky toilet?": ("house_fix", "A leaky toilet, by where the wa"),
    "how do I tell if a hen is laying?": ("animal_facts", "Telling whether a hen is laying"),
    "how do I keep bees from swarming?": ("animal_facts", "Preventing swarms: they swarm w"),
    "how do I fix a fence wire?": ("land_rule", "Fixing a broken fence wire: an "),
    "how do I build a chicken tractor?": ("craft_rule", "A chicken tractor (a bottomless"),
}

# nearby questions and the answers they had before the new rows
KEPT = [
    (house_fix, "my toilet keeps running", "A running toilet"),
    (house_fix, "my toilet is leaking at the base", "Replacing a toilet's wax ring"),
    (say, "there's a swarm of bees in my tree", "A swarm is the old queen"),
    (say, "how do I prevent a swarm?", "Preventing swarms"),
    (land_rule, "how do I fix a loose fence post?", "A loose fence post"),
    (say, "how old do pullets start laying?", "Pullets start laying"),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fifth_mixed_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_fifth_sweeps_new_rows_leave_nearby_questions_alone(tool, said, head):
    assert tool(SimpleNamespace(), said).startswith(head)


def test_no_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
