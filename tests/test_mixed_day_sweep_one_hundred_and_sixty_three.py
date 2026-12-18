"""A hundred-and-sixty-third mixed day (2026-12-18): the pond and the fish tank said as they are.

What it is: the pond sentences that went to the model ("the pond has algae", "the muskrats are digging the dam", "the
aquaponics pH is dropping"), most with an answer core/land_rules already had, plus a seeping dam and an eroding
spillway, which got the leaking pond and overflow pipe answers, and jumping koi and snails in the tank, which had none.
What it does: checks each reaches land_rule with its own answer, and that nearby sentences (a beautiful pond, a fish
tank in the garage, the bass biting) aren't routed there. How: through `_own_tool_for` and `land_rules.land_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.land_rules import land_rule

ANSWERS = {
    'the pond has algae': 'Algae in a pond comes from nut',
    'the pond level is dropping': 'A pond going low: in summer mo',
    'the pond has cattails taking over': 'Weeds in a pond: keep the edge',
    'the pond fish are dying': 'A fish kill is almost always l',
    'the pond is muddy': 'Muddy pond water is clay held ',
    'the muskrats are digging the dam': 'Muskrats tunneling in a dam ca',
    'the beavers are damming the creek': 'Beavers damming a creek: teari',
    'the aquaponics plants are yellow': 'Yellow aquaponics plants: usua',
    'the aquaponics pH is dropping': 'pH dropping in aquaponics is n',
    'the koi are jumping': 'Fish jumping or flashing (rubb',
    'the fish tank has snails everywhere': 'Snails everywhere: they boom o',
    'the pond weeds are too thick': 'Weeds in a pond: keep the edge',
    'the dam is seeping': 'A dam seeping: look at the bac',
    'the spillway is eroding': 'A spillway eroding: fix it bef',
    'the bluegill are stunted': "Fish that aren't growing: usua",
}

NEARBY = [
    'the pond is beautiful',
    'the pond is full',
    'the fish tank is in the garage',
    'the bass are biting',
    'the dam is holding',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_pond_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_pond(said):
    found = _own_tool_for(SimpleNamespace(), said)
    assert not found or found[0] != "land_rule"
