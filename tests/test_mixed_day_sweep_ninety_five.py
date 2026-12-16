"""The ninety-fifth mixed day sweep: the forge, welding and metalwork said as they are.

What it is: the tests for a ninety-fifth mixed sweep (2026-12-16), in which 28 of 30 forge, welding and metalwork
troubles said as statements ("the forge weld won't stick", "the mig wire keeps bird nesting", "the anvil doesn't
ring") went to the model, several with an answer MIA already had (a cracked or warped quench, porous and cracking
welds, spatter, warping, penetration, drilling steel, a rusted bolt).
What it does: checks that each has a route and its answer (rows in core/craft_rules.py for forge heat and smoke,
edges after heat treat, brittle steel, the file test, forge welds, scale, the anvil's ring and rebound, bird nesting,
tungsten, plasma, a broken tap, gas forges, tongs, twists, punches and a helmet that won't darken); that a kitchen
tap, a plot twist, barbecue tongs and a computer file get none of the metal answers; and that nearby everyday
sentences aren't routed to them.
How: `_own_tool_for` picks the tool and the tool's function is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# each tool's function, called the way the turn calls it
TOOLS = {
    "craft_rule": lambda said: craft_rules.craft_rule(None, said),
    "shop_rule": lambda said: shop_facts.shop_rule(said),
}

# sentence -> (its tool, the start of its answer), from the probe after the fix
ROUTED = {
    "the forge won't get hot enough": ('craft_rule', "A forge that won't get hot eno"),
    'the coal forge is smoky': ('craft_rule', 'A smoky coal forge: fresh coal'),
    'the steel cracked when I quenched it': ('craft_rule', 'A blade cracking in the quench'),
    'the blade warped in the quench': ('craft_rule', 'A blade warping in the quench:'),
    "the knife won't hold an edge after heat treat": ('craft_rule', "A knife that won't hold an edg"),
    'the steel is too hard and brittle': ('craft_rule', 'Steel too hard and brittle was'),
    'the file skates on the blade': ('craft_rule', 'A file skating on the blade me'),
    "the forge weld won't stick": ('craft_rule', "A forge weld that won't stick:"),
    'the scale is pitting the steel': ('craft_rule', 'Scale pitting steel: it was ha'),
    "the anvil doesn't ring": ('craft_rule', "An anvil that doesn't ring: a "),
    'the hammer is bouncing off the anvil': ('craft_rule', 'A hammer bouncing off the anvi'),
    'the weld is porous': ('shop_rule', 'Holes in a weld (porosity) are'),
    'the welder keeps sticking the rod': ('shop_rule', 'A welding rod sticking: too li'),
    "the weld won't penetrate": ('craft_rule', "A weld that won't penetrate (s"),
    'the mig wire keeps bird nesting': ('craft_rule', 'MIG wire bird nesting (tanglin'),
    'the weld has spatter everywhere': ('craft_rule', 'Too much weld spatter: wire sp'),
    'the welds are cracking': ('shop_rule', 'Welds cracking: a crack down t'),
    'the metal is warping when I weld': ('craft_rule', 'Keeping metal from warping whi'),
    'the tig tungsten keeps getting contaminated': ('craft_rule', 'A contaminated TIG tungsten: i'),
    'the plasma cutter is cutting rough': ('craft_rule', 'A rough plasma cut: worn consu'),
    "the drill bit won't go through the steel": ('shop_rule', 'Drilling metal: high-speed ste'),
    'the tap broke off in the hole': ('craft_rule', 'A tap broken in the hole: the '),
    'the bolt is rusted solid': ('shop_rule', 'A rusted bolt: soak it in pene'),
    'the grinder wheel is wobbling': ('shop_rule', 'A grinder vibrating: turn it o'),
    'the gas forge keeps going out': ('craft_rule', 'A gas forge going out: too muc'),
    'the propane forge is roaring': ('craft_rule', 'A roaring propane forge is nor'),
    "the tongs won't hold the stock": ('craft_rule', "Tongs that won't hold the stoc"),
    'the twist came out uneven': ('craft_rule', "An uneven twist: the bar wasn'"),
    'the punch is sticking in the hot steel': ('craft_rule', 'A punch sticking in hot steel:'),
    "the welding helmet isn't darkening": ('craft_rule', "A welding helmet that isn't da"),
}

# everyday sentences near the new routes, none a forge, welding or metal trouble
NEARBY = [
    'the kitchen tap broke',
    'the bathroom tap is dripping',
    'the tap water tastes funny',
    'the bird is nesting in the gutter',
    'the birds are nesting in the barn',
    'the wire fence is down',
    'the punch bowl is sticking to the table',
    'the kids punch each other',
    'the twist ties are lost',
    'the plot twist was uneven',
    'the scale says I gained weight',
    'the fish scale is broken',
    'the kettle has scale',
    "the file won't open",
    'the file is corrupted',
    'the computer file skates past',
    'the hammer is missing',
    'the tongs are in the drawer',
    "the bbq tongs won't grip the steak",
    'the steel water bottle is dented',
    'the steak is too hard',
    'the bread is too hard',
    'my nails are brittle',
    'my bones are brittle',
    "the helmet doesn't fit",
    'the bike helmet is cracked',
    'the anvil cloud looks scary',
    "the forge app won't load",
    'the gas grill keeps going out',
]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_squash_or_melon_trouble_said_as_it_is_gets_its_answer(said):
    tool, head = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert TOOLS[tool](said).startswith(head)


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_sentences_near_a_squash_or_melon_trouble_are_not_routed_to_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) not in {(tool, True) for tool in TOOLS}


@pytest.mark.parametrize("said", ["the kitchen tap broke", "the punch bowl is sticking to the table",
                                  "the plot twist was uneven", "the computer file skates past",
                                  "the bbq tongs won't grip the steak"])
def test_taps_punch_bowls_plots_files_and_kitchen_tongs_get_no_metal_answer(said):
    answer = craft_rules.craft_rule(None, said) or ""
    assert not answer.startswith(("A tap broken", "A punch sticking", "An uneven twist", "A file skating", "Tongs that"))


def test_no_ninety_fifth_sweep_answer_carries_a_dated_sweep_note():
    for said, (tool, _head) in ROUTED.items():
        assert "sweep, 20" not in TOOLS[tool](said)
