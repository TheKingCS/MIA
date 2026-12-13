"""The fruit tree sweep: an orchard's everyday questions answered in code.

What it is: the tests for a fruit tree sweep (2026-12-13), in which 10 of 30 everyday questions about apple, pear,
peach, plum and cherry trees went to the model.
What it does: checks each question land_rule answers has a route to it and the answer recorded (land_rules'
`ORCHARD`, with black on apple leaves, splitting fruit and young trees through winter, a pollinator asked as "do I need
two", and an apple from seed), and that deer in winter and splitting tomatoes stay off the new rows.
How: `_own_tool_for` picks the tool and `land_rules.land_rule` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I plant an apple tree?': 'Planting a fruit tree: dig a ho',
    'why is my apple tree not producing fruit?': "A fruit tree that won't fruit, ",
    'how do I thin apples?': 'Thinning apples: about 4 to 6 w',
    'how do I graft an apple tree?': 'Grafting a fruit tree, in outli',
    "what's the best rootstock for a small orchard?": 'Choosing a rootstock: it sets t',
    'do I need two apple trees to get fruit?': 'Most apple trees need a pollina',
    'how far apart do I plant fruit trees?': 'Fruit trees by their size (the ',
    'how do I protect fruit trees from deer?': 'Protecting young trees from dee',
    'how do I keep worms out of my apples?': 'Codling moth is the worm in the',
    "what's that black stuff on my apple leaves?": 'Black on apple leaves is usuall',
    'how do I treat fire blight?': 'Fire blight, a bacterial diseas',
    'how do I spray fruit trees organically?': 'Spraying fruit trees, the usual',
    'when do I spray dormant oil?': 'Dormant oil is a refined hortic',
    'why are my peaches splitting?': 'Fruit splitting: uneven water. ',
    'how do I treat peach leaf curl?': 'Peach leaf curl: red, puckered,',
    'why is my pear tree not blooming?': "A fruit tree that won't fruit, ",
    'when do I pick pears?': 'Picking pears: European pears r',
    'how do I grow cherries?': 'Growing cherries: sour (pie) ch',
    'how do I keep birds out of my cherry tree?': 'Keeping birds off berries: nett',
    'why are my plums falling off early?': 'Fruit falling early: some drop ',
    'how do I fertilize fruit trees?': 'Fertilizing fruit trees: often ',
    'how do I protect young fruit trees in winter?': 'Young fruit trees through winte',
    'how do I stop rabbits chewing my fruit trees?': 'Keeping rabbits and voles off y',
    'can I grow an apple tree from a seed?': "Apple seeds don't grow true: ev",
    'how do I store apples for winter?': 'Apples: only unbruised ones, ke',
    'how do I make cider from my apples?': 'Sweet apple cider: wash a mix o',
    'what fruit trees grow in zone 5?': 'Fruit trees by hardiness zone, ',
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fruit_tree_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_deer_in_winter_and_splitting_tomatoes_stay_off_the_new_rows():
    assert land_rule(SimpleNamespace(), "how do I protect my trees from deer in winter?").startswith("Protecting young")
    assert not (land_rule(SimpleNamespace(), "why are my tomatoes splitting?") or "").startswith("Fruit splitting")


def test_an_apple_from_seed_is_said_not_to_grow_true():
    assert land_rule(SimpleNamespace(), "can I grow an apple tree from a seed?").startswith("Apple seeds don't grow true")
