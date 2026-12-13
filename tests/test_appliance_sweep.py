"""An appliance sweep (2026-12-13): forty everyday questions on kitchen and laundry appliances through whole turns; twenty-four had gone to the model.

What it does: checks each now reaches its own answer in core/house_fixes.py's `APPLIANCES` (a dishwasher that won't
drain, dirty dishes, its filter, a white film; a washer that won't spin, smells, shakes, repair or replace; a slow
or squeaking dryer and its belt; a frosting freezer and defrosting, fridge coils, a leak, the water filter, the ice
maker; an oven, a gas burner, a microwave, a range hood filter, a dehumidifier, how long appliances last); that a
hair dryer, a camper's fridge and a roof keep out of them; that gas and a microwave's capacitor are said first.
How: `_own_tool_for` for the route, `house_fix` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.house_fixes import house_fix  # noqa: E402

ROUTED = {
    'why is my dishwasher not draining?': "A dishwasher that won't drain: ",
    'why are my dishes still dirty after the dishwasher?': 'A dishwasher leaving dishes dir',
    'how do I clean my dishwasher filter?': 'Cleaning a dishwasher filter, o',
    'why is my washing machine not spinning?': "A washer that won't spin: most ",
    'why does my washer smell?': 'A smelly washer (front-loaders ',
    'why is my washing machine shaking?': 'A washer shaking or walking: on',
    'why is my dryer taking so long?': 'A dryer taking too long: almost',
    'why is my freezer frosting up?': 'A freezer frosting up: the door',
    'how do I clean refrigerator coils?': 'Cleaning fridge coils, once or ',
    'why is my fridge leaking water?': 'A fridge leaking water: inside ',
    'how do I change my fridge water filter?': 'Changing a fridge water filter,',
    'why is my ice maker not working?': 'An ice maker not working: the a',
    'why is my oven not heating?': 'An oven not heating: electric, ',
    "why won't my gas burner light?": "A gas burner that won't light: ",
    'why is my microwave not heating?': "A microwave that runs but won't",
    'why does my dehumidifier keep stopping?': 'A dehumidifier that keeps stopp',
    'how long do appliances last?': 'How long appliances usually las',
    'should I repair or replace my washer?': 'Repair or replace: a rule of th',
    'how do I level my washing machine?': 'A washer shaking or walking: on',
    'how do I replace a dryer belt?': 'Replacing a dryer belt: unplug ',
    'why does my dryer squeak?': 'A squeaking dryer: unplug it. U',
    'how do I defrost my freezer?': 'A freezer frosting up: the door',
    'how do I clean my range hood filter?': 'Cleaning a range hood filter, m',
    'why does my dishwasher leave white residue?': 'White film from a dishwasher: u',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_appliance_question_gets_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert (house_fix(None, question) or "").startswith(ROUTED[question])


def test_a_hair_dryer_a_camper_fridge_and_a_roof_are_not_the_appliances():
    for question in ("why is my hair dryer taking so long?", "why does my camper fridge leak water?",
                     "should I repair or replace my roof?"):
        said = house_fix(None, question) or ""
        assert not said.startswith(("A dryer taking", "A fridge leaking", "Repair or replace")), question


def test_gas_and_the_microwaves_capacitor_are_said_first():
    burner = house_fix(None, "why won't my gas burner light?")
    assert burner.index("smell gas") < burner.index("clean")
    assert "never open its case" in house_fix(None, "why is my microwave not heating?")
