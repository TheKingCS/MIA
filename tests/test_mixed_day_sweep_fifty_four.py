"""The fifty-fourth mixed day sweep: camping and outdoor troubles said as they are.

What it is: the tests for a fifty-fourth mixed sweep (2026-12-15), in which 26 of 30 camping and outdoor troubles said
as statements ("the campfire won't stay lit", "the canoe tipped over", "the air mattress keeps deflating") went to the
model, seven of them with an answer woods_rules, craft_rules, offgrid_rules or fix_rules already had.
What it does: checks that each trouble has a route and its answer (new CAMP rows in core/woods_rules.py for a
campfire, a cold sleeping bag, a camp stove, a lantern mantle, a backpack's fit, a washed-out trail, a leaking or
tipped kayak or canoe, a hammock, an air mattress, a headlamp, a compass, a wet map, animals in the food, a tarp,
tent stakes, wet matches, trekking poles and a smelly water bottle; fix_rules' tick row and craft_rules' tent row
widened); that a tipped canoe's answer warns of cold water; that a camp stove is never lit in a tent; and that nearby
everyday sentences (the tent is set up, the matches are dry) aren't routed. "The bear got into the food" meets
first_aid_floor's animal attack answer, a question for Zac, and a stolen trail camera stays the model's.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, fix_rules, offgrid_rules, woods_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"woods_rule": lambda w: woods_rules.woods_rule(None, w), "craft_rule": lambda w: craft_rules.craft_rule(None, w),
         "offgrid_rule": lambda w: offgrid_rules.offgrid_rule(None, w), "fix_rule": lambda w: fix_rules.fix_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the campfire won't stay lit": ('woods_rule', "A campfire that won't stay lit"),
    'the tent is leaking': ('craft_rule', 'Repairing a tent: a small hole'),
    'the tent zipper is stuck': ('craft_rule', 'A zipper: stuck, rub graphite '),
    'the sleeping bag is too cold': ('woods_rule', 'A cold night in a sleeping bag'),
    "the camp stove won't light": ('woods_rule', "A camp stove that won't light:"),
    'the lantern mantle broke': ('woods_rule', "A broken lantern mantle won't "),
    'the cooler ice melted': ('offgrid_rule', 'Keeping a cooler cold longer: '),
    'the boots are giving me blisters': ('woods_rule', 'Preventing blisters: boots tha'),
    'the backpack hurts my shoulders': ('woods_rule', 'A backpack that hurts your sho'),
    'the trail is washed out': ('woods_rule', "A washed-out trail: don't cros"),
    'the kayak is leaking': ('woods_rule', 'A leaking kayak or canoe: find'),
    'the canoe tipped over': ('woods_rule', 'A canoe or kayak that tipped o'),
    'the hammock keeps sagging': ('woods_rule', 'A sagging hammock: hang it wit'),
    'the air mattress keeps deflating': ('woods_rule', 'An air mattress deflating: new'),
    'the headlamp died': ('woods_rule', 'A headlamp that died: fresh ba'),
    'the compass is off': ('woods_rule', 'A compass that seems off: hold'),
    'the map got wet': ('woods_rule', 'A map that got wet: lay it fla'),
    'there are ticks on my legs': ('fix_rule', 'Taking a tick off: fine-tipped'),
    'the raccoons got into the cooler': ('woods_rule', 'Animals got into the camp food'),
    'the tarp keeps flapping': ('woods_rule', 'A tarp that keeps flapping: pu'),
    "the tent stakes won't go in": ('woods_rule', "Tent stakes that won't go in: "),
    'the rain fly is torn': ('craft_rule', 'Repairing a tent: a small hole'),
    'the matches got wet': ('woods_rule', 'Wet matches: dry them by rubbi'),
    "the hiking poles won't lock": ('woods_rule', "Trekking poles that won't lock"),
    'the water bottle smells': ('woods_rule', 'A water bottle that smells: wa'),
}

# everyday sentences near the new routes, none a trouble
NEARBY = [
    'the campfire is going great',
    'the tent is set up',
    'the sleeping bag is warm',
    'the camp stove is packed',
    'the lantern is bright',
    'the boots are new',
    'the backpack is packed',
    'the trail is beautiful',
    'the kayak is on the truck',
    'the canoe is in the water',
    'the hammock is comfy',
    'the air mattress is inflated',
    'the headlamp is in my bag',
    'the compass is in the pack',
    'the map is in the car',
    'the raccoons were cute',
    'the tarp is up',
    'the tent stakes are in the bag',
    'the matches are dry',
    'the hiking poles are new',
    'the water bottle is full',
    'there are ticks in the woods',
    'the rain fly is on',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_camping_or_outdoor_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_camping_or_outdoor_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_tipped_canoe_answer_warns_of_cold_water():
    answer = woods_rules.woods_rule(None, "the canoe tipped over")
    assert "Cold water" in answer and "hypothermia" in answer


def test_a_camp_stove_is_never_lit_in_a_tent():
    assert "never in a tent" in woods_rules.woods_rule(None, "the camp stove won't light")


def test_a_stolen_trail_camera_stays_the_models():
    assert _own_tool_for(SimpleNamespace(), "the trail camera got stolen") is None


def test_no_fifty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
