"""A hundred-and-fifty-fourth mixed day (2026-12-17): wood heat said as it is.

What it is: the wood heat sentences that went to the model or to the wrong answer ("the stove won't draw", "the cord
of wood looks short", "the stove door won't close tight", which got a house door's answer). What it does: checks each
reaches offgrid_rule and gets its own answer, and that nearby sentences (a bare stove too hot, a kitchen stove's door,
the back door) aren't routed there. How: through `_own_tool_for` and `offgrid_rules.offgrid_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.offgrid_rules import offgrid_rule

ANSWERS = {
    "the stove won't draw": "A stove that won't draw: the f",
    "the chimney won't draw": "A stove that won't draw: the f",
    'the woodpile has mice': "Mice in the woodpile: they'll ",
    'the wood is too green': 'Wood too wet to burn well: it ',
    'the firebrick cracked': 'A cracked firebox: first, whic',
    'the cord of wood looks short': 'Checking a cord: stack it tigh',
    "the stove door won't close tight": "Replacing a wood stove's door ",
    "the wood stove door won't latch": "Replacing a wood stove's door ",
}

NEARBY = [
    'the stove is too hot',
    'the wood is green and pretty',
    "the gas stove door won't close",
    "the back door won't close",
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_wood_heat_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("offgrid_rule", True)
    assert offgrid_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_wood_heat(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("offgrid_rule", True)
