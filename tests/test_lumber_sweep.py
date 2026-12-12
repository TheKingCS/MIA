"""A lumber and sawmilling sweep (2026-12-12): forty questions on milling, drying, finding and choosing wood through whole turns; thirty-four had gone to the model and kiln- or air-dried lumber got "Nothing I've found meets one of your projects' needs".

What it does: checks each now reaches its own answer in core/craft_rules.py (`LUMBER`, checked first; the chainsaw
mill and a burl bowl the older rows', the milling row widened to "mill a log with a chainsaw"), that a walnut log's
worth is said in his currency (`_walnut_log`), and that board feet in a log reach the log scale (log_board_feet).
How: `_own_tool_for` for the route, `craft_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import craft_rules  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

LUMBER = {
    'how do I mill a log with a chainsaw?': 'Milling a log into lumber: a ch',
    'what is an alaskan mill?': 'Milling a log into lumber: a ch',
    'how do I set up a chainsaw mill?': 'Milling a log into lumber: a ch',
    'what chain should I use for milling?': 'A milling chain is a ripping ch',
    'how do I quarter saw a log?': 'Quartersawing a log: split or s',
    'what is the difference between quarter sawn and flat sawn?': 'Quartersawn or flat-sawn: flat-',
    'how do I keep lumber from warping while drying?': 'Keeping lumber from warping as ',
    'how do I seal the ends of logs?': 'Sealing the ends of logs and bo',
    'what is end checking?': 'End checking is splitting at a ',
    'what moisture content should wood be for furniture?': 'Wood for indoor furniture shoul',
    'how do I build a solar kiln?': 'A solar kiln: a small insulated',
    'how do I find free wood?': 'Finding free or cheap wood: tre',
    'where can I get logs for woodworking?': 'Finding free or cheap wood: tre',
    'how do I get wood from tree services?': 'Finding free or cheap wood: tre',
    'how do I read a log for figure?': 'Reading a log for figure: crotc',
    'what is crotch wood?': 'Crotch wood comes from where a ',
    'what is burl wood?': 'A burl is a rounded outgrowth o',
    'how do I find burls?': 'A burl is a rounded outgrowth o',
    'how do I cut a burl?': 'A bowl from a burl: rough it ou',
    'what woods are toxic to work with?': 'Woods to be careful with: wood ',
    'is black walnut wood toxic?': 'Woods to be careful with: wood ',
    'is cedar safe for cutting boards?': 'Cedar for a cutting board: no. ',
    'what is the hardest wood for tool handles?': 'Wood for tool handles: hickory ',
    'what wood is best for bowls?': 'Woods for bowls: for turning, g',
    'what wood is best for outdoor furniture?': 'Woods for outdoor furniture: na',
    'how do I tell oak from ash?': 'Oak from ash: look at a clean e',
    'how do I identify wood?': 'Identifying wood: plane or cut ',
    'what does board foot mean?': "A board foot is lumber's unit o",
    'how much is a walnut log worth?': "A walnut log's worth depends on",
    'how do I sell lumber?': 'Selling lumber: dry it first (a',
    'how do I store lumber?': 'Storing lumber: flat and well s',
    'how do I kill bugs in firewood or lumber?': 'Killing bugs in wood: heat is t',
    'what are powder post beetles?': 'Powderpost beetles: tiny holes ',
    'should I buy kiln dried or air dried lumber?': 'Kiln-dried or air-dried: kiln-d',
}


@pytest.mark.parametrize("question", sorted(LUMBER))
def test_each_lumber_question_reaches_its_own_answer(question):
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(None, question).startswith(LUMBER[question])


def test_a_walnut_logs_worth_is_said_in_his_currency(monkeypatch):
    import core.region

    monkeypatch.setattr(core.region, "money", lambda amount, spec=",.2f": f"£{format(amount, spec)}")
    said = craft_rules.craft_rule(None, "how much is a walnut log worth?")
    assert "£1 to £3" in said and "$" not in said


def test_board_feet_in_a_log_reach_the_log_scale():
    assert _own_tool_for(SimpleNamespace(), "how do I calculate board feet in a log?") == ("log_board_feet", True)


def test_walnut_is_still_safe_for_cutting_boards():
    assert craft_rules.craft_rule(None, "is walnut safe for cutting boards?").startswith("Walnut for cutting boards: yes")
