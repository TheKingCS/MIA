"""The second lawn sweep: everyday lawn care questions answered in code.

What it is: the tests for the second lawn sweep (2026-12-13), in which 20 of 40 everyday lawn questions went to the
model.
What it does: checks each of those questions now has a route to land_rule and the answer recorded (land_rules'
`LAWN_TWO`, and older rows for brown patches, lime and leveling), and that the weed killer answer never sends the
person to a product that kills the grass too.
How: `_own_tool_for` picks the tool and `land_rules.land_rule` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import land_rules
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how often should I mow my lawn?': 'How often to mow: by growth, no',
    'how do I get rid of dandelions?': 'Dandelions: dig them out with a',
    'what time of day should I water grass?': 'When to water grass: early morn',
    'why does my lawn have brown patches?': 'A lawn turning yellow or brown:',
    'how do I fix dog urine spots on grass?': 'Dog urine spots: soak the spot ',
    'how do I make my lawn greener?': 'A greener lawn: feed it at the ',
    'how do I start a lawn from seed?': 'A lawn from seed: early fall fo',
    'should I lime my lawn?': "Lime by a soil test's numbers, ",
    'how do I level a bumpy lawn?': 'Leveling a yard: for small dips',
    'how do I lay sod?': 'Laying sod: prepare the soil li',
    'how long after seeding can I mow?': "Mowing new grass: when it's abo",
    'how do I get rid of mushrooms in my lawn?': 'Mushrooms in a lawn: they come ',
    'how do I kill weeds without killing grass?': 'Killing weeds but not grass: a ',
    'how do I prepare my lawn for winter?': 'A lawn ready for winter: keep m',
    'when should I stop mowing in the fall?': 'When to stop mowing in fall: wh',
    'how do I get rid of ants in my lawn?': 'Ants in the lawn: most do no ha',
    'how much grass seed do I need?': 'How much grass seed: by the bag',
    'how do I keep grass from growing in flower beds?': 'Keeping grass out of flower bed',
    'what is the best grass for full sun?': 'Grass for full sun: in warm cli',
    'how do I care for a new lawn?': 'Caring for a new lawn: keep the',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_lawn_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert land_rules.land_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_killing_weeds_in_a_lawn_warns_off_glyphosate():
    """A non-selective weed killer kills grass too, so the answer names it as the one not to use."""
    answer = land_rules.land_rule(SimpleNamespace(), "how do I kill weeds without killing grass?")
    assert "never a non-selective one like glyphosate" in answer


def test_mushrooms_in_the_lawn_are_picked_before_kids_or_pets_eat_them():
    """Some lawn mushrooms are poisonous, so the answer says to pick them."""
    assert "some are poisonous" in land_rules.land_rule(SimpleNamespace(), "how do I get rid of mushrooms in my lawn?")
