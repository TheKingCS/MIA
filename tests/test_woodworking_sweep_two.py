"""The second woodworking sweep: everyday woodworking questions answered in code.

What it is: the tests for a woodworking sweep (2026-12-13), in which 18 of 40 everyday woodworking questions went
to the model and three got the wrong answer: "board feet" got feet for a cutting board, "splitting when I screw it"
got drying cracks, and "joints without screws" got the lesson's butt joint with screws.
What it does: checks each of those questions now has a route to craft_rule and the answer recorded (craft_rules'
`WOOD_THREE`, checked last, and older rows), that the older rows those three wrongly hit still answer their own
questions, that the oily rags answer fits both "how do I dispose" and "can they catch fire", and that stripping an
old finish warns about lead paint.
How: `_own_tool_for` picks the tool and `craft_rules.craft_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules, lesson_answer
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I sand wood smoothly?': 'Sanding wood smooth: start at t',
    'how do I keep pine from blotching when I stain it?': 'Blotchy stain: pine, cherry, ma',
    'how long does polyurethane take to dry?': "Polyurethane's drying time: oil",
    'how long should wood glue clamp?': 'Clamping wood glue: 30 to 60 mi',
    'how do I fill nail holes in wood?': 'Filling nail holes in wood: set',
    'how do I fix a crack in wood?': 'Fixing a crack in wood: a hairl',
    'how do I dry green wood?': 'Drying green wood: seal the end',
    "what's the difference between hardwood and softwood?": 'Hardwood and softwood: hardwood',
    'how do I flatten a board with a hand plane?': 'Flattening a board with a hand ',
    'how do I measure board feet?': 'Board feet: thickness in inches',
    'how do I square up rough lumber?': 'Milling rough lumber square (fo',
    'how do I finish a wooden bowl?': 'Finishing a wooden bowl: for fo',
    'how do I prevent wood from warping?': 'Keeping lumber from warping as ',
    'how do I remove old finish from wood?': 'Removing an old finish: a chemi',
    'how do I make wood joints without screws?': 'Joints without screws: glue alo',
    'how do I keep wood from splitting when I screw it?': 'Keeping wood from splitting at ',
    "what's the best way to cut plywood?": 'Cutting plywood without splinte',
    'how do I make a wood burning design?': 'Burning a design into wood (pyr',
    'what safety gear do I need for woodworking?': 'Safety gear in the shop: safety',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_woodworking_question_goes_to_its_own_answer(question):
    """Each question the model used to get, or got wrong, has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("craft_rule", True)
    assert craft_rules.craft_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question, start", [
    ("how do I put feet on a cutting board?", "Feet on a cutting board"),
    ("how do I keep my slabs from cracking?", "Keeping wood from cracking"),
])
def test_the_rows_that_took_the_wrong_questions_keep_their_own(question, start):
    """Narrowing the cutting-board feet and cracking rows left their own questions with them."""
    assert craft_rules.craft_rule(SimpleNamespace(), question).startswith(start)


def test_joints_without_screws_skip_the_lesson():
    """The joints lesson opens with screws, so a question asking for none doesn't get it."""
    assert lesson_answer.find("how do I make wood joints without screws?") is None


def test_the_oily_rags_answer_fits_both_ways_of_asking():
    """One answer serves "how do I dispose of them" and "can they catch fire", so it no longer opens with "Yes"."""
    for question in ("how do I dispose of oily rags?", "can linseed oil rags catch fire?"):
        assert craft_rules.craft_rule(SimpleNamespace(), question).startswith("Oily rags can catch fire by themselves")


def test_stripping_an_old_finish_warns_about_lead_paint():
    """Sanding or scraping old lead paint is a poisoning risk, so the answer says to test it first."""
    answer = craft_rules.craft_rule(SimpleNamespace(), "how do I remove old finish from wood?")
    assert "may contain lead: test it" in answer
