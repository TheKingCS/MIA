"""A hundred-and-fifty-fifth mixed day (2026-12-17): the wood shop said as it is.

What it is: the woodworking sentences that went to the model ("the screw stripped out", "the dust collector lost
suction", "the cutting board smells") or matched the wrong row ("the pocket hole screws are poking through" got
mending a pocket's answer). What it does: checks each reaches craft_rule and gets its own answer, and that nearby
sentences (where the wood is, a board meeting, a nice cutting board) aren't routed there. How: through
`_own_tool_for` and `craft_rules.craft_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.craft_rules import craft_rule

ANSWERS = {
    "the stain won't dry": "A tacky finish that won't dry:",
    'the screw stripped out': 'A stripped screw hole in wood:',
    'the board is twisted': 'Warping is wood moving with mo',
    'the spoon blank is checking': 'A spoon cracks from the pith (',
    'the wood has a black stain from the clamp': 'Black stains from a clamp: iro',
    'the table top is warping': 'Warping is wood moving with mo',
    'the dust collector lost suction': 'A dust collector losing suctio',
    'the saw blade is wandering': 'A saw cut wandering: a dull or',
    'the pocket hole screws are poking through': 'Pocket screws poking through: ',
    'the walnut is blotchy with oil': 'Blotchy stain: pine, cherry, m',
    'the cutting board smells': 'A smelly cutting board: scrub ',
    'the dovetails are gappy': 'Gappy dovetails: small gaps ta',
}

NEARBY = [
    'the wood is in the shed',
    'the board meeting is at 3',
    'the screws are in the drawer',
    'the cutting board is beautiful',
    'the wood is dry',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_wood_shop_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("craft_rule", True)
    assert craft_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_wood_shop(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("craft_rule", True)
