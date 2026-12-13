"""A woodturning, carving and finishing sweep (2026-12-12): forty questions on spoons, bowls, the lathe, finishes and slabs through whole turns; thirty had gone to the model and a spoon's and a bowl's finish got the cutting board's.

What it does: checks each now reaches its own answer in core/craft_rules.py (`WOODTURN`, checked first: a hook
knife, drying and cracked spoons, a bowl's finish, an end-grain board, walnut, oiling a board, rough-turning and
drying a bowl, warping, lathe speed, a catch, friction polish, spalted wood, epoxy and CA fills, a glass-smooth
finish, tung and linseed oil and their rags, time between coats, blotchy stain, a live-edge table and slabs; a
spoon's finish is the older row's, widened, with its oily-rag warning), and that a cutting board's finish stays the
shop sums' food_safe_finish.
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

WOOD = {
    'what wood is best for carving spoons?': 'Carving a spoon: green (fresh-c',
    'how do I use a hook knife?': 'Using a hook knife (for a spoon',
    'how do I dry a green wood spoon?': 'Drying a green wood spoon: carv',
    'why did my spoon crack?': 'A spoon cracks from the pith (t',
    'what finish should I use on a wooden spoon?': 'Finishing a wooden spoon: leave',
    'how often should I oil a cutting board?': 'Oiling a cutting board: about o',
    'how do I make an end grain cutting board?': 'An end-grain cutting board: rip',
    'what wood should I not use for a cutting board?': 'Cutting board woods: hard, clos',
    'is walnut safe for cutting boards?': 'Walnut for cutting boards: yes,',
    'how do I rough turn a green bowl?': 'Rough-turning a green bowl: mou',
    'how long does a rough turned bowl take to dry?': 'Drying a rough-turned bowl: wit',
    'why did my bowl crack while drying?': 'A bowl cracking is wood drying ',
    'how do I stop a bowl from warping?': 'A bowl warps because wood shrin',
    'what speed should my lathe be for a bowl?': 'Lathe speed for a bowl: a commo',
    'what is a catch on a lathe?': "A catch on a lathe is the tool'",
    'how do I sand a turned bowl?': 'Sanding wood smooth: start at t',
    'what finish should I use on a wooden bowl?': 'Finishing a wooden bowl: for fo',
    'how do I apply a friction polish?': 'Friction polish: sand the piece',
    'what is spalted wood?': 'Spalted wood is wood a fungus h',
    'is spalted wood safe to work?': 'Spalted wood is safe to work wi',
    'how do I fill cracks in wood with epoxy?': 'Filling cracks with epoxy: the ',
    'how do I fill a crack with CA glue?': 'Filling a crack with CA glue: f',
    'how do I get a glass smooth finish on wood?': 'A glass-smooth finish: sand thr',
    'how do I apply tung oil?': 'Applying pure tung oil: the fir',
    'what is the difference between tung oil and linseed oil?': 'Tung oil and linseed oil both c',
    'can linseed oil rags catch fire?': 'Oily rags can catch fire by them',
    'how do I apply wipe on polyurethane?': 'Applying polyurethane: a clean,',
    'how long should finish dry between coats?': 'Time between coats, by finish (',
    'how do I fix blotchy stain?': 'Blotchy stain: pine, cherry, ma',
    'how do I make a live edge table?': 'A live-edge table: a slab dried',
    'how do I flatten a slab?': 'Flattening a slab: a router sle',
    'how do I dry a slab?': 'Drying a slab: seal the ends ri',
}


@pytest.mark.parametrize("question", sorted(WOOD))
def test_each_wood_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(WOOD[question])


@pytest.mark.parametrize("question", ["what finish should I use on a wooden spoon?",
                                      "what finish should I use on a wooden bowl?",
                                      "how do I apply tung oil?"])
def test_an_oil_finish_says_its_rags_can_catch_fire(question):
    assert "catch fire on their own" in craft_rules.craft_rule(None, question)


def test_a_cutting_boards_finish_stays_the_food_safe_finish():
    assert _own_tool_for(SimpleNamespace(), "what finish should I use on a cutting board?") == ("food_safe_finish",
                                                                                               False)


def test_the_lathe_answers_put_the_face_shield_in():
    assert "face shield" in craft_rules.craft_rule(None, "what speed should my lathe be for a bowl?")
    assert "face shield" in craft_rules.craft_rule(None, "what is a catch on a lathe?")
