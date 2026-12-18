"""A hundred-and-sixtieth mixed day (2026-12-17): seed starting said as it is.

What it is: the seed starting sentences that went to the model ("the seedlings fell over at the soil", "the soil
blocks are drying out", "the cold frame is too cold") or got the wrong answer ("the onion seedlings are flopping
over" got transplant shock). What it does: checks each reaches grow_rule and gets its own answer, and that nearby
sentences (seeds arriving, where the seedlings are) aren't routed there. How: through `_own_tool_for` and
`crop_growing.grow_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.crop_growing import grow_rule

ANSWERS = {
    'the seedlings fell over at the soil': 'Seedlings falling over at the ',
    'the seed starting mix has mold on top': 'White fuzz or mold on seed sta',
    'the seed trays have gnats': 'Fungus gnats in seed trays: th',
    'the cucumber seedlings have curled leaves': 'Cucumber or squash seedlings w',
    'the soil blocks are drying out': 'Soil blocks drying out: they d',
    'the transplants got frosted': 'Frosted transplants: wait a da',
    'the bean seeds rotted': 'Seeds that rot before sproutin',
    'the hardening off went bad': 'Hardening off gone wrong (leav',
    'the cold frame is too cold': 'A cold frame too cold at night',
    'the seedling leaves have brown edges': 'Seedlings with brown, crispy l',
    'the squash seedlings got eaten overnight': 'Seedlings that came up and the',
    'the onion seedlings are flopping over': 'Onion seedlings flopping over ',
}

NEARBY = [
    'the seeds arrived today',
    'the seedlings are in the window',
    'the seedlings look great',
    'the seeds are in the mail',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_seed_starting_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_seed_starting(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("grow_rule", True)
