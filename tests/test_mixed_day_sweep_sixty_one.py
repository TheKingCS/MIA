"""The sixty-first mixed day sweep: ATV, trailer and implement troubles said as they are.

What it is: the tests for a sixty-first mixed sweep (2026-12-15), in which 26 of 30 ATV, trailer and tractor implement
troubles said as statements ("the UTV belt is slipping", "the baler is missing knots", "the loader bucket is leaking
down") went to the model, eight of them with an answer equipment_rules or truck_facts already had.
What it does: checks that each trouble has a route and its answer (new SPRING_GEAR rows in core/equipment_rules.py
for an ATV bogging down, a UTV belt, a winch, trailer brakes and a trailer jack, a brush hog vibrating, wrapped tiller
tines, a box blade, a hay rake, a baler's knots, a disc harrow, a spreader, a sprayer, a plow, a 3-point that won't
lift, a loader leaking down, a grease gun and a stump grinder's teeth; older rows widened for a burst hydraulic hose,
a chipper or snowblower clogging, and hot trailer bearings); that trailer brakes no longer get the answer for a
car's brakes failing; and that nearby everyday sentences aren't routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import equipment_rules, truck_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"equipment_rule": lambda w: equipment_rules.equipment_rule(None, w), "truck_rule": truck_facts.truck_rule}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the four wheeler is bogging down': ('equipment_rule', 'An ATV bogging down: most ofte'),
    'the UTV belt is slipping': ('equipment_rule', 'A slipping UTV belt: look at i'),
    'the side by side is overheating': ('truck_rule', 'Overheating: pull over safely '),
    "the ATV winch won't pull": ('equipment_rule', "A winch that won't pull: check"),
    'the trailer tire keeps going flat': ('truck_rule', 'A tire that keeps losing air: '),
    'the trailer bearings are hot': ('truck_rule', 'A wheel bearing running hot: w'),
    "the trailer brakes aren't working": ('equipment_rule', 'Trailer brakes not working: ch'),
    'the trailer jack is stuck': ('equipment_rule', 'A stuck trailer jack: take the'),
    'the brush hog is vibrating': ('equipment_rule', 'A brush hog vibrating: stop, P'),
    'the bush hog shear bolt broke': ('equipment_rule', 'A PTO shear pin is the driveli'),
    'the tiller tines are wrapped with grass': ('equipment_rule', 'Tiller tines wrapped with gras'),
    'the box blade is digging in': ('equipment_rule', 'A box blade digging in: adjust'),
    "the hay rake won't turn": ('equipment_rule', "A hay rake that won't turn: on"),
    'the baler is missing knots': ('equipment_rule', 'A baler missing knots: twine f'),
    'the disc harrow is clogging': ('equipment_rule', 'A disc harrow clogging: trash '),
    'the spreader is clumping': ('equipment_rule', 'A spreader clumping or spreadi'),
    'the sprayer is dripping': ('equipment_rule', 'A sprayer dripping: a worn or '),
    'the plow is skipping out of the ground': ('equipment_rule', 'A plow skipping out of the gro'),
    "the three point hitch won't lift": ('equipment_rule', "A three-point hitch that won't"),
    'the loader bucket is leaking down': ('equipment_rule', 'A loader bucket leaking down: '),
    "the grease gun won't pump": ('equipment_rule', "A grease gun that won't pump: "),
    'the hydraulic hose burst': ('equipment_rule', 'A hydraulic leak: never feel f'),
    'the tractor tire is leaking fluid': ('equipment_rule', 'A flat tractor tire: rear tire'),
    'the snowblower attachment is clogging': ('equipment_rule', 'Before clearing any jam: PTO o'),
    'the wood chipper is jammed': ('equipment_rule', 'Before clearing any jam: PTO o'),
    'the stump grinder teeth are dull': ('equipment_rule', 'Dull stump grinder teeth: carb'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the ATV is in the shed',
    'the UTV is new',
    'the winch is mounted',
    'the trailer is hitched',
    'the trailer brakes are new',
    'the brush hog is on the tractor',
    'the tiller is in the garden',
    'the box blade is on',
    'the hay rake is in the barn',
    'the baler is ready',
    'the sprayer is full',
    'the plow is sharp',
    'the loader is up',
    'the grease gun is full',
    'the chipper is running',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_atv_trailer_or_implement_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_implement_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_trailer_brakes_get_the_trailer_answer_not_a_cars_failing_brakes():
    assert equipment_rules.equipment_rule(None, "the trailer brakes aren't working").startswith("Trailer brakes")


def test_no_sixty_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
