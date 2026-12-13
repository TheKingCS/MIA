"""The second houseplant sweep: everyday houseplant questions answered in code.

What it is: the tests for the second houseplant sweep (2026-12-13), in which 25 of 40 everyday houseplant questions
went to the model, and "why is my plant leggy?" got the seedlings' answer.
What it does: checks each of those questions now has a route to grow_rule and the answer recorded (crop_growing's
`INDOOR_TWO`), that seedlings keep their own leggy answer, and that the pet-safe list warns about lilies.
How: `_own_tool_for` picks the tool and `crop_growing.grow_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import crop_growing
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    "why are the tips of my plant's leaves brown?": 'Brown leaf tips: most often dry',
    'how do I know if my plant needs repotting?': 'When a plant needs repotting: r',
    'what is the best soil for houseplants?': 'Soil for houseplants: a bagged ',
    'how do I get rid of mealybugs?': 'Mealybugs (white cottony fluff ',
    'what houseplants are easy to care for?': 'Easy houseplants: snake plant, ',
    'what houseplants do well in low light?': 'Houseplants for low light: ZZ p',
    'how do I care for a pothos?': 'A pothos: very easy. Bright, in',
    'how do I care for a peace lily?': 'A peace lily: medium to low, in',
    'how do I care for a monstera?': 'A monstera: bright, indirect li',
    'how often should I water a succulent?': 'Watering succulents: soak and d',
    'how do I propagate succulents?': 'Propagating succulents: twist o',
    'how do I save an overwatered plant?': 'Saving an overwatered plant: st',
    'should I mist my houseplants?': 'Misting houseplants: it raises ',
    'how do I increase humidity for plants?': 'More humidity for plants: a hum',
    'should I fertilize houseplants in winter?': 'Feeding houseplants: a balanced',
    'how often should I fertilize houseplants?': 'Feeding houseplants: a balanced',
    'why is my plant leggy?': "A leggy houseplant: it's reachi",
    'how do I care for a poinsettia?': 'A poinsettia: a bright spot wit',
    'how do I care for a jade plant?': 'A jade plant: as much sun as yo',
    'how do I water plants while on vacation?': "Watering plants while you're aw",
    'what houseplants are safe for cats?': 'Houseplants safe for cats (and ',
    'how do I clean houseplant leaves?': 'Cleaning houseplant leaves: wip',
    'can I use tap water for houseplants?': 'Tap water for houseplants: fine',
    'how do I care for a spider plant?': 'A spider plant: easy. Bright, i',
    'how do I care for a rubber plant?': 'A rubber plant: bright, indirec',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_houseplant_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert crop_growing.grow_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_leggy_seedlings_keep_their_own_answer():
    """Narrowing the seedlings' leggy row for houseplants left seedlings with it."""
    for question in ("why are my seedlings leggy?", "my tomato starts are leggy"):
        assert crop_growing.grow_rule(SimpleNamespace(), question).startswith("Leggy seedlings")


def test_the_pet_safe_list_warns_about_lilies():
    """Lilies kill cats, so the list of safe plants names them as ones to keep away."""
    assert "lilies (deadly to cats" in crop_growing.grow_rule(SimpleNamespace(), "what houseplants are safe for cats?")
