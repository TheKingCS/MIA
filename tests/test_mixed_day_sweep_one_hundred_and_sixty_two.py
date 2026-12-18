"""A hundred-and-sixty-second mixed day (2026-12-18): the hunt and the catch said as they are.

What it is: the hunting and fishing sentences that went to the model ("the decoys aren't working", "the smoked fish
is too dry", "the rabbit has spots on the liver", which now gets a tularemia warning), and salty jerky, which got
"add more of everything else". What it does: checks each reaches woods_rule (or making_food, for jerky) with its own
answer, and that nearby sentences (meat in the freezer, a rabbit eating hay, a full cooler) aren't routed there. How:
through `_own_tool_for`, `woods_rules.woods_rule` and `kitchen_making.making_food`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.kitchen_making import making_food
from core.woods_rules import woods_rule

ANSWERS = {
    'the fish tastes muddy': "Fish that tastes muddy: it's i",
    "the trail camera isn't taking pictures": "A trail camera that isn't work",
    'the deer stand is wobbly': 'A wobbly tree stand: get down ',
    "the decoys aren't working": 'Decoys not working: birds see ',
    'the reel is slipping': 'A reel slipping line: tighten ',
    'the hooks keep snagging': 'Hooks snagging: fish weedless ',
    'the deer is hanging too long': 'How long a deer can hang: only',
    'the meat has hair on it': 'Hair on the meat: pick it off ',
    'the fish fillets have bones': 'Bones in fillets: pike and pic',
    'the smoked fish is too dry': 'Smoked fish too dry: it went t',
    'the rabbit has spots on the liver': 'White or yellow spots on a wil',
    'the squirrel has warbles': 'Warbles in a squirrel (bot fly',
    'the deer has a lump on its neck': 'A lump on a deer: most are har',
    'the ground blind is too hot': 'A ground blind too hot: open t',
    "the cooler won't keep ice": "A cooler that won't keep ice: ",
}

NEARBY = [
    'the meat is in the freezer',
    'the rabbit is eating hay',
    'the squirrel is cute',
    'the cooler is full',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_hunting_or_fishing_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(start)


def test_salty_jerky_gets_its_own_answer_not_the_cooking_one():
    assert making_food(None, "the jerky is too salty").startswith("Jerky too salty")


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_hunt(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("woods_rule", True)
