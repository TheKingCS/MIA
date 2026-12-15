"""The seventy-second mixed day sweep: clothes, boots and mending said as they are.

What it is: the tests for a seventy-second mixed sweep (2026-12-15), in which 22 of 30 clothing, boot and mending
troubles said as statements ("the seam is coming apart", "the work boots smell", "the snap came off") went to the
model, eleven of them with an answer MIA already had (a button, a hole in jeans, a split zipper, a grease stain, worn
gloves, torn coveralls, a waistband's elastic, a pocket hole, a backpack strap, a torn tent) and six more once
widened (a zipper off its track, a sweater or sock with a hole, a hem come down, a messy bobbin thread, a sole coming
off a boot).
What it does: checks that each trouble has a route and its answer (new MEND_TWO rows in core/craft_rules.py for a
seam coming apart, smelly boots, wool felting, a snap come off, a patch peeling and a broken shoelace); that a zipper
off its track no longer gets the barn door answer, nor a train; and that nearby everyday sentences aren't routed or
answered.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, house_fixes, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "house_fix": lambda said: house_fixes.house_fix(None, said),
}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the zipper came off the track': ('craft_rule', 'A zipper: stuck, rub graphite '),
    'the button fell off': ('craft_rule', 'Sewing on a button: double thr'),
    'the jeans have a hole in the knee': ('craft_rule', 'Patching clothes: trim loose t'),
    'the seam is coming apart': ('craft_rule', 'A seam coming apart: turn the '),
    'the sweater has a hole': ('craft_rule', 'Darning a sock or sweater: woo'),
    'the hem came down': ('craft_rule', 'Hemming pants: put them on wit'),
    'the work boots smell': ('craft_rule', 'Smelly boots: they need to dry'),
    'the bobbin thread is a mess': ('craft_rule', 'Thread bunching underneath (a '),
    'the jacket zipper split': ('craft_rule', 'A zipper: stuck, rub graphite '),
    'the shirt has a grease stain': ('house_fix', 'Grease or oil out of clothes: '),
    'the socks have holes in the heels': ('craft_rule', 'Darning a sock or sweater: woo'),
    'the gloves are worn through': ('craft_rule', 'Work gloves worn through: leat'),
    'the coveralls are torn': ('craft_rule', 'Patching clothes: trim loose t'),
    'the wool socks are felting': ('craft_rule', 'Wool felting: heat, agitation '),
    'the elastic is shot in the waistband': ('craft_rule', 'Worn-out elastic in a waistban'),
    'the pocket has a hole': ('craft_rule', 'A hole in a pocket: turn it in'),
    'the snap came off': ('craft_rule', 'A snap that came off: sew-on s'),
    'the patch is peeling off': ('craft_rule', 'A patch peeling off: iron-on p'),
    'the shoelace broke': ('craft_rule', 'A broken shoelace: tie the two'),
    'the sole is coming off my boot': ('craft_rule', 'Repairing boots: a sole coming'),
    'the backpack strap ripped': ('craft_rule', 'Fixing a torn backpack strap: '),
    'the tent has a tear': ('craft_rule', 'Fixing a hole in a tent: clean'),
}

# everyday sentences near the new routes, none a mending trouble
NEARBY = [
    'the zipper is new',
    'the sweater is warm',
    'the boots are by the door',
    'the socks are in the drawer',
    'the snap peas are ready',
    'the train came off the track',
    'the patch of grass is dead',
    'the seam of coal is deep',
    'the sole fish is in the fridge',
    'the hem is pretty',
    'the button on the remote is stuck',
    'the gloves are in the truck',
    'the shoelaces are untied',
    'the tent is up',
    'the pocket knife is sharp',
    'the elastic is new',
    'the conversation came off the track',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_clothing_or_mending_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_mending_trouble_are_neither_routed_nor_answered(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}
    assert not craft_rules.craft_rule(None, said)


@pytest.mark.parametrize("said", ["the zipper came off the track", "the train came off the track"])
def test_something_off_its_track_that_is_not_a_door_gets_no_barn_door_answer(said):
    assert not shop_facts.shop_rule(said)


def test_no_seventy_second_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
