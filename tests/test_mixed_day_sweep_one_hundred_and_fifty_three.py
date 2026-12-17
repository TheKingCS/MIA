"""A hundred-and-fifty-third mixed day (2026-12-17): canning and keeping food said as it is.

What it is: the preserving sentences that went to the model ("the kombucha has a white film", "the jam has
crystals", "the potatoes in the cellar are sprouting"). What it does: checks each reaches making_food and gets its own
answer, and that nearby sentences (onions still in the garden, kombucha that's ready) aren't routed there. How:
through `_own_tool_for` and `kitchen_making.making_food`, as the earlier sweeps do.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.kitchen_making import making_food

ANSWERS = {
    'the salsa is too runny': 'Watery salsa: slicing tomatoes',
    'the kombucha has a white film': "A kombucha's top: a new, pale,",
    'the frozen corn is mushy': 'Mushy frozen vegetables: they ',
    'the potatoes in the cellar are sprouting': 'Green potatoes: the green come',
    'the squash in storage got soft spots': 'Winter squash going soft in st',
    'the fermented pickles are slimy': 'Slimy fermented pickles: throw',
    'the jam has crystals': 'Crystals in jam or jelly: too ',
    'the green beans lost liquid in the jars': 'Liquid lost from jars (siphoni',
}

NEARBY = [
    'the onions in the garden are rotting',
    'the potatoes are blooming',
    'the kombucha is ready',
    'the salsa is delicious',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_preserving_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_making_food(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)
