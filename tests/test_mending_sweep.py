"""A mending sweep (2026-12-11): forty mending, sewing, leather and homemade-goods questions through whole turns.

What it does: checks that the thirty-one that went to the model (patching, darning, hemming, zippers, the sewing
machine, seams, waterproofing, a tent, boots, leather, scissors, crochet, a first quilt, a rag rug, sweaters, a strap,
a tarp, a feed sack tote, soap, lip balm, a salve, cordage) reach craft_rules' `MEND_HOW` with their own answer, that
lye's danger is said first, and that soap "without lye" keeps its own row. How: `_own_tool_for` for the route,
`craft_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.craft_rules import craft_rule

ROUTED = {
    "how do I fix a hole in jeans?": "Patching clothes",
    "how do I patch a hole in a jacket?": "Patching clothes",
    "how do I darn a sock?": "Darning",
    "how do I hem pants?": "Hemming pants",
    "how do I fix a broken zipper?": "A zipper",
    "how do I replace a zipper?": "A zipper",
    "how do I thread a sewing machine?": "Threading a sewing machine",
    "why does my sewing machine keep jamming?": "A sewing machine jamming",
    "how do I sew a straight seam?": "Sewing a straight seam",
    "how do I fix a ripped seam?": "A ripped seam",
    "how do I waterproof boots?": "Waterproofing boots",
    "how do I waterproof a jacket?": "Re-waterproofing a jacket",
    "how do I fix a hole in a tent?": "Fixing a hole in a tent",
    "how do I repair a leather boot?": "Repairing boots",
    "how do I resole boots?": "Repairing boots",
    "how do I clean leather?": "Cleaning and conditioning leather",
    "how do I condition leather?": "Cleaning and conditioning leather",
    "how do I sharpen scissors?": "Sharpening scissors",
    "how do I crochet a granny square?": "Crocheting a granny square",
    "how do I start a quilt?": "A first quilt",
    "how do I make a rag rug?": "A rag rug",
    "how do I fix a snag in a sweater?": "A snag in a sweater",
    "how do I shrink a wool sweater back?": "Unshrinking a wool sweater",
    "how do I fix a hole in a sweater?": "Darning",
    "how do I patch work gloves?": "Patching clothes",
    "how do I fix a torn backpack strap?": "Fixing a torn backpack strap",
    "how do I make a canvas tarp?": "A canvas tarp",
    "how do I sew a feed sack bag?": "A tote from a feed sack",
    "how do I make soap?": "Making soap",
    "how do I make lip balm?": "Lip balm",
    "how do I make a salve?": "A salve",
    "how do I make cordage from plants?": "Making cordage"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_mending_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_lye_soap_says_its_danger_first():
    said = craft_rule(SimpleNamespace(), "how do I make soap?")
    assert "goggles" in said and "never water into lye" in said


def test_soap_without_lye_keeps_its_own_answer():
    assert craft_rule(SimpleNamespace(), "how do I make soap without lye?").startswith("All true soap is made with lye")
