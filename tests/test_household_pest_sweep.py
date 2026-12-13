"""The household pest sweep: everyday questions about pests in the house answered in code.

What it is: the tests for a household pest sweep (2026-12-13), in which 15 of 30 everyday questions about pests in
the house went to the model and rats got the mice answer.
What it does: checks each of those questions now has a route to house_fix and the answer recorded (house_fixes'
`CRITTERS_TWO`, checked just before `CRITTERS`, and its older rows), that rats get their own answer while rats in the
chicken feed don't, and that mice keep theirs.
How: `_own_tool_for` picks the tool and `house_fixes.house_fix` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import house_fixes
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I know if I have bed bugs?': 'Bed bugs: be sure first (small ',
    'how do I get rid of pantry moths?': 'Pantry moths: throw out anythin',
    'how do I get rid of silverfish?': 'Silverfish: they live on damp a',
    'how do I get rid of house flies?': 'House flies: they breed in garb',
    "what's the best mouse trap?": 'The best mouse trap: the plain ',
    'are mouse droppings dangerous?': 'Cleaning up after mice safely (',
    'how do I get rid of spiders in my house?': 'Spiders out of the house: seal ',
    'how do I get rid of ladybugs in my house?': 'Ladybugs in the house (usually ',
    'how do I know if I have termites?': 'Termites: look for mud tubes (p',
    'how do I get rid of wasps?': 'Wasps, hornets and yellow jacke',
    'how do I get rid of a bat in my house?': 'A bat in the house: close inter',
    'how do I get rid of squirrels in my attic?': 'Squirrels in the attic: find th',
    'how do I get rid of drain flies?': 'Drain flies: they breed in the ',
    'how do I get rid of centipedes?': "House centipedes: they're harml",
    'how do I keep bugs out of my house?': 'Keeping bugs out of the house: ',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_household_pest_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert house_fixes.house_fix(SimpleNamespace(), question).startswith(ROUTED[question])


def test_rats_get_their_own_answer():
    """Rats chew through what stops mice, so they get their own answer."""
    assert house_fixes.house_fix(SimpleNamespace(), "how do I get rid of rats?").startswith("Rats: they need bigger")


def test_rats_in_the_chicken_feed_are_not_the_house_s():
    """Rats at the chickens' feed are the flock's question, never the house's rat row."""
    assert not str(house_fixes.house_fix(SimpleNamespace(), "how do I keep rats out of the chicken feed?")).startswith(
        "Rats: they need")


def test_mice_keep_their_answer():
    """The rat row names rats, so mice keep theirs."""
    assert house_fixes.house_fix(SimpleNamespace(), "how do I get rid of mice in my house?").startswith("Mice: seal")
