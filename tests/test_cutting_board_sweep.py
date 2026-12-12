"""A cutting board sweep (2026-12-12): forty questions on making, finishing, caring for and selling cutting boards through whole turns; thirty-two had gone to the model and oiling one got the bench course's Danish-oil step.

What it does: checks each now reaches its own answer in core/craft_rules.py (`BOARDS`, checked first; an end-grain
board, the woods, walnut, food-safe glue, board butter, how often to oil and a board from scraps stay the older
rows'), that an end-grain board never goes through a planer, that a wooden board never goes in the dishwasher, that
oiling a cutting board is no longer the bench lesson while finishing one still is, and that epoxy is kept off a
cutting surface.
How: `_own_tool_for` for the route, `craft_rule` for the answers, `lesson_answer.find` for the lesson.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules, lesson_answer  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

BOARDS = {
    'how do I make an end grain cutting board?': 'An end-grain cutting board: rip',
    'how do I make an edge grain cutting board?': 'An edge-grain cutting board: ri',
    'what wood is best for a cutting board?': 'Cutting board woods: hard, clos',
    'what woods should I avoid for cutting boards?': 'Woods to avoid for cutting boar',
    'is walnut safe for a cutting board?': 'Walnut for cutting boards: yes,',
    'is oak good for a cutting board?': 'Oak for a cutting board: not th',
    'how thick should a cutting board be?': 'Cutting board thickness: about ',
    'what size should a cutting board be?': 'Cutting board sizes: small (bar',
    'how do I flatten an end grain cutting board?': 'Flattening an end-grain board: ',
    'can I plane an end grain board?': 'Flattening an end-grain board: ',
    'how do I glue up a cutting board?': 'Gluing up a cutting board: stri',
    'what glue is food safe for cutting boards?': 'Food-safe glue: Titebond III (a',
    'how do I add juice grooves?': 'Juice grooves: a core-box or ro',
    'how do I make a cutting board handle?': 'Cutting board handles: routed f',
    'how do I add feet to a cutting board?': 'Feet on a cutting board: rubber',
    'how do I round over the edges of a cutting board?': "Rounding a cutting board's edge",
    'how do I sand a cutting board?': 'Sanding wood smooth: start at t',
    'how do I raise the grain?': 'Raising the grain: after sandin',
    'how do I oil a cutting board?': "A cutting board's finish: food-",
    'how do I make board butter?': 'Spoon butter (board butter): 1 ',
    'how often should I oil a cutting board?': 'Oiling a cutting board: about o',
    'why did my cutting board crack?': 'A cracked cutting board: wood d',
    'how do I fix a warped cutting board?': 'A warped cutting board: it drie',
    'how do I clean a cutting board?': 'Cleaning a wooden cutting board',
    'can a cutting board go in the dishwasher?': 'A wooden cutting board in the d',
    'how do I sanitize a wooden cutting board?': 'Sanitizing a wooden cutting boa',
    'how do I get stains out of a cutting board?': 'Stains on a cutting board: coar',
    'how do I make a charcuterie board?': 'A charcuterie board: a thinner ',
    'how do I make a serving board?': 'A serving board: like a charcut',
    'how do I make a chopping block?': 'A chopping block (butcher block',
    'how do I price a cutting board?': 'Pricing a cutting board: wood, ',
    'how do I make a cutting board pattern?': 'A cutting board pattern: contra',
    'how do I make a checkerboard cutting board?': 'A cutting board pattern: contra',
    'how do I engrave a cutting board?': 'Engraving a cutting board: a la',
    'how do I make a cutting board from scrap wood?': 'Making a cutting board: a close',
    'how long does a cutting board take to make?': 'How long a cutting board takes:',
    'how do I make a bread board?': 'A bread board: end grain or edg',
    'how do I make a pastry board?': 'A pastry board: wide and flat, ',
    'how do I make a board with epoxy?': 'Epoxy in a board: for a serving',
    'what care card should I include with a cutting board?': 'A care card for a cutting board',
}


@pytest.mark.parametrize("question", sorted(BOARDS))
def test_each_cutting_board_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(BOARDS[question])


def test_an_end_grain_board_never_goes_through_a_planer():
    assert "never run it through a thickness planer" in craft_rules.craft_rule(None, "can I plane an end grain board?")


def test_a_wooden_board_never_goes_in_the_dishwasher():
    assert craft_rules.craft_rule(None, "can a cutting board go in the dishwasher?").startswith(
        "A wooden cutting board in the dishwasher: no")


def test_oiling_a_board_is_its_own_row_while_finishing_one_is_the_lesson():
    assert lesson_answer.find("how do I oil a cutting board?") is None
    assert lesson_answer.find("how do I finish a cutting board") == ("woodworking", "finishes")


def test_epoxy_is_kept_off_a_cutting_surface():
    assert "Not for cutting surfaces" in craft_rules.craft_rule(None, "how do I make a board with epoxy?")
