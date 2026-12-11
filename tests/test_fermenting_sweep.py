"""A fermenting and brewing sweep (2026-12-11): forty fermenting, brewing and homemade questions through whole turns;
thirty-one had gone to the model.

What it does: checks the twenty-five about method and safety now reach core/kitchen_making.py with their own answer
(mead, grape and fruit wine, beer, sanitizing, a finished fermentation, a hydrometer, alcohol by volume, a quiet
airlock, bottling, a ginger bug, ginger beer, water and milk kefir, mozzarella, cream cheese, ricotta, a slimy ferment,
kahm yeast and mold, salt, keeping it under brine, maple sugar, birch syrup, elderberry syrup), that the safety lines
are said (bottles that burst, mold means throw it out, elderberries always cooked), and that a plain recipe stays the
model's. How: `_own_tool_for` for the route, `making_food` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

ROUTED = {
    "how do I make mead?": "Mead: 3 lb",
    "how do I make wine from grapes?": "Grape wine: ripe",
    "how do I make blackberry wine?": "Fruit wine (a",
    "how do I make beer at home?": "Brewing beer, the",
    "how do I sanitize brewing equipment?": "Brewing sanitation: clean",
    "how do I know when fermentation is done?": "Fermentation is finished",
    "how do I use a hydrometer?": "Using a hydrometer:",
    "how do I calculate alcohol content?": "Alcohol by volume:",
    "why is my airlock not bubbling?": "An airlock not",
    "how do I bottle homemade wine?": "Bottling wine: only",
    "how do I make ginger beer?": "Ginger beer: simmer",
    "how do I make a ginger bug?": "A ginger bug:",
    "how do I make water kefir?": "Water kefir: 1/4",
    "how do I make milk kefir?": "Milk kefir: 1",
    "how do I make mozzarella?": "Mozzarella (30-minute): a",
    "how do I make cream cheese?": "Cream cheese: the",
    "how do I make ricotta?": "Ricotta: heat a",
    "why is my ferment slimy?": "Sauerkraut gone wrong",
    "is white film on my ferment safe?": "A flat white",
    "what is kahm yeast?": "A flat white",
    "how much salt for a ferment?": "Salt for fermenting:",
    "how do I keep ferments under the brine?": "Keeping a ferment",
    "how do I make maple sugar?": "Maple sugar: boil",
    "how do I make birch syrup?": "Birch syrup: tap",
    "how do I make elderberry syrup?": "Elderberry syrup: only"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fermenting_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


def test_the_safety_lines_are_said():
    assert "explode" in making_food(None, "how do I make ginger beer?")
    assert "throw it out" in making_food(None, "what is kahm yeast?")
    assert "always cooked" in making_food(None, "how do I make elderberry syrup?")
    assert "burst" in making_food(None, "how do I know when fermentation is done?")


def test_sauerkraut_salt_keeps_its_own_calculator():
    assert _own_tool_for(SimpleNamespace(), "how much salt for sauerkraut?") == ("kraut_salt", True)


def test_a_plain_recipe_stays_the_models():
    for said in ("how do I make apple butter?", "how do I make root beer?", "how do I make fruit leather?"):
        assert _own_tool_for(SimpleNamespace(), said) is None, said
