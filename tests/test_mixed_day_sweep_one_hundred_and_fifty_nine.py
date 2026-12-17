"""A hundred-and-fifty-ninth mixed day (2026-12-17): farm machines said as they are.

What it is: the machine sentences that went to the model ("the loader won't lift", "the hay baler isn't tying
knots") or got the wrong answer ("the disc harrow isn't cutting" had only what a harrow is). What it does: checks each
reaches equipment_rule and gets its own answer, and that nearby sentences (where the tractor is, a scratched disc)
aren't routed there. How: through `_own_tool_for` and `equipment_rules.equipment_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.equipment_rules import equipment_rule

ANSWERS = {
    "the loader won't lift": "A loader that won't lift: chec",
    "the three point hitch won't raise": "A three-point hitch that won't",
    'the mower deck is scalping': 'A mower scalping: raise the de',
    'the zero turn pulls to one side': 'A zero-turn pulling to one sid',
    'the trailer tire blew': 'A trailer tire that blew: pull',
    "the hay baler isn't tying knots": 'A square baler not tying: look',
    'the tractor is hard to shift': 'A tractor hard to shift: stop ',
    "the disc harrow isn't cutting": 'A disc harrow not cutting in: ',
}

NEARBY = [
    'the tractor is in the barn',
    'the tractor is new',
    'the disc is scratched',
    'the mower is great',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_farm_machine_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("equipment_rule", True)
    assert equipment_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_machines(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("equipment_rule", True)
