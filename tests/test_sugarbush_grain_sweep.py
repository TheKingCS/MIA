"""A sugarbush, mushroom and grain sweep (2026-12-12): forty maple, nut, mushroom and grain-milling questions through whole turns; thirty-one had gone to the model.

What it does: checks each now reaches its own answer: maple sap boiled down, finished, filtered, kept, canned and
never boiled indoors, other trees to tap, hickory nuts, chestnuts stored and roasted, nuts dried, pecans shelled
and nut butter in core/woods_rules.py's `SUGARBUSH`; mushroom grow bags, spawn, straw, a wine cap bed, forcing
shiitake, lion's mane, a green bag, milling flour, choosing a mill, storing wheat berries, cornmeal, whole wheat
flour's keeping and oat flour in core/making_facts.py's `GROWN`; a tree's taps in core/maple_syrup.py; and that the
safety stays: sap boiled outdoors, horse chestnuts named poisonous, a green bag never opened indoors, pellagra.
How: `_own_tool_for` for the route, each tool's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import maple_syrup  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402
from core.making_facts import making_rule  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ANSWER = {
    "woods_rule": lambda q: woods_rule(SimpleNamespace(), q),
    "making_rule": making_rule,
    "maple_syrup": lambda q: maple_syrup.say(SimpleNamespace(), q),
}

ROUTED = {
    'how do I tap a maple tree?': ('woods_rule', 'Tapping a maple: when nights f'),
    'when should I tap maple trees?': ('maple_syrup', 'Tap in late winter, when days '),
    'how many taps can a maple tree take?': ('maple_syrup', "Taps by the tree's diameter at"),
    'how do I boil down maple sap?': ('woods_rule', 'Boiling down sap: outdoors, in'),
    'how much sap makes a gallon of syrup?': ('maple_syrup', 'For 1 gallon of syrup: about 4'),
    'how do I know when maple syrup is done?': ('woods_rule', 'Maple syrup is done at 7 F abo'),
    'how do I filter maple syrup?': ('woods_rule', 'Filtering maple syrup: filter '),
    'how do I store maple sap?': ('woods_rule', 'Keeping maple sap: it spoils l'),
    'can I tap other trees besides maple?': ('woods_rule', 'Other trees to tap: any maple '),
    'how do I can maple syrup?': ('woods_rule', 'Canning maple syrup: heat the '),
    'can I boil sap indoors?': ('woods_rule', 'Boiling sap indoors: not the m'),
    'how do I grow shiitake on logs?': ('making_rule', 'Mushrooms on logs (shiitake th'),
    'how do I inoculate mushroom logs?': ('making_rule', 'Mushrooms on logs (shiitake th'),
    'what wood is best for shiitake logs?': ('making_rule', 'Mushrooms on logs (shiitake th'),
    'how do I make a mushroom grow bag?': ('making_rule', 'A mushroom grow bag: a filter-'),
    'how do I pasteurize straw for mushrooms?': ('making_rule', 'Pasteurizing straw for mushroo'),
    'how do I make a wine cap mushroom bed?': ('making_rule', 'A wine cap mushroom bed: in sp'),
    'how long until shiitake logs fruit?': ('making_rule', 'Mushrooms on logs (shiitake th'),
    'how do I force fruit shiitake logs?': ('making_rule', 'Forcing shiitake logs to fruit'),
    "how do I grow lion's mane?": ('making_rule', "Lion's mane: on supplemented h"),
    'how do I make mushroom spawn?': ('making_rule', 'Making mushroom spawn: grain s'),
    'why is my mushroom bag green?': ('making_rule', 'Green on a mushroom bag or jar'),
    'how do I mill my own flour?': ('making_rule', 'Milling your own flour: grind '),
    'what grain mill should I buy?': ('making_rule', 'Choosing a grain mill: an impa'),
    'how do I store wheat berries long term?': ('making_rule', 'Storing wheat berries long ter'),
    'how do I make cornmeal?': ('making_rule', 'Cornmeal and ground corn: from'),
    'how do I make whole wheat flour last?': ('making_rule', 'Making whole wheat flour last:'),
    'how do I grind corn by hand?': ('making_rule', 'Cornmeal and ground corn: from'),
    'how do I make oat flour?': ('making_rule', 'Oat flour: blend rolled oats i'),
    'how do I crack black walnuts?': ('woods_rule', 'Black walnuts: gather them whe'),
    'how do I process acorns to eat?': ('woods_rule', 'Acorns are food once leached: '),
    'how do I leach acorns?': ('woods_rule', 'Acorns are food once leached: '),
    'how do I harvest hickory nuts?': ('woods_rule', 'Hickory nuts: gather them off '),
    'how do I store chestnuts?': ('woods_rule', "Storing chestnuts: they're fre"),
    'how do I dry nuts?': ('woods_rule', 'Drying nuts: in the shell, hul'),
    'how do I shell pecans fast?': ('woods_rule', 'Shelling pecans fast: soak the'),
    'how do I make nut butter?': ('woods_rule', 'Nut butter: roast the shelled '),
    'how do I roast chestnuts?': ('woods_rule', 'Roasting chestnuts: cut an X t'),
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_sugarbush_mushroom_and_grain_question_reaches_its_own_answer(question):
    """Routed to its own tool, and answered by its own row."""
    tool, start = ROUTED[question]
    assert _own_tool_for(SimpleNamespace(), question) == (tool, True)
    assert ANSWER[tool](question).startswith(start)


def test_boiling_sap_indoors_is_turned_outdoors():
    """A gallon of syrup is 39 gallons of steam: only the finish comes indoors."""
    said = woods_rule(SimpleNamespace(), "can I boil sap indoors?")
    assert "outdoors" in said and "carbon monoxide" in said


@pytest.mark.parametrize("question", ["how do I store chestnuts?", "how do I roast chestnuts?"])
def test_chestnut_answers_name_horse_chestnuts_poisonous(question):
    """Horse chestnuts and buckeyes look alike and are poisonous: both answers say so."""
    assert "poisonous" in woods_rule(SimpleNamespace(), question)


def test_a_green_mushroom_bag_is_never_opened_indoors_or_eaten():
    """Trichoderma's spores: the bag goes out closed, and nothing from it is eaten."""
    said = making_rule("why is my mushroom bag green?")
    assert "Don't open it indoors" in said and "Don't eat" in said


def test_corn_as_a_staple_names_pellagra():
    """Corn as a main food without lime causes pellagra; cornmeal's answer says so."""
    assert "pellagra" in making_rule("how do I make cornmeal?")
