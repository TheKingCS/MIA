"""The camping sweep: everyday camping and hiking questions answered in code.

What it is: the tests for the camping sweep (2026-12-13), in which 36 of 40 everyday camping and hiking questions
went to the model.
What it does: checks each of those questions now has a route to woods_rule and the answer recorded (woods_rules'
`CAMP`, and older rows for staying warm in winter, ticks and a trip plan), that heat stroke sends the person to
their emergency number, that poison ivy is never burned, and that a question outside the list still goes to the
model.
How: `_own_tool_for` picks the tool and `woods_rules.woods_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import woods_rules
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I pick a campsite?': 'Picking a campsite: flat, high-',
    'how do I set up a tent?': 'Setting up a tent: practice onc',
    'how do I stay warm camping in the cold?': 'Staying warm sleeping out in wi',
    'what should I bring camping?': 'Camping checklist: tent, stakes',
    'how do I keep food safe from bears?': 'Food and bears: cook and store ',
    'what should I pack for a day hike?': "A day hike's pack: water (about",
    'how do I prevent blisters when hiking?': 'Preventing blisters: boots that',
    'how do I choose hiking boots?': 'Choosing hiking boots: try them',
    'how do I break in hiking boots?': 'Breaking in hiking boots: wear ',
    'how much water should I bring on a hike?': 'Water for a hike: about half a ',
    'how do I pack a backpack?': 'Packing a backpack: the sleepin',
    'how heavy should my backpack be?': 'How heavy a backpack: about 20%',
    'what sleeping bag rating do I need?': 'A sleeping bag\'s rating: the "c',
    'how do I stay dry camping in the rain?': 'Camping in the rain: pitch on h',
    'how do I keep mosquitoes away while camping?': 'Keeping mosquitoes away: repell',
    'how do I go to the bathroom in the woods?': 'Going to the bathroom in the wo',
    'what is leave no trace?': 'Leave No Trace, seven principle',
    'how do I cook while camping?': 'Cooking while camping: a camp s',
    'how do I clean dishes while camping?': 'Washing dishes camping: scrape ',
    'how do I choose a sleeping pad?': 'Choosing a sleeping pad: by its',
    'how do I keep my phone charged while camping?': 'Keeping a phone charged camping',
    'how do I avoid ticks when hiking?': 'Keeping ticks off: permethrin o',
    'how do I avoid poison ivy?': 'Avoiding poison ivy: "leaves of',
    'how do I hike uphill without getting tired?': 'Hiking uphill without wearing o',
    'how do I use trekking poles?': 'Using trekking poles: adjust th',
    'how do I plan a backpacking trip?': 'Planning a backpacking trip: pi',
    'how do I store a tent?': 'Storing a tent: completely dry ',
    'how do I clean a tent?': 'Cleaning a tent: shake out the ',
    'how do I keep my feet dry hiking?': 'Keeping feet dry hiking: waterp',
    'what is car camping?': 'Car camping: camping at a site ',
    'how do I camp with a dog?': 'Camping with a dog: check that ',
    'what are the ten essentials?': 'The ten essentials: navigation ',
    'how do I tell someone my hiking plan?': 'A trip plan: leave it with some',
    'how do I stay cool hiking in the heat?': 'Hiking in the heat: start at da',
    'how long does it take to hike a mile?': 'How long a mile takes hiking: a',
    'how do I find a good hiking trail?': 'Finding a hiking trail: AllTrai',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_camping_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("woods_rule", True)
    assert woods_rules.woods_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_hiking_in_the_heat_names_heat_stroke_and_the_emergency_number():
    """Heat stroke can kill, so the heat answer says to call the person's emergency number, never a fixed one."""
    answer = woods_rules.woods_rule(SimpleNamespace(), "how do I stay cool hiking in the heat?")
    assert "heat stroke: call your emergency number" in answer
    assert "911" not in answer


def test_poison_ivy_is_never_burned():
    """Burning poison ivy harms the lungs, so the answer says never to."""
    assert "Never burn it" in woods_rules.woods_rule(SimpleNamespace(), "how do I avoid poison ivy?")


def test_a_camping_question_outside_the_list_still_goes_to_the_model():
    """A camping question the sweep didn't cover, like a gear brand, gets no route."""
    assert _own_tool_for(SimpleNamespace(), "which brand of tent is best for a family of five?") is None
