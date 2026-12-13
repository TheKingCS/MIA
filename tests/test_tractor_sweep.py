"""The tractor sweep: everyday tractor questions answered in code.

What it is: the tests for a tractor sweep (2026-12-13), in which 29 of 40 everyday tractor questions went to the
model.
What it does: checks each of those questions now has a route to equipment_rule and the answer recorded
(equipment_rules' `TRACTORS`, checked last, the hook-up row ahead of what a three-point hitch is, and the size and
box blade rows), that rollover answers keep the ROPS and seatbelt together, that hitching goes to the drawbar only,
and that a three-point hitch asked about is still described.
How: `_own_tool_for` picks the tool and `equipment_rules.equipment_rule` is called with the question; nothing touches
the model.
"""

from types import SimpleNamespace

import pytest

from core import equipment_rules
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what horsepower tractor do I need for a homestead?': 'A tractor by the land and the j',
    'how do I hook up a three point hitch?': 'Hooking up to a three-point hit',
    'what is a category 1 hitch?': 'Three-point hitch categories, b',
    "what's the difference between 2wd and 4wd tractors?": '2WD or 4WD in a tractor: four-w',
    'do I need a front loader?': 'A front loader: on a homestead,',
    'what implements should I get first?': 'First tractor implements: a rot',
    'what is a box blade used for?': 'A box blade is a three-sided st',
    "what's a rotary cutter?": 'A rotary cutter (often called a',
    'how do I use a box blade to level a driveway?': 'Using a box blade: set the blad',
    'what is a tiller vs a disc?': 'A tiller or a disc: a PTO tille',
    'how do I keep my tractor from tipping over?': 'Keeping a tractor from rolling ',
    "what's a ROPS?": 'ROPS is the rollover protective',
    'should I wear a seatbelt on a tractor?': 'A seatbelt on a tractor: yes, w',
    'how do I mow a steep hill with a tractor?': 'Mowing a hill with a tractor: g',
    'what is hydrostatic transmission?': 'A hydrostatic transmission (hyd',
    'how do I store a tractor for winter?': 'Storing a tractor for winter: c',
    "what's a good used tractor brand?": "A used tractor's brand: Kubota,",
    'what tire pressure for tractor tires?': 'Tractor tire pressure: go by th',
    'should I fill my tractor tires with ballast?': 'Liquid ballast in tractor tires',
    'what is a ballast box?': 'A ballast box is a box on the 3',
    'can I plow snow with a tractor?': 'Snow with a tractor: yes: a rea',
    "what's a post hole digger attachment?": 'A post hole digger is a PTO-dri',
    'how deep should I plow?': 'Plowing depth: about 6 to 8 in ',
    'what is a subsoiler?': 'A subsoiler (ripper) is a singl',
    'how do I hitch a trailer to a tractor?': 'Hitching a trailer to a tractor',
    'how fast does a tractor go?': "A tractor's speed: most compact",
    'do I need a license to drive a tractor on the road?': 'Driving a tractor on the road: ',
    'what is a slow moving vehicle sign?': 'A slow-moving vehicle sign is t',
    'how do I change the hydraulic filter?': "Changing a tractor's hydraulic ",
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_tractor_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("equipment_rule", True)
    assert equipment_rules.equipment_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I keep my tractor from tipping over?",
                                      "should I wear a seatbelt on a tractor?"])
def test_rollover_answers_keep_the_rops_and_seatbelt_together(question):
    """The bar protects only a belted driver, so both answers name both."""
    answer = equipment_rules.equipment_rule(SimpleNamespace(), question)
    assert "ROPS" in answer and ("seatbelt" in answer or "belt" in answer)


def test_a_trailer_hitches_to_the_drawbar_only():
    """Hitching high flips a tractor backward, so the answer names the drawbar and warns off the top link."""
    answer = equipment_rules.equipment_rule(SimpleNamespace(), "how do I hitch a trailer to a tractor?")
    assert "drawbar only" in answer and "top link" in answer


def test_a_three_point_hitch_asked_about_is_still_described():
    """The hook-up row needs hooking up, so "what is a three point hitch?" keeps its description."""
    assert equipment_rules.equipment_rule(SimpleNamespace(), "what is a three point hitch?").startswith(
        "A three-point hitch is the tractor")
