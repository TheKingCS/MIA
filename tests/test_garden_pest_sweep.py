"""The garden pest sweep: everyday garden pest questions answered in code.

What it is: the tests for a garden pest sweep (2026-12-13), in which 12 of 40 everyday questions about garden pests
and diseases went to the model.
What it does: checks each of those questions now has a route to garden_trouble and the answer recorded (its new rows,
its widened question words, and the older cabbage, beneficial insect, neem, DE and squash pollination rows), that
neem's safety names its harm to bees and fish, and that ants in the kitchen aren't the garden's.
How: `_own_tool_for` picks the tool and `garden_trouble.trouble` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import garden_trouble
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    "what's making holes in my cabbage?": 'Cabbage worms (green caterpilla',
    'what is early blight?': 'Early blight is a fungus of tom',
    'what are good bugs for the garden?': 'Attracting beneficial insects: ',
    'is neem oil safe?': 'Neem oil is one of the gentler ',
    'how do I make insecticidal soap?': 'Homemade insecticidal soap: abo',
    'how do I get rid of grubs in my garden?': 'White grubs in the garden (the ',
    'why are my bean leaves full of holes?': 'Holes in bean leaves, by the cu',
    "what's wrong with my zucchini, the fruit rots at the end?": 'Squash or cucumbers not setting',
    'should I use diatomaceous earth?': 'Diatomaceous earth: food-grade ',
    'how do I rotate crops to avoid disease?': 'Rotating crops against disease:',
    'how do I get rid of ants in my garden?': 'Ants in the garden: mostly harm',
    'how do I get rid of earwigs?': 'Earwigs: they eat other pests a',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_garden_pest_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("garden_trouble", True)
    assert garden_trouble.trouble(question).startswith(ROUTED[question])


def test_neem_s_safety_names_bees_and_fish():
    """Neem is gentle on people and pets but not on bees and fish, and the answer says so."""
    answer = garden_trouble.trouble("is neem oil safe?")
    assert "bees" in answer and "fish" in answer


def test_ants_in_the_kitchen_are_not_the_garden_s():
    """The ants row needs the garden or a plant named."""
    assert not str(garden_trouble.trouble("how do I get rid of ants in my kitchen?")).startswith("Ants in the garden")
