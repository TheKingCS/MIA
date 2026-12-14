"""The nineteenth mixed day sweep: 30 shop troubles said as they are, each to its answer.

What it is: the tests for a nineteenth mixed sweep (2026-12-14), in which 28 of 30 troubles in the shop said as
statements ("my drill bit keeps slipping", "the table saw is binding", "the epoxy didn't cure") went to the model,
seven of them with an answer in core/craft_rules.py or core/shop_facts.py that only a question reached.
What it does: checks each has a route and its answer: new core/shop_facts.py rows (a bit slipping in the chuck, a
saw burning the wood, a dull chisel, a failed glue joint, a bandsaw blade breaking, welds cracking, a sputtering
welder, a table saw binding, epoxy that didn't cure, a leaking air hose, a loose vise, swirl marks, a cupped board,
bubbles in polyurethane, a nail gun jamming, a vibrating grinder, a print that won't stick, too cold to glue), the
tearout row widened to "the router is tearing out", and nearby shop sentences left alone.
How: `_own_tool_for` picks the tool and the tool's own function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, equipment_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

TOOLS = {"shop_rule": shop_facts.shop_rule, "craft_rule": lambda w: craft_rules.craft_rule(None, w),
         "equipment_rule": lambda w: equipment_rules.equipment_rule(None, w)}

# trouble -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'my drill bit keeps slipping': ('shop_rule', 'A drill bit slipping in the ch'),
    'the saw blade is burning the wood': ('shop_rule', 'A saw burning the wood: a dull'),
    'my chisel is dull': ('shop_rule', 'A dull chisel: flatten the bac'),
    'the glue joint failed': ('shop_rule', 'A glue joint that let go: look'),
    'the stain came out blotchy': ('craft_rule', 'Blotchy stain: pine, cherry, m'),
    'the bandsaw blade keeps breaking': ('shop_rule', 'A bandsaw blade that keeps bre'),
    'my welds keep cracking': ('shop_rule', 'Welds cracking: a crack down t'),
    'the welder keeps sputtering': ('shop_rule', 'A sputtering welder: the groun'),
    'the router is tearing out the edge': ('craft_rule', 'Tearout, the fixes: a sharp bl'),
    'the screw head stripped': ('shop_rule', 'A stripped screw: a wide rubbe'),
    'the bolt is rusted on': ('shop_rule', 'A rusted bolt: soak it in pene'),
    'the table saw is binding': ('shop_rule', 'A table saw binding is the war'),
    'my planer is leaving snipe': ('craft_rule', 'Planer snipe (a deeper cut at '),
    'the finish is sticky': ('craft_rule', "A tacky finish that won't dry:"),
    'the wood split when I screwed it': ('craft_rule', 'Keeping wood from splitting at'),
    "the epoxy didn't cure": ('shop_rule', "Epoxy that didn't cure: almost"),
    "the cordless drill battery won't charge": ('equipment_rule', 'A cordless tool battery that w'),
    'the air hose is leaking': ('shop_rule', 'A leaking air hose: find it wi'),
    'my vise is loose': ('shop_rule', 'A loose vise: tighten the moun'),
    'the sanding left swirl marks': ('shop_rule', 'Swirl marks from sanding: from'),
    'the board is cupped': ('shop_rule', 'A cupped board: let it sit to '),
    'the miter joints have gaps': ('craft_rule', 'A tight 45-degree miter: check'),
    'the polyurethane has bubbles': ('shop_rule', 'Bubbles in polyurethane: stir '),
    'the nail gun keeps jamming': ('shop_rule', 'A nail gun that keeps jamming:'),
    'the grinder is vibrating': ('shop_rule', 'A grinder vibrating: turn it o'),
    'the 3d print is warping': ('craft_rule', 'Prints warping (corners liftin'),
    "the print won't stick to the bed": ('shop_rule', "A print that won't stick to th"),
    'the shop is too cold to glue': ('shop_rule', 'Most wood glue needs about 50 '),
}

# everyday shop sentences, none a trouble
NEARBY = ["my drill is charged", "the saw is sharp", "the glue is dry", "the bolt is in the drawer", "the board is cut",
          "the finish looks great", "the print is done", "the welder is in the truck", "my vise is on the bench",
          "the table saw is clean", "the board meeting is at noon", "there are bubbles in my drink"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_shop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_shop_sentences_get_no_shop_trouble(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(t, True) for t in TOOLS}
    assert shop_facts.shop_rule(said) is None


def test_a_vibrating_grinder_says_stop_first():
    assert shop_facts.shop_rule("the grinder is vibrating").startswith("A grinder vibrating: turn it off and unplug it")


def test_no_nineteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
