"""A metalwork sweep (2026-12-11): forty welding, cutting, drilling and forge questions through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer, in core/shop_facts.py (MIG against stick, flux-core, a 120 V
welder, the 6013 and 7018 rods, striking an arc, holes in a weld, a helmet's shade, galvanized, thin sheet, cast
iron, MIG gas and settings, undercut, cleaning before welding, a welding blanket, grinder discs and cutting with one,
a cutting torch, a plasma cutter, drilling speed, tapping a hole and its drill, a broken bolt, sharpening a drill bit,
tools kept from rust, bending steel) or core/craft_rules.py (annealing, a forge's makeup and fuel); that galvanized
warns of zinc fumes and cleaning never uses brake cleaner; and that a fishing rod or a broken heart isn't taken for
these.
How: `_own_tool_for` for the route, `shop_rule` or `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402
from core.shop_facts import shop_rule  # noqa: E402

ROUTED = {
    'mig or stick welder?': ('shop_rule', 'MIG, stick and'),
    'what is flux core welding?': ('shop_rule', 'Flux-core welding is'),
    'can I weld with a 110 welder?': ('shop_rule', 'A 120 V'),
    'what is a 6013 rod?': ('shop_rule', 'Stick rods for'),
    'what is 7018 used for?': ('shop_rule', 'Stick rods for'),
    'how do I strike an arc?': ('shop_rule', 'Striking an arc'),
    'why does my weld have holes in it?': ('shop_rule', 'Holes in a'),
    'what is porosity in welding?': ('shop_rule', 'Holes in a'),
    'what shade welding helmet do I need?': ('shop_rule', 'Welding helmet shade:'),
    'can I weld galvanized steel?': ('shop_rule', 'Welding galvanized steel:'),
    'how do I weld thin sheet metal?': ('shop_rule', 'Welding thin sheet'),
    'how do I weld cast iron?': ('shop_rule', 'Welding cast iron'),
    'what gas do I use for mig welding?': ('shop_rule', 'MIG gas: C25'),
    'how do I set my mig welder?': ('shop_rule', 'Setting a MIG'),
    'what is undercut in welding?': ('shop_rule', 'Undercut is a'),
    'how do I clean metal before welding?': ('shop_rule', 'Cleaning metal before'),
    'what is a welding blanket for?': ('shop_rule', 'A welding blanket'),
    'how do I cut steel with an angle grinder?': ('shop_rule', 'Cutting metal without'),
    'what grinding disc do I need?': ('shop_rule', 'Angle grinder discs:'),
    'how do I use a cutting torch?': ('shop_rule', 'An oxy-acetylene cutting'),
    'what is a plasma cutter?': ('shop_rule', 'A plasma cutter'),
    'what speed should I drill metal?': ('shop_rule', 'Drilling metal: high-speed'),
    'how do I tap a hole?': ('shop_rule', 'Tapping threads in'),
    'what size drill for a 3/8 tap?': ('shop_rule', 'Tapping threads in'),
    'how do I remove a broken bolt?': ('shop_rule', 'A broken bolt:'),
    'how do I sharpen a drill bit?': ('shop_rule', 'Sharpening a drill'),
    'how do I keep tools from rusting?': ('shop_rule', 'Keeping tools from'),
    'how do I bend steel without a bender?': ('shop_rule', 'Bending steel without'),
    'what is annealing?': ('craft_rule', 'Annealing makes steel'),
    'what is a forge made of?': ('craft_rule', 'A forge needs'),
    'what coal do I need for a forge?': ('craft_rule', 'Forge fuel: lump'),
}


def _answer(tool, said):
    """The answer the routed tool gives to his words."""
    return shop_rule(said) if tool == "shop_rule" else craft_rule(None, said)


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_metalwork_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert _answer(tool, said).startswith(start)


def test_galvanized_warns_of_zinc_fumes_and_cleaning_never_uses_brake_cleaner():
    assert "metal fume fever" in shop_rule("can I weld galvanized steel?")
    assert "Never use brake cleaner" in shop_rule("how do I clean metal before welding?")


def test_nearby_words_are_never_taken_for_these():
    assert not (shop_rule("what rod should I use for bass fishing?") or "").startswith("Stick rods")
    assert shop_rule("how do I fix a broken heart?") is None
