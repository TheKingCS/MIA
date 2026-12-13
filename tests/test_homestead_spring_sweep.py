"""The spring sweep: getting a homestead's garden, stock, bees, machines, fences and house going again, in code.

What it is: the tests for a homestead spring sweep (2026-12-13), in which 22 of 30 everyday spring questions went to
the model and two more (a mower and a camper after winter) got winter's answer.
What it does: checks each one has a route and the answer recorded (the `SPRING_GARDEN`, `SPRING_STOCK`,
`SPRING_GEAR`, `SPRING_LAND` and `SPRING_HOUSE` tables, and older rows), that the winter questions beside them keep
their own answers, and that the lambing and kidding answers name the vet.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.animal_facts import say  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.crop_growing import grow_rule  # noqa: E402
from core.equipment_rules import equipment_rule  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

TOOLS = {"grow_rule": grow_rule, "animal_facts": say, "equipment_rule": equipment_rule, "land_rule": land_rule,
         "house_fix": house_fix}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I get my garden beds ready in spring?': ('grow_rule', 'Getting garden beds ready in sp'),
    'how do I clean out the chicken coop in spring?': ('animal_facts', 'Two ways, both fine: clean out '),
    "when do I put the bees' honey supers on?": ('animal_facts', 'Supers: a strong hive in a good'),
    'how do I check my hive after winter?': ('animal_facts', 'The first check of a hive after'),
    'how do I get my lawn mower running after winter?': ('equipment_rule', 'Getting a mower or tiller going'),
    'how do I de-winterize my camper?': ('equipment_rule', 'De-winterizing a camper: set th'),
    'how do I get my tiller ready for spring?': ('equipment_rule', 'Getting a mower or tiller going'),
    'when should I put my cows out on pasture?': ('animal_facts', 'Putting stock out on spring pas'),
    'how do I prepare for lambing?': ('animal_facts', 'Getting ready for lambing: a mo'),
    'what do I need for kidding season?': ('animal_facts', 'Getting ready for kidding: a cl'),
    'how do I check my fences after winter?': ('land_rule', 'Checking fences after winter: w'),
    'how do I fix frost heave in a fence post?': ('land_rule', 'A post heaved by frost: wait un'),
    'when do I take the row covers off?': ('grow_rule', 'Taking row covers off: cover ke'),
    'how do I spring clean my house?': ('house_fix', 'Spring cleaning, a room at a ti'),
    'how do I clean the gutters in spring?': ('house_fix', 'Cleaning gutters, in spring and'),
    'how do I turn the outdoor water back on?': ('house_fix', 'Turning the outdoor water back '),
    'how do I get rid of mud around the barn?': ('land_rule', 'Mud around the barn: first move'),
    'how do I start a cold frame in early spring?': ('grow_rule', 'A cold frame: a bottomless box '),
    'when should I fertilize fruit trees?': ('land_rule', 'Fertilizing fruit trees: often '),
    'how do I divide perennials in spring?': ('grow_rule', 'Dividing perennials: every 3 to'),
    'when do I uncover my strawberries?': ('grow_rule', 'Uncovering strawberries: pull t'),
    'how do I check the roof after winter?': ('house_fix', 'Checking the roof after winter:'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_spring_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


def test_the_winter_questions_beside_them_keep_their_own_answers():
    assert equipment_rule(SimpleNamespace(), "how do I winterize a camper?").startswith("Winterizing a camper")
    assert equipment_rule(SimpleNamespace(), "how do I store a tiller for winter?").startswith("Storing a mower")
    assert not (say(SimpleNamespace(), "how many cows per acre of pasture?") or "").startswith("Putting stock out")
    assert not (house_fix(SimpleNamespace(), "how do I winterize the outdoor faucet?") or "").startswith("Turning")


def test_the_lambing_and_kidding_answers_name_the_vet():
    assert "vet" in say(SimpleNamespace(), "how do I prepare for lambing?")
    assert "vet" in say(SimpleNamespace(), "what do I need for kidding season?")
