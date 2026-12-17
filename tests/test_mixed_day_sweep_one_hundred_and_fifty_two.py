"""A hundred-and-fifty-second mixed day (2026-12-17): bees said as they are.

What it is: the beekeeping sentences that went to the model ("the queen isn't laying", "the skunk is scratching at
the hive", "the mouse got in the hive"). What it does: checks each reaches animal_facts and gets its own answer, and
that nearby sentences (a skunk under the porch, a queen laying well) don't get a bee answer. How: through
`_own_tool_for` and `animal_facts.say`, as the earlier sweeps do.
"""

from types import SimpleNamespace

import pytest

from core.animal_facts import say
from core.assistant_turn import _own_tool_for

ANSWERS = {
    "the queen isn't laying": 'A queen not laying: first, is ',
    'the queen stopped laying': 'A queen not laying: first, is ',
    'the ants are in the hive': 'Ants in a hive: a strong hive ',
    'the skunk is scratching at the hive': 'A skunk at the hive: scratched',
    'the hive is full of drones': 'Only drones hatching (raised b',
    "the bees won't go up into the super": 'Bees not moving into the super',
    'the mouse got in the hive': 'A mouse in the hive: they move',
}

NEARBY = [
    'the skunk is under the porch',
    'the queen is laying well',
    'the mouse is in the kitchen',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_bee_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("animal_facts", True)
    assert say(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_get_no_bee_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("animal_facts", True)
