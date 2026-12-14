"""The twenty-seventh mixed day sweep: 30 canning, baking and making troubles said as they are, each to its answer.

What it is: the tests for a twenty-seventh mixed sweep (2026-12-14), in which 21 of 30 canning, baking and making
troubles said as statements ("the lids buckled", "the jelly is cloudy", "the lid popped up after a week") went to the
model, and "the pickles are hollow" or "the bread is gummy in the middle" got the soft-pickle or dense-bread answer.
What it does: checks each is routed to core/kitchen_making.py's making_food and gets its answer: new CANNING rows
(hollow pickles, canned tomatoes separating, buckled lids, jars losing liquid, cloudy jelly, white film on jars,
gummy bread, a hard crust, cheese that won't curdle), rows widened to hear the statement (a starter that isn't bubbling,
spots on kombucha, a slimy blob in vinegar, a tough pie crust); that a lid popping up later gets the botulism signs;
and that everyday kitchen sentences aren't routed.
How: `_own_tool_for` picks the tool and making_food is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import kitchen_making  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

# trouble -> the start of its answer, from the probe after the fix
ROUTED = {
    "the jars didn't seal": "Jars that didn't seal: check t",
    "the jam didn't set": 'Runny jam: give it time first:',
    'the pickles are soft': 'Soft pickles, by the usual cau',
    "the bread didn't rise": 'Dense bread, by the usual caus',
    'the sourdough starter smells like nail polish': 'A sourdough starter smelling o',
    'the canned tomatoes separated': 'Canned tomatoes separating (th',
    'the lids buckled': 'Buckled canning lids: the band',
    "there's liquid missing from the jars": 'Jars losing liquid (siphoning)',
    'the jelly is cloudy': 'Cloudy jelly: the juice was sq',
    'the sauerkraut has mold on top': 'On a ferment: a flat white fil',
    'the kombucha has white spots': 'A black or fuzzy kombucha scob',
    'the bread is dense': 'Dense bread, by the usual caus',
    'the jars broke in the canner': 'Jars breaking in the canner: u',
    'the pressure canner is leaking steam': 'A pressure canner not coming u',
    'the canned beans are cloudy': 'A bulging lid, a seal that pop',
    'the jam is too runny': 'Runny jam: give it time first:',
    'the pickles are hollow': 'Hollow pickles: the cucumbers ',
    'the fermented carrots are slimy': 'Sauerkraut gone wrong (the Nat',
    'the bread crust is too hard': 'A bread crust too hard: brush ',
    "the yogurt didn't set": 'Runny yogurt, the usual causes',
    "the cheese didn't curdle": "Cheese milk that won't curdle:",
    'the dehydrated apples turned brown': 'Dehydrating, by the food (the ',
    'the vinegar has a slimy blob': 'A vinegar mother is the slimy,',
    'the lid popped up after a week': 'A bulging lid, a seal that pop',
    'the pie crust is tough': 'A tough pie crust comes from t',
    'the jars have white film on the outside': 'White film on the outside of j',
    'the honey crystallized': 'Crystallized honey is still go',
    "the butter won't come together": "Butter that won't come: the cr",
    'the bread is gummy in the middle': 'Gummy bread in the middle: und',
    "the starter isn't bubbling": "A sourdough starter that won't",
}

# everyday sentences near the new route, none a kitchen trouble
NEARBY = ["the jars are on the shelf", "the jam is delicious", "the pickles are ready", "the bread smells amazing",
          "the starter is in the fridge", "the tomatoes are ripe", "the lids are new", "the bread is in the oven",
          "the cheese is aging", "the honey is from our bees", "the pie is cooling", "the butter is soft",
          "the kombucha is fizzy", "the vinegar is ready"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_canning_or_baking_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert kitchen_making.making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_everyday_kitchen_sentences_are_not_routed_to_a_trouble(said):
    assert _own_tool_for(SimpleNamespace(), said) != ("making_food", True)


def test_a_lid_that_popped_up_later_gets_the_botulism_signs():
    assert "bulging lid" in kitchen_making.making_food(None, "the lid popped up after a week")


def test_no_twenty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in kitchen_making.making_food(None, said)
