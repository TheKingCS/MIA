"""An orchard sweep two (2026-12-11): forty fruit tree, berry and grape questions put through whole turns.

What it does: checks that the twenty-five that went to the model reach land_rules (or grow_rule for a soil's pH) and
get their own answer, that elderberries are said to be cooked first, and that a fig's winter stays the winter table's.
How: `_own_tool_for` for the route, `land_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

from core.assistant_turn import _own_tool_for
from core.crop_growing import grow_rule
from core.land_rules import land_rule

ROUTED = {
    "how do I plant a fruit tree?": "Planting a fruit tree",
    "why are my apples falling off early?": "Fruit falling early",
    "what rootstock should I use?": "Choosing a rootstock",
    "how do I keep rabbits from chewing my trees?": "Keeping rabbits and voles",
    "how do I spray fruit trees organically?": "Spraying fruit trees",
    "what is dormant oil?": "Dormant oil",
    "how do I deal with apple scab?": "Apple scab",
    "how do I prune blueberries?": "Pruning blueberries",
    "how do I grow grapes?": "Growing grapes",
    "how do I prune grapes?": "Pruning grapes",
    "how do I build a grape trellis?": "A grape trellis",
    "how do I grow elderberries?": "Growing elderberries",
    "how do I grow figs?": "Growing figs",
    "how do I grow pears?": "Growing pears",
    "when do I pick pears?": "Picking pears",
    "how do I grow cherries?": "Growing cherries",
    "how do I keep birds off my berries?": "Keeping birds off berries",
    "how do I water a new tree?": "Watering trees",
    "how much should I water fruit trees?": "Watering trees",
    "how do I fertilize fruit trees?": "Fertilizing fruit trees",
    "how do I start an orchard?": "Starting a home orchard",
    "how do I grow a lemon tree indoors?": "A lemon tree indoors",
    "how do I propagate a fig?": "Propagating a fig",
    "how do I take cuttings from a currant?": "Currant and gooseberry cuttings"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_orchard_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("land_rule", True)
    assert land_rule(SimpleNamespace(), said).startswith(ROUTED[said])


def test_lowering_the_soils_ph_for_blueberries_reaches_the_garden_table():
    said = "how do I lower soil pH for blueberries?"
    assert _own_tool_for(SimpleNamespace(), said) == ("grow_rule", True)
    assert grow_rule(SimpleNamespace(), said).startswith("Making soil more acidic")


def test_elderberries_are_said_to_be_cooked_first():
    assert "Cook the berries" in land_rule(SimpleNamespace(), "how do I grow elderberries?")


def test_a_figs_winter_is_not_the_growing_answer():
    assert not (land_rule(SimpleNamespace(), "how do I grow figs through the winter?") or "").startswith("Growing figs")
