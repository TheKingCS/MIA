"""The watering sweep: everyday garden watering questions answered in code.

What it is: the tests for a watering sweep (2026-12-13), in which 27 of 30 everyday questions about watering the garden
went to the model.
What it does: checks each of those questions now has a route to grow_rule and the answer recorded (crop_growing's
`WATERING`, checked first, and the older tomato watering row), that setting up drip still gets its setup answer
while drip's run time, pressure and winterizing get their own, and that a rain barrel's safety isn't the
how-to-water answer.
How: `_own_tool_for` picks the tool and `crop_growing.grow_rule` is called with the question; nothing touches the
model.
"""

from types import SimpleNamespace

import pytest

from core import crop_growing
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'what time of day should I water?': 'The best time to water is early',
    'is drip irrigation worth it?': 'Drip irrigation is worth it for',
    'what is a soaker hose?': 'A soaker hose is a porous hose ',
    'soaker hose vs drip irrigation?': 'Soaker hose or drip: a soaker h',
    'how long should I run my drip system?': 'How long to run drip: by the em',
    'how do I know if my plants need water?': 'Knowing when plants need water:',
    'can you overwater a garden?': 'Overwatering: yes, it happens: ',
    'how do I water tomatoes?': 'Tomatoes: about 1 to 2 inches o',
    'how deep should I water?': 'How deep to water: wet the soil',
    'should I water in the rain?': 'Watering when it rains: usually',
    'how do I water seedlings?': 'Watering seedlings: gently, wit',
    'what is a rain barrel good for?': 'A rain barrel catches roof wate',
    'can I water my garden with a rain barrel?': 'Watering from a rain barrel: ye',
    'is rain barrel water safe for vegetables?': 'Rain barrel water on vegetables',
    'how do I water a garden on a timer?': 'Watering on a timer: a battery ',
    'what is an ollas?': 'An olla is an unglazed clay pot',
    'how do I water raised beds?': 'Watering raised beds: they drai',
    'how much water do squash need?': 'Squash and their kin (zucchini,',
    'how do I save water in the garden?': 'Saving water in the garden: mul',
    'does mulch help hold water?': 'Mulch holds water: yes, 2 to 3 ',
    'why are my plants wilting in the afternoon?': 'Plants wilting in the afternoon',
    'should I water before a frost?': 'Water before a frost: yes: mois',
    "how do I water when I'm away on vacation?": "Watering while you're away: dri",
    'what pressure does drip irrigation need?': 'Drip pressure: most drip system',
    'do I need a pressure regulator for drip?': 'A pressure regulator for drip: ',
    'how do I winterize a drip system?': 'Winterizing drip: before the ha',
    'how often should I water container plants?': 'Watering containers: often dail',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_watering_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("grow_rule", True)
    assert crop_growing.grow_rule(SimpleNamespace(), question).startswith(ROUTED[question])


def test_setting_up_drip_keeps_its_setup_answer():
    """The new drip rows need run time, pressure, winter or worth; setting it up keeps the older answer."""
    assert crop_growing.grow_rule(SimpleNamespace(), "how do I set up drip irrigation?").startswith(
        "Setting up drip irrigation")


def test_a_rain_barrel_s_safety_is_not_the_how_to_water_answer():
    """Asking whether barrel water is safe gets the safety answer, never "yes" to watering from it."""
    assert crop_growing.grow_rule(SimpleNamespace(), "is rain barrel water safe for vegetables?").startswith(
        "Rain barrel water on vegetables")
