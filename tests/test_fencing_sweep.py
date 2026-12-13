"""The fencing sweep (2026-12-13): everyday fencing questions answered in code.

23 of 40 went to the model before. Each question here must reach its tool (shop_rule: core/shop_facts.FENCING and
older rows; animal_facts: an animal's own fence) and start with its answer. A split rail fence, a hog panel trellis and
rabbits kept out of a garden must stay the shop's: the animal rules would read them as a hive's split, a pig's
pregnancy or a rabbit's.
"""

from types import SimpleNamespace

import pytest

from core import animal_facts, shop_facts
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I build a fence?': ('shop_rule', 'Building a fence, in order: dec'),
    'how far apart should fence posts be?': ('shop_rule', 'Fence post spacing: a wood priv'),
    'how do I set a fence post in concrete?': ('shop_rule', 'Setting a fence post in concret'),
    'should I set fence posts in concrete or gravel?': ('shop_rule', 'Concrete or gravel for fence po'),
    'how do I build an h brace?': ('shop_rule', 'An H brace for a fence corner: '),
    'how do I stretch woven wire fence?': ('shop_rule', 'Stretching woven wire: braced c'),
    'how do I stretch barbed wire?': ('shop_rule', 'Stretching barbed wire: braced '),
    'what fence is best for goats?': ('animal_facts', 'Fencing for goats: they test ev'),
    'what fence is best for sheep?': ('animal_facts', 'Fencing for sheep: woven wire a'),
    'what fence keeps pigs in?': ('animal_facts', 'Fencing pigs: electric is the e'),
    'what fence is best for horses?': ('animal_facts', 'Fencing for horses: about 5 ft '),
    'how tall should a fence be for deer?': ('shop_rule', 'Fencing out deer: 8 ft tall is '),
    'how do I build a deer fence for my garden?': ('shop_rule', 'Fencing out deer: 8 ft tall is '),
    'what is high tensile fence?': ('shop_rule', 'High-tensile fence is 12.5 gaug'),
    'how do I install t posts?': ('shop_rule', 'Driving T-posts: a post driver '),
    'how do I pull t posts?': ('shop_rule', 'Pulling T-posts: a T-post pulle'),
    'how far apart should t posts be?': ('shop_rule', 'Fence post spacing: a wood priv'),
    'how do I build a wooden gate?': ('shop_rule', 'Building a wooden gate: make it'),
    'why is my gate sagging?': ('shop_rule', "A gate that won't sag: a stout "),
    'how do I hang a farm gate?': ('shop_rule', 'Hanging a farm gate: the hinge '),
    'how do I fix a sagging gate?': ('shop_rule', "A gate that won't sag: a stout "),
    'how do I build a split rail fence?': ('shop_rule', 'A split rail fence: posts with '),
    'how do I build a privacy fence?': ('shop_rule', 'A privacy fence: 4x4 posts (6x6'),
    'how do I keep chickens in a fence?': ('shop_rule', 'Keeping hens in a fence: 4 to 6'),
    'how do I keep dogs from digging under a fence?': ('shop_rule', 'Stopping a dog digging under a '),
    'how do I fix a leaning fence post?': ('shop_rule', 'Fixing a leaning fence post: di'),
    'how do I replace a rotted fence post?': ('shop_rule', 'Replacing a rotted fence post: '),
    'how long do treated fence posts last?': ('shop_rule', 'Treated fence posts: ground-con'),
    'what wood is best for fence posts?': ('shop_rule', 'The best wood for fence posts: '),
    'how do I build a cattle panel fence?': ('shop_rule', 'A cattle panel fence: 16 ft by '),
    'how do I build a hog panel trellis?': ('shop_rule', 'A hog or cattle panel trellis ('),
    'how do I put up a temporary fence?': ('shop_rule', 'A temporary fence: electric pol'),
    'how do I use electric netting?': ('animal_facts', 'Electric poultry netting: a por'),
    'how do I build a fence on a slope?': ('shop_rule', 'A fence on a slope: wire fences'),
    'how do I fence a garden from rabbits?': ('shop_rule', 'Fencing rabbits out of a garden'),
    'how close to the property line can I build a fence?': ('shop_rule', 'How close to a property line a '),
}


def _answer(tool, question):
    """The answer the question's tool gives, called the way the turn calls it."""
    return shop_facts.shop_rule(question) if tool == "shop_rule" else animal_facts.say(None, question)


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_fencing_question_is_answered_in_code(question):
    """Each sweep question routes to its tool and gets its own answer, never the model's."""
    tool, start = ANSWERS[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert _answer(tool, question).startswith(start)


def test_fences_named_like_animals_stay_the_shops():
    """A split rail fence, a hog panel trellis and rabbits out of a garden route to the shop, never the animals."""
    for question in ("how do I build a split rail fence?", "how do I build a hog panel trellis?",
                     "how do I fence a garden from rabbits?"):
        assert _own_tool_for(SimpleNamespace(), question) == ("shop_rule", True)


def test_barbed_wire_says_to_stand_aside():
    """Stretching barbed wire warns that a snapped wire whips."""
    assert "snapped wire whips" in shop_facts.shop_rule("how do I stretch barbed wire?")
