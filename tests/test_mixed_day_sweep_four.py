"""The fourth mixed day sweep: 30 more everyday homestead questions, the five the model had each given its own answer.

What it is: the tests for a fourth mixed sweep (2026-12-14), in which 5 of 30 questions went to the model.
What it does: checks each of the five has a route and the answer recorded (new rows: seasoning cast iron, trimming a
horse's hooves, a simple bench; older rows for splitting a log with a maul and a dog that chases chickens), and that
the new rows stay narrow: soap on cast iron, rust off it, a new grill, kindling, a workbench, a bee hive split, picking
out hooves and how often a goat's are trimmed keep the answers they had before.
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
from core.kitchen_making import making_food  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"animal_facts": say, "craft_rule": craft_rule, "making_food": making_food, "woods_rule": woods_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "how do I split a log with a maul?": ("woods_rule", "Splitting firewood: a splitting"),
    "how do I keep a cast iron pan seasoned?": ("making_food", "Seasoning cast iron: wash and d"),
    "how do I trim a horse's hooves?": ("animal_facts", "A horse's hooves want a trim ev"),
    "how do I keep a dog from chasing chickens?": ("animal_facts", "Stopping a dog chasing chickens"),
    "how do I make a simple bench?": ("craft_rule", "A simple bench from 2x lumber: "),
}

# nearby questions and the answers they had before the new rows (what each tool says, and must keep saying)
KEPT = [
    (making_food, "can I use soap on cast iron?", "Soap on cast iron"),
    (making_food, "how do I get rust off cast iron?", "Rusty cast iron"),
    (making_food, "how do I season a new grill?", "Seasoning a new grill"),
    (woods_rule, "what's the best way to split kindling?", "Splitting kindling"),
    (craft_rule, "how do I build a workbench?", "A first workbench"),
    (say, "how do I split a hive?", "Making a split"),
    (say, "how do I pick out a horse's hooves?", "Picking out hooves"),
    (say, "how often should I trim my goat's hooves?", "Hoof trimming"),
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fourth_mixed_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("tool, said, head", KEPT)
def test_the_fourth_sweeps_new_rows_leave_nearby_questions_alone(tool, said, head):
    assert tool(SimpleNamespace(), said).startswith(head)


def test_no_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](SimpleNamespace(), said)
