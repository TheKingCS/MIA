"""The second laundry sweep: everyday laundry and clothing care questions answered in code.

What it is: the tests for the second laundry and clothing care sweep (2026-12-13), in which 23 of 40 everyday
questions went to the model and "how do I get deodorant marks off clothes?" was answered with a recipe for making
deodorant.
What it does: checks that each of those questions now has its own route and answer (house_fixes' `LAUNDRY_TWO`, and
craft_rule for sewing on a button), and that near misses (a gas cap, a car, dishes, chicken, making deodorant) don't.
How: `_own_tool_for` picks the tool and the tool is called directly with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import craft_rules, house_fixes
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I get sweat stains out of shirts?': 'Sweat stains: make a paste of b',
    'how do I remove rust stains from clothes?': 'Rust stains on clothes: never b',
    'how do I get paint out of clothes?': "Paint on clothes: act while it'",
    'how do I get deodorant marks off clothes?': 'Deodorant marks: rub the white ',
    'how do I keep jeans from fading?': 'Keeping jeans from fading: wash',
    'how do I wash a weighted blanket?': 'Washing a weighted blanket: rea',
    'how do I get static out of clothes?': 'Static in clothes: take things ',
    'how do I keep whites white?': 'Keeping whites white: wash them',
    'how do I wash workout clothes?': 'Washing workout clothes: soon a',
    'how do I get smell out of towels?': 'Smelly towels: wash them hot wi',
    'why are my towels not absorbent?': "Towels that won't absorb: fabri",
    'how much detergent should I use?': 'How much detergent: less than t',
    'can I wash clothes in cold water?': 'Washing in cold water: yes, for',
    'what do laundry symbols mean?': 'Laundry symbols: a tub is washi',
    'how do I wash a hat?': 'Washing a hat: a cotton or poly',
    'how do I clean sneakers?': 'Cleaning sneakers: laces and in',
    'how do I get pilling off a sweater?': 'Pilling: a fabric shaver (lint ',
    'how do I sew a button back on?': 'Sewing on a button: double thre',
    'how do I hem pants without sewing?': 'Hemming without sewing: iron-on',
    'how do I fold a fitted sheet?': 'Folding a fitted sheet: hold it',
    'how do I store winter clothes?': 'Storing winter clothes: wash or',
    'how do I get rid of moths in my closet?': 'Clothes moths: empty the closet',
    'how do I hand wash clothes?': 'Washing by hand: a clean sink o',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_laundry_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    tool = "craft_rule" if "button" in question else "house_fix"
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    answer = (craft_rules.craft_rule(None, question) if tool == "craft_rule"
              else house_fixes.house_fix(None, question))
    assert answer.startswith(ROUTED[question])


@pytest.mark.parametrize("question", [
    "how do I clean my gas cap?", "how do I hand wash my car?", "can I wash dishes in cold water?",
    "how do I clean a radiator cap?", "should I wash chicken in cold water?",
])
def test_near_misses_are_not_given_a_laundry_answer(question):
    """A cap on an engine, a car, dishes or chicken aren't laundry."""
    assert house_fixes.house_fix(None, question) is None


def test_deodorant_marks_are_not_answered_with_a_deodorant_recipe():
    """The wrong answer the sweep found: marks on clothes now get the laundry row, and making deodorant keeps its recipe."""
    assert house_fixes.house_fix(None, "how do I get deodorant marks off clothes?").startswith("Deodorant marks")
    assert craft_rules.craft_rule(None, "how do I make deodorant?").startswith("Deodorant: 3 tbsp")


def test_rust_stains_are_never_told_to_use_chlorine_bleach():
    """Chlorine bleach sets rust, so the rust answer warns against it."""
    assert "never bleach" in house_fixes.house_fix(None, "how do I remove rust stains from clothes?")
