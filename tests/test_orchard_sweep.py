"""The orchard sweep (2026-12-13): everyday fruit tree and berry questions answered in code.

14 of 40 went to the model before, "how do I keep worms out of my apples?" got storing apples, and curling peach
leaves got a drought's brown leaves. Each question here must reach land_rule through its route and start with the
answer core/land_rules.ORCHARD (or an older row) gives.
"""

from types import SimpleNamespace

import pytest

from core import land_rules
from core.assistant_turn import _own_tool_for

ANSWERS = {
    'how do I plant a fruit tree?': 'Planting a fruit tree: dig a ho',
    'how far apart should I plant fruit trees?': 'Fruit trees by their size (the ',
    'what fruit trees grow in my zone?': 'Fruit trees by hardiness zone, ',
    'do I need two apple trees for pollination?': 'Most apple trees need a pollina',
    'what is a pollinator tree?': 'A pollinator tree is a second v',
    'how do I graft an apple tree?': 'Grafting a fruit tree, in outli',
    'what is a rootstock?': 'Choosing a rootstock: it sets t',
    'why is my apple tree not fruiting?': "A fruit tree that won't fruit, ",
    'why are my apples falling off early?': 'Fruit falling early: some drop ',
    'how do I thin apples?': 'Thinning apples: about 4 to 6 w',
    'when do I pick apples?': 'Picking apples: when the backgr',
    'how do I store apples?': 'Apples: only unbruised ones, ke',
    'what is fire blight?': 'Fire blight, a bacterial diseas',
    'how do I treat fire blight?': 'Fire blight, a bacterial diseas',
    'how do I stop apple scab?': 'Apple scab (olive-brown spots o',
    'what is codling moth?': 'Codling moth is the worm in the',
    'how do I keep worms out of my apples?': 'Codling moth is the worm in the',
    'when should I spray dormant oil?': 'Dormant oil is a refined hortic',
    'how do I protect fruit trees from deer?': 'Protecting young trees from dee',
    'how do I protect fruit trees from rabbits?': 'Keeping rabbits and voles off y',
    'how do I fertilize fruit trees?': 'Fertilizing fruit trees: often ',
    'how much water does a young fruit tree need?': 'Watering trees: a new one, abou',
    'why is my peach tree leaves curling?': 'Peach leaf curl: red, puckered,',
    'how do I treat peach leaf curl?': 'Peach leaf curl: red, puckered,',
    'how do I prune blueberries?': 'Pruning blueberries, in late wi',
    'how do I grow grapes?': 'Growing grapes: full sun, good ',
    'how do I prune grape vines?': 'Pruning grapes, in late winter ',
    'how do I grow figs in a cold climate?': 'Figs where winters are cold: a ',
    'how do I make apple cider?': 'Sweet apple cider: wash a mix o',
    'how do I start a small orchard?': 'Starting a home orchard: a sunn',
    'how do I plant a bare root tree?': 'Planting a bare-root tree, in e',
}


@pytest.mark.parametrize("question", sorted(ANSWERS))
def test_each_orchard_question_is_answered_in_code(question):
    """Each sweep question routes to land_rule and gets its own answer, never the model's."""
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert land_rules.land_rule(None, question).startswith(ANSWERS[question])


def test_worms_in_apples_and_curling_peach_leaves_get_their_own_answers():
    """Worms in apples are codling moth, never storing apples; curling peach leaves are leaf curl, never drought."""
    assert land_rules.land_rule(None, "how do I keep worms out of my apples?").startswith("Codling moth")
    assert land_rules.land_rule(None, "why is my peach tree leaves curling?").startswith("Peach leaf curl")
    assert land_rules.land_rule(None, "how do I store apples?").startswith("Apples: only unbruised")
