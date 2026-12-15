"""The ninety-fourth mixed day sweep: woodworking, finishing and turning said as they are.

What it is: the tests for a ninety-fourth mixed sweep (2026-12-15), in which 19 of 30 woodworking, finishing and
turning troubles said as statements ("the lacquer turned white", "the tool is catching on the lathe", "the walnut is
too dark") went to the model, several with an answer MIA already had (an oil finish that won't dry, a cracking cutting
board, bubbles in epoxy, a spoon cracked after carving). "The bowl cracked while drying" could be clay, so only a
wooden bowl is routed.
What it does: checks that each has a route and its answer (rows in core/craft_rules.py for blushing lacquer,
tear-out, warping after a cut, wooden bowls cracking and going oval, a vibrating lathe, catches, chisel edges, wet
wood, end checks, a rocking table, router chipping, dark walnut, orange pine and loose dovetails); that brownies, nail
polish and pine trees get none of the wood answers; and that nearby everyday sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the stain is blotchy': ('craft_rule', 'Blotchy stain: pine, cherry, m'),
    'the finish is sticky': ('craft_rule', "A tacky finish that won't dry:"),
    "the oil finish won't dry": ('craft_rule', "A tacky finish that won't dry:"),
    'the lacquer turned white': ('craft_rule', 'Lacquer turning white or cloud'),
    'the wood is tearing out': ('craft_rule', 'Tear-out: the edge lifts fiber'),
    'the board warped after I cut it': ('craft_rule', 'A board that warps after cutti'),
    'the walnut bowl cracked while drying': ('craft_rule', 'A wooden bowl cracking while d'),
    'the wooden bowl went oval': ('craft_rule', 'A wooden bowl going oval is no'),
    'the lathe is vibrating': ('craft_rule', 'A vibrating lathe: the blank i'),
    'the tool is catching on the lathe': ('craft_rule', 'Catches on the lathe: the edge'),
    "the chisel won't hold an edge": ('craft_rule', "A chisel that won't hold an ed"),
    'the miter joints have gaps': ('craft_rule', 'A tight 45-degree miter: check'),
    'the dovetails are loose': ('craft_rule', 'Loose dovetails: the saw cut o'),
    'the wood is too wet to use': ('craft_rule', 'Wood too wet to use: a moistur'),
    'the end grain is splitting': ('craft_rule', 'End grain splitting (checking)'),
    'the cutting board is cracking': ('craft_rule', 'A cracked cutting board: wood '),
    'the epoxy has bubbles': ('craft_rule', 'Bubbles in epoxy: seal the woo'),
    'the table top is rocking': ('craft_rule', 'A rocking table: set it on a f'),
    'the router is chipping the edge': ('craft_rule', 'A router chipping the edge: cl'),
    'the walnut is too dark': ('craft_rule', 'Walnut too dark: oil finishes '),
    'the pine stain looks orange': ('craft_rule', 'Pine looking orange under stai'),
    'the spoon cracked after carving': ('craft_rule', 'A spoon cracks from the pith ('),
}

# everyday sentences near the new routes, none a woodworking or finishing trouble
NEARBY = [
    'the kid is tearing out pages',
    'the dog is tearing out the stuffing',
    'my hair is tearing out',
    'the chisel is in the drawer',
    'the lathe is in the garage',
    'the pine tree is turning yellow',
    'the pine needles are orange',
    'the walnut brownies are too dark',
    'the coffee is too dark',
    'the photo is too dark',
    'the room is too dark',
    'the table is set',
    'the table is too small',
    'the boat is rocking',
    'the baby is rocking',
    'the washing machine is vibrating',
    'the phone is vibrating',
    'the cereal bowl is cracked',
    'the toilet bowl cracked',
    'the mixing bowl is chipped',
    'the fish bowl is cloudy',
    'the nail polish is chipping',
    'the paint is chipping',
    'the teeth are chipping',
    'the lacquer nail polish turned white',
    'the end of the rope is splitting',
    'my nails are splitting',
    'the clothes are too wet',
    'the hay is too wet to bale',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the walnut brownies are too dark", "the lacquer nail polish turned white",
                                  "the pine tree is turning yellow", "the pine needles are orange",
                                  "the bowl cracked while drying", "the bowl went oval"])
def test_brownies_nail_polish_trees_and_a_plain_bowl_get_no_wood_answer(said):
    answer = craft_rules.craft_rule(None, said) or ""
    assert not answer.startswith(("Walnut too dark", "Lacquer turning", "Pine looking", "A wooden bowl"))


def test_no_ninety_fourth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
