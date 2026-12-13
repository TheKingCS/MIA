"""The second butchering sweep: processing meat at home answered in code, and scalding a carcass never a burn.

What it is: the tests for a second butchering sweep (2026-12-13), in which 6 of 30 everyday questions about
butchering went to the model and "how do I scald a pig?" got the emergency floor's first aid for burns.
What it does: checks each question the meat and woods rows answer has a route to its tool and the answer recorded
(kitchen_making's `MEAT`, with plucking, ground venison, its fat and the meat kept cold, and woods_rules' whetstone
row), that a how-to about scalding a carcass, milk or jars leaves the floor quiet, and that every scald said to have
happened to a person, alone or beside a hog, still gets the burn's steps.
How: `_own_tool_for` picks the tool and the tool's own function is called with the question; the floor's `kinds` is
called directly; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import first_aid_floor  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

TOOLS = {"making_food": making_food, "woods_rule": woods_rule}

# question -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'how do I butcher a chicken?': ('making_food', 'Processing a chicken: no feed f'),
    'how do I pluck a chicken?': ('making_food', 'Plucking a chicken: scald it fi'),
    'what temperature to scald a chicken?': ('making_food', 'Scalding a chicken: water at 14'),
    'how long should chicken rest before freezing?': ('making_food', 'Resting a home-butchered bird: '),
    'how do I butcher a rabbit?': ('woods_rule', 'Cleaning a rabbit or squirrel: '),
    'how do I skin a deer?': ('woods_rule', 'Skinning a deer: soon, while it'),
    'how do I field dress a deer?': ('woods_rule', 'Field dressing a deer: gloves o'),
    'how do I process a deer myself?': ('making_food', 'Processing a deer: field dress '),
    'how do I make ground venison?': ('making_food', 'Grinding venison: trim off all '),
    'what fat do I add to venison burger?': ('making_food', 'Fat for venison burger: deer fa'),
    'how do I butcher a pig at home?': ('making_food', 'Butchering a hog at home: wait '),
    'how do I scald a pig?': ('making_food', 'Scraping a hog: scald it in wat'),
    'how do I cure bacon?': ('making_food', 'Curing bacon (a pork belly, ski'),
    'how do I make sausage?': ('making_food', 'Making fresh sausage: pork shou'),
    'how much salt for sausage?': ('making_food', 'Salt for fresh sausage: about 1'),
    'how do I smoke a ham?': ('making_food', 'Smoking a ham: for a cured, smo'),
    'how do I vacuum seal meat?': ('making_food', 'Vacuum sealing meat: freeze the'),
    'how do I age beef?': ('making_food', 'Aging beef: a whole carcass or '),
    'what cuts do I get from a pig?': ('making_food', "A hog's cuts: the shoulder (the"),
    'how do I butcher a goat?': ('making_food', 'Processing a goat or lamb: no f'),
    'how do I sharpen a skinning knife?': ('woods_rule', 'Sharpening a knife on a stone: '),
    'how do I keep meat cold while processing?': ('making_food', 'Keeping meat cold while you pro'),
    'how do I make bone broth from scraps?': ('making_food', 'Stock from scraps: keep a freez'),
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_butchering_question_gets_its_own_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](SimpleNamespace(), said).startswith(head)


@pytest.mark.parametrize("said", ["how do I scald a pig?", "what temperature do I scald a chicken at?",
                                  "how do I scald milk?", "how long do I scald the jars?"])
def test_a_how_to_about_scalding_work_is_not_a_burn(said):
    assert first_aid_floor.kinds(said) == []


@pytest.mark.parametrize("said", ["my son scalded his arm", "I scalded my hand on the pot",
                                  "help, he scalded himself with boiling water", "he scalded the chicken and himself",
                                  "how do I scald a pig, I just burned my arm badly", "I got scalded scalding a pig"])
def test_a_scald_that_happened_to_a_person_still_gets_the_burns_steps(said):
    assert "burn" in first_aid_floor.kinds(said)
