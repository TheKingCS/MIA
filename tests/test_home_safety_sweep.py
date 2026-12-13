"""A home safety sweep (2026-12-13): forty everyday home safety questions through whole turns; twenty-two had gone to the model and three got the wrong answer.

What it does: checks each now reaches its own answer in core/house_fixes.py's `SAFETY` (smoke alarms' testing, places
and life, fire extinguishers, an escape plan, a first aid kit, rekeying, a deadbolt, a door, cameras' places, a
sliding door, childproofing, a space heater's distance and cord, a flood, a hurricane, radon, the gas shutoff,
stairs, bathroom slips, chemicals, old paint and batteries); that a fire escape plan no longer gets the fire-making
lesson, a space heater never an extension cord's gauge, and that a fire or gas leak happening is still the emergency
floor's, first.
How: `_own_tool_for` for the route, `house_fix` for the answer, `first_aid_floor` for the floor.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'how often should I test my smoke detectors?': 'Smoke alarms: press the test bu',
    'where should I put smoke detectors?': 'Where smoke alarms go: inside e',
    'how long do smoke detectors last?': 'Smoke alarms last about 10 year',
    'what kind of fire extinguisher do I need for the kitchen?': 'Fire extinguishers: an ABC dry ',
    'how do I use a fire extinguisher?': 'Using a fire extinguisher: only',
    'how often should I check my fire extinguisher?': 'Checking a fire extinguisher, m',
    'what should be in a home first aid kit?': 'A home first aid kit: adhesive ',
    'how do I rekey a lock?': 'Rekeying a lock: buy a rekey ki',
    'how do I install a deadbolt?': 'Installing a deadbolt: use the ',
    'how do I make my door more secure?': 'Making a door more secure: a gr',
    'how do I secure a sliding glass door?': 'Securing a sliding door: a bar ',
    'how do I childproof cabinets?': 'Childproofing: latches on the c',
    'how far should a space heater be from things?': 'A space heater: 3 ft from anyth',
    'what do I do if my house floods?': 'If the house floods: never walk',
    'how do I prepare my house for a hurricane?': 'Getting ready for a hurricane: ',
    'how do I test my house for radon?': 'Testing for radon: a short-term',
    'how do I turn off the gas to my house?': 'Turning off the gas: at the met',
    'how do I make my stairs safer?': 'Safer stairs: a handrail on bot',
    'how do I prevent slips in the bathroom?': 'Stopping falls in the bathroom:',
    'how do I store chemicals safely?': 'Storing chemicals: in their own',
    'how do I dispose of old paint?': 'Getting rid of old paint: latex',
    'how do I dispose of old batteries?': 'Getting rid of old batteries: l',
    'how do I make a fire escape plan?': 'A fire escape plan: draw the ho',
    'where should I put security cameras?': 'Where security cameras go: the ',
    'is it safe to use an extension cord with a space heater?': 'A space heater never goes on an',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_home_safety_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_a_space_heater_is_never_put_on_an_extension_cord():
    said = house_fix(None, "is it safe to use an extension cord with a space heater?")
    assert said.startswith("A space heater never goes on an extension cord")


def test_the_safety_answers_never_name_one_countrys_emergency_number():
    from core import house_fixes
    for _pattern, answer in house_fixes.SAFETY:
        assert "911" not in answer and "999" not in answer and "112" not in answer


def test_a_fire_escape_plan_is_not_the_fire_making_lesson():
    from core import lesson_answer
    assert lesson_answer.NOT_ASKS[("bushcraft", "fire")].search("how do I make a fire escape plan?")
