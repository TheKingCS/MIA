"""A perennials sweep (2026-12-12): forty questions on perennial fruits, nuts and vegetables through whole turns; thirty-five had gone to the model and three got wrong answers.

What it does: checks each now reaches its own answer in core/land_rules.py (`PERENNIAL`, after `PROPAGATE`: a
strawberry bed renovated, asparagus planted and picked, rhubarb's leaves, its stopping and its flowers, horseradish,
artichokes, ginger, cranberries, hardy kiwi, pawpaws, persimmons, mulberries, hazelnuts, black walnuts and
juglone, pecans, chestnuts, gooseberries, currants, honeyberries, serviceberries, sea buckthorn, aronia, the
easiest perennial vegetables, sunchokes, walking onions and a food forest); that harvesting horseradish and hazelnuts
no longer gets "which crop?" and walking onions no longer get onions from seed; and that the safety rides on the
answers (rhubarb leaves poisonous, horseradish's fumes, chokecherry told from aronia).
How: `_own_tool_for` for the route, `land_rule` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.land_rules import land_rule  # noqa: E402

LAND = {
    'how do I renovate a strawberry bed?': 'Renovating a June-bearing stra',
    'when do I plant asparagus crowns?': 'Planting asparagus crowns: in ',
    'how long until I can harvest asparagus?': 'Harvesting asparagus: cut or s',
    'how do I harvest asparagus?': 'Harvesting asparagus: cut or s',
    'when do I stop picking rhubarb?': 'When to stop picking rhubarb: ',
    'why is my rhubarb flowering?': 'Rhubarb flowering is normal, o',
    'are rhubarb leaves poisonous?': 'Rhubarb leaves are poisonous: ',
    'how do I grow horseradish?': 'Growing horseradish: plant a p',
    'when do I harvest horseradish?': 'Harvesting horseradish: dig th',
    'how do I grow artichokes?': 'Growing globe artichokes: pere',
    'how do I grow ginger root?': 'Growing ginger: buy plump orga',
    'how do I grow cranberries?': 'Growing cranberries: they need',
    'how do I grow hardy kiwi?': 'Growing hardy kiwi (kiwiberry)',
    "why isn't my kiwi vine fruiting?": "A kiwi vine that won't fruit, ",
    'how do I grow pawpaw trees?': 'Growing pawpaws: a native unde',
    'when are pawpaws ripe?': 'Ripe pawpaws: late summer to e',
    'how do I grow persimmons?': 'Growing persimmons: American p',
    'when are persimmons ripe?': 'Ripe persimmons: American pers',
    'how do I grow mulberry trees?': 'Growing mulberries: easy and f',
    'how do I grow hazelnuts?': 'Growing hazelnuts: shrubs 10 t',
    'when do I harvest hazelnuts?': 'Harvesting hazelnuts: in late ',
    'how do I harvest black walnuts?': 'Harvesting black walnuts: gath',
    "why won't anything grow under my walnut tree?": 'Nothing grows under a black wa',
    'how do I grow pecans?': 'Growing pecans: big trees, 70 ',
    'how long until a pecan tree produces nuts?': 'A pecan tree takes about 6 to ',
    'how do I grow chestnuts?': 'Growing chestnuts: Chinese and',
    'how do I grow elderberry bushes?': 'Growing elderberries: easy and',
    'how do I grow gooseberries?': 'Growing gooseberries: a hardy,',
    'how do I grow currants?': 'Growing currants: easy, hardy ',
    'how do I grow honeyberries?': 'Growing honeyberries (haskap):',
    'how do I grow serviceberries?': 'Growing serviceberries (Junebe',
    'how do I grow sea buckthorn?': 'Growing sea buckthorn: a very ',
    'how do I grow aronia berries?': 'Growing aronia (black chokeber',
    'what are the easiest perennial vegetables?': 'The easiest perennial vegetabl',
    'how do I grow sunchokes?': 'Growing sunchokes (Jerusalem a',
    'how do I keep sunchokes from spreading?': 'Keeping sunchokes from spreadi',
    'how do I grow walking onions?': 'Growing walking (Egyptian) oni',
    'how do I plant a food forest?': 'Planting a food forest: design',
}


@pytest.mark.parametrize("question", sorted(LAND))
def test_each_perennial_question_reaches_its_own_answer(question):
    """Routed to land_rule, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("land_rule", True)
    assert land_rule(SimpleNamespace(), question).startswith(LAND[question])


@pytest.mark.parametrize("question", ["when do I harvest horseradish?", "when do I harvest hazelnuts?"])
def test_harvesting_a_perennial_no_longer_asks_which_crop(question):
    """Before this sweep the harvest route answered "Which crop?"."""
    assert "Which crop" not in land_rule(SimpleNamespace(), question)


def test_walking_onions_no_longer_get_onions_from_seed():
    """A perennial onion planted from its top bulbs isn't started indoors from seed."""
    assert "start indoors" not in land_rule(SimpleNamespace(), "how do I grow walking onions?")


@pytest.mark.parametrize("question,safety", [("are rhubarb leaves poisonous?", "never feed them to livestock"),
                                             ("when do I harvest horseradish?", "fumes sting"),
                                             ("how do I grow aronia berries?", "chokecherry, whose pits")])
def test_the_safety_rides_on_the_answers(question, safety):
    """Poisonous leaves, stinging fumes and a dangerous look-alike are said with the answers that need them."""
    assert safety in land_rule(SimpleNamespace(), question)
