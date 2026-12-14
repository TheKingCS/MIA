"""The thirty-seventh mixed day sweep: 30 deck, shed, barn and outbuilding troubles said as they are.

What it is: the tests for a thirty-seventh mixed sweep (2026-12-14), in which 22 of 30 troubles with decks, sheds,
barns, fences and outbuildings said as statements ("the deck boards are loose", "the culvert is clogged", "the
retaining wall is leaning") went to the model, and "the shed door won't close" got the sliding barn door's answer.
What it does: checks each has a route and its answer: new OUTDOOR rows in core/shop_facts.py (loose deck boards, a
rotting deck, popping deck nails, a splintering deck, a rotting shed floor, a shed door, a barn door off its track,
sagging woven wire, a clogged culvert, a leaning retaining wall, a rusting barn roof, a stuck coop door, torn
greenhouse plastic, wobbly porch steps), a rotted post, loose barbed wire and cracking concrete widened, and
routes to land_rules, crop_growing and house_fixes; and that everyday sentences, and a cracked foundation, aren't
routed.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import crop_growing, house_fixes, land_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"shop_rule": shop_facts.shop_rule, "land_rule": lambda w: land_rules.land_rule(None, w),
         "grow_rule": lambda w: crop_growing.grow_rule(None, w), "house_fix": lambda w: house_fixes.house_fix(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the fence post rotted': ('shop_rule', 'Replacing a rotted fence post:'),
    "the gate won't latch": ('land_rule', "A gate that won't close or lat"),
    'the deck boards are loose': ('shop_rule', 'Loose deck boards: drive each '),
    'the deck is rotting': ('shop_rule', 'A rotting deck: push a screwdr'),
    'the deck nails are popping': ('shop_rule', 'Deck nails popping up: the woo'),
    'the shed floor is rotting': ('shop_rule', 'A rotting shed floor: find the'),
    'the barn door is off the track': ('shop_rule', 'A barn door off its track: get'),
    'the woven wire is sagging': ('shop_rule', 'Sagging woven wire: tighten fr'),
    'the barbed wire is loose': ('shop_rule', 'Stretching barbed wire: braced'),
    'the deck is splintering': ('shop_rule', 'A splintering deck: dry weathe'),
    'the deck stain is peeling': ('shop_rule', 'Staining or sealing a deck: ne'),
    'the gravel driveway is washing out': ('land_rule', 'Potholes in a gravel drive: fi'),
    'the culvert is clogged': ('shop_rule', 'A clogged culvert: clear it in'),
    'the retaining wall is leaning': ('shop_rule', "A leaning retaining wall: it's"),
    'the concrete is cracking': ('shop_rule', 'Fixing concrete cracks: clean '),
    'the barn roof is rusting': ('shop_rule', 'A rusting metal roof: wire bru'),
    'the chicken coop door is stuck': ('shop_rule', 'A stuck coop door: a sliding o'),
    'the greenhouse plastic is torn': ('shop_rule', 'Torn greenhouse plastic: patch'),
    'the hoop house is collapsing in the snow': ('grow_rule', 'Keeping snow off a hoop house:'),
    'the porch steps are wobbly': ('shop_rule', 'Wobbly porch steps: find what '),
    'the railing is loose': ('house_fix', 'Fixing a loose stair railing: '),
    "the shed door won't close": ('shop_rule', "A shed door that won't close: "),
}

# everyday sentences near the new routes, none an outbuilding trouble; a cracked foundation isn't a patio's crack
NEARBY = ["the deck is finished", "the shed is red", "the barn door is open", "the fence is new",
          "the woven wire came today", "the culvert is 12 inch", "the concrete is poured", "the coop door is open",
          "the greenhouse is warm", "the porch steps are painted", "the deck boards are cedar",
          "the retaining wall is done", "the foundation is cracked", "the barn roof is metal"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_outbuilding_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_an_outbuilding_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_cracked_foundation_never_gets_the_patch_a_crack_answer():
    assert not (shop_facts.shop_rule("the foundation is cracking") or "").startswith("Fixing concrete cracks")


def test_no_thirty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
