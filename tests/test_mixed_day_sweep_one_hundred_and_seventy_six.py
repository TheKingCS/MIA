"""A hundred-and-seventy-sixth mixed day (2026-12-18): winter on the place.

What it is: nine of thirty winter questions went to the model: the power out ("what do I do first"), goats kept warm,
a horse's blanket, a tractor or chainsaw that won't start in the cold, ice dams, salt or sand, a truck in snow and how
cold freezes pipes. What it does: checks each is routed to the module that answers it and gets its answer, that the
power out asked "what do I do first" gets the first things (core/outage_plan) while "the power went out at 6" stays
the outage clock's. How: through `_own_tool_for`,
`outage_plan.reply` and each module's own answer.
"""

import inspect
from types import SimpleNamespace

import pytest

from core import animal_facts, equipment_rules, fix_rules, house_fixes, offgrid_rules, outage_plan, truck_facts
from core.assistant_turn import _own_tool_for

_ANSWER = {"animal_facts": lambda said: animal_facts.say(None, said),
           "equipment_rule": equipment_rules.equipment_rule,
           "fix_rule": fix_rules.fix_rule,
           "offgrid_rule": offgrid_rules.offgrid_rule,
           "house_fix": lambda said: house_fixes.house_fix(None, said),
           "truck_rule": truck_facts.truck_rule}


def _answer(tool, said):
    """The module's own answer for these words, whichever way its function is called."""
    answer = _ANSWER[tool]
    takes_context = "context" in inspect.signature(answer).parameters
    return answer(None, said) if takes_context else answer(said)


@pytest.mark.parametrize("said, tool, start", [
    ("how do I keep the goats warm", "animal_facts", "Goats and sheep in winter"),
    ("should I blanket my horse", "animal_facts", "Horse blankets"),
    ("how do I get the tractor to start in the cold", "equipment_rule", "A diesel hard to start in the cold"),
    ("my chainsaw won't start in the cold", "fix_rule", "A small engine that won't start"),
    ("how do I clear ice dams", "offgrid_rule", "Ice dams come from heat"),
    ("should I salt the steps or use sand", "house_fix", "Salt or sand"),
    ("should I use sand or salt on the driveway", "house_fix", "Salt or sand"),
    ("how cold does it have to be for pipes to freeze", "house_fix", "Pipes freeze when"),
    ("how do I make my truck better in snow", "truck_rule", "A pickup in snow")])
def test_each_winter_question_is_routed_and_answered(said, tool, start):
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert _answer(tool, said).startswith(start)


def test_the_power_out_asked_what_first_gets_the_first_things_and_the_clock_keeps_its_own():
    assert outage_plan._ASKED.search("the power is out what do I do first")
    assert not outage_plan._ASKED.search("the power went out at 6")
