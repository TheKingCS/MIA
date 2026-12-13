"""The canning sweep: everyday canning questions answered in code.

What it is: the tests for a canning sweep (2026-12-13), in which 12 of 30 everyday canning questions went to the model,
and green beans' pressure canner, soup, chicken and crunchy pickles got a preserving lesson's step that didn't answer.
What it does: checks each of those questions now has a route to making_food and the answer recorded (kitchen_making's
`CANNING`, checked first), that the lessons stand aside for them, that chicken keeps canning_time's tested times, that
crunchy pickles get their own answer, and that low-acid foods are said to be the pressure canner's alone.
How: `_own_tool_for` picks the tool, `kitchen_making.making_food` and `lesson_answer.find` are called with the
question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import kitchen_making, lesson_answer
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what is headspace?': 'Headspace is the gap left betwe',
    'why did my jars break in the canner?': 'Jars breaking in the canner: us',
    'should I add lemon juice to canned tomatoes?': 'Lemon juice in canned tomatoes:',
    'can I double a jam recipe?': 'Doubling a jam recipe: no, not ',
    'what is pectin?': 'Pectin is a natural fiber in fr',
    'can I use table salt for pickling?': 'Table salt for pickling: no: it',
    'what vinegar for pickling?': 'Vinegar for pickling: any with ',
    'how do I sterilize jars?': 'Sterilizing jars: only needed w',
    'do I have to sterilize jars?': 'Sterilizing jars: only needed w',
    'can I stack jars in a pressure canner?': 'Stacking jars: in a pressure ca',
    'how long should canned jars sit before moving?': 'After canning, leave the jars u',
    'why did liquid leak out of my jars?': 'Liquid lost from jars (siphonin',
    'do I need a pressure canner for green beans?': 'Green beans: yes, a pressure ca',
    'can I can soup?': 'Canning soup: yes, in a pressur',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_canning_question_goes_to_its_own_answer(question):
    """Each question the model (or a lesson's step) used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert kitchen_making.making_food(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["do I need a pressure canner for green beans?", "can I can soup?",
                                      "how do I can chicken?", "how do I make pickles crunchy?"])
def test_the_preserving_lessons_stand_aside(question):
    """These have their own answers now, so no lesson's step takes them."""
    assert lesson_answer.find(question) is None


def test_canning_chicken_keeps_the_tested_times():
    """Chicken goes to canning_time, which gives the USDA's times."""
    assert _own_tool_for(SimpleNamespace(), "how do I can chicken?") == ("canning_time", True)


def test_crunchy_pickles_get_their_own_answer():
    """Crunchy pickles reach making_food's own row, not the lesson's vinegar step."""
    assert kitchen_making.making_food(SimpleNamespace(), "how do I make pickles crunchy?").startswith("Crunchy pickles")


@pytest.mark.parametrize("question", ["do I need a pressure canner for green beans?", "can I can soup?"])
def test_low_acid_foods_are_the_pressure_canner_s_alone(question):
    """Botulism: green beans and soup are said to need a pressure canner, never a water bath."""
    assert "pressure canner only" in kitchen_making.making_food(SimpleNamespace(), question)
