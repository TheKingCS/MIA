"""A cold storage sweep (2026-12-12): forty questions on keeping food cold and stored without power through whole turns; twenty-one had gone to the model and three got a course's drying page.

What it does: checks each now reaches its own answer in core/offgrid_rules.py (`COLD`, checked first: an ice house,
harvesting pond ice, a pot-in-pot cooler, a cooler kept cold, dry ice, snow, a springhouse's temperature, a root
cellar's vents, mice and keepers, cabbage and onions over winter, eggs, butter and cheese without a fridge, camping
without ice and a basement's corner); that a root cellar's vents, mice and onions no longer get the gardening
course's drying page (core/lesson_answer); that "should I throw out food after a power outage?" gets the outage
plan's 40 F and 2 hour rule; that apples beside potatoes reach land_rules' row; that the safety rides on the answers
(ice thickness, dry ice's gas, the 40 F rule); and that a hole in the ice for fish and a swamp cooler stay out of it.
How: `_own_tool_for` for the route, `offgrid_rule`, `outage_plan.reply` and `lesson_answer.find` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.offgrid_rules import offgrid_rule  # noqa: E402

COLD = {
    'how do I build an ice house?': 'An ice house keeps ice from wi',
    'how long does ice last in an ice house?': 'An ice house keeps ice from wi',
    'how do I harvest ice from a pond?': 'Harvesting pond ice: cut when ',
    'how thick should pond ice be to cut?': 'Harvesting pond ice: cut when ',
    'what is a zeer pot?': 'A pot-in-pot (zeer) cooler: on',
    'how do I make a clay pot refrigerator?': 'A pot-in-pot (zeer) cooler: on',
    'how do I keep a cooler cold longer?': 'Keeping a cooler cold longer: ',
    'how much dry ice do I need for a freezer?': 'Dry ice for a freezer: about 2',
    'can I use snow to keep food cold?': 'Snow keeps food cold outside i',
    'how cold is a springhouse?': 'A springhouse stays about as c',
    'which vegetables can I store in a root cellar?': 'Root cellar keepers: cold and ',
    'how do I store cabbage over winter?': 'Storing cabbage over winter: l',
    'how do I keep eggs without refrigeration?': 'Eggs without refrigeration: on',
    'how do I store butter without a fridge?': 'Butter without a fridge: salte',
    'how long does cheese keep without refrigeration?': 'Cheese without a fridge: hard,',
    'what is a pot in pot cooler?': 'A pot-in-pot (zeer) cooler: on',
    'how do I make an evaporative cooler for food?': 'A pot-in-pot (zeer) cooler: on',
    'how do I keep food cool when camping without ice?': 'Food cool when camping without',
    'how do I store garden produce in a basement?': 'Storing produce in a basement:',
    'how do I vent a root cellar?': 'Venting a root cellar: two pip',
    'how do I keep mice out of my root cellar?': 'Mice out of a root cellar: 1/4',
    'how do I store onions over winter?': 'Storing onions over winter: cu',
}


@pytest.mark.parametrize("question", sorted(COLD))
def test_each_cold_storage_question_reaches_its_own_answer(question):
    """Routed to offgrid_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("offgrid_rule", True)
    assert offgrid_rule(SimpleNamespace(), question).startswith(COLD[question])


@pytest.mark.parametrize("question", ["how do I vent a root cellar?", "how do I keep mice out of my root cellar?",
                                      "how do I store onions over winter?"])
def test_the_drying_lesson_no_longer_takes_a_root_cellars_vents_mice_or_onions(question):
    """Before this sweep the gardening course's drying page answered these with herbs and jerky."""
    from core import lesson_answer

    assert lesson_answer.find(question) is None


def test_throwing_out_food_after_an_outage_gets_the_two_hour_rule():
    """The outage plan's AFTER: fridge food above 40 F for more than 2 hours goes."""
    from core import outage_plan

    answer = outage_plan.reply(SimpleNamespace(), "should I throw out food after a power outage?")
    assert "more than 2 hours goes" in answer


def test_apples_beside_potatoes_reach_the_land_rules_row():
    """Land_rules already said to keep them apart; only the route was missing."""
    assert _own_tool_for(SimpleNamespace(), "can I store apples and potatoes together?") == ("land_rule", True)


@pytest.mark.parametrize("question,safety", [("how do I harvest ice from a pond?", "never alone"),
                                             ("how do I build an ice house?", "4 in of clear"),
                                             ("how much dry ice do I need for a freezer?", "suffocate"),
                                             ("what is a zeer pot?", "never taste"),
                                             ("how do I keep a cooler cold longer?", "more than 2 hours")])
def test_the_safety_rides_on_the_answers(question, safety):
    """Ice, dry ice's gas and the 40 F rule are said with the answers that need them."""
    assert safety in offgrid_rule(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["should I cut a hole in the ice for my fish?",
                                      "how do I keep my swamp cooler from smelling?"])
def test_a_fish_hole_or_a_swamp_cooler_never_gets_the_cold_storage_rows(question):
    """The ice harvest needs ice blocks, not a hole for fish; the cooler row skips swamp and evaporative coolers."""
    answer = offgrid_rule(SimpleNamespace(), question) or ""
    assert "Harvesting pond ice" not in answer and "Keeping a cooler cold" not in answer
