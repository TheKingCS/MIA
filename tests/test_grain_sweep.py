"""A grain sweep (2026-12-12): forty questions on threshing, milling and storing grains, beans and nuts by hand through whole turns; twenty-eight had gone to the model.

What it does: checks each now reaches its own answer, in core/kitchen_making.py (`GRAIN`, after `BREW`: hulling
and rolling oats, backyard rice, nixtamal, masa and hominy, corn dried on the cob, dry beans shelled, stored and
softened, the best acorns, nuts kept from going rancid, quinoa and its saponins, amaranth, roasted sunflower seeds,
sprouted grain flour, malt, flour without a mill and weevils) or the older rows in land_rules, making_facts,
woods_rules and crop_growing; and that pickling lime's caution rides on nixtamal and hominy.
How: `_own_tool_for` for the route, `making_food` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

FOOD = {
    'how do I grind wheat into flour?': 'Grinding flour: a grain mill (',
    'how do I hull oats?': 'Hulling oats at home is the ha',
    'how do I make rolled oats?': 'Rolled oats at home: steam hul',
    'how do I grow rice in a backyard?': 'Rice in a backyard: it needs a',
    'how do I nixtamalize corn?': 'Nixtamal (for masa and tortill',
    'how do I make masa from dried corn?': 'Nixtamal (for masa and tortill',
    'how do I dry corn on the cob?': 'Drying corn on the cob: leave ',
    'how do I shell dry beans?': 'Shelling dry beans: pull the p',
    'how do I thresh dry beans?': 'Shelling dry beans: pull the p',
    'how do I store dry beans?': 'Storing dry beans: dry them un',
    "why won't my old beans soften?": "Old beans that won't soften: b",
    'which acorns are best to eat?': 'The best acorns to eat: white ',
    "how do I store nuts so they don't go rancid?": "Storing nuts so they don't go ",
    'how do I grow quinoa?': 'Growing quinoa: it likes cool ',
    'how do I wash saponins off quinoa?': 'Washing saponins off quinoa: t',
    'how do I grow amaranth for grain?': 'Growing amaranth for grain: so',
    'how do I roast sunflower seeds?': 'Roasting sunflower seeds: soak',
    'how do I sprout grain for flour?': 'Sprouted grain flour: soak whe',
    'how do I make malt?': 'Malting barley (or wheat): soa',
    'how do I make flour without a mill?': 'Grinding without a mill or pow',
    'how do I grind corn without electricity?': 'Grinding without a mill or pow',
    'how do I make hominy?': 'Hominy is nixtamalized corn co',
    'how do I kill weevils in flour?': 'Weevils in flour: throw out fl',
}

OLDER = {
    'how do I thresh wheat by hand?': 'land_rule',
    'how do I winnow grain?': 'land_rule',
    'what grain mill should I buy?': 'making_rule',
    'how do I store wheat berries long term?': 'making_rule',
    'how long does whole wheat flour keep?': 'making_rule',
    'how do I grow oats for food?': 'land_rule',
    'how do I make cornmeal?': 'making_rule',
    'how do I leach acorns?': 'woods_rule',
    'how do I make acorn flour?': 'woods_rule',
    'how do I crack hickory nuts?': 'woods_rule',
    'how do I shell pecans?': 'woods_rule',
    'how do I harvest sunflower seeds?': 'making_rule',
    'how do I grow buckwheat?': 'land_rule',
    'how do I grow barley?': 'land_rule',
    'how do I thresh barley?': 'land_rule',
    'how do I grow flint corn?': 'grow_rule',
    'how do I store grain from mice?': 'land_rule',
}


@pytest.mark.parametrize("question", sorted(FOOD))
def test_each_grain_question_reaches_its_own_answer(question):
    """Routed to making_food, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert making_food(SimpleNamespace(), question).startswith(FOOD[question])


@pytest.mark.parametrize("question", sorted(OLDER))
def test_each_older_grain_question_reaches_the_tool_that_had_it(question):
    """Threshing, small grains, grain storage, flour's keeping, nuts and corn stay with the rows that had them."""
    assert _own_tool_for(SimpleNamespace(), question) == (OLDER[question], True)


@pytest.mark.parametrize("question", ["how do I nixtamalize corn?", "how do I make hominy?"])
def test_pickling_lime_is_said_to_be_caustic(question):
    """Cal burns skin and eyes: the caution rides on both lime answers."""
    assert "is caustic" in making_food(SimpleNamespace(), question)
