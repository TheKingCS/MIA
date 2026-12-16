"""The hundred-and-thirteenth mixed day sweep: the wood shop said as it is.

What it is: the tests for a hundred-and-thirteenth mixed sweep (2026-12-16), in which 11 of 30 wood shop troubles said
as statements ("the wood is warping", "the bowl cracked while drying", "the pine sap is bleeding through the paint")
went to the model, and "the drill bit is burning" got the house-fire reply; five had an answer MIA already had
(blotchy pine, a cracked cutting board, cloudy epoxy, a tacky oil finish, a wandering bandsaw blade).
What it does: checks that each has a route and its answer (core/craft_rules.py's WOOD_FOUR rows), that a burning bit
gets core/calm_checks' calm answer while a burning house keeps the floor, and that nearby everyday sentences (a
bleeding nose, a dull knife, a cloudy sky, a splitting headache) aren't routed to the shop.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import calm_checks, craft_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "shop_rule": shop_facts.shop_rule,
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    'the wood is warping': ('craft_rule', 'Warping is wood moving with mo'),
    'the stain is blotchy on the pine': ('craft_rule', 'Blotchy stain: pine, cherry, m'),
    'the finish is cloudy': ('craft_rule', 'A cloudy or milky finish: mois'),
    'the wood is splitting': ('craft_rule', 'Wood splitting at the ends is '),
    'the cutting board cracked': ('craft_rule', 'A cracked cutting board: wood '),
    'the bowl cracked while drying': ('craft_rule', 'A turned bowl cracking as it d'),
    'the table saw blade is dull': ('craft_rule', 'A dull saw blade burns the woo'),
    'the plane is tearing out the grain': ('craft_rule', 'Tearout comes from cutting aga'),
    'the epoxy is cloudy': ('craft_rule', 'Cloudy epoxy: moisture (humid '),
    'the oil finish is still tacky': ('craft_rule', "A tacky finish that won't dry:"),
    'the pine sap is bleeding through the paint': ('craft_rule', 'Sap and knots bleeding through'),
    'the bandsaw blade keeps wandering': ('shop_rule', 'A bandsaw blade drifting: a du'),
}

# everyday sentences near the new routes, none a wood shop trouble
NEARBY = [
    'my nose is bleeding',
    'the knife blade is dull',
    'the mower blade is dull',
    'the tea is cloudy',
    'the sky is cloudy',
    'my vision is cloudy',
    'my lips are splitting',
    'my head is splitting',
    'the phone screen cracked',
    'my heel cracked',
    'my skin is cracking',
    'the record is warping',
    'my voice is cracking',
    'the paint is peeling',
    'the dog is wandering',
    'my mind keeps wandering',
    'the baby is drifting off',
    'the wound is bleeding through the bandage',
    'the ink is bleeding through the paper',
    'the house is burning',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_wood_shop_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_wood_shop_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


def test_a_burning_drill_bit_is_calm_while_a_burning_house_keeps_the_floor():
    assert calm_checks.answer("the drill bit is burning").startswith("Stop and let it cool")
    assert calm_checks.answer("the house is burning") is None
    assert calm_checks.answer("the drill bit is burning and my hand is cut") is None


def test_no_hundred_and_thirteenth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
