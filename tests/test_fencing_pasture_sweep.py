"""A fencing and pasture sweep (2026-12-11): forty questions about fences, gates, pasture and clearing land through whole turns; twenty-nine had gone to the model.

What it does: checks each now reaches code with its own answer: core/shop_facts.py (corner posts, barbed wire's
tension, high-tensile, T-posts at corners and driving and pulling them, cattle panels, hanging a gate (a sagging one stays the older row's),
deer fences, a dog digging under, a muddy paddock, a washed-out drive, and the older H brace, ground rods, charger
and culvert), core/land_rules.py (rotational grazing, reseeding, mowing, thistles and weeds, frost seeding, lime and
fertilizer, clearing brush, a stump) and core/animal_facts.py (each kind's fence). Also that a fence question about
cattle, sheep, pigs or horses is never answered with a gestation, and that the stump answer says to call before you
dig. How: `_own_tool_for` for the route, each module's own function for the answer.
"""
from types import SimpleNamespace

import pytest

import tools.cloud_tests as ct

ct.stub_missing()

from core import animal_facts, land_rules, shop_facts  # noqa: E402
from core.assistant_turn import _own_tool_for  # noqa: E402

ANSWER = {"shop_rule": shop_facts.shop_rule, "land_rule": lambda said: land_rules.land_rule(None, said),
          "animal_facts": lambda said: animal_facts.say(None, said)}

ROUTED = {
    "how do I set a corner post?": ("shop_rule", "Setting a corner"),
    "what is an h brace?": ("shop_rule", "An H brace"),
    "how tight should barbed wire be?": ("shop_rule", "Barbed wire tension:"),
    "what is high tensile fence?": ("shop_rule", "High-tensile fence is"),
    "how many strands of electric fence for goats?": ("animal_facts", "Fencing for goats:"),
    "how many strands for cattle?": ("animal_facts", "Fencing for cattle:"),
    "how many ground rods do I need for an electric fence?": ("shop_rule", "Grounding an electric"),
    "what joule charger do I need?": ("shop_rule", "Sizing a fence"),
    "can I use t posts for corners?": ("shop_rule", "T-posts aren't strong"),
    "how do I drive t posts?": ("shop_rule", "Driving T-posts: a"),
    "how do I pull t posts?": ("shop_rule", "Pulling T-posts: a"),
    "what is a cattle panel?": ("shop_rule", "A cattle panel"),
    "how do I hang a farm gate?": ("shop_rule", "Hanging a farm"),
    "how do I fix a sagging gate?": ("shop_rule", "A gate that"),
    "what fence keeps deer out?": ("shop_rule", "Fencing out deer:"),
    "how tall should a deer fence be?": ("shop_rule", "Fencing out deer:"),
    "how do I keep dogs from digging under a fence?": ("shop_rule", "Stopping a dog"),
    "what is rotational grazing?": ("land_rule", "Rotational grazing: split"),
    "how do I reseed a pasture?": ("land_rule", "Reseeding a pasture:"),
    "when should I mow my pasture?": ("land_rule", "Mowing a pasture:"),
    "how do I get rid of thistles in my pasture?": ("land_rule", "Weeds in a"),
    "what is frost seeding?": ("land_rule", "Frost seeding: broadcasting"),
    "how do I fix a muddy paddock?": ("shop_rule", "Fixing a muddy"),
    "how do I lime a pasture?": ("land_rule", "Lime and fertilizer"),
    "what fertilizer for pasture?": ("land_rule", "Lime and fertilizer"),
    "how do I clear brush?": ("land_rule", "Clearing brush: cut"),
    "how do I remove a stump?": ("land_rule", "Removing a stump:"),
    "how do I build a culvert?": ("shop_rule", "Installing a culvert:"),
    "how do I fix a washed out driveway?": ("shop_rule", "Fixing a washed-out")
}


@pytest.mark.parametrize("said", sorted(ROUTED))
def test_each_fencing_and_pasture_question_gets_its_own_answer(said):
    tool, start = ROUTED[said]
    assert _own_tool_for(SimpleNamespace(), said) == (tool, True)
    assert ANSWER[tool](said).startswith(start)


@pytest.mark.parametrize("kind", ["cattle", "sheep", "pigs", "horses"])
def test_a_fence_for_each_kind_is_never_a_gestation(kind):
    answer = animal_facts.say(None, f"what fence for {kind}?")
    assert answer.startswith("Fencing") and " carries about " not in answer


def test_the_stump_answer_says_to_call_before_digging():
    assert "811" in land_rules.land_rule(None, "how do I remove a stump?")
