"""The organizing sweep: everyday questions about organizing and decluttering at home answered in code.

What it is: the tests for the organizing sweep (2026-12-13), in which 39 of 40 everyday questions about organizing
and decluttering went to the model.
What it does: checks each of those questions now has a route to house_fix and the answer recorded (house_fixes'
`ORGANIZE`), that the ones about her own features (your week, recipes, inbox, photos) stay with the model, and that
tax records follow the person's country.
How: `_own_tool_for` picks the tool and `house_fixes.house_fix` is called with the question; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

from core import house_fixes
from core.assistant_turn import _own_tool_for

# question -> the start of its answer, from the probe after the fix
ROUTED = {
    'how do I start decluttering?': 'Starting to declutter: one smal',
    'how do I declutter my closet?': 'Decluttering a closet: take eve',
    'how do I organize my garage?': 'Organizing a garage: empty it o',
    'how do I organize a small kitchen?': 'Organizing a small kitchen: cle',
    'how do I organize my pantry?': 'Organizing a pantry: empty it, ',
    'how do I organize under the sink?': 'Organizing under the sink: empt',
    'how do I organize my desk?': 'Organizing a desk or home offic',
    'how do I organize paperwork at home?': 'Organizing paperwork: one inbox',
    'how long should I keep tax records?': 'Keeping tax records (the IRS): ',
    'what papers should I keep?': 'Papers to keep: forever, birth ',
    'how do I organize cables?': 'Organizing cables: unplug and l',
    'how do I organize a junk drawer?': 'A junk drawer: empty it, toss t',
    'how do I organize my bathroom?': 'Organizing a bathroom: toss exp',
    'how do I organize a linen closet?': 'A linen closet: two sets of she',
    'how do I keep my house clean every day?': 'Keeping a house clean every day',
    'how do I make a cleaning schedule?': 'A cleaning schedule: daily, the',
    'how do I get motivated to clean?': 'Getting motivated to clean: set',
    'how do I fold clothes to save space?': 'Folding to save space: file-fol',
    'how do I store seasonal decorations?': 'Storing seasonal decorations: s',
    'how do I organize tools in a shed?': 'Organizing tools in a shed: get',
    'how do I organize a chest freezer?': 'Organizing a chest freezer: bas',
    'how do I organize spices?': "Organizing spices: toss what's ",
    "how do I get rid of stuff I don't need?": "Getting rid of things you don't",
    'where can I donate old clothes?': 'Donating clothes: thrift stores',
    "how do I sell things I don't need?": "Selling things you don't need: ",
    'how do I organize a small bedroom?': 'A small bedroom: a bed with dra',
    'how do I make more space in a small house?': 'More space in a small house: de',
    'how do I organize my car?': 'Organizing a car: empty the tra',
    'how do I stop clutter from building up?': 'Keeping clutter from building u',
    'how do I organize shoes?': 'Organizing shoes: keep only wha',
    'how do I organize a home office?': 'Organizing a desk or home offic',
    'how do I pack for a move?': 'Packing for a move: declutter f',
    'how do I label moving boxes?': 'Labeling moving boxes: on the t',
    'what is the konmari method?': 'The KonMari method (Marie Kondo',
}


@pytest.mark.parametrize("question", sorted(ROUTED))
def test_each_organizing_question_goes_to_its_own_answer(question):
    """Each question the model used to get has a route, and its answer starts as recorded."""
    assert _own_tool_for(SimpleNamespace(), question) == ("house_fix", True)
    assert house_fixes.house_fix(SimpleNamespace(), question).startswith(ROUTED[question])


@pytest.mark.parametrize("question", ['how do I organize kids toys?', 'how do I organize my email inbox?', 'how do I organize my digital photos?', 'how do I organize my week?', 'how do I organize recipes?'])
def test_questions_about_her_own_features_stay_with_the_model(question):
    """Your week, recipes, inbox and photos are her own tools' (the model picks them), never a general organizing row."""
    assert _own_tool_for(SimpleNamespace(), question) is None
    assert house_fixes.house_fix(SimpleNamespace(), question) is None


def test_tax_records_follow_the_persons_country(monkeypatch):
    """The IRS's years are only for the US; elsewhere the answer points to that country's tax agency."""
    import core.region
    monkeypatch.setattr(core.region, "country_of", lambda context: "US")
    assert "(the IRS)" in house_fixes.house_fix(SimpleNamespace(), "how long should I keep tax records?")
    monkeypatch.setattr(core.region, "country_of", lambda context: "GB")
    answer = house_fixes.house_fix(SimpleNamespace(), "how long should I keep tax records?")
    assert "IRS" not in answer and "your country's tax agency" in answer
