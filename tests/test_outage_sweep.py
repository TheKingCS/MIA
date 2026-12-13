"""The outage sweep: everyday power outage and emergency questions answered in code.

What it is: the tests for an outage and preparedness sweep (2026-12-13), in which 15 of 40 everyday questions about
outages, storms, evacuating and shutting things off went to the model.
What it does: checks each of those questions now has a route to fix_rule and the answer recorded (fix_rules'
`OUTAGE`, checked after `RULES`, and the older well backup row), that a gas stove or a grill indoors is a plain no
for carbon monoxide, that no answer writes a fixed emergency number, and that smelling gas still reaches the first-aid
floor before any route.
How: `_own_tool_for` picks the tool and `fix_rules.fix_rule` is called with the question; the first-aid floor's
`detect` is checked for the gas leak; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import first_aid_floor, fix_rules
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I keep food cold during a power outage?': 'Keeping food cold in an outage:',
    'is it safe to use a gas stove for heat?': 'No: never heat a house with a g',
    'can I use a grill indoors?': 'No: never use a grill, charcoal',
    'how do I get water if the power is out and I have a well?': 'A backup for the well, in order',
    'how do I make a 72 hour kit?': 'A 72-hour kit, one per person i',
    'how do I make an evacuation plan?': 'An evacuation plan: know two wa',
    'what should I take if I have to evacuate?': 'What to take when you evacuate ',
    'how do I shut off my gas?': 'Shutting off the gas at the met',
    'how do I shut off my water main?': 'Shutting off the water main: fi',
    'what do I do after a flood?': 'After a flood: return only when',
    'how do I know if food is safe after a power outage?': 'Is the food safe after an outag',
    'how do I keep my medicine cold without power?': 'Medicine that needs cold in an ',
    'how do I stay cool without power?': 'Staying cool without power: sta',
    'what batteries should I keep on hand?': 'Batteries to keep: AA and AAA f',
    'how do I prepare for an earthquake?': 'Preparing for an earthquake: st',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_outage_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("fix_rule", True)
    assert fix_rules.fix_rule(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ["is it safe to use a gas stove for heat?", "can I use a grill indoors?"])
def test_a_stove_or_grill_for_heat_or_indoors_is_a_plain_no(question):
    """Both can fill a closed space with carbon monoxide, so the answer starts with no."""
    answer = fix_rules.fix_rule(SimpleNamespace(), question)
    assert answer.startswith("No: never") and "carbon monoxide" in answer


def test_no_outage_answer_writes_a_fixed_emergency_number():
    """Emergency numbers differ by country, so every answer says "your emergency number"."""
    assert not any("911" in answer for _, answer in fix_rules.OUTAGE)


def test_smelling_gas_still_reaches_the_first_aid_floor():
    """A gas leak is the first-aid floor's, ahead of any route, even when the shut-off question comes with it."""
    assert first_aid_floor.detect("how do I shut off my gas? I smell gas")
