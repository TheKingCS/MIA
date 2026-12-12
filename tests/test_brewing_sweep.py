"""A brewing sweep (2026-12-12): forty questions on mead, kombucha, kefir, vinegar, sodas, beer, hops, wine, yogurt, ferments and sourdough through whole turns; fifteen had gone to the model and two got wrong answers.

What it does: checks each now reaches its own answer in core/kitchen_making.py (`BREW`, checked first: mead's time
and a stuck one, a kombucha scoby grown and judged, fizzy kombucha, a vinegar mother, bursting bottles, hops grown
and harvested, wild berry and dandelion wine, an airlock, aging wine, wine gone to vinegar, runny yogurt, a starter
that won't rise, and kahm yeast's older row); that "when do I harvest hops?" no longer gets "which crop?" and a
starter that won't rise no longer gets dense bread's causes; that hard cider from juice reaches making_facts; and that
the safety rides on the answers (bottles that burst, hops poisonous to dogs, moldy scobies thrown out).
How: `_own_tool_for` for the route, `making_food` for the answers.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

BREW = {
    'how long does mead take to ferment?': "Mead's time: the main ferment ",
    'why did my mead stop bubbling?': 'Mead stopped bubbling: first t',
    'how do I make a kombucha scoby?': 'Growing a kombucha scoby: pour',
    'why is my kombucha scoby black?': 'A black or fuzzy kombucha scob',
    'what is a vinegar mother?': 'A vinegar mother is the slimy,',
    'can homemade soda bottles explode?': 'Yes, homemade soda bottles can',
    'how do I grow hops?': 'Growing hops: plant rhizomes i',
    'how do I make wine from wild berries?': 'Wine from wild berries: be sur',
    'what is an airlock for?': 'An airlock lets the carbon dio',
    'how long should wine age?': 'Aging homemade wine: most frui',
    'why does my homemade wine taste like vinegar?': 'Wine that tastes like vinegar ',
    'why is my yogurt runny?': 'Runny yogurt, the usual causes',
    'is kahm yeast dangerous?': 'A flat white film on a ferment',
    'why is my sourdough starter not rising?': "A sourdough starter that won't",
    'when do I harvest hops?': 'Harvesting hops: in late summe',
    'how do I make kombucha fizzy?': 'Fizzy kombucha: a second ferme',
    'how do I make dandelion wine?': 'Dandelion wine: pick about 2 q',
}


@pytest.mark.parametrize("question", sorted(BREW))
def test_each_brewing_question_reaches_its_own_answer(question):
    """Routed to making_food, and answered by its own row."""
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert making_food(SimpleNamespace(), question).startswith(BREW[question])


def test_hard_cider_from_juice_reaches_making_facts():
    """making_facts already had hard cider; only this wording's route was missing."""
    assert _own_tool_for(SimpleNamespace(), "how do I make hard cider from apple juice?") == ("making_rule", True)


@pytest.mark.parametrize("question", ["can homemade soda bottles explode?", "how do I make kombucha fizzy?"])
def test_bottled_ferments_warn_that_bottles_burst(question):
    """A second ferment builds pressure: the answer says how to keep the glass from flying."""
    assert "can burst and throw glass" in making_food(SimpleNamespace(), question)


@pytest.mark.parametrize("question", ["how do I grow hops?", "when do I harvest hops?"])
def test_hops_are_said_to_be_poisonous_to_dogs(question):
    """Hops cones and spent hops can kill a dog."""
    assert "poisonous to dogs" in making_food(SimpleNamespace(), question)


def test_a_moldy_scoby_goes_with_its_batch():
    """Fuzzy mold on a scoby means the whole batch is thrown out."""
    assert "throw out the scoby and the whole batch" in making_food(SimpleNamespace(), "why is my kombucha scoby black?")
