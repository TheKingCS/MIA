"""A hide and leather sweep (2026-12-12): forty hide, leather and fiber questions through whole turns; twenty-nine had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py's `LEATHER` (brain tanning and smoking,
fleshing and salting, rawhide, softening, a cowhide and a sheepskin, buckskin, the saddle stitch, thread, holes,
cutting, dyeing and edges, a sheath, moccasins, a tear, stretching, a wallet's leather,
vegetable tanning, sinew, hide glue, a pouch, a saddle's care, storing a hide, carding wool), and leather boots reach the mending sweep's waterproofing; that brain tanning
names chronic wasting disease; and that a deer hide's tanning keeps core/making_facts's outline.
How: `_own_tool_for` for the route, `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402

ROUTED = {
    'how do I brain tan a hide?': 'Brain tanning',
    'how do I flesh a hide?': 'Fleshing a hide',
    'how do I salt a hide?': 'Salting a hide to keep it unti',
    'how do I make rawhide?': 'Rawhide',
    'what is the difference between rawhide and leather?': "Rawhide is skin that's",
    'how do I soften a tanned hide?': 'Softening a tanned hide',
    'how do I smoke a brain tanned hide?': 'Smoking a brain-tanned hide',
    'how do I tan a cow hide?': 'Tanning a cowhide',
    'how do I tan a sheepskin?': 'Tanning a sheepskin with the w',
    'how do I make buckskin?': 'Buckskin is a brain-ta',
    'how do I sew leather by hand?': 'Sewing leather by hand (the sa',
    'what is a saddle stitch?': 'Sewing leather by hand (the sa',
    'what thread do I use for leather?': 'Thread for leather',
    'how do I punch holes in leather?': 'Punching holes in leather',
    'how do I cut leather?': 'Cutting leather',
    'how do I dye leather?': 'Dyeing leather',
    'how do I finish leather edges?': 'Finishing leather edges',
    'how do I make a knife sheath?': 'Making a knife sheath',
    'how do I make moccasins?': 'Making moccasins',
    'how do I fix a tear in leather?': 'Fixing a tear in leather',
    'how do I stretch leather?': 'Stretching leather (sh',
    'what leather is best for a wallet?': 'Leather for a wallet',
    'what is vegetable tanned leather?': 'Vegetable-tanned leath',
    'how do I make sinew thread?': 'Making sinew thread',
    'how do I make glue from hides?': 'Hide glue',
    'how do I make a leather pouch?': 'A leather pouch',
    'how do I care for a leather saddle?': 'Caring for a leather saddle',
    'how do I store a hide?': 'Storing a hide',
    'how do I card wool?': 'Carding wool',
    'how do I waterproof leather boots?': 'Waterproofing boots',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_hide_and_leather_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_brain_tanning_names_chronic_wasting_disease_and_a_deer_hide_keeps_its_outline():
    assert "chronic wasting disease" in craft_rule(SimpleNamespace(), "how do I brain tan a hide?")
    assert _own_tool_for(SimpleNamespace(), "how do I tan a deer hide?") != ("craft_rule", True)
