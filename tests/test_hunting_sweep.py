"""A hunting and fishing sweep (2026-12-11): forty questions through whole turns; twenty-one had gone to the model.

What it does: checks each now reaches core/woods_rules.py with its own answer (skinning a deer, curing venison, a
fishing rod, bait for catfish and bass, trout, ice, keeping fish fresh, a duck, a trail camera, tracking a hit deer,
where to aim, a tree stand, cleaning and storing guns, a deer hide, chronic wasting disease, ticks from a deer, aging a
deer by its teeth), that processing a deer at home reaches the kitchen's answer, that the safety lines are said (ice
thickness, a harness, unloaded and locked, never eat a positive deer, the exact cure), and that a dog's ticks and a
roof's ice are never a hunting answer. How: `_own_tool_for` for the route, `woods_rule` for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.woods_rules import woods_rule  # noqa: E402

ROUTED = {
    "how do I skin a deer?": "Skinning a deer",
    "how do I cure venison?": "Curing venison",
    "how do I set up a fishing rod?": "Setting up a fishing rod",
    "what bait should I use for catfish?": "Catfish bait",
    "what bait for bass?": "Bass bait",
    "how do I catch trout?": "Trout",
    "how do I go ice fishing safely?": "Ice: new, clear, hard ice only",
    "how thick should ice be to walk on?": "Ice: new, clear, hard ice only",
    "how do I keep fish fresh after catching?": "Keeping fish fresh",
    "how do I clean a duck?": "Cleaning a duck or goose",
    "how do I use a trail camera?": "A trail camera",
    "how do I track a wounded deer?": "Tracking a hit deer",
    "where should I aim on a deer?": "Where to aim on a deer",
    "how do I hang a tree stand safely?": "Tree stand safety",
    "how do I clean my rifle?": "Cleaning a gun",
    "how do I store guns safely?": "Storing guns safely",
    "what do I do with a deer hide?": "A deer hide",
    "can I eat a deer with chronic wasting disease?": "Chronic wasting disease",
    "how do I check a deer for ticks?": "Deer and ticks",
    "how do I age a deer by its teeth?": "Aging a deer by its teeth"
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_hunting_and_fishing_question_gets_its_own_answer(said):
    assert _own_tool_for(SimpleNamespace(), said) == ("woods_rule", True)
    assert woods_rule(None, said).startswith(ROUTED[said])


def test_processing_a_deer_at_home_is_the_kitchen_answer():
    assert _own_tool_for(SimpleNamespace(), "how do I process a deer at home?") == ("making_food", True)


def test_the_safety_lines_are_said():
    assert "Under 4 inches stay off" in woods_rule(None, "how thick should ice be to walk on?")
    assert "full-body harness" in woods_rule(None, "how do I hang a tree stand safely?")
    assert "unload it" in woods_rule(None, "how do I clean my rifle?")
    assert "ammunition locked" in woods_rule(None, "how do I store guns safely?")
    assert "never eating meat from a deer that tested positive" in woods_rule(None, "what is cwd?")
    assert "poisonous" in woods_rule(None, "how do I cure venison?")


def test_a_dogs_ticks_and_a_roofs_ice_are_never_a_hunting_answer():
    for said in ("does my dog have ticks from the deer?", "is the ice safe on my roof?"):
        assert _own_tool_for(SimpleNamespace(), said) != ("woods_rule", True), said
