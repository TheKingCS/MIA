"""A grilling sweep (2026-12-13): forty everyday grilling and outdoor cooking questions through whole turns; thirty-four had gone to the model and medium-rare steak got the raw-meat warning.

What it does: checks each now reaches its own answer in core/kitchen_making.py's `GRILL` (charcoal, two zones, vents,
grates, propane, steak, burgers, chicken, chops, fish, vegetables, corn, marks, flipping, resting, the reverse sear,
smoke on gas, pizza, kebabs, sticking, flare-ups, ribs, sauce, rub, marinating, storing charcoal, never in a garage)
or its older chimney starter and Dutch oven rows, and cast iron in core/house_fixes.py; that "medium rare" is a
doneness in core/kitchen_sums.safe_temp while rare chicken and tartare keep the raw answer; that compost, a truck's
grill and a leather rub stay out.
How: `_own_tool_for` for the route, `making_food`, `house_fix` or `safe_temp` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.kitchen_sums import safe_temp  # noqa: E402

ROUTED = {
    'how do I light a charcoal grill?': 'Lighting a charcoal grill: a ch',
    'how do I use a chimney starter?': 'A charcoal chimney starter: fil',
    'how long should I let charcoal burn before cooking?': 'Charcoal is ready when the coal',
    'how do I set up two zone grilling?': 'Two-zone grilling: coals banked',
    'how do I control the temperature on a charcoal grill?': 'Controlling a charcoal grill: t',
    'how do I clean a grill grate?': 'Cleaning a grill grate: heat it',
    'how do I season a new grill?': 'Seasoning a new grill: wash the',
    'how do I know when my propane tank is empty?': 'How much propane is left: pour ',
    'how do I hook up a propane tank to my grill?': 'Hooking up a propane tank: all ',
    "why won't my gas grill light?": "A gas grill that won't light: l",
    'how do I grill a steak?': 'Grilling a steak: out of the fr',
    'how long do I grill burgers?': 'Grilling burgers: 80/20 beef, p',
    'how do I grill chicken without drying it out?': 'Grilling chicken without drying',
    'how do I grill pork chops?': 'Grilling pork chops: 1 to 1.5 i',
    'how do I grill fish without it sticking?': 'Grilling fish without sticking:',
    'how do I grill vegetables?': 'Grilling vegetables: cut into t',
    'how do I grill corn on the cob?': 'Grilling corn on the cob: huske',
    'how do I make grill marks?': 'Grill marks: a very hot, clean,',
    'when should I flip a burger?': 'When to flip: when the food rel',
    'how long should I rest meat after grilling?': 'Resting meat: steaks, chops and',
    'how do I reverse sear a steak?': 'Reverse searing a thick steak (',
    'how do I use wood chips on a gas grill?': 'Wood chips on a gas grill: a sm',
    'how many coals do I need for a dutch oven?': 'A Dutch oven over coals: for ba',
    'how do I grill pizza?': 'Grilling pizza: a thin, stretch',
    'how do I make kebabs?': 'Kebabs: meat in even 1 to 1.5 i',
    'how do I keep food from sticking to the grill?': 'Keeping food from sticking: a c',
    'how do I deal with grill flare ups?': 'Grill flare-ups: move the food ',
    'how do I cook ribs on a gas grill?': 'Ribs on a gas grill: pull off t',
    'how do I make barbecue sauce?': 'Barbecue sauce: simmer 1 cup ke',
    'how do I make a dry rub?': 'A dry rub: 2 parts brown sugar,',
    'how long should I marinate chicken?': 'How long to marinate: chicken 2',
    'how do I store charcoal?': 'Storing charcoal: dry, in its b',
    'is it safe to grill in the garage?': 'Never grill in a garage, a tent',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_grilling_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert (making_food(None, question) or "").startswith(ROUTED[question])


def test_cast_iron_after_camping_is_the_house_answer():
    question = "how do I clean a cast iron skillet after camping?"
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert house_fix(None, question).startswith("Cast iron")


def test_medium_rare_is_a_doneness_and_raw_stays_raw():
    assert safe_temp(None, "what temperature is medium rare steak?").startswith("Steak doneness")
    assert "130 to 135" in safe_temp(None, "what temperature is medium rare steak?")
    assert safe_temp(None, "is rare chicken safe?").startswith("Eaten raw")
    assert safe_temp(None, "can I eat steak tartare?").startswith("Eaten raw")


def test_compost_a_trucks_grill_and_a_leather_rub_stay_out():
    for question in ("when should I flip my compost?", "how do I clean the grill on my truck?",
                     "how do I make a rub for leather?"):
        assert making_food(None, question) is None, question


def test_a_garage_is_never_a_place_to_grill():
    assert "carbon monoxide" in making_food(None, "is it safe to grill in the garage?")
