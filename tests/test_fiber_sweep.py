"""A fiber sweep (2026-12-12): forty fleece, spinning, dyeing, felting, weaving, flax and rug questions through whole turns; twenty-nine had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py (`FIBER`, checked first: skirting a
fleece, hand carders, a drop spindle made, a spinning wheel, plying, setting the twist, mordants and alum, onion skin,
walnut hull and indigo dyes, needle felting, a felted soap, warping and weaving on a loom, a frame loom, a rigid
heddle, a willow basket, flax to linen, casting on, a braided rug, storing and selling fleece; then the older carding,
dye, felting, basket, cordage, knitting and crochet rows), and that dye pots stay out of the kitchen and indigo's
lime keeps its gloves and goggles.
How: `_own_tool_for` for the route, `craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.craft_rules import craft_rule  # noqa: E402

ROUTED = {
    'how do I skirt a fleece?': 'Skirting a fleece: spread it c',
    'how do I card wool?': 'Carding wool: wash it first. W',
    'how do I use hand carders?': 'Using hand carders: sit with o',
    'how do I spin yarn on a drop spindle?': 'Spinning wool: start with a dr',
    'how do I make a drop spindle?': 'Making a drop spindle: a dowel',
    'how do I spin on a spinning wheel?': 'Spinning on a wheel: first tre',
    'how do I ply yarn?': 'Plying yarn: spin two bobbins ',
    'how do I set the twist in yarn?': 'Setting the twist: wind the ya',
    'how do I dye wool with plants?': 'Natural dyes: wool and silk ta',
    'what plants make natural dye?': 'Natural dyes: wool and silk ta',
    'what is a mordant?': 'A mordant is a metal salt that',
    'how do I use alum as a mordant?': 'Alum as a mordant: about 10 to',
    'how do I dye with onion skins?': 'Dyeing with onion skins: yello',
    'how do I dye with black walnut hulls?': 'Dyeing with black walnut hulls',
    'how do I dye with indigo?': 'Dyeing with indigo: indigo won',
    'how do I felt wool?': 'Felting wool: wet felting lays',
    'how do I wet felt?': 'Felting wool: wet felting lays',
    'how do I needle felt?': 'Needle felting: a barbed felti',
    'how do I make a felted soap?': 'A felted soap: wrap a bar of s',
    'how do I weave on a loom?': 'Weaving on a loom: with the wa',
    'how do I warp a loom?': 'Warping a loom: the warp is th',
    'how do I make a simple frame loom?': 'A simple frame loom: four piec',
    'what is a rigid heddle loom?': 'A rigid heddle loom is a simpl',
    'how do I weave a basket?': 'A first basket: reed (from a c',
    'how do I make a willow basket?': 'A willow basket: cut one-year ',
    'how do I process flax into linen?': 'Flax to linen: pull the plants',
    'how do I ret flax?': 'Flax to linen: pull the plants',
    'how do I make cordage from plants?': 'Making cordage from plants: st',
    'how do I make rope from plant fiber?': 'Making cordage from plants: st',
    'how do I knit for beginners?': 'Starting to knit: medium (wors',
    'how do I cast on knitting?': 'Casting on (the long-tail cast',
    'how do I crochet a granny square?': 'Crocheting a granny square: a ',
    'how do I start crocheting?': 'Crocheting a granny square: a ',
    'how do I make a rag rug?': 'A rag rug, the easy way: cut o',
    'how do I braid a rug?': 'A braided rug: cut wool or cot',
    'how do I tan a sheepskin?': 'Tanning a sheepskin with the w',
    'how do I store raw fleece?': 'Storing raw fleece: skirt it, ',
    'how do I sell my wool?': 'Selling wool: raw fleeces sell',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_fiber_question_reaches_its_own_answer(question):
    """Routed to craft_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["how do I use alum as a mordant?", "how do I dye with onion skins?",
                                      "how do I dye with black walnut hulls?", "how do I dye with indigo?"])
def test_dye_answers_keep_the_pots_out_of_the_kitchen(question):
    """A dye pot never goes back to cooking: every dye answer says so."""
    assert "never back to cooking" in craft_rule(SimpleNamespace(), question)


def test_an_indigo_vat_keeps_gloves_and_goggles():
    """Lime and lye are caustic: the indigo answer asks for gloves and goggles."""
    assert "gloves, goggles" in craft_rule(SimpleNamespace(), "how do I dye with indigo?")
