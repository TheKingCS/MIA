"""The hundred-and-thirty-seventh mixed day sweep: canning and keeping food, said as they are.

What it is: the tests for a hundred-and-thirty-seventh mixed sweep (2026-12-17), in which 15 of 30 canning, freezing
and storage sentences went to the model ("the lids are bulging", "a jar cracked in the canner", "the jelly is too
runny"), nine of them with an answer core/kitchen_making already had, a bulging lid's botulism signs among them.
What it does: checks that each reaches core/kitchen_making's answer through a route of preserving statements (gated on
the table having an answer), the new rows (`PRESERVING_THREE`), that a bulging lid and cloudy canned beans get the
botulism answer, that anything still in the garden, on the vine or the tree isn't routed here (squash soft in
storage, never squash rotting on the vine), and that plain statements ("the jam is delicious") aren't routed.
How: `_own_tool_for` picks the tool and the table is called with the words; nothing touches the model.
"""

from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402

# sentence -> the start of its answer, from the probe after the fix
ROUTED = {
    'a jar cracked in the canner': 'Jars breaking in the canner: u',
    'the lids are bulging': 'A bulging lid, a seal that pop',
    'the jelly is too runny': 'Runny jam: give it time first:',
    'the canned beans look cloudy': 'A bulging lid, a seal that pop',
    "the gauge on my canner hasn't been tested": 'A dial gauge on a pressure can',
    'the fermented pickles have white film on top': 'A white film on top of a ferme',
    'the frozen corn tastes like the freezer': 'Frozen food tasting of the fre',
    'the canned peaches floated to the top': 'Fruit floating in the jars: it',
    'the applesauce is too thin': 'Thin applesauce: cook it down ',
    'the garlic turned blue in the pickles': 'Blue or green garlic in pickle',
    'the jar lids are rusty': 'Rusty lids on canned jars: rus',
    'the dill pickles are hollow': 'Hollow pickles: the cucumbers ',
    'the freezer bags got freezer burn': "Preventing freezer burn: it's ",
    'the apples in the root cellar are shriveling': 'Apples going soft: they keep b',
    'the squash is going soft in storage': 'Winter squash going soft in st',
}

# plain statements, and food still growing, none routed here
NEARBY = ["the jars are in the pantry", "the jam is delicious", "my pickles won first prize", "the canner is new",
          "the squash is ready to pick", "the apples are ripe", "the corn is tall", "the beans are up",
          "the garlic is planted", "the peaches are on sale", "the squash is rotting on the vine",
          "my pumpkins are rotting in the garden", "the apples are rotting on the tree"]


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_preserving_trouble_said_as_it_is_gets_its_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("making_food", True)
    assert making_food(None, said).startswith(ROUTED[said])


@pytest.mark.parametrize("said", NEARBY)
def test_plain_statements_and_food_still_growing_are_never_given_a_preserving_answer(said):
    assert (_own_tool_for(SimpleNamespace(), said) or ("",))[0] != "making_food"


@pytest.mark.parametrize("said", ["the lids are bulging", "the canned beans look cloudy"])
def test_a_bulging_lid_or_cloudy_canned_beans_get_the_botulism_answer(said):
    assert making_food(None, said).startswith("A bulging lid, a seal that popped up")


def test_an_untested_canner_gauge_names_botulism():
    assert "botulism" in making_food(None, "the gauge on my canner hasn't been tested")


def test_no_hundred_and_thirty_seventh_sweep_answer_carries_a_dated_sweep_note():
    for said in ROUTED:
        assert "sweep, 20" not in making_food(None, said)
