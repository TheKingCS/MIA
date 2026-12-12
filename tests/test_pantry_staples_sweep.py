"""A pantry staples sweep (2026-12-12): forty from-scratch staple questions through whole turns; thirty-two went to the model, which keeps plain recipes, and rendering lard got the hog's yield.

What it does: checks that "how do I render lard?" now gets how to render it (core/making_facts), its yield staying
with "how much lard"; that homemade mayonnaise's raw egg is answered in code with its safety (core/kitchen_making);
and that a plain recipe ("how do I make pasta from scratch?") stays the model's.
How: `_own_tool_for` for the route, `making_rule` and `making_food` for the answers.
"""
from types import SimpleNamespace

import tools.cloud_tests as ct

ct.stub_missing()

from core.assistant_turn import _own_tool_for  # noqa: E402
from core.kitchen_making import making_food  # noqa: E402
from core.making_facts import making_rule  # noqa: E402


def test_rendering_lard_gets_the_how_and_its_fire_safety():
    """Before this sweep it got how much lard a hog gives."""
    assert _own_tool_for(SimpleNamespace(), "how do I render lard?") == ("making_rule", True)
    answer = making_rule("how do I render lard?")
    assert answer.startswith("Rendering lard") and "never water" in answer


def test_how_much_lard_keeps_the_hogs_yield():
    """The yield's row still answers its own question."""
    assert making_rule("how much lard from a hog?").startswith("A 250 lb hog gives")


def test_homemade_mayonnaise_says_pasteurized_eggs():
    """Raw yolk can carry salmonella: the answer names pasteurized eggs and the fridge."""
    question = "is homemade mayonnaise safe?"
    assert _own_tool_for(SimpleNamespace(), question) == ("making_food", True)
    assert "pasteurized eggs" in making_food(SimpleNamespace(), question)


def test_a_plain_recipe_stays_the_models():
    """Plain recipes are the model's by design (core/kitchen_making's opening)."""
    assert _own_tool_for(SimpleNamespace(), "how do I make pasta from scratch?") is None
