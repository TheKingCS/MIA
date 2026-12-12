"""A joinery and furniture sweep (2026-12-12): forty questions on joints, glue-ups, furniture builds and the machines through whole turns; thirty-four had gone to the model.

What it does: checks each now reaches its own answer in core/craft_rules.py (`JOINERY`, checked first; hide glue
and jointing stay the older rows'), that the furniture answers point to her own material list and cut list, that the
broad words stay narrow (a biscuit to eat, a game of dominoes and a sticking drawer are no joinery rows), and that
the table saw answer keeps the riving knife and push stick.
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

JOINERY = {
    'how do I cut dovetails by hand?': 'Hand-cut dovetails, tails first',
    'what is a half lap joint?': 'A half-lap joint: each board cu',
    'how do I make a box joint?': 'A box joint (finger joint): squ',
    'what is a rabbet joint?': 'A rabbet is a step cut along a ',
    'how do I use pocket screws?': 'Pocket screws: a jig drills an ',
    'how do I use a biscuit joiner?': 'A biscuit joiner cuts matching ',
    'what is a domino joiner?': "A Domino is Festool's joiner: i",
    'how do I make a bridle joint?': 'A bridle joint is an open morti',
    'how do I drawbore a joint?': 'Drawboring a mortise and tenon:',
    'what is the strongest wood joint?': 'The strongest wood joints: a we',
    'how many clamps do I need for a glue up?': 'Clamps for a glue-up: one every',
    'how do I get rid of glue squeeze out?': 'Glue squeeze-out: let it skin o',
    'what glue is best for woodworking?': 'Glue for woodworking: yellow PV',
    'what is hide glue?': 'Hide glue: simmer hide scraps o',
    'how do I build a table?': 'Building a table: four legs, ap',
    'how do I attach a tabletop to the base?': 'Attaching a tabletop: let it mo',
    'how do I account for wood movement?': 'Wood movement: wood swells and ',
    'how do I build a bookshelf?': 'A bookshelf: two sides, shelves',
    'how do I make drawers?': 'Making drawers: a box of four s',
    'how do I build a cabinet door?': 'A frame-and-panel door: two sti',
    'how do I make a frame and panel door?': 'A frame-and-panel door: two sti',
    'how do I square a cabinet?': 'Squaring a cabinet: measure bot',
    'how do I fix a wobbly chair?': 'Fixing a loose or wobbly chair:',
    'how do I fix a loose chair joint?': 'Fixing a loose or wobbly chair:',
    'how do I build a blanket chest?': 'A blanket chest: four sides joi',
    'how do I make a shaker box?': 'A Shaker oval box: thin bands (',
    'how do I steam bend wood?': 'Steam bending: a steam box (a p',
    'what wood is best for steam bending?': 'Woods for steam bending: air-dr',
    'how do I make a cutting list?': 'A cut list: every part of the p',
    'how do I mill rough lumber square?': 'Milling rough lumber square (fo',
    'how do I use a jointer?': 'Jointing a board: on a jointer,',
    'how do I use a planer without snipe?': 'Planer snipe (a deeper cut at a',
    'how do I use a table saw safely?': 'Using a table saw safely: the r',
    'how do I cut a perfect 45 degree miter?': 'A tight 45-degree miter: check ',
}


@pytest.mark.parametrize("question", sorted(JOINERY))
def test_each_joinery_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(JOINERY[question])


def test_furniture_answers_point_to_her_own_lists():
    assert '"materials for a bookshelf"' in craft_rules.craft_rule(None, "how do I build a bookshelf?")
    assert '"cut list:"' in craft_rules.craft_rule(None, "how do I make a cutting list?")


@pytest.mark.parametrize("question", ["how do I make biscuits?", "how do I play dominoes?",
                                      "how do I fix a sticking drawer?"])
def test_the_broad_words_are_no_joinery_rows(question):
    said = craft_rules.craft_rule(None, question) or ""
    assert not said.startswith(("A biscuit joiner", "A Domino is", "Making drawers"))


def test_the_table_saw_answer_keeps_its_guards():
    said = craft_rules.craft_rule(None, "how do I use a table saw safely?")
    assert "riving knife" in said and "push stick" in said
