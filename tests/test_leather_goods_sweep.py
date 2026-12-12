"""A leather goods sweep (2026-12-12): forty questions on making, finishing and selling leather goods through whole turns; twenty-eight had gone to the model and two got a single lesson step.

What it does: checks each now reaches its own answer in core/craft_rules.py (`LEATHERGOODS`, checked first; a
sheath, cutting, conditioning and thread stay the older rows'), that a wallet and a belt are craft how-tos and no
longer the cutting-and-stitching lesson, that the broad words stay narrow (rivets
in steel, snaps of fingers and mold on a wall are no leather rows), and that the knife answer is a leather knife's.
How: `_own_tool_for` for the route, `craft_rule` for the answers, `lesson_answer.find` for the lesson.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, lesson_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

LEATHER = {
    'how do I make a leather belt?': 'A leather belt: a strap of 8 to',
    'how do I make a leather wallet?': 'A leather wallet: 2 to 4 oz veg',
    'how do I make an axe mask?': 'An axe mask: 7 to 9 oz vegetabl',
    'what leather should I use for a wallet?': 'Leather for a wallet: 2 to 4 oz',
    'what does leather weight in ounces mean?': "Leather's weight in ounces is i",
    'what is chrome tanned leather?': 'Chrome-tanned leather is tanned',
    'how do I use stitching chisels?': 'Stitching chisels (or pricking ',
    'how do I bevel leather edges?': 'Finishing leather edges: bevel ',
    'how do I get even leather dye?': 'Even leather dye: clean the sur',
    'how do I seal leather after dyeing?': 'Sealing leather after dye: let ',
    'how do I stamp leather?': 'Stamping leather: vegetable-tan',
    'how do I tool leather?': 'Tooling (carving) leather: vege',
    'how do I case leather?': 'Casing leather is dampening veg',
    'how do I wet mold leather?': 'Wet-molding leather: vegetable-',
    'how do I set rivets in leather?': 'Setting rivets in leather: punc',
    'how do I set snaps on leather?': 'Setting snaps on leather (line ',
    'how do I punch holes in a belt?': 'Punching holes in a belt: mark ',
    'how do I skive leather?': 'Skiving is thinning leather whe',
    'how do I glue leather?': 'Gluing leather: contact cement ',
    'what glue should I use for leather?': 'Gluing leather: contact cement ',
    'how do I fix a scratch in leather?': 'A scratch in leather: on oiled ',
    'how do I waterproof leather?': 'Waterproofing leather: a beeswa',
    'how do I make leather patterns?': 'Making leather patterns: draw i',
    'how do I price leather goods?': 'Pricing leather goods: the leat',
    'how do I sharpen a leather knife?': 'Sharpening a leather knife: hon',
    'what tools do I need to start leatherwork?': 'Tools to start leatherwork: a s',
    'how do I make a leather journal cover?': 'A leather journal cover: 4 to 5',
    'how do I make a dog collar?': 'A leather dog collar: 6 to 8 oz',
    'how do I stop leather from stretching?': 'Keeping leather from stretching',
    'how do I make a leather tool roll?': 'A leather tool roll: 3 to 5 oz ',
}


@pytest.mark.parametrize("question", sorted(LEATHER))
def test_each_leather_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(LEATHER[question])


def test_a_wallet_and_a_belt_are_no_longer_the_stitching_lesson():
    for question in ("how do I make a leather wallet?", "how do I make a leather belt?"):
        found = lesson_answer.find(question)
        assert not found or "cut_stitch" not in str(found)


@pytest.mark.parametrize("question", ["how do I set rivets in steel?", "how do I get rid of mold on the wall?",
                                      "how do I fix snaps on a jacket?"])
def test_the_broad_words_are_no_leather_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not said.startswith(("Setting rivets in leather", "Setting snaps", "Wet-molding leather"))


def test_the_knife_answer_is_a_leather_knifes():
    said = craft_rules.craft_rule(None, "how do I sharpen a leather knife?")
    assert said.startswith("Sharpening a leather knife") and "strop" in said
