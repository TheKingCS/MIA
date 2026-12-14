"""The thirty-first mixed day sweep: 30 shop and tool troubles said as they are, each to its answer.

What it is: the tests for a thirty-first mixed sweep (2026-12-14), in which 17 of 30 workshop troubles said as
statements ("the bandsaw blade keeps drifting", "the shop vac lost suction", "the extension cord is getting hot")
went to the model, seven of them with an answer in core/shop_facts.py or core/craft_rules.py that no route reached.
What it does: checks each has a route and its answer: new shop_facts RULES rows (a drifting bandsaw blade, a
sticking welding rod, a shop vac's suction, a spitting sprayer, jointer ridges, lathe chatter, clogging sandpaper,
a hot extension cord), the cupped board and tacky finish rows widened; and that everyday shop sentences aren't
routed, while a smoking cord stays the fire floor's.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"shop_rule": shop_facts.shop_rule, "craft_rule": lambda w: craft_rules.craft_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the table saw blade is burning the wood': ('shop_rule', 'A saw burning the wood: a dull'),
    'the bandsaw blade keeps drifting': ('shop_rule', 'A bandsaw blade drifting: a du'),
    'the wood is cupping': ('shop_rule', 'A cupped board: let it sit to '),
    'the finish is blotchy': ('craft_rule', 'Blotchy stain: pine, cherry, m'),
    'the stain is tacky': ('craft_rule', "A tacky finish that won't dry:"),
    'the miter cuts have gaps': ('craft_rule', 'A tight 45-degree miter: check'),
    'the nail gun is jamming': ('shop_rule', 'A nail gun that keeps jamming:'),
    'the welder keeps sticking the rod': ('shop_rule', 'A welding rod sticking: too li'),
    'my welds are porous': ('craft_rule', 'Porous welds (gas trapped as i'),
    'the bolt is seized': ('shop_rule', 'A rusted bolt: soak it in pene'),
    'the wood is splitting when I screw it': ('craft_rule', 'Keeping wood from splitting at'),
    'the shop vac lost suction': ('shop_rule', 'A shop vac losing suction: the'),
    'the paint sprayer is spitting': ('shop_rule', 'A paint sprayer spitting: the '),
    'the jointer leaves ridges': ('shop_rule', 'A jointer leaving ridges: a ni'),
    'the lathe is chattering': ('shop_rule', 'A lathe chattering: a dull too'),
    'the sandpaper keeps clogging': ('shop_rule', 'Sandpaper clogging: sanding a '),
    'the extension cord is getting hot': ('shop_rule', 'An extension cord getting hot:'),
}

# everyday sentences near the new routes, none a shop trouble
NEARBY = ["the table saw is new", "the bandsaw is in the shop", "the wood is dry", "the finish looks great",
          "the stain is walnut", "the nail gun is loud", "the welder is on sale", "the shop vac is full",
          "the sprayer is clean", "the jointer is 8 inch", "the lathe is running", "the sandpaper is 120 grit",
          "the extension cord is 50 feet", "my fishing rod is stuck"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_shop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_shop_trouble_are_not_routed_to_it(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}


def test_a_smoking_extension_cord_is_still_the_fire_floors():
    from core import first_aid_floor
    assert first_aid_floor.detect("the extension cord is smoking") == "fire"


def test_no_thirty_first_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
