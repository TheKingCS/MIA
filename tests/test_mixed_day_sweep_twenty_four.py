"""The twenty-fourth mixed day sweep: 30 yard troubles said as they are, each to its answer.

What it is: the tests for a twenty-fourth mixed sweep (2026-12-14), in which 24 of 30 yard and outdoor-tool troubles
said as statements ("the lawn has brown patches", "the deck boards are cupping", "the pressure washer has no
pressure") went to the model, most with an answer that only a question reached.
What it does: checks each has a route and its answer: new rows in core/land_rules.py (a sprinkler that doesn't
reach, grass under a tree, bare spots in a hedge, a tree leaning toward the house, sinking pavers, ants in the
driveway cracks), core/equipment_rules.py (trimmer line breaking, uncut strips, a pressure washer with no pressure)
and core/house_fixes.py (cupping deck boards, moss on the roof); clover, a dull mower blade and moles widened to hear
the statement; that everyday yard sentences aren't routed; and that a smoking mower gets the calm "shut it off and
check" answer (DEC-0314, 2026-12-16: it had kept the fire floor), while flames said beside it still get the floor.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import (equipment_rules, first_aid_floor, fix_rules, garden_trouble, house_fixes, land_rules,  # noqa: E402
                  shop_facts)
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"land_rule": lambda w: land_rules.land_rule(None, w),
         "equipment_rule": lambda w: equipment_rules.equipment_rule(None, w),
         "house_fix": lambda w: house_fixes.house_fix(None, w),
         "garden_trouble": garden_trouble.trouble,
         "shop_rule": shop_facts.shop_rule,
         "fix_rule": lambda w: fix_rules.fix_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the lawn has brown patches': ('land_rule', 'A lawn turning yellow or brown'),
    "the mower won't start": ('fix_rule', "A small engine that won't star"),
    'the grass is full of clover': ('land_rule', 'Clover in a lawn: many keep it'),
    'there are mushrooms in the lawn': ('land_rule', 'Mushrooms in a lawn: they come'),
    'the weed eater line keeps breaking': ('equipment_rule', 'Trimmer line that keeps breaki'),
    'the chainsaw chain keeps coming off': ('equipment_rule', 'A chainsaw chain that comes of'),
    "the leaf blower won't start": ('fix_rule', "A small engine that won't star"),
    'moles are tearing up the yard': ('garden_trouble', 'Moles eat grubs and worms, not'),
    'the gutters are overflowing': ('house_fix', 'Cleaning gutters, in spring an'),
    'the hose is leaking at the spigot': ('shop_rule', 'A leaking garden hose: at the '),
    "the sprinkler isn't reaching the corner": ('land_rule', "A sprinkler that doesn't reach"),
    'the mower is leaving strips of uncut grass': ('equipment_rule', 'A mower leaving strips of uncu'),
    "the riding mower won't move": ('equipment_rule', "A riding mower that won't move"),
    'the fence post is leaning': ('land_rule', 'A loose fence post: dig around'),
    'the gate is sagging': ('shop_rule', "A gate that won't sag: a stout"),
    'the deck boards are cupping': ('house_fix', 'Cupping deck boards: the under'),
    'the patio pavers are sinking': ('land_rule', 'Sunken pavers: pry the low one'),
    'moss is growing on the roof': ('house_fix', 'Moss on the roof: never pressu'),
    'there are ants in the driveway cracks': ('land_rule', 'Ants in the cracks of a drivew'),
    'the yard floods when it rains': ('shop_rule', 'Standing water in a yard: find'),
    'the tree is leaning toward the house': ('land_rule', 'A tree leaning toward the hous'),
    'the stump keeps sprouting': ('land_rule', 'Stopping stump sprouts: cut th'),
    "the grass won't grow under the tree": ('land_rule', 'Grass under a tree: shade and '),
    'the hedge has bare spots': ('land_rule', 'Bare spots in a hedge: most of'),
    "there's a wasp nest under the eaves": ('house_fix', 'Wasps, hornets and yellow jack'),
    'the pressure washer has no pressure': ('equipment_rule', 'A pressure washer with no pres'),
    'the mower blade is dull': ('equipment_rule', 'Sharpening a mower blade: pull'),
    'the lawn is full of dandelions': ('land_rule', 'Dandelions in a lawn: dig them'),
    # a shed's own door since the thirty-seventh sweep (2026-12-14), no longer the sliding barn door's answer
    "the shed door won't close": ('shop_rule', "A shed door that won't close: "),
}

# everyday sentences near the new routes, none a yard trouble
NEARBY = ["the lawn looks great", "the mower is in the shed", "the grass is green", "the hedge is trimmed",
          "the tree is tall", "the gate is open", "the pressure washer is new", "the hose is in the garage",
          "the deck boards are stained", "the roof is new", "the moles are back", "the gutters are clean",
          "the pavers are delivered"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_yard_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_yard_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_smoking_mower_gets_the_calm_answer_and_flames_keep_the_fire_floor():
    """DEC-0314 (Zac, 2026-12-16): a smoking mower is shut off and checked (core/calm_checks.py), no longer the fire
    floor; flames said beside it still are."""
    from core import calm_checks

    assert first_aid_floor.detect("the push mower is smoking") is None
    assert calm_checks.answer("the push mower is smoking").startswith("Shut it off")
    assert first_aid_floor.detect("the push mower is smoking and there are flames") == "fire"


def test_a_mole_on_the_skin_is_never_the_yard_answer():
    assert not (garden_trouble.trouble("the mole on my skin is growing") or "").startswith("Moles eat grubs")


def test_no_twenty_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
