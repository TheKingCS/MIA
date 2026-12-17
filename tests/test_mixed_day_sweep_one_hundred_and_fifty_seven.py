"""A hundred-and-fifty-seventh mixed day (2026-12-17): the orchard said as it is.

What it is: the fruit tree, berry and nut sentences that went to the model ("the apple tree has scab", "the fig
froze back", "the pecans are empty", which had only a how-to-grow-pecans answer). What it does: checks each reaches
land_rule and gets its own answer, and that nearby sentences (fruit that's delicious, where a tree is, a family or
Christmas tree) aren't routed there. How: through `_own_tool_for` and `land_rules.land_rule`.
"""

from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.land_rules import land_rule

ANSWERS = {
    'the apple tree has scab': 'Apple scab: olive-green to bla',
    'the tree bark is split': 'A split tree trunk: a split wh',
    'the grafted tree has suckers': 'Suckers at the base of a fruit',
    'the fig froze back': 'A fig frozen back: wait. Figs ',
    'the blueberry leaves are yellow': 'Yellow blueberry leaves: most ',
    'the grapes have black rot': 'Grapes rotting on the vine: bl',
    'the blackberry canes died': 'Blackberry or raspberry canes ',
    'the tree has too much fruit': 'Too much fruit: thin it, or th',
    'the cedar apple rust is on the apple leaves': 'Cedar-apple rust: bright yello',
    'the pecans are empty': 'Empty nuts (pecans, walnuts, h',
    'the walnut tree is dropping nuts early': 'Walnuts dropping early: some d',
    "the elderberries aren't ripening": 'Elderberries not ripening: the',
}

NEARBY = [
    'the apples are delicious',
    'the tree is in the front yard',
    'the apple tree is beautiful',
    'the family tree is long',
    'the christmas tree is up',
    'the grapes are ripe',
]


@pytest.mark.parametrize("said, start", sorted(ANSWERS.items()))
def test_each_orchard_trouble_said_as_it_is_gets_its_own_answer(said, start):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(None, said).startswith(start)


@pytest.mark.parametrize("said", NEARBY)
def test_nearby_sentences_are_not_routed_to_the_orchard(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("land_rule", True)
